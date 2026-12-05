# Endpoint statistik dataset dan kecocokan merek-tipe.

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.stats import BrandTypeCompatibilityResponse, DatasetStatsResponse
from app.services import stats_service

router = APIRouter()


@router.get("/brand-types/compatibility", response_model=BrandTypeCompatibilityResponse)
def brand_type_compatibility(db: Session = Depends(get_db),
                             brand: str = Query(min_length=1, max_length=64),
                             brand_type: str = Query(min_length=1, max_length=128)):
    # Periksa apakah brand_type dikenal di listing dan cocok dengan merek yang diberikan.
    brand, brand_type = brand.strip(), brand_type.strip()
    if not brand or not brand_type:
        raise HTTPException(status_code=422, detail="brand and brand_type must not be blank")
    return stats_service.brand_type_compatibility(db, brand, brand_type)


@router.get("/stats/dataset", response_model=DatasetStatsResponse)
def dataset_stats(db: Session = Depends(get_db),
                  brand: Optional[str] = Query(default=None, max_length=64),
                  location: Optional[str] = Query(default=None, max_length=64),
                  machine_type: Optional[str] = Query(default=None, max_length=32),
                  year_min: Optional[int] = Query(default=None, ge=1900, le=2100),
                  year_max: Optional[int] = Query(default=None, ge=1900, le=2100)):
    # Kembalikan statistik dataset terfilter, rincian kelompok, dan histogram harga.
    return stats_service.dataset_stats(db, f={"brand": brand, "location": location,
                                              "machine_type": machine_type,
                                              "year_min": year_min, "year_max": year_max})
