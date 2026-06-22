import asyncio
import json
import pickle
import re
from dataclasses import dataclass, field
from pathlib import Path

import chromadb
import jieba
from rank_bm25 import BM25Okapi

from app.config import get_settings
from app.core.embeddings import get_embedding_model

IMAGE_PATTERN = re.compile(r'!\[.*?\]\((https?://[^\)]+)\)')


@dataclass
class RetrievalResult:
    chunk_id: str
    title: str
    category_path: str
    content: str
    score: float
    source: str  # bm25 / vector / hybrid
    images: list[str] = field(default_factory=list)


class HybridRetriever:
    def __init__(self):
        settings = get_settings()
        self.top_k = settings.retrieval_top_k
        self.rrf_k = settings.rrf_k
        self.enriched_dir = Path(settings.enriched_dir)

        # 加载 BM25 索引
        with open(settings.bm25_path, "rb") as f:
            bm25_data = pickle.load(f)
        self.bm25: BM25Okapi = bm25_data["bm25"]
        self.bm25_corpus_tokens: list[list[str]] = bm25_data["tokenized_corpus"]
        self.bm25_chunk_ids: list[str] = bm25_data["chunk_ids"]

        # 加载 chunk metadata
        with open(settings.chunk_metadata_path, "r", encoding="utf-8") as f:
            self.chunk_metadata: dict = json.load(f)

        # 初始化 ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=settings.chroma_path)
        self.chroma_collection = self.chroma_client.get_collection("bestieu_docs")

        # Embedding 模型
        self.embedding_model = get_embedding_model()

        # 图片缓存：parent_id -> list[image_url]
        self._image_cache: dict[str, list[str]] = {}

    def _get_parent_images(self, parent_id: str) -> list[str]:
        """从 enriched 原始文件中提取该文档的所有图片 URL。"""
        if parent_id in self._image_cache:
            return self._image_cache[parent_id]

        enriched_file = self.enriched_dir / f"{parent_id}.md"
        images = []
        if enriched_file.exists():
            try:
                content = enriched_file.read_text(encoding="utf-8")
                images = IMAGE_PATTERN.findall(content)
            except Exception:
                pass

        self._image_cache[parent_id] = images
        return images

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        tokens = jieba.lcut(text)
        return [t for t in tokens if len(t) > 1 and not re.match(r'^[\W\d]+$', t)]

    def _bm25_search(self, query: str, top_k: int) -> list[tuple[str, float]]:
        tokens = self._tokenize(query)
        scores = self.bm25.get_scores(tokens)
        indexed = list(enumerate(scores))
        indexed.sort(key=lambda x: x[1], reverse=True)
        return [(self.bm25_chunk_ids[i], float(s)) for i, s in indexed[:top_k] if s > 0]

    def _vector_search(self, query: str, top_k: int) -> list[tuple[str, float]]:
        query_embedding = self.embedding_model.embed_query(query)
        results = self.chroma_collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "distances"],
        )
        chunk_ids = results["ids"][0]
        distances = results["distances"][0]
        return [(cid, 1 - d / 2) for cid, d in zip(chunk_ids, distances)]

    @staticmethod
    def _rrf_fusion(
        bm25_results: list[tuple[str, float]],
        vector_results: list[tuple[str, float]],
        k: int = 60,
    ) -> list[tuple[str, float]]:
        scores: dict[str, float] = {}

        for rank, (chunk_id, _) in enumerate(bm25_results):
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank + 1)

        for rank, (chunk_id, _) in enumerate(vector_results):
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank + 1)

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return ranked

    def _build_result(self, chunk_id: str, score: float, source: str) -> RetrievalResult:
        meta = self.chunk_metadata.get(chunk_id, {})
        metadata = meta.get("metadata", {}) if isinstance(meta, dict) else {}
        parent_id = metadata.get("parent_id", "")
        images = self._get_parent_images(parent_id) if parent_id else []
        return RetrievalResult(
            chunk_id=chunk_id,
            title=metadata.get("title", ""),
            category_path=metadata.get("category_path", ""),
            content=metadata.get("content", ""),
            score=score,
            source=source,
            images=images,
        )

    def _retrieve_sync(self, query: str, k: int, rerank: bool = False) -> list[RetrievalResult]:
        bm25_results = self._bm25_search(query, k * 2)
        vector_results = self._vector_search(query, k * 2)
        return self._merge_results(query, k, bm25_results, vector_results, use_reranker=rerank)

    def _merge_results(
        self,
        query: str,
        k: int,
        bm25_results: list[tuple[str, float]],
        vector_results: list[tuple[str, float]],
        use_reranker: bool = False,
    ) -> list[RetrievalResult]:
        fused = self._rrf_fusion(bm25_results, vector_results, self.rrf_k)
        bm25_ids = {cid for cid, _ in bm25_results}
        vector_ids = {cid for cid, _ in vector_results}

        # 多取一些候选给 reranker
        candidate_k = k * 3 if use_reranker else k
        results = []
        for chunk_id, score in fused[:candidate_k]:
            if chunk_id in bm25_ids and chunk_id in vector_ids:
                source = "hybrid"
            elif chunk_id in bm25_ids:
                source = "bm25"
            else:
                source = "vector"
            results.append(self._build_result(chunk_id, score, source))

        # LLM 精排
        if use_reranker and len(results) > k:
            from app.core.reranker import rerank_with_llm
            results = rerank_with_llm(query, results, top_n=k)

        from app.core.link_expander import expand_results
        results = expand_results(results)
        return results

    def retrieve(self, query: str, top_k: int | None = None, rewrite: bool = True, rerank: bool = False) -> list[RetrievalResult]:
        k = top_k or self.top_k
        original_query = query
        if rewrite:
            from app.core.query_rewriter import get_query_rewriter
            query = get_query_rewriter().rewrite(query)
        results = self._retrieve_sync(query, k, rerank=rerank)
        if not results and query != original_query:
            results = self._retrieve_sync(original_query, k, rerank=rerank)
        return results

    async def retrieve_async(self, query: str, top_k: int | None = None, rewrite: bool = True, rerank: bool = False) -> list[RetrievalResult]:
        k = top_k or self.top_k
        original_query = query
        if rewrite:
            from app.core.query_rewriter import get_query_rewriter
            query = get_query_rewriter().rewrite(query)
        bm25_task = asyncio.to_thread(self._bm25_search, query, k * 2)
        vector_task = asyncio.to_thread(self._vector_search, query, k * 2)
        bm25_results, vector_results = await asyncio.gather(bm25_task, vector_task)
        results = await self._merge_results_async(query, k, bm25_results, vector_results, use_reranker=rerank)
        if not results and query != original_query:
            bm25_task = asyncio.to_thread(self._bm25_search, original_query, k * 2)
            vector_task = asyncio.to_thread(self._vector_search, original_query, k * 2)
            bm25_results, vector_results = await asyncio.gather(bm25_task, vector_task)
            results = await self._merge_results_async(original_query, k, bm25_results, vector_results, use_reranker=rerank)
        return results

    async def _merge_results_async(
        self,
        query: str,
        k: int,
        bm25_results: list[tuple[str, float]],
        vector_results: list[tuple[str, float]],
        use_reranker: bool = False,
    ) -> list[RetrievalResult]:
        fused = self._rrf_fusion(bm25_results, vector_results, self.rrf_k)
        bm25_ids = {cid for cid, _ in bm25_results}
        vector_ids = {cid for cid, _ in vector_results}

        candidate_k = k * 3 if use_reranker else k
        results = []
        for chunk_id, score in fused[:candidate_k]:
            if chunk_id in bm25_ids and chunk_id in vector_ids:
                source = "hybrid"
            elif chunk_id in bm25_ids:
                source = "bm25"
            else:
                source = "vector"
            results.append(self._build_result(chunk_id, score, source))

        if use_reranker and len(results) > k:
            from app.core.reranker import rerank_with_llm
            results = rerank_with_llm(query, results, top_n=k)

        from app.core.link_expander import expand_results_async
        results = await expand_results_async(results)
        return results


_retriever: HybridRetriever | None = None


def get_retriever() -> HybridRetriever:
    global _retriever
    if _retriever is None:
        _retriever = HybridRetriever()
    return _retriever
