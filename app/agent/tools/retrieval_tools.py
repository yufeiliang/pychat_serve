import asyncio
import json
from pathlib import Path

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from app.config import settings
from app.rag.vector_store import get_vector_db
from app.agent.tools.web_search import search_web


class QueryInput(BaseModel):
    query: str = Field(min_length=1, max_length=500)


def search_documents(query):
    docs = get_vector_db().similarity_search(query, k=settings.RETRIEVAL_TOP_K)
    return {"documents": [
        {"text": doc.page_content[:4000],
         "source": Path(str(doc.metadata.get("source", "知识库文档"))).name}
        for doc in docs
    ]}


@tool(args_schema=QueryInput)
async def search_knowledge_base(query: str) -> str:
    """检索企业知识库。内部政策、业务资料和用户上传文档优先使用此工具，可以改写查询词再次检索。"""
    result = await asyncio.to_thread(search_documents, query)
    return json.dumps(result, ensure_ascii=False)


def get_tools():
    return [search_knowledge_base, search_web]
