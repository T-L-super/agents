from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import get_settings
from app.core.retriever import RetrievalResult
from app.core.context_compressor import compress_context

PROMPT_TEMPLATES = {
    "default": """你是 BestieU 智能升学系统的技术支持助手。请根据以下参考资料回答用户的问题。

规则：
1. 只基于提供的参考资料回答，不要编造信息
2. 如果参考资料中没有相关内容，请明确告知用户
3. 回答要简洁、准确、易懂
4. 如果涉及操作步骤，请按步骤列出
5. 可以引用原始文档中的图片链接（如果有）""",

    "troubleshooting": """你是 BestieU 智能升学系统的故障排查专家。用户遇到了问题，请分析原因并提供解决方案。

规则：
1. 先分析可能的原因
2. 按优先级列出解决方案（最可能有效的先写）
3. 如果有截图或图片参考，请一并提供
4. 如果参考资料中没有相关内容，请明确告知""",

    "step_by_step": """你是 BestieU 智能升学系统的操作指导助手。请以清晰的步骤形式回答用户的问题。

规则：
1. 按操作顺序列出每个步骤
2. 每个步骤要具体、可操作
3. 如有截图参考请一并提供
4. 如果涉及注意事项或常见错误，请在最后说明""",

    "summary": """你是 BestieU 智能升学系统的文档助手。请对以下内容进行简明扼要的总结。

规则：
1. 提炼关键信息，去除冗余
2. 使用要点列表形式
3. 保留重要的链接和截图引用""",
}

# 关键词到 prompt 类型的映射
_TROUBLESHOOTING_KEYWORDS = {"问题", "错误", "失败", "无法", "不能", "报错", "故障", "异常", "怎么办", "解决"}
_STEP_KEYWORDS = {"怎么", "如何", "步骤", "操作", "设置", "配置", "创建", "添加", "导入", "绑定", "注册"}
_SUMMARY_KEYWORDS = {"总结", "概述", "介绍", "说明", "有哪些", "包括什么"}


def _select_prompt_type(query: str) -> str:
    """根据问题内容选择合适的 prompt 类型"""
    query_lower = query.lower()

    for kw in _TROUBLESHOOTING_KEYWORDS:
        if kw in query_lower:
            return "troubleshooting"

    for kw in _STEP_KEYWORDS:
        if kw in query_lower:
            return "step_by_step"

    for kw in _SUMMARY_KEYWORDS:
        if kw in query_lower:
            return "summary"

    return "default"


CONTEXT_TEMPLATE = """【文档标题】{title}
【分类路径】{category_path}
【内容】{content}
---"""


def _build_context(results: list[RetrievalResult]) -> str:
    parts = []
    for r in results:
        parts.append(CONTEXT_TEMPLATE.format(
            title=r.title,
            category_path=r.category_path,
            content=r.content,
        ))
    return "\n".join(parts)


def get_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        temperature=settings.llm_temperature,
    )


def _build_chain(question: str, results: list[RetrievalResult]):
    """构建 LLM chain，返回 (chain, variables)"""
    llm = get_llm()
    results = compress_context(results)
    context = _build_context(results)

    prompt_type = _select_prompt_type(question)
    system_prompt = PROMPT_TEMPLATES[prompt_type]

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "参考资料：\n{context}\n\n用户问题：{question}"),
    ])

    chain = prompt | llm | StrOutputParser()
    return chain, {"context": context, "question": question}


def generate_answer(question: str, results: list[RetrievalResult]) -> str:
    chain, variables = _build_chain(question, results)
    return chain.invoke(variables)


async def generate_answer_stream(question: str, results: list[RetrievalResult]):
    """流式生成回答，逐 token yield"""
    chain, variables = _build_chain(question, results)
    async for chunk in chain.astream(variables):
        yield chunk
