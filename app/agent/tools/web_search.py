"""Public web search; only the explicit query is sent to the search provider."""
import asyncio
import json

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from app.config import settings


class WebSearchInput(BaseModel):
    query: str = Field(min_length=1, max_length=500)


def search_web_sync(query: str) -> dict:
    from ddgs import DDGS

    results = DDGS(timeout=settings.WEB_SEARCH_TIMEOUT_SECONDS).text(
        query, max_results=settings.WEB_SEARCH_MAX_RESULTS,
    )
    return {"results": [
        {"title": str(row.get("title", ""))[:300],
         "url": str(row.get("href", ""))[:2000],
         "snippet": str(row.get("body", ""))[:1500]}
        for row in results[:settings.WEB_SEARCH_MAX_RESULTS]
        if str(row.get("href", "")).startswith(("https://", "http://"))
    ]}


@tool(args_schema=WebSearchInput)
async def search_web(query: str) -> str:
    """搜索公开互联网信息、最新资讯及网上资源，返回标题、网页链接和摘要。查询不得包含密码、密钥或内部文档原文。摘要不等同于已阅读网页全文。"""
    result = await asyncio.to_thread(search_web_sync, query)
    return json.dumps(result, ensure_ascii=False)
