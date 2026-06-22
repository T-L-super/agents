"""查询重写模块：将模糊/简短的用户问题改写为更精确的检索查询"""

import logging
from app.core.generator import get_llm

logger = logging.getLogger(__name__)

REWRITE_PROMPT = """你是一个文档检索优化助手。请将用户的问题改写成更适合文档检索的形式。

规则：
1. 保留原意，不要改变问题的核心含义
2. 补充必要的上下文信息（如系统名称 BestieU）
3. 将口语化表达转换为更精确的技术表述
4. 如果问题已经很清晰，直接返回原问题
5. 只输出改写后的问题，不要有其他内容

用户问题：{query}

改写后的问题："""


class QueryRewriter:
    def __init__(self):
        self._llm = None

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_llm()
        return self._llm

    def rewrite(self, query: str) -> str:
        """将模糊问题改写为更精确的检索查询"""
        try:
            prompt = REWRITE_PROMPT.format(query=query)
            result = self.llm.invoke(prompt)
            rewritten = result.content.strip()
            if rewritten and rewritten != query:
                logger.info(f"Query rewritten: '{query}' -> '{rewritten}'")
                return rewritten
            return query
        except Exception as e:
            logger.warning(f"Query rewrite failed, using original: {e}")
            return query


_rewriter: QueryRewriter | None = None


def get_query_rewriter() -> QueryRewriter:
    global _rewriter
    if _rewriter is None:
        _rewriter = QueryRewriter()
    return _rewriter
