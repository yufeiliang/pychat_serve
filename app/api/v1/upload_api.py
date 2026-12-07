from fastapi import (APIRouter, UploadFile, File)
from app.service.upload_service import (upload_pdf_service)
from app.schema.common_response import (success)
from app.exception.business_exception import (
    BusinessException
)

router = APIRouter(
    prefix="/upload",
    tags=["知识库"]
)

UPLOAD_DIR = "uploads"


@router.post("/pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise BusinessException(
            code=400,
            msg="仅支持PDF文件"
        )
    result = await upload_pdf_service(file)
    return success(result)
