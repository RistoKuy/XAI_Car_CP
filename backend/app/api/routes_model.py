# Endpoint metadata model dan metrik evaluasi.

import json
import re
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import logger
from app.db.models import ModelActivation, ModelMetric, ModelVersion, Prediction, TrainingJob
from app.db.session import get_db
from app.repositories import model_repository
from app.schemas.model import ModelActiveResponse, ModelRollbackRequest
from app.services.model_manager import get_manager


router = APIRouter()


@router.get("/models/active", response_model=ModelActiveResponse)
def active_model(db: Session = Depends(get_db)):
    # Kembalikan metadata dan metrik split untuk versi model aktif.
    mv = model_repository.get_active(db)
    if mv is None:
        raise HTTPException(status_code=404, detail="no active model")
    rows = db.query(ModelMetric).filter(ModelMetric.model_version_id == mv.id).all()
    metrics = {r.split_name: {"mae": float(r.mae), "rmse": float(r.rmse),
                              "mape": float(r.mape), "r2": float(r.r2)} for r in rows}
    if not metrics and get_manager().loaded:
        metrics = get_manager().metrics
    return ModelActiveResponse(model_version=mv.version, model_name=mv.model_name, active=mv.active,
                               artifact_path=mv.artifact_path, metrics=metrics)


@router.get("/models")
def list_models(db: Session = Depends(get_db)):
    # Daftar seluruh versi model terdaftar beserta metrik split-nya.
    from app.db.models import ModelVersion
    out = []
    for mv in db.query(ModelVersion).order_by(ModelVersion.trained_at.desc()).all():
        if not Path(mv.artifact_path).is_file():
            continue
        rows = db.query(ModelMetric).filter(ModelMetric.model_version_id == mv.id).all()
        out.append({"model_version": mv.version, "model_name": mv.model_name, "active": mv.active,
                    "dataset_id": str(mv.dataset_id) if mv.dataset_id else None,
                    "artifact_path": mv.artifact_path, "trained_at": mv.trained_at,
                    "metrics": {r.split_name: {"mae": float(r.mae), "rmse": float(r.rmse),
                                               "mape": float(r.mape), "r2": float(r.r2)} for r in rows}})
    return {"models": out}


@router.post("/models/rollback")
def rollback_model(payload: ModelRollbackRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    baseline = model_repository.get_version(db, "xgb-v1")
    try:
        if baseline is None:
            raise FileNotFoundError("xgb-v1 is not registered")
        state = get_manager().load_state(
            baseline.version, baseline.artifact_path, baseline.preprocessing_path)
        test = state.metrics["test"]
        if test["r2"] < settings.MIN_MODEL_R2 or test["mape"] > settings.MAX_MODEL_MAPE:
            raise ValueError("xgb-v1 does not meet the configured quality gate")
        with (Path(baseline.artifact_path).parent / "training_config.json").open(
                encoding="utf-8") as fp:
            source_sha256 = json.load(fp)["dataset_sha256"]
        if not isinstance(source_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", source_sha256):
            raise ValueError("xgb-v1 dataset hash is invalid")
    except Exception as error:
        logger.error("baseline rollback failed: %s", error)
        raise HTTPException(status_code=409, detail=f"xgb-v1 cannot be activated: {error}") from error

    previous = model_repository.get_active(db)
    db.query(ModelVersion).filter(ModelVersion.active.is_(True)).update({ModelVersion.active: False})
    baseline.active = True
    db.add(ModelActivation(
        previous_model_version_id=previous.id if previous else None,
        new_model_version_id=baseline.id, source_sha256=source_sha256,
        reason=f"operator_rollback: {payload.reason}"))
    db.flush()
    referenced_ids = {
        model_id for (model_id,) in db.query(Prediction.model_version_id).distinct()
    }
    referenced_ids.update(
        model_id for row in db.query(ModelActivation.previous_model_version_id,
                                     ModelActivation.new_model_version_id).all()
        for model_id in row if model_id is not None)
    for model in db.query(ModelVersion).filter(ModelVersion.id != baseline.id).all():
        if model.id not in referenced_ids:
            db.query(ModelMetric).filter(ModelMetric.model_version_id == model.id).delete()
            db.delete(model)
    db.query(TrainingJob).filter(
        TrainingJob.status.in_(("PENDING", "RUNNING"))).update(
            {TrainingJob.status: "CANCELLED"}, synchronize_session=False)
    db.commit()
    get_manager().activate(state)

    artifact_root = Path(settings.ARTIFACT_ROOT).resolve()
    for directory in artifact_root.glob("xgb-v*"):
        if directory.is_dir() and directory.resolve().parent == artifact_root and directory.name != "xgb-v1":
            try:
                shutil.rmtree(directory)
            except OSError:
                logger.exception("could not remove rolled-back model artifact %s", directory)

    return {"status": "activated", "model_version": baseline.version,
            "previous_model_version": previous.version if previous else None}
