# Helper repositori untuk registrasi versi model dan seeding metrik.

import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Dataset, ModelMetric, ModelVersion


def get_active(db: Session) -> ModelVersion | None:
    return db.query(ModelVersion).filter(ModelVersion.active.is_(True)).order_by(
        ModelVersion.trained_at.desc()).first()


def get_version(db: Session, version: str) -> ModelVersion | None:
    return db.query(ModelVersion).filter(ModelVersion.version == version).first()


def ensure_active_version(db: Session) -> ModelVersion:
    s = get_settings()
    ds = db.query(Dataset).filter(Dataset.name == s.DATASET_NAME).first()
    if ds is None:
        ds = Dataset(name=s.DATASET_NAME, source=s.DATASET_SOURCE, version="v1")
        db.add(ds)
        db.flush()
    mv = get_active(db)
    if mv is None:
        mv = get_version(db, s.MODEL_VERSION)
        if mv is None:
            mv = ModelVersion(dataset_id=ds.id, model_name="xgboost", version=s.MODEL_VERSION,
                              artifact_path=f"{s.MODEL_DIR}/model.json",
                              preprocessing_path=f"{s.MODEL_DIR}/preprocessing.joblib", active=True)
            db.add(mv)
            db.flush()
        else:
            mv.active = True
    try:
        with (Path(mv.artifact_path).parent / "metrics.json").open(encoding="utf-8") as fp:
            metrics = json.load(fp)
        for split, m in metrics.items():
            exists = db.query(ModelMetric).filter(ModelMetric.model_version_id == mv.id,
                                                  ModelMetric.split_name == split).first()
            if exists is None:
                db.add(ModelMetric(model_version_id=mv.id, split_name=split, mae=m["mae"],
                                   rmse=m["rmse"], mape=m["mape"], r2=m["r2"]))
    except OSError:
        pass
    db.query(ModelVersion).filter(ModelVersion.id != mv.id).update({ModelVersion.active: False})
    db.commit()
    db.refresh(mv)
    return mv
