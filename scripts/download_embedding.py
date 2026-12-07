"""Prepare embedding assets explicitly before starting the application."""

import json

from huggingface_hub import HfApi, snapshot_download

from app.config import settings


def main():
    model_path = settings.embedding_model_path
    # Resolve a branch/tag once so all files come from the same immutable revision.
    info = HfApi().model_info(
        settings.EMBEDDING_MODEL, revision=settings.EMBEDDING_REVISION
    )
    if not info.sha:
        raise RuntimeError("Could not resolve the embedding model revision")
    manifest = model_path / "deployment-model.json"
    identity = {"repo_id": settings.EMBEDDING_MODEL, "revision": info.sha}
    if manifest.is_file() and json.loads(manifest.read_text(encoding="utf-8")) != identity:
        raise RuntimeError(
            "This directory contains a different model or revision. "
            "Set EMBEDDING_MODEL_PATH to a new directory to avoid mixing model files."
        )
    print(f"Preparing {settings.EMBEDDING_MODEL}@{info.sha} in {model_path}")
    snapshot_download(
        repo_id=settings.EMBEDDING_MODEL,
        revision=info.sha,
        local_dir=model_path,
        # The application uses PyTorch, not the alternative ONNX/TF backends.
        ignore_patterns=["onnx/*", "openvino/*", "*.onnx", "*.h5", "*.msgpack"],
    )
    manifest.write_text(
        json.dumps(identity, indent=2),
        encoding="utf-8",
    )
    print(f"Model files ready. Pin EMBEDDING_REVISION={info.sha} for repeat deployments.")


if __name__ == "__main__":
    main()
