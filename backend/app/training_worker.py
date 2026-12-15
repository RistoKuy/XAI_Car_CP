import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.core.logging import logger
from app.db.models import Dataset, EtlJob, ModelActivation, ModelMetric, ModelVersion, TrainingJob
from app.db.session import SessionLocal
from app.repositories import model_repository


def recover_running_jobs() -> None:
    with SessionLocal() as db:
        for job in db.query(TrainingJob).filter(TrainingJob.status == "RUNNING").all():
            job.status = "PENDING"
            job.started_at = None
        db.commit()


def _validate_artifact_in_process(directory: Path, version: str) -> tuple[dict, str]:
    from app.services.model_manager import ModelManager

    state = ModelManager.load_state(
        version, str(directory / "model.json"), str(directory / "preprocessing.joblib"))
    with (directory / "feature_schema.json").open(encoding="utf-8") as fp:
        schema = json.load(fp)
    if len(schema["features"]) != state.booster.num_features():
        raise ValueError("candidate feature schema does not match the model")
    with (directory / "metrics.json").open(encoding="utf-8") as fp:
        metrics = json.load(fp)
    with (directory / "training_config.json").open(encoding="utf-8") as fp:
        training_config = json.load(fp)
    return metrics, training_config["dataset_sha256"]


def _validate_artifact(directory: Path, version: str) -> tuple[dict, str]:
    required = ("model.json", "preprocessing.joblib", "feature_schema.json",
                "metrics.json", "training_config.json", "shap_config.json")
    missing = [name for name in required if not (directory / name).is_file()]
    if missing:
        raise FileNotFoundError(f"candidate artifact is incomplete: {', '.join(missing)}")
    environment = os.environ.copy()
    backend_root = Path(__file__).resolve().parents[1]
    environment["PYTHONPATH"] = os.pathsep.join(
        [str(backend_root), environment.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    result = subprocess.run(
        [sys.executable, "-m", "app.training_worker", "--validate", str(directory), version],
        cwd=backend_root, env=environment, capture_output=True, text=True,
        timeout=get_settings().TRAINING_TIMEOUT_S, check=False)
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()[-800:]
        raise RuntimeError(f"artifact validation failed: {detail}")
    payload = json.loads(result.stdout)
    return payload["metrics"], payload["dataset_sha256"]


def _run_trainer(model_version: str, source_path: str, dataset_revision: int | None,
                 etl_job_id, temporary_root: Path) -> Path:
    settings = get_settings()
    script = Path(settings.TRAINING_SCRIPT_PATH).resolve()
    output = temporary_root / model_version
    environment = os.environ.copy()
    environment.update({
        "ARTIFACT_ROOT": str(temporary_root),
        "DATASET_PATH": source_path,
        "MODEL_VERSION": model_version,
        "DATASET_REVISION": str(dataset_revision or ""),
        "ETL_JOB_ID": str(etl_job_id or ""),
        "RANDOM_SEED": str(settings.RANDOM_SEED),
    })
    backend_root = script.parents[2] / "backend"
    python_root = backend_root if backend_root.is_dir() else script.parents[2]
    environment["PYTHONPATH"] = os.pathsep.join(
        [str(python_root), environment.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    result = subprocess.run(
        [sys.executable, str(script)], cwd=script.parents[2], env=environment,
        capture_output=True, text=True, timeout=settings.TRAINING_TIMEOUT_S, check=False)
    if result.returncode:
        detail = (result.stderr or result.stdout)[-800:]
        raise RuntimeError(f"trainer exited {result.returncode}: {detail}")
    if not output.is_dir():
        raise FileNotFoundError(f"trainer did not create {output}")
    return output


def _complete_job(job_id, candidate_dir: Path, metrics: dict, source_sha256: str) -> bool:
    settings = get_settings()
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).with_for_update().one()
        if job.status != "RUNNING":
            return False
        dataset = None
        if job.dataset_id is not None:
            dataset = db.query(Dataset).filter(Dataset.id == job.dataset_id).with_for_update().one()
        model = model_repository.get_version(db, job.model_version)
        if model is not None:
            raise RuntimeError(f"model version already exists: {job.model_version}")
        model = ModelVersion(
            dataset_id=job.dataset_id, model_name="xgboost", version=job.model_version,
            artifact_path=str(candidate_dir / "model.json"),
            preprocessing_path=str(candidate_dir / "preprocessing.joblib"), active=False)
        db.add(model)
        db.flush()
        for split, values in metrics.items():
            db.add(ModelMetric(
                model_version_id=model.id, split_name=split, mae=values["mae"],
                rmse=values["rmse"], mape=values["mape"], r2=values["r2"]))
        test = metrics["test"]
        quality_error = None
        if test["r2"] < settings.MIN_MODEL_R2 or test["mape"] > settings.MAX_MODEL_MAPE:
            quality_error = (
                f"quality gate failed: R2={test['r2']:.4f}, MAPE={test['mape']:.4f}%")
        stale = False
        if dataset is not None and job.dataset_revision is not None:
            current_revision = int(dataset.version.removeprefix("v"))
            stale = current_revision != job.dataset_revision
        job.finished_at = datetime.now(timezone.utc)
        if quality_error:
            job.status, job.error_message = "FAILED", quality_error
        elif stale:
            job.status, job.error_message = "SUPERSEDED", "dataset revision changed before promotion"
        else:
            previous = model_repository.get_active(db)
            db.query(ModelVersion).filter(ModelVersion.active.is_(True)).update(
                {ModelVersion.active: False})
            model.active = True
            db.add(ModelActivation(
                previous_model_version_id=previous.id if previous else None,
                new_model_version_id=model.id, source_sha256=source_sha256,
                reason=job.activation_reason or "automatic_retraining"))
            job.status, job.error_message = "SUCCEEDED", None
        db.commit()
        return True


def _record_failure(job_id, message: str) -> None:
    with SessionLocal() as db:
        job = db.query(TrainingJob).filter(TrainingJob.id == job_id).with_for_update().one()
        if job.status == "RUNNING":
            job.status = "FAILED"
            job.error_message = message[-1024:]
            job.finished_at = datetime.now(timezone.utc)
            db.commit()


def process_next_job() -> bool:
    with SessionLocal() as db:
        pending = db.query(TrainingJob).filter(TrainingJob.status == "PENDING").with_for_update(
            skip_locked=True).all()
        if not pending:
            return False
        job = min(pending, key=lambda row: int(row.model_version.rsplit("v", 1)[1]))
        job.status = "RUNNING"
        job.started_at = datetime.now(timezone.utc)
        job_id = job.id
        model_version = job.model_version
        db.commit()

    settings = get_settings()
    root = Path(settings.ARTIFACT_ROOT)
    final_directory = root / model_version
    temporary_root = root / ".training" / str(job_id)
    try:
        if final_directory.exists():
            metrics, source_sha256 = _validate_artifact(final_directory, model_version)
        else:
            if temporary_root.exists():
                shutil.rmtree(temporary_root)
            temporary_root.mkdir(parents=True, exist_ok=True)
            with SessionLocal() as db:
                job = db.query(TrainingJob).filter(TrainingJob.id == job_id).one()
                source_path, dataset_revision, etl_job_id = (
                    job.source_path, job.dataset_revision, job.etl_job_id)
            candidate_directory = _run_trainer(
                model_version, source_path, dataset_revision, etl_job_id, temporary_root)
            metrics, source_sha256 = _validate_artifact(candidate_directory, model_version)
            root.mkdir(parents=True, exist_ok=True)
            if final_directory.exists():
                raise FileExistsError(f"model artifact already exists: {final_directory}")
            candidate_directory.rename(final_directory)
        if not _complete_job(job_id, final_directory, metrics, source_sha256):
            shutil.rmtree(final_directory, ignore_errors=True)
        return True
    except Exception as error:
        logger.exception("training job %s failed", job_id)
        _record_failure(job_id, str(error))
        return True
    finally:
        if temporary_root.exists():
            try:
                shutil.rmtree(temporary_root)
            except OSError:
                logger.exception("could not remove training workspace %s", temporary_root)


def main() -> None:
    interval = get_settings().TRAINING_POLL_INTERVAL_S
    while True:
        try:
            with SessionLocal() as db:
                db.query(TrainingJob.id).limit(1).all()
                db.query(EtlJob.snapshot_path).limit(1).all()
            break
        except SQLAlchemyError:
            logger.warning("database schema is not ready for training jobs")
            time.sleep(interval)
    recover_running_jobs()
    while True:
        if not process_next_job():
            time.sleep(interval)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--validate":
        metrics, dataset_sha256 = _validate_artifact_in_process(Path(sys.argv[2]), sys.argv[3])
        print(json.dumps({"metrics": metrics, "dataset_sha256": dataset_sha256}))
    else:
        main()
