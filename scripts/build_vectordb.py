"""构建 ChromaDB 向量索引 + BM25 索引

从 chunks/ 目录读取所有 .md 文件（包括 chunk_* 和 prefix_*），
使用 embedding 模型生成向量写入 ChromaDB，同时构建 BM25 索引。

用法:
    python scripts/build_vectordb.py
"""

import json
import os
import pickle
import re
import sys
from pathlib import Path

import chromadb
import jieba
import yaml
from rank_bm25 import BM25Okapi

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings
from app.core.embeddings import get_embedding_model


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """解析 YAML front matter，返回 (metadata, body)。容错处理 YAML 解析失败的情况。"""
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)', content, re.DOTALL)
    if not match:
        return {}, content
    raw_meta = match.group(1)
    body = match.group(2).strip()
    try:
        meta = yaml.safe_load(raw_meta) or {}
    except yaml.YAMLError:
        # YAML 解析失败时，用正则提取关键字段
        meta = _extract_meta_fallback(raw_meta)
    return meta, body


def _extract_meta_fallback(raw: str) -> dict:
    """从损坏的 YAML 中用正则提取关键元数据"""
    meta = {}
    patterns = {
        "chunk_id": r'chunk_id:\s*"([^"]*)"',
        "parent_id": r'parent_id:\s*"([^"]*)"',
        "title": r'title:\s*"([^"]*)"',
        "category_path": r'category_path:\s*"([^"]*)"',
        "summary": r'summary:\s*"([^"]*)"',
        "level_1": r'level_1:\s*"([^"]*)"',
        "level_2": r'level_2:\s*"([^"]*)"',
        "level_3": r'level_3:\s*"([^"]*)"',
        "level_4": r'level_4:\s*"([^"]*)"',
    }
    for key, pattern in patterns.items():
        m = re.search(pattern, raw)
        if m:
            meta[key] = m.group(1)
    # 提取 generated_questions
    questions = re.findall(r'-\s*"([^"]*)"', raw)
    if questions:
        meta["generated_questions"] = questions
    return meta


def _tokenize(text: str) -> list[str]:
    """jieba 分词，去除短词和标点"""
    tokens = jieba.lcut(text)
    return [t for t in tokens if len(t) > 1 and not re.match(r'^[\W\d]+$', t)]


def main():
    settings = get_settings()
    chunks_dir = settings.chunks_dir
    chroma_path = settings.chroma_path
    index_dir = Path(settings.data_dir) / "index"

    print(f"Chunks 目录: {chunks_dir}")
    print(f"ChromaDB 路径: {chroma_path}")
    print(f"索引目录: {index_dir}")

    # 读取所有 .md 文件（包括 chunk_* 和 prefix_*）
    chunk_files = sorted(Path(chunks_dir).glob("*.md"))
    # 排除非 chunk 文件（如 prefix_info.json 等）
    chunk_files = [f for f in chunk_files if f.stem.startswith(("chunk_", "prefix_"))]
    print(f"找到 {len(chunk_files)} 个文档文件")

    # 解析所有文件
    all_chunks = []  # (chunk_id, meta, body, doc_text)
    chunk_metadata = {}

    for chunk_file in chunk_files:
        content = chunk_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(content)

        if not body or len(body.strip()) < 10:
            continue

        chunk_id = meta.get("chunk_id", chunk_file.stem)

        # 将 generated_questions 拼入文档以提升检索
        questions = meta.get("generated_questions", [])
        doc_text = body
        if questions:
            doc_text = "\n".join(questions) + "\n" + body

        all_chunks.append((chunk_id, meta, body, doc_text))
        chunk_metadata[chunk_id] = {
            "filename": chunk_file.name,
            "metadata": {**meta, "content": body},
        }

    print(f"有效文档: {len(all_chunks)} 个")

    # ---- 构建 BM25 索引 ----
    print("\n[1/2] 构建 BM25 索引...")
    tokenized_corpus = [_tokenize(doc_text) for _, _, _, doc_text in all_chunks]
    bm25 = BM25Okapi(tokenized_corpus)
    bm25_data = {
        "bm25": bm25,
        "tokenized_corpus": tokenized_corpus,
        "chunk_ids": [cid for cid, _, _, _ in all_chunks],
    }
    index_dir.mkdir(parents=True, exist_ok=True)
    bm25_path = index_dir / "bm25_index.pkl"
    with open(bm25_path, "wb") as f:
        pickle.dump(bm25_data, f)
    print(f"  BM25 索引已保存: {len(bm25_data['chunk_ids'])} 条")

    # ---- 构建 ChromaDB 向量索引 ----
    print("\n[2/2] 构建 ChromaDB 向量索引...")
    embedding_model = get_embedding_model()

    client = chromadb.PersistentClient(path=chroma_path)
    try:
        client.delete_collection("bestieu_docs")
    except Exception:
        pass
    collection = client.create_collection(
        name="bestieu_docs",
        metadata={"hnsw:space": "cosine"},
    )

    batch_size = 100
    total = len(all_chunks)

    for batch_start in range(0, total, batch_size):
        batch = all_chunks[batch_start:batch_start + batch_size]

        ids = []
        documents = []
        metadatas = []

        for chunk_id, meta, body, doc_text in batch:
            chroma_meta = {}
            for k, v in meta.items():
                if isinstance(v, list):
                    chroma_meta[k] = ", ".join(str(i) for i in v)
                elif isinstance(v, (str, int, float, bool)):
                    chroma_meta[k] = v

            ids.append(chunk_id)
            documents.append(doc_text)
            metadatas.append(chroma_meta)

        embeds = embedding_model.embed_documents(documents)
        collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeds)

        print(f"  已处理 {min(batch_start + batch_size, total)}/{total}")

    print(f"\n完成！ChromaDB: {collection.count()} 条, BM25: {len(bm25_data['chunk_ids'])} 条")

    # ---- 保存 chunk_metadata ----
    metadata_path = Path(settings.chunk_metadata_path)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(chunk_metadata, f, ensure_ascii=False, indent=2)
    print(f"Chunk metadata 已保存: {len(chunk_metadata)} 条 -> {metadata_path}")


if __name__ == "__main__":
    main()
