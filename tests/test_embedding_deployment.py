import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.config import settings
from app.rag import embedding
from scripts import download_embedding


class EmbeddingDeploymentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        config = patch.object(settings, "EMBEDDING_MODEL_PATH", self.path)
        config.start()
        self.addCleanup(config.stop)
        old = embedding._embedding
        embedding._embedding = None
        self.addCleanup(setattr, embedding, "_embedding", old)

    def test_missing_assets_fail_before_constructor(self):
        with patch.object(embedding, "HuggingFaceEmbeddings") as constructor:
            with self.assertRaisesRegex(RuntimeError, "scripts.download_embedding"):
                embedding.get_embedding()
            constructor.assert_not_called()

    def test_local_only_loading_warmup_and_reuse(self):
        (self.path / "modules.json").write_text("[]", encoding="utf-8")
        with patch.object(embedding, "HuggingFaceEmbeddings") as constructor:
            result = embedding.get_embedding()
            self.assertIs(embedding.get_embedding(), result)
            constructor.assert_called_once_with(
                model_name=str(self.path.resolve()),
                model_kwargs={"local_files_only": True},
            )
            result.embed_query.assert_called_once()

    def test_failed_warmup_is_not_cached(self):
        (self.path / "modules.json").write_text("[]", encoding="utf-8")
        with patch.object(embedding, "HuggingFaceEmbeddings") as constructor:
            constructor.return_value.embed_query.side_effect = ValueError("bad weights")
            with self.assertRaisesRegex(RuntimeError, "Failed to load or warm up"):
                embedding.get_embedding()
            self.assertIsNone(embedding._embedding)

    def test_relative_path_is_project_relative(self):
        with patch.object(settings, "EMBEDDING_MODEL_PATH", Path("model-dir/test")):
            self.assertEqual(
                settings.embedding_model_path,
                Path(__file__).resolve().parents[1] / "model-dir" / "test",
            )

    def test_download_uses_resolved_commit_and_records_it(self):
        with patch.object(download_embedding, "HfApi") as api, patch.object(
            download_embedding, "snapshot_download"
        ) as download:
            api.return_value.model_info.return_value.sha = "test-commit"
            download_embedding.main()
            self.assertEqual(download.call_args.kwargs["revision"], "test-commit")
            self.assertEqual(download.call_args.kwargs["local_dir"], self.path.resolve())
            self.assertIn("test-commit", (self.path / "deployment-model.json").read_text())


if __name__ == "__main__":
    unittest.main()
