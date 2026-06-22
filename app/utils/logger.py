"""结构化日志模块：记录查询、检索、LLM 调用日志"""

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("rag_system")

# 日志文件目录
LOG_DIR = Path("./logs")
LOG_DIR.mkdir(exist_ok=True)


def setup_logging(level: int = logging.INFO):
    """配置日志系统"""
    formatter = logging.Formatter(
        "%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台输出
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    # 文件输出
    file_handler = logging.FileHandler(
        LOG_DIR / "rag_system.log", encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def log_query(
    query: str,
    latency_ms: int,
    cached: bool,
    results_count: int,
    prompt_type: str = "default",
):
    """记录查询日志"""
    logger.info(
        f"QUERY | q={query[:60]} | latency={latency_ms}ms | cached={cached} | "
        f"results={results_count} | prompt={prompt_type}"
    )


def log_retrieval(
    query: str,
    results_count: int,
    sources: list[str],
    latency_ms: int = 0,
):
    """记录检索日志"""
    source_types = {}
    for s in sources:
        source_types[s] = source_types.get(s, 0) + 1
    logger.info(
        f"RETRIEVAL | q={query[:60]} | count={results_count} | "
        f"sources={source_types} | latency={latency_ms}ms"
    )


def log_llm_call(
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    latency_ms: int = 0,
    model: str = "",
):
    """记录 LLM 调用日志"""
    logger.info(
        f"LLM | model={model} | prompt_tokens={prompt_tokens} | "
        f"completion_tokens={completion_tokens} | latency={latency_ms}ms"
    )


def log_error(module: str, error: Exception, context: str = ""):
    """记录错误日志"""
    logger.error(f"ERROR | module={module} | error={str(error)} | context={context}")
