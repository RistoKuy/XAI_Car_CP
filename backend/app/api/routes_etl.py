# Endpoint riwayat job ETL.

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.models import EtlJob, TrainingJob
from app.db.session import get_db

router = APIRouter()


@router.get("/etl/jobs")
def list_etl_jobs(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    # Kembalikan daftar job ETL terbaru diurutkan dari waktu mulai terbaru.
    rows = db.query(EtlJob).order_by(EtlJob.started_at.desc()).limit(limit).all()
    jobs = []
    for job in rows:
        training = db.query(TrainingJob).filter(TrainingJob.etl_job_id == job.id).first()
        jobs.append({"etl_job_id": str(job.id), "dataset_id": str(job.dataset_id) if job.dataset_id else None,
                     "mode": job.mode, "status": job.status, "filename": job.filename,
                     "total_rows": job.total_rows, "valid_rows": job.valid_rows,
                     "rejected_rows": job.rejected_rows, "error_message": job.error_message,
                     "training_job_id": str(training.id) if training else None,
                     "training_status": training.status if training else None,
                     "model_version": training.model_version if training else None,
                     "training_error": training.error_message if training else None,
                     "started_at": job.started_at, "finished_at": job.finished_at})
    return {"jobs": jobs}


@router.get("/training/jobs")
def list_training_jobs(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    rows = db.query(TrainingJob).order_by(TrainingJob.created_at.desc()).limit(limit).all()
    return {"jobs": [{"training_job_id": str(job.id), "etl_job_id": str(job.etl_job_id) if job.etl_job_id else None,
                      "model_version": job.model_version, "source_type": job.source_type,
                      "status": job.status, "error_message": job.error_message,
                      "created_at": job.created_at, "started_at": job.started_at,
                      "finished_at": job.finished_at} for job in rows]}
