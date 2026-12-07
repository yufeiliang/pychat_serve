from langchain_huggingface import (
    HuggingFaceEmbeddings
)

from app.config import settings


_embedding = None


def get_embedding():
    global _embedding

    if _embedding is None:
        _embedding = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL
        )

    return _embedding
