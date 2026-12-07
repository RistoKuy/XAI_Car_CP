# Endpoint healthcheck layanan.

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories import model_repository
from app.services.model_manager import get_manager

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)):
    # Kembalikan 200 jika model termuat, atau 503 jika belum.
    if not get_manager().loaded:
        raise HTTPException(status_code=503, detail="model not loaded")
    mv = model_repository.get_active(db)
    if mv is None:
        raise HTTPException(status_code=503, detail="no active model")
    return {"status": "ok", "model_version": mv.version}
