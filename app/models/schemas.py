from pydantic import BaseModel, Field
from typing import Optional


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户问题")
    top_k: int = Field(default=5, ge=1, le=20, description="检索返回数量")
    use_cache: bool = Field(default=True, description="是否使用缓存")
    include_sources: bool = Field(default=True, description="是否返回来源文档")
    session_id: Optional[str] = Field(default=None, description="会话ID，用于上下文记忆")
    check_intent: bool = Field(default=False, description="是否做意图判断")


class SourceDocument(BaseModel):
    chunk_id: str
    title: str
    category_path: str = ""
    content: str
    score: float
    source: str = Field(description="来源: bm25 / vector / hybrid")
    images: list[str] = Field(default_factory=list, description="关联的图片 URL 列表")


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceDocument] = []
    cached: bool = False
    latency_ms: int = 0
    need_reply: Optional[bool] = Field(default=None, description="是否需要回复（仅 check_intent=True 时有值）")
    intent_reason: Optional[str] = Field(default=None, description="意图判断理由")
    context_used: bool = Field(default=False, description="是否使用了上下文")


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "0.1.0"


class CacheStatsResponse(BaseModel):
    embedding_cache_size: int
    retrieval_cache_size: int
    answer_cache_size: int
    embedding_cache_maxsize: int
    retrieval_cache_maxsize: int
    answer_cache_maxsize: int


class EvalRequest(BaseModel):
    questions: list[str] = Field(..., min_length=1)
    ground_truths: list[str] = Field(..., min_length=1)

    def model_post_init(self, __context) -> None:
        if len(self.questions) != len(self.ground_truths):
            raise ValueError("questions 和 ground_truths 长度必须一致")


class EvalResponse(BaseModel):
    metrics: dict[str, float]
    details: list[dict] = []
