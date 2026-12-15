# Engine database, factory sesi, dan dependency FastAPI.

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
use_null_pool = os.getenv("DB_USE_NULL_POOL", "").strip().lower() in ("1", "true", "yes")
pool_kwargs = {"poolclass": NullPool} if use_null_pool else {"pool_size": 5, "max_overflow": 10}
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, connect_args=connect_args, **pool_kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    # Sediakan sesi SQLAlchemy per request dan tutup setelah selesai.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
