from fastapi import APIRouter
from fastapi import Depends

from app.core.deps import get_current_user

from fastapi.responses import StreamingResponse

from app.schema.chat_schema import (
    ChatRequest
)

from app.rag.rag_chain import (
    rag_chat_stream
)

router = APIRouter(
    prefix="/chat",
    tags=["AI聊天"]
)

@router.post("/stream")
async def chat(
        req: ChatRequest,
        user=Depends(get_current_user)
):

    # user里面就是token解析结果
    print(user)

    return StreamingResponse(
        rag_chat_stream(req.question),
        media_type="text/event-stream"
    )