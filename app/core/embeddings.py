from langchain_core.embeddings import Embeddings
from openai import OpenAI

from app.config import get_settings


class QwenEmbeddings(Embeddings):
    """千问 DashScope embedding，直接发送文本而非 token。"""

    def __init__(self, model: str, api_key: str, base_url: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # DashScope 单次最多 6 条，分批处理
        all_embeddings = []
        batch_size = 6
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            resp = self.client.embeddings.create(model=self.model, input=batch)
            all_embeddings.extend([d.embedding for d in resp.data])
        return all_embeddings

    def embed_query(self, text: str) -> list[float]:
        resp = self.client.embeddings.create(model=self.model, input=[text])
        return resp.data[0].embedding


def get_embedding_model() -> QwenEmbeddings:
    settings = get_settings()
    return QwenEmbeddings(
        model=settings.embedding_model,
        api_key=settings.embedding_api_key,
        base_url=settings.embedding_base_url,
    )
