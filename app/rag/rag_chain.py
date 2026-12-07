from langchain_core.output_parsers import StrOutputParser

from app.core.logger import logger
from app.config import settings

from app.rag.vector_store import (
    get_vector_db
)

from app.llm.ollama_llm import llm


async def rag_chat_stream(question: str):

    logger.info(f"用户问题: {question}")

    # 向量库
    db = get_vector_db()

    # 检索
    docs = db.similarity_search(
        question,
        k=settings.RETRIEVAL_TOP_K
    )

    logger.info(f"召回文档数量: {len(docs)}")

    # 拼接上下文
    context = "\n\n".join([
        doc.page_content
        for doc in docs
    ])

    prompt = f"""
你是企业知识库AI助手。

请严格根据知识库内容回答问题。

如果知识库没有相关内容，请明确说明：
"知识库中未找到相关信息"

知识库内容:
{context}

用户问题:
{question}
"""

    logger.info("开始调用LLM")

    # 流式输出
    async for chunk in (llm | StrOutputParser()).astream(prompt):

        if chunk:
            yield chunk
