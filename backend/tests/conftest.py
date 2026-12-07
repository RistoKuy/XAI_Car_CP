import os
import tempfile

SNAPSHOT_TMP = tempfile.TemporaryDirectory(prefix="otovalue-training-snapshots-")
os.environ["DATASET_SNAPSHOT_DIR"] = SNAPSHOT_TMP.name
TMP_DB = os.path.join(tempfile.gettempdir(), "test_carprice.db")
if os.path.exists(TMP_DB):
    os.remove(TMP_DB)

os.environ["DATABASE_URL"] = f"sqlite:///{TMP_DB}"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MODEL_DIR"] = os.path.join(ROOT, "artifacts", "models", "xgboost", "xgb-v1")
os.environ["MODEL_VERSION"] = "xgb-v1"
os.environ["DATASET_PATH"] = os.path.join(ROOT, "dataset.csv")
os.environ["ARTIFACT_ROOT"] = os.path.join(ROOT, "artifacts", "models", "xgboost")
os.environ["TRAINING_SCRIPT_PATH"] = os.path.join(ROOT, "ml", "scripts", "train_baseline.py")
os.environ["RANDOM_SEED"] = "42"
os.environ["MIN_MODEL_R2"] = "0.93"
os.environ["MAX_MODEL_MAPE"] = "9"
os.environ["TRAINING_TIMEOUT_S"] = "60"
os.environ["TRAINING_POLL_INTERVAL_S"] = "1"
os.environ["INFERENCE_TIMEOUT_S"] = "30"
os.environ["SEED_ON_STARTUP"] = "false"

import pytest
from fastapi.testclient import TestClient

from app.db.models import Base
from app.db.session import SessionLocal, engine
from app.main import create_app


@pytest.fixture(scope="session")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(create_app()) as c:
        yield c
    Base.metadata.drop_all(bind=engine)
    SNAPSHOT_TMP.cleanup()
