from langchain_huggingface import (
    HuggingFaceEmbeddings
)

from app.config import settings


embedding = HuggingFaceEmbeddings(
    model_name=settings.EMBEDDING_MODEL
)
