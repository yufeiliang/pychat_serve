from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

from app.core.logger import logger
from app.rag.vector_store import get_vector_db

from app.api.router import api_router
from app.exception.business_exception import (
    BusinessException
)

from app.exception.global_exception import (
    business_exception_handler,
    global_exception_handler
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading local embedding model and vector store...")
    try:
        await run_in_threadpool(get_vector_db)
    except Exception:
        logger.exception("Startup failed while preparing the local vector store")
        raise
    logger.info("Embedding model warmed up; application ready.")
    yield


app = FastAPI(title="LangChain RAG System", lifespan=lifespan)

# 注册路由
app.include_router(api_router)

# 注册业务异常
app.add_exception_handler(
    BusinessException,
    business_exception_handler
)

# 注册全局异常
app.add_exception_handler(
    Exception,
    global_exception_handler
)
