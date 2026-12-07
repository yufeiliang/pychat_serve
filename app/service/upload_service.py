import os
import uuid
import shutil

from fastapi import UploadFile

from app.rag.loader import load_pdf
from app.rag.splitter import split_docs
from app.rag.vector_store import save_to_vector
from app.core.logger import logger
from app.config import settings

UPLOAD_DIR = settings.UPLOAD_DIR


async def upload_pdf_service(
        file: UploadFile
):
    """
    PDF上传服务
    """

    # 创建目录
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    # 文件后缀
    suffix = os.path.splitext(
        file.filename
    )[1]

    # UUID文件名
    new_file_name = (
            str(uuid.uuid4())
            + suffix
    )

    file_path = os.path.join(
        UPLOAD_DIR,
        new_file_name
    )

    # 保存文件
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    # PDF加载
    docs = load_pdf(file_path)
    logger.info(docs)
    # 文档切片
    chunks = split_docs(docs)
    logger.info(chunks)
    # 向量化
    save_to_vector(chunks)

    return {
        "file_name": file.filename,
        "chunk_count": len(chunks)
    }
