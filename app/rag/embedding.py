from langchain_huggingface import (
    HuggingFaceEmbeddings
)

from app.config import settings


_embedding = None


def get_embedding():
    global _embedding

    if _embedding is None:
        model_path = settings.embedding_model_path
        if not model_path.is_dir() or not (model_path / "modules.json").is_file():
            raise RuntimeError(
                f"Local embedding model is missing or incomplete: {model_path}. "
                "Run: python -m scripts.download_embedding"
            )
        try:
            candidate = HuggingFaceEmbeddings(
                model_name=str(model_path),
                model_kwargs={"local_files_only": True},
            )
            # Publish the cached instance only after successful loading and warmup.
            candidate.embed_query("模型预热")
        except Exception as exc:
            raise RuntimeError(
                f"Failed to load or warm up local embedding model: {model_path}. "
                "Check model files and runtime dependencies. "
                "To prepare model files run: python -m scripts.download_embedding"
            ) from exc
        _embedding = candidate

    return _embedding
