# Endpoint unggah, daftar, dan detail dataset.

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

import uuid as uuid_lib

from app.core.config import get_settings
from app.db.models import Dataset, EtlJob, TrainingJob
from app.db.session import get_db
from app.services import etl_service
router = APIRouter()


@router.post("/datasets/upload")
def upload_dataset(mode: str = Form("append"), file: UploadFile = File(...),
                   db: Session = Depends(get_db)):
    # Validasi file CSV yang diunggah dan jalankan ingesti ETL streaming.
    s = get_settings()
    try:
        canonical = etl_service.normalize_mode(mode)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="file harus berformat .csv")
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if not size:
        raise HTTPException(status_code=400, detail="file kosong")
    if size > s.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"file melebihi batas {s.MAX_UPLOAD_MB}MB")
    try:
        return etl_service.run_etl(db, file.file, file.filename, canonical)
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    # Daftar seluruh dataset terdaftar beserta jumlah listing dan job ETL terbaru.
    out = []
    for ds in db.query(Dataset).order_by(Dataset.created_at.desc()).all():
        jobs = db.query(EtlJob).filter(EtlJob.dataset_id == ds.id).order_by(
            EtlJob.started_at.desc()).limit(5).all()
        recent_jobs = []
        for job in jobs:
            training = db.query(TrainingJob).filter(TrainingJob.etl_job_id == job.id).first()
            recent_jobs.append({"etl_job_id": str(job.id), "mode": job.mode, "status": job.status,
                                "filename": job.filename, "total_rows": job.total_rows,
                                "valid_rows": job.valid_rows, "rejected_rows": job.rejected_rows,
                                "training_status": training.status if training else None,
                                "model_version": training.model_version if training else None,
                                "training_error": training.error_message if training else None})
        out.append({"dataset_id": str(ds.id), "name": ds.name, "version": ds.version,
                    "status": ds.status or "READY", "total_listings": _count_for(db, ds.id),
                    "valid_rows": ds.valid_rows or 0, "rejected_rows": ds.rejected_rows or 0,
                    "recent_jobs": recent_jobs})
    return {"datasets": out}


@router.get("/datasets/{dataset_id}")
def dataset_detail(dataset_id: uuid_lib.UUID, db: Session = Depends(get_db)):
    # Kembalikan metadata dan riwayat job ETL terbaru untuk satu dataset.
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if ds is None:
        raise HTTPException(status_code=404, detail="dataset not found")
    jobs = db.query(EtlJob).filter(EtlJob.dataset_id == ds.id).order_by(
        EtlJob.started_at.desc()).limit(20).all()
    job_details = []
    for job in jobs:
        training = db.query(TrainingJob).filter(TrainingJob.etl_job_id == job.id).first()
        job_details.append({"etl_job_id": str(job.id), "mode": job.mode, "status": job.status,
                            "filename": job.filename, "total_rows": job.total_rows,
                            "valid_rows": job.valid_rows, "rejected_rows": job.rejected_rows,
                            "training_status": training.status if training else None,
                            "model_version": training.model_version if training else None,
                            "training_error": training.error_message if training else None,
                            "started_at": job.started_at})
    return {"dataset_id": str(ds.id), "name": ds.name, "source": ds.source, "version": ds.version,
            "status": ds.status or "READY", "total_listings": _count_for(db, ds.id),
            "valid_rows": ds.valid_rows or 0, "rejected_rows": ds.rejected_rows or 0,
            "jobs": job_details}


def _count_for(db: Session, dataset_id) -> int:
    # Kembalikan jumlah total baris listing milik dataset tertentu.
    from sqlalchemy import func
    from app.db.models import Listing
    return db.query(func.count(Listing.id)).filter(Listing.dataset_id == dataset_id).scalar() or 0
