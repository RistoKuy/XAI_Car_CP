from pathlib import Path

import pytest

from app.core.config import get_settings
from app.db.models import Dataset, ModelActivation, ModelMetric, ModelVersion, TrainingJob
from app.db.session import SessionLocal


@pytest.fixture(autouse=True)
def cleanup_models():
    yield
    with SessionLocal() as db:
        db.query(ModelActivation).delete()
        db.query(TrainingJob).delete()
        candidate = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v2").first()
        if candidate:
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


def test_rollback_activates_baseline_and_audits_reason(client):
    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        previous = _candidate(db, baseline)
        previous_id = previous.id

    response = client.post("/api/v1/models/rollback", json={"reason": "restore default"})

    assert response.status_code == 200, response.text
    assert response.json()["model_version"] == "xgb-v1"
    assert client.get("/api/v1/health").json()["model_version"] == "xgb-v1"
    with SessionLocal() as db:
        active = db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one()
        activation = db.query(ModelActivation).one()
        assert active.version == "xgb-v1"
        assert activation.previous_model_version_id == previous_id
        assert activation.source_sha256
        assert activation.reason == "operator_rollback: restore default"


def test_rollback_queues_baseline_rebuild_when_artifact_is_invalid(client):
    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        _candidate(db, baseline)
        baseline.artifact_path = str(Path(get_settings().MODEL_DIR) / "missing.json")
        db.commit()

    response = client.post("/api/v1/models/rollback", json={"reason": "recover baseline"})

    assert response.status_code == 202, response.text
    assert response.json()["status"] == "rebuild_queued"
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.model_version == "xgb-v3").one()
        assert job.source_type == "default_dataset"
        assert job.source_path == get_settings().DATASET_PATH
        assert job.activation_reason == "baseline_rebuild: recover baseline"


def test_rollback_queues_rebuild_when_default_dataset_hash_changed(client, tmp_path, monkeypatch):
    with SessionLocal() as db:
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        _candidate(db, baseline)

    changed_dataset = tmp_path / "dataset.csv"
    changed_dataset.write_text("changed default dataset", encoding="utf-8")
    monkeypatch.setattr(get_settings(), "DATASET_PATH", str(changed_dataset))

    response = client.post("/api/v1/models/rollback", json={"reason": "restore default"})

    assert response.status_code == 202, response.text
    assert response.json()["status"] == "rebuild_queued"
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.model_version == "xgb-v3").one()
        assert job.source_type == "default_dataset"
        assert job.source_path == str(changed_dataset)
        assert db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one().version == "xgb-v2"
