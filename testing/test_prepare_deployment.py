import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prepare_deployment import (
    ARTIFACT_FILES,
    ROOT,
    artifact_status,
    ensure_pip,
    parse_env_file,
    resolve_dataset,
)


class PrepareDeploymentTests(unittest.TestCase):
    def test_resolve_dataset_uses_compose_mounted_dataset(self):
        self.assertEqual(resolve_dataset("dataset.csv"), ROOT / "dataset.csv")

    def test_resolve_dataset_rejects_path_not_mounted_by_compose(self):
        with self.assertRaisesRegex(RuntimeError, "DATASET_PATH harus menunjuk"):
            resolve_dataset("data/custom.csv")

    @patch("prepare_deployment.run")
    @patch("prepare_deployment.subprocess.run")
    def test_ensure_pip_bootstraps_missing_pip(self, subprocess_run, run_command):
        subprocess_run.return_value.returncode = 1

        ensure_pip(Path(".venv/python"))

        run_command.assert_called_once_with([str(Path(".venv/python")), "-m", "ensurepip", "--upgrade"])

    def test_parse_env_file_ignores_comments_and_unquotes_values(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            env_file = Path(temp_dir) / ".env"
            env_file.write_text(
                "# comment\nMODEL_VERSION=custom-v2\nDATASET_PATH='data/cars.csv'\n",
                encoding="utf-8",
            )

            self.assertEqual(
                parse_env_file(env_file),
                {"MODEL_VERSION": "custom-v2", "DATASET_PATH": "data/cars.csv"},
            )

    def test_artifact_status_rejects_missing_artifacts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ready, detail = artifact_status(Path(temp_dir), "xgb-v1")

            self.assertFalse(ready)
            self.assertTrue(any("model.json" in item for item in detail))

    def test_artifact_status_accepts_complete_nonempty_files_with_matching_version_metadata(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_dir = Path(temp_dir)
            for name in ARTIFACT_FILES:
                path = artifact_dir / name
                if name.endswith(".json"):
                    path.write_text("{}", encoding="utf-8")
                else:
                    path.write_bytes(b"artifact")
            (artifact_dir / "training_config.json").write_text(
                json.dumps({"model_version": "xgb-v1"}), encoding="utf-8"
            )

            ready, detail = artifact_status(artifact_dir, "xgb-v1")

            self.assertTrue(ready)
            self.assertEqual(detail, [])


    def test_artifact_status_rejects_version_mismatch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_dir = Path(temp_dir)
            for name in ARTIFACT_FILES:
                path = artifact_dir / name
                if name.endswith(".json"):
                    path.write_text("{}", encoding="utf-8")
                else:
                    path.write_bytes(b"artifact")
            (artifact_dir / "training_config.json").write_text(
                json.dumps({"model_version": "xgb-v2"}), encoding="utf-8"
            )

            ready, detail = artifact_status(artifact_dir, "xgb-v1")

            self.assertFalse(ready)
            self.assertIn("training_config.json model_version must be xgb-v1", detail)


if __name__ == "__main__":
    unittest.main()
