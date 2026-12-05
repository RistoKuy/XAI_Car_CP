# Engine database, factory sesi, dan dependency FastAPI.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, pool_size=5, max_overflow=10,
                       connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    # Sediakan sesi SQLAlchemy per request dan tutup setelah selesai.
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
