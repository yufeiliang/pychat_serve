from fastapi import FastAPI

from app.api.router import api_router
from app.exception.business_exception import (
    BusinessException
)

from app.exception.global_exception import (
    business_exception_handler,
    global_exception_handler
)

app = FastAPI(title="LangChain RAG System")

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
