"""LLM 精排模块：使用 LLM 对检索结果进行相关性重排序"""

import logging
import re
from app.core.generator import get_llm
from app.core.retriever import RetrievalResult

logger = logging.getLogger(__name__)

RERANK_PROMPT = """你是一个文档相关性评估专家。请根据用户问题，对以下文档的相关性进行评分（1-10分）。

用户问题：{query}

请对以下文档逐一评分，每行格式为：序号. 分数
只输出分数，不要有其他内容。

{documents}"""


def _parse_scores(text: str, count: int) -> list[float]:
    """从 LLM 输出中解析分数"""
    scores = []
    for line in text.strip().split("\n"):
        match = re.search(r'(\d+)[.、]\s*(\d+(?:\.\d+)?)', line)
        if match:
            scores.append(float(match.group(2)))
    # 如果解析失败，返回均匀分数
    while len(scores) < count:
        scores.append(5.0)
    return scores[:count]


def rerank_with_llm(
    query: str,
    results: list[RetrievalResult],
    top_n: int | None = None,
) -> list[RetrievalResult]:
    """使用 LLM 对检索结果进行精排"""
    if len(results) <= 1:
        return results

    try:
        llm = get_llm()

        # 构建文档列表
        doc_lines = []
        for i, r in enumerate(results):
            title = r.title or r.chunk_id
            content_preview = r.content[:200]
            doc_lines.append(f"{i+1}. 【{title}】{content_preview}")

        documents_text = "\n".join(doc_lines)
        prompt = RERANK_PROMPT.format(query=query, documents=documents_text)

        result = llm.invoke(prompt)
        scores = _parse_scores(result.content, len(results))

        # 按 LLM 分数重排序
        scored_results = list(zip(results, scores))
        scored_results.sort(key=lambda x: x[1], reverse=True)

        reranked = [r for r, s in scored_results]
        if top_n:
            reranked = reranked[:top_n]

        logger.info(f"LLM reranked {len(results)} docs, top scores: {[s for _, s in scored_results[:3]]}")
        return reranked

    except Exception as e:
        logger.warning(f"LLM reranking failed, using original order: {e}")
        return results[:top_n] if top_n else results
