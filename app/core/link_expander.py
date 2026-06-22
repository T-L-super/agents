import re

import httpx
from cachetools import TTLCache

from app.core.retriever import RetrievalResult

# 匹配 help.bestieu.cn 的 markdown 链接
_LINK_PATTERN = re.compile(
    r'\[([^\]]+)\]\((https?://help\.bestieu\.cn/[^\)]+)\)'
)
# 从 URL 提取 page_id（?page_id=xxx 格式）
_PAGE_ID_PATTERN = re.compile(r'[?&]page_id=(\d+)')
# 从 URL 提取 unique_key（/p/xxx 格式）
_UNIQUE_KEY_PATTERN = re.compile(r'/p/([a-f0-9]+)')

_API_PAGE_INFO = "https://help.bestieu.cn/server/index.php?s=/api/page/info&page_id={page_id}"
_API_ITEM_INFO = "https://help.bestieu.cn/server/index.php?s=/api/item/info&item_id={item_id}"

# 缓存
_page_cache: TTLCache[str, dict] = TTLCache(maxsize=500, ttl=3600)
_title_to_page_id: dict[str, str] | None = None


def _build_title_mapping() -> dict[str, str]:
    """从 ShowDoc 菜单构建 title → page_id 映射（懒加载，带缓存）。"""
    global _title_to_page_id
    if _title_to_page_id is not None:
        return _title_to_page_id

    mapping: dict[str, str] = {}
    try:
        resp = httpx.get(_API_ITEM_INFO.format(item_id=22), timeout=15)
        data = resp.json()
        if data.get("error_code") == 0 and data.get("data"):
            menu = data["data"].get("menu", {})

            def walk(node: dict):
                for p in node.get("pages", []):
                    title = p.get("page_title", "").strip()
                    pid = p.get("page_id", "")
                    if title and pid:
                        mapping[title] = pid
                for c in node.get("catalogs", []):
                    walk(c)

            walk(menu)
    except Exception:
        pass

    _title_to_page_id = mapping
    return mapping


def _extract_page_id(url: str, link_text: str = "") -> str | None:
    """从 URL 提取 page_id。支持 ?page_id=xxx 和 /p/xxx 两种格式。"""
    # 格式1: ?page_id=xxx
    m = _PAGE_ID_PATTERN.search(url)
    if m:
        return m.group(1)

    # 格式2: /p/unique_key → 通过 title 映射查找 page_id
    m = _UNIQUE_KEY_PATTERN.search(url)
    if m and link_text:
        mapping = _build_title_mapping()
        # 精确匹配
        if link_text in mapping:
            return mapping[link_text]
        # 模糊匹配：忽略空格差异
        link_text_normalized = link_text.replace(" ", "")
        for title, pid in mapping.items():
            if title.replace(" ", "") == link_text_normalized:
                return pid

    return None


def _fetch_page(page_id: str) -> dict | None:
    if page_id in _page_cache:
        return _page_cache[page_id]

    try:
        resp = httpx.get(_API_PAGE_INFO.format(page_id=page_id), timeout=10, follow_redirects=True)
        data = resp.json()
        if data.get("error_code") == 0 and data.get("data"):
            info = {
                "title": data["data"].get("page_title", ""),
                "content": data["data"].get("page_content", ""),
            }
            _page_cache[page_id] = info
            return info
    except Exception:
        pass

    return None


def parse_links(text: str) -> list[tuple[str, str]]:
    """从文本中提取 help.bestieu.cn 链接，返回 [(显示文字, url), ...]"""
    return _LINK_PATTERN.findall(text)


def expand_links(content: str) -> str:
    """解析 content 中的 help.bestieu.cn 链接，抓取实际内容并拼接返回。"""
    links = parse_links(content)
    if not links:
        return ""

    expansions = []
    for link_text, url in links:
        page_id = _extract_page_id(url, link_text)
        if not page_id:
            continue
        page = _fetch_page(page_id)
        if page and page["content"]:
            expansions.append(
                f"【链接文档】{page['title']}\n{page['content']}"
            )

    return "\n\n".join(expansions)


def expand_results(results: list[RetrievalResult]) -> list[RetrievalResult]:
    """对检索结果中包含 help.bestieu.cn 链接的 chunk，追加链接文档内容。"""
    for r in results:
        extra = expand_links(r.content)
        if extra:
            r.content = r.content + "\n\n" + extra
    return results
