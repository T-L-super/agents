"""上下文压缩模块：去除冗余信息，控制总 token 数"""

import logging
from app.core.retriever import RetrievalResult

logger = logging.getLogger(__name__)

# 单个 chunk 最大字符数（约 500 token）
MAX_CHUNK_CHARS = 2000

# 总上下文最大字符数（约 3000 token）
MAX_CONTEXT_CHARS = 12000


def _truncate_content(content: str, max_chars: int = MAX_CHUNK_CHARS) -> str:
    """截断过长的内容，保留开头和结尾"""
    if len(content) <= max_chars:
        return content
    half = max_chars // 2
    return content[:half] + "\n...(内容已截断)...\n" + content[-half:]


def _deduplicate(results: list[RetrievalResult]) -> list[RetrievalResult]:
    """去除内容高度重复的文档"""
    seen_contents: list[str] = []
    deduped: list[RetrievalResult] = []

    for r in results:
        content_prefix = r.content[:200]
        is_dup = False
        for seen in seen_contents:
            if content_prefix and seen and content_prefix[:100] == seen[:100]:
                is_dup = True
                break
        if not is_dup:
            deduped.append(r)
            seen_contents.append(content_prefix)

    return deduped


def compress_context(results: list[RetrievalResult]) -> list[RetrievalResult]:
    """压缩上下文：去重 + 截断 + 总量控制"""
    if not results:
        return results

    # Step 1: 去重
    results = _deduplicate(results)

    # Step 2: 截断单个过长文档
    compressed = []
    for r in results:
        new_content = _truncate_content(r.content)
        if len(new_content) < len(r.content):
            logger.debug(f"Truncated {r.chunk_id}: {len(r.content)} -> {len(new_content)} chars")
        compressed.append(RetrievalResult(
            chunk_id=r.chunk_id,
            title=r.title,
            category_path=r.category_path,
            content=new_content,
            score=r.score,
            source=r.source,
            images=r.images,
        ))

    # Step 3: 总量控制，按 score 排序保留高分文档
    total_chars = 0
    final: list[RetrievalResult] = []
    for r in compressed:
        chunk_len = len(r.title) + len(r.category_path) + len(r.content)
        if total_chars + chunk_len > MAX_CONTEXT_CHARS and final:
            logger.info(f"Context limit reached, kept {len(final)}/{len(compressed)} docs")
            break
        final.append(r)
        total_chars += chunk_len

    return final
