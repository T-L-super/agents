from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    # LLM 配置
    llm_provider: str = Field(default="deepseek", alias="LLM_PROVIDER")
    llm_model: str = Field(default="deepseek-chat", alias="LLM_MODEL")
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_base_url: str = Field(default="https://api.deepseek.com", alias="LLM_BASE_URL")
    llm_temperature: float = Field(default=0.3, alias="LLM_TEMPERATURE")

    # Embedding 配置
    embedding_provider: str = Field(default="openai", alias="EMBEDDING_PROVIDER")
    embedding_model: str = Field(default="text-embedding-3-small", alias="EMBEDDING_MODEL")
    embedding_api_key: str = Field(default="", alias="EMBEDDING_API_KEY")
    embedding_base_url: str = Field(default="https://api.openai.com/v1", alias="EMBEDDING_BASE_URL")

    # 向量数据库
    vector_db: str = Field(default="chroma", alias="VECTOR_DB")
    chroma_path: str = Field(default="./data/chroma_db", alias="CHROMA_PATH")

    # 检索配置
    retrieval_top_k: int = Field(default=5, alias="RETRIEVAL_TOP_K")
    rrf_k: int = Field(default=60, alias="RRF_K")

    # 缓存配置
    cache_ttl: int = Field(default=3600, alias="CACHE_TTL")
    cache_max_size: int = Field(default=1000, alias="CACHE_MAX_SIZE")

    # 数据路径
    data_dir: str = Field(default="./data", alias="DATA_DIR")
    enriched_dir: str = Field(default="D:/公司资料/enriched", alias="ENRICHED_DIR")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    @property
    def bm25_path(self) -> str:
        return f"{self.data_dir}/index/bm25_index.pkl"

    @property
    def chunk_metadata_path(self) -> str:
        return f"{self.data_dir}/index/chunk_metadata.json"

    @property
    def parent_child_map_path(self) -> str:
        return f"{self.data_dir}/parent_child_map.json"

    @property
    def enrichment_cache_path(self) -> str:
        return f"{self.data_dir}/enrichment_cache.json"

    @property
    def chunks_dir(self) -> str:
        return f"{self.data_dir}/chunks"


@lru_cache
def get_settings() -> Settings:
    return Settings()
