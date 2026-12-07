from typing import Any
from typing import Generic, TypeVar, Optional
from datetime import datetime

from pydantic import BaseModel

T = TypeVar("T")

class CommonResponse(BaseModel, Generic[T]):
    """
    通用响应
    """

    code: int

    msg: str

    data: Optional[T] = None

    timestamp: str = (datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


def success(
        data=None,
        msg="success"
):
    """
    成功响应
    """

    return CommonResponse(
        code=200,
        msg=msg,
        data=data
    )


def fail(
        msg="fail",
        code=500,
        data=None
):
    """
    失败响应
    """

    return CommonResponse(
        code=code,
        msg=msg,
        data=data
    )
