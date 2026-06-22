import hashlib
from cachetools import TTLCache
from app.config import get_settings


class CacheManager:
    def __init__(self):
        settings = get_settings()
        maxsize = settings.cache_max_size

        # Embedding 缓存：文本向量几乎不变，TTL 24 小时
        self.embedding_cache: TTLCache = TTLCache(maxsize=maxsize * 10, ttl=86400)
        # 检索缓存：相同查询的检索结果，TTL 6 小时
        self.retrieval_cache: TTLCache = TTLCache(maxsize=maxsize * 5, ttl=21600)
        # 答案缓存：高频查询的答案，TTL 1 小时
        self.answer_cache: TTLCache = TTLCache(maxsize=maxsize, ttl=3600)
        self._hits = {"embedding": 0, "retrieval": 0, "answer": 0}
        self._misses = {"embedding": 0, "retrieval": 0, "answer": 0}

    @staticmethod
    def _make_key(text: str) -> str:
        normalized = text.strip().lower()
        return hashlib.sha256(normalized.encode()).hexdigest()[:16]

    def get_embedding(self, text: str):
        key = self._make_key(text)
        result = self.embedding_cache.get(key)
        if result is not None:
            self._hits["embedding"] += 1
        else:
            self._misses["embedding"] += 1
        return result

    def set_embedding(self, text: str, value):
        key = self._make_key(text)
        self.embedding_cache[key] = value

    def get_retrieval(self, text: str):
        key = self._make_key(text)
        result = self.retrieval_cache.get(key)
        if result is not None:
            self._hits["retrieval"] += 1
        else:
            self._misses["retrieval"] += 1
        return result

    def set_retrieval(self, text: str, value):
        key = self._make_key(text)
        self.retrieval_cache[key] = value

    def get_answer(self, text: str):
        key = self._make_key(text)
        result = self.answer_cache.get(key)
        if result is not None:
            self._hits["answer"] += 1
        else:
            self._misses["answer"] += 1
        return result

    def set_answer(self, text: str, value):
        key = self._make_key(text)
        self.answer_cache[key] = value

    def stats(self) -> dict:
        return {
            "embedding_cache_size": len(self.embedding_cache),
            "retrieval_cache_size": len(self.retrieval_cache),
            "answer_cache_size": len(self.answer_cache),
            "embedding_cache_maxsize": self.embedding_cache.maxsize,
            "retrieval_cache_maxsize": self.retrieval_cache.maxsize,
            "answer_cache_maxsize": self.answer_cache.maxsize,
            "hits": dict(self._hits),
            "misses": dict(self._misses),
        }


_cache_manager: CacheManager | None = None


def get_cache_manager() -> CacheManager:
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager
