# Entrypoint aplikasi FastAPI, inisialisasi lifespan, dan registrasi router.

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_health import router as health_router
from app.api.routes_dataset import router as dataset_router
from app.api.routes_developer import router as developer_router
from app.api.routes_etl import router as etl_router
from app.api.routes_model import router as model_router
from app.api.routes_prediction import router as prediction_router
from app.api.routes_stats import router as stats_router
from app.core.config import get_settings
from app.core.memory import release_freed_memory
from app.db.models import Base
from app.db.migrations import ensure_etl_columns
from app.db.session import SessionLocal, engine
from app.repositories.model_repository import ensure_active_version
from app.services.model_manager import get_manager
from app.services.stats_service import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Muat artefak ML, inisialisasi skema/seed DB, dan pangkas heap startup.
    Base.metadata.create_all(bind=engine)
    ensure_etl_columns()
    db = SessionLocal()
    try:
        mv = ensure_active_version(db)
        get_manager().load_version(mv.version, mv.artifact_path, mv.preprocessing_path)
        s = get_settings()
        seed_if_empty(db, mv.dataset_id, s.SEED_CSV_PATH, s.SEED_ON_STARTUP, s.SEED_FALLBACK_CSV_PATH)
    finally:
        db.close()
    release_freed_memory()
    yield


def create_app() -> FastAPI:
    # Bangun dan konfigurasi aplikasi FastAPI dengan CORS dan router v1.
    app = FastAPI(title="CarPrice XAI")
    app.router.lifespan_context = lifespan
    app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_list,
                       allow_methods=["*"], allow_headers=["*"])
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(dataset_router, prefix="/api/v1")
    app.include_router(etl_router, prefix="/api/v1")
    app.include_router(developer_router, prefix="/api/v1")
    app.include_router(prediction_router, prefix="/api/v1")
    app.include_router(model_router, prefix="/api/v1")
    app.include_router(stats_router, prefix="/api/v1")
    return app


app = create_app()
