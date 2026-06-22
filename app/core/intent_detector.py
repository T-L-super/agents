"""意图判断模块 — 判断用户消息是否需要 AI 回答"""

import json
import re
import logging

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import get_settings

logger = logging.getLogger(__name__)

_INTENT_PROMPT = """你是一个意图判断助手。根据用户的消息和对话上下文，判断这条消息是否需要AI回答。

需要回答的情况：
- 明确的技术问题或使用问题（如"怎么添加学生？"）
- 对之前回答的追问或确认（如"是这样吗？""然后呢？""还有其他方法吗？"）
- 需要操作指导的请求（如"帮我看看这个怎么弄"）
- 描述问题现象（如"我这边显示报错了"）
- 不完整的消息，但结合上下文能看出是在提问题

不需要回答的情况：
- 纯粹的寒暄（"你好""谢谢""好的""嗯嗯""收到"）
- 与系统使用完全无关的闲聊
- 表达情绪但无实质问题（"666""哈哈""👍"）
- 纯图片/表情/文件（无文字内容）
- 员工之间的内部对话

{context_section}

当前消息：{message}

请以 JSON 格式输出，不要输出其他内容：{{"need_reply": true/false, "reason": "简要理由"}}"""

# 规则前置过滤：命中则直接判定为不需要回答
_NO_REPLY_PATTERNS = [
    r"^[\s]*$",                    # 空白
    r"^[\W\s]{1,3}$",             # 纯标点/符号（1-3字符）
    r"^[\U0001F600-\U0001F9FF\U00002702-\U000027B0\U0001FA00-\U0001FA6F\s]+$",  # 纯 emoji
]

_NO_REPLY_KEYWORDS = {
    "谢谢", "感谢", "thank", "thanks",
    "好的", "好", "ok", "okay", "收到", "嗯", "嗯嗯",
    "你好", "hi", "hello", "嗨",
    "再见", "拜拜", "bye",
}


class IntentDetector:
    def __init__(self):
        self._compiled_patterns = [re.compile(p) for p in _NO_REPLY_PATTERNS]

    def _rule_check(self, message: str) -> dict | None:
        """规则前置过滤。返回 None 表示规则无法判定，需交给 LLM。"""
        msg = message.strip()

        if not msg:
            return {"need_reply": False, "reason": "空消息"}

        for pat in self._compiled_patterns:
            if pat.match(msg):
                return {"need_reply": False, "reason": "非文字内容"}

        if len(msg) <= 2 and msg.lower() in _NO_REPLY_KEYWORDS:
            return {"need_reply": False, "reason": f"短回复：{msg}"}

        if msg.lower() in _NO_REPLY_KEYWORDS:
            return {"need_reply": False, "reason": f"寒暄/确认：{msg}"}

        return None

    def is_question(self, message: str, context: str | None = None) -> dict:
        """判断消息是否需要回答。

        Returns:
            {"need_reply": bool, "reason": str}
        """
        rule_result = self._rule_check(message)
        if rule_result is not None:
            logger.debug("Intent rule hit: %s -> %s", message[:30], rule_result)
            return rule_result

        context_section = ""
        if context:
            context_section = f"对话上下文：\n{context}"

        settings = get_settings()
        llm = ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            temperature=0.1,
        )
        prompt = ChatPromptTemplate.from_messages([
            ("human", _INTENT_PROMPT),
        ])
        chain = prompt | llm | StrOutputParser()

        try:
            raw = chain.invoke({
                "context_section": context_section,
                "message": message,
            })
            raw = raw.strip()
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                result = json.loads(match.group())
                result.setdefault("need_reply", True)
                result.setdefault("reason", "")
                logger.debug("Intent LLM result: msg=%s -> %s", message[:30], result)
                return result
        except Exception as e:
            logger.error("Intent detection LLM call failed: %s", e)

        return {"need_reply": True, "reason": "LLM判断失败，默认需要回复"}


_instance = None


def get_intent_detector() -> IntentDetector:
    global _instance
    if _instance is None:
        _instance = IntentDetector()
    return _instance
