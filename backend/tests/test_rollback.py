import shutil
from pathlib import Path

import pytest

from app.core.config import get_settings
from app.db.models import ModelActivation, ModelMetric, ModelVersion, TrainingJob
from app.db.session import SessionLocal


@pytest.fixture(autouse=True)
def cleanup_models():
    yield
    with SessionLocal() as db:
        db.query(ModelActivation).delete()
        db.query(TrainingJob).delete()
        candidates = db.query(ModelVersion).filter(ModelVersion.version != "xgb-v1").all()
        for candidate in candidates:
            db.query(ModelMetric).filter(ModelMetric.model_version_id == candidate.id).delete()
            db.delete(candidate)
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        baseline.artifact_path = str(Path(get_settings().MODEL_DIR) / "model.json")
        baseline.preprocessing_path = str(Path(get_settings().MODEL_DIR) / "preprocessing.joblib")
        baseline.active = True
        db.commit()


def _candidate(db, baseline):
    baseline.active = False
    candidate = ModelVersion(
        dataset_id=baseline.dataset_id, version="xgb-v2", artifact_path=baseline.artifact_path,
        preprocessing_path=baseline.preprocessing_path, active=True)
    db.add(candidate)
    db.commit()
    return candidate


def test_rollback_activates_baseline_and_removes_other_artifacts(
    client, tmp_path, monkeypatch
):
    artifact_root = tmp_path / "models"
    baseline_dir = artifact_root / "xgb-v1"
    other_dir = artifact_root / "xgb-v2"
    shutil.copytree(Path(get_settings().MODEL_DIR), baseline_dir)
    shutil.copytree(Path(get_settings().MODEL_DIR), other_dir)
    monkeypatch.setattr(get_settings(), "ARTIFACT_ROOT", str(artifact_root))

    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        baseline.artifact_path = str(baseline_dir / "model.json")
        baseline.preprocessing_path = str(baseline_dir / "preprocessing.joblib")
        previous = _candidate(db, baseline)
        previous.artifact_path = str(other_dir / "model.json")
        previous.preprocessing_path = str(other_dir / "preprocessing.joblib")
        previous_id = previous.id
        db.add(TrainingJob(
            dataset_id=baseline.dataset_id, source_type="default_dataset",
            source_path=get_settings().DATASET_PATH, model_version="xgb-v3"))
        db.commit()

    response = client.post("/api/v1/models/rollback", json={"reason": "restore default"})

    assert response.status_code == 200, response.text
    assert response.json()["model_version"] == "xgb-v1"
    assert client.get("/api/v1/health").json()["model_version"] == "xgb-v1"
    assert baseline_dir.is_dir()
    assert not other_dir.exists()
    with SessionLocal() as db:
        active = db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one()
        activation = db.query(ModelActivation).one()
        assert active.version == "xgb-v1"
        assert activation.previous_model_version_id == previous_id
        assert activation.reason == "operator_rollback: restore default"
        assert db.query(TrainingJob).filter_by(model_version="xgb-v3").one().status == "CANCELLED"
    assert [model["model_version"] for model in client.get("/api/v1/models").json()["models"]] == ["xgb-v1"]


def test_rollback_rejects_invalid_baseline_without_queueing_rebuild(client):
    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        _candidate(db, baseline)
        baseline.artifact_path = str(Path(get_settings().MODEL_DIR) / "missing.json")
        db.commit()

    response = client.post("/api/v1/models/rollback", json={"reason": "recover baseline"})

    assert response.status_code == 409, response.text
    with SessionLocal() as db:
        assert db.query(TrainingJob).count() == 0
        assert db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one().version == "xgb-v2"


def test_rollback_activates_baseline_when_default_dataset_hash_changed(client, tmp_path, monkeypatch):
    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        _candidate(db, baseline)

    changed_dataset = tmp_path / "dataset.csv"
    changed_dataset.write_text("changed default dataset", encoding="utf-8")
    monkeypatch.setattr(get_settings(), "DATASET_PATH", str(changed_dataset))

    response = client.post("/api/v1/models/rollback", json={"reason": "restore default"})

    assert response.status_code == 200, response.text
    assert response.json()["model_version"] == "xgb-v1"
    with SessionLocal() as db:
        assert db.query(TrainingJob).count() == 0
        assert db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one().version == "xgb-v1"
