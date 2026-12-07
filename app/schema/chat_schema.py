from typing import Any
from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    """
    聊天请求
    """

    question: str


class ChatResponse(BaseModel):
    """
    聊天响应
    """

    code: int

    msg: str

    data: str

def success(
        data=None,
        msg:str="success"
):
    """
    成功响应
    """

    return ChatResponse(code=200, msg=msg, data=data)

def fail(msg="fail",
         code=500,
         data=None):
    """
    失败响应
    """
    return ChatResponse(code=code, msg=msg, data=data)