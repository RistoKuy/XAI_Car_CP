import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.db.models import Dataset, EtlJob, ModelActivation, ModelMetric, ModelVersion, TrainingJob
from app.db.session import SessionLocal
from app import training_worker

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "artifacts" / "models" / "xgboost" / "xgb-v1"


@pytest.fixture
def worker_state(client, tmp_path, monkeypatch):
    with SessionLocal() as db:
        db.query(TrainingJob).delete()
        db.query(EtlJob).delete()
        db.query(ModelActivation).delete()
        db.query(ModelMetric).filter(
            ModelMetric.model_version_id.in_(
                db.query(ModelVersion.id).filter(ModelVersion.version != "xgb-v1"))).delete(
                    synchronize_session=False)
        db.query(ModelVersion).filter(ModelVersion.version != "xgb-v1").delete(
            synchronize_session=False)
        dataset = db.query(Dataset).filter(Dataset.name == "carprice-used").one()
        dataset.version = "v2"
        baseline = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").one()
        baseline.active = True
        job = TrainingJob(
            dataset_id=dataset.id, dataset_revision=2, snapshot_path="snapshot.csv",
            source_type="dataset_snapshot", source_path="snapshot.csv",
            model_version="xgb-v2")
        db.add(job)
        db.commit()
        job_id = job.id

    settings = SimpleNamespace(
        ARTIFACT_ROOT=str(tmp_path / "artifacts"),
        TRAINING_SCRIPT_PATH=str(ROOT / "ml" / "scripts" / "train_baseline.py"),
        TRAINING_TIMEOUT_S=30, RANDOM_SEED=42, MIN_MODEL_R2=0.93, MAX_MODEL_MAPE=9)
    monkeypatch.setattr(training_worker, "get_settings", lambda: settings)

    def copy_baseline(version, source_path, revision, etl_job_id, temporary_root):
        destination = temporary_root / version
        shutil.copytree(BASELINE, destination)
        return destination

    monkeypatch.setattr(training_worker, "_run_trainer", copy_baseline)
    yield job_id, tmp_path

    with SessionLocal() as db:
        db.query(TrainingJob).delete()
        db.query(EtlJob).delete()
        db.query(ModelActivation).delete()
        db.query(ModelMetric).filter(
            ModelMetric.model_version_id.in_(
                db.query(ModelVersion.id).filter(ModelVersion.version != "xgb-v1"))).delete(
                    synchronize_session=False)
        db.query(ModelVersion).filter(ModelVersion.version != "xgb-v1").delete(
            synchronize_session=False)
        dataset = db.query(Dataset).filter(Dataset.name == "carprice-used").one()
        dataset.version = "v1"
        db.query(ModelVersion).filter(ModelVersion.version == "xgb-v1").update(
            {ModelVersion.active: True})
        db.commit()


def test_worker_validates_and_promotes_candidate(client, worker_state):
    job_id, tmp_path = worker_state
    assert training_worker.process_next_job() is True

    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).one()
        active = db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one()
        activation = db.query(ModelActivation).one()
        assert job.status == "SUCCEEDED"
        assert active.version == "xgb-v2"
        assert activation.source_sha256
    assert (tmp_path / "artifacts" / "xgb-v2" / "model.json").is_file()
    response = client.post("/api/v1/predictions", json={
        "brand": "Honda", "brand_type": "City 1.5 E Sedan", "machine_type": "Automatic",
        "location": "DKI Jakarta", "year": 2021, "km_1": 45000, "km_2": 45000})
    assert response.status_code == 200, response.text
    assert response.json()["model_version"] == "xgb-v2"


def test_worker_does_not_promote_a_cancelled_job(worker_state, tmp_path):
    job_id, _ = worker_state
    with SessionLocal() as db:
        db.query(TrainingJob).filter(TrainingJob.id == job_id).update(
            {TrainingJob.status: "CANCELLED"})
        db.commit()

    assert training_worker._complete_job(job_id, tmp_path, {}, "a" * 64) is False
    with SessionLocal() as db:
        assert db.query(ModelVersion).filter(ModelVersion.version == "xgb-v2").count() == 0
        assert db.query(TrainingJob).filter(TrainingJob.id == job_id).one().status == "CANCELLED"


def test_worker_marks_candidate_stale_without_promoting(worker_state):
    job_id, _ = worker_state
    with SessionLocal() as db:
        dataset = db.query(Dataset).filter(Dataset.name == "carprice-used").one()
        dataset.version = "v3"
        db.commit()

    assert training_worker.process_next_job() is True
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).one()
        active = db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one()
        candidate = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v2").one()
        assert job.status == "SUPERSEDED"
        assert active.version == "xgb-v1"
        assert candidate.active is False


def test_quality_gate_failure_keeps_baseline_active(worker_state, monkeypatch):
    job_id, _ = worker_state
    original = training_worker._run_trainer

    def poor_candidate(*args):
        destination = original(*args)
        metrics_path = destination / "metrics.json"
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        metrics["test"]["r2"] = 0.1
        metrics_path.write_text(json.dumps(metrics), encoding="utf-8")
        return destination

    monkeypatch.setattr(training_worker, "_run_trainer", poor_candidate)
    assert training_worker.process_next_job() is True
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).one()
        active = db.query(ModelVersion).filter(ModelVersion.active.is_(True)).one()
        candidate = db.query(ModelVersion).filter(ModelVersion.version == "xgb-v2").one()
        assert job.status == "FAILED"
        assert "quality gate failed" in job.error_message
        assert active.version == "xgb-v1"
        assert candidate.active is False


def test_failed_job_version_is_not_reused(client, worker_state, monkeypatch):
    def fail_training(*args):
        raise RuntimeError("training failed")

    monkeypatch.setattr(training_worker, "_run_trainer", fail_training)
    assert training_worker.process_next_job() is True
    response = client.post(
        "/api/v1/datasets/upload", data={"mode": "update"},
        files={"file": ("new.csv", b"brand,brand_type,machine_type,location,year,KM_1,KM_2,price,listing__type\n"
                b"Honda,City,Automatic,Jakarta,2021,1000,1000,100000000,Bekas\n", "text/csv")})
    assert response.status_code == 200, response.text
    assert response.json()["model_version"] == "xgb-v3"


def test_worker_recovers_running_jobs(client):
    with SessionLocal() as db:
        job = TrainingJob(
            source_type="dataset_snapshot", source_path="snapshot.csv", model_version="xgb-v2",
            status="RUNNING")
        db.add(job)
        db.commit()
        job_id = job.id

    training_worker.recover_running_jobs()

    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).one()
        assert job.status == "PENDING"
        assert job.started_at is None
        db.delete(job)
        db.commit()


def test_worker_import_keeps_ml_stack_unloaded():
    import os
    import subprocess
    import sys

    env = os.environ.copy()
    env["DB_USE_NULL_POOL"] = "true"
    backend_root = ROOT / "backend"
    env["PYTHONPATH"] = os.pathsep.join(
        [str(backend_root), env.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    code = (
        "import sys; from sqlalchemy.pool import NullPool; "
        "import app.training_worker; from app.db.session import engine; "
        "heavy = [m for m in ('xgboost', 'pandas', 'sklearn', 'joblib') if m in sys.modules]; "
        "assert not heavy, f'heavy modules imported: {heavy}'; "
        "assert isinstance(engine.pool, NullPool), type(engine.pool)"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=backend_root, env=env,
        capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr or result.stdout
