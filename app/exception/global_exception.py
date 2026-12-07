from fastapi import Request
from fastapi.responses import JSONResponse

from app.exception.business_exception import (
    BusinessException
)


async def business_exception_handler(
        request: Request,
        exc: BusinessException
):
    """
    业务异常处理
    """

    return JSONResponse(
        status_code=200,
        content={
            "code": exc.code,
            "msg": exc.msg,
            "data": None
        }
    )


async def global_exception_handler(
        request: Request,
        exc: Exception
):
    """
    全局异常处理
    """

    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "msg": str(exc),
            "data": None
        }
    )
