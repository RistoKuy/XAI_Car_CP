import csv
import io
from pathlib import Path
import uuid

import pytest

from app.db.models import Base, EtlJob, Listing, TrainingJob
from app.db.session import SessionLocal, engine
from app.services.etl_service import REQUIRED, _validate_headers


@pytest.fixture(autouse=True)
def _clean():
    Base.metadata.create_all(bind=engine)
    _wipe()
    yield
    _wipe()


def _wipe():
    db = SessionLocal()
    db.query(Listing).delete()
    db.query(TrainingJob).delete()
    db.query(EtlJob).delete()
    db.commit()
    db.close()


CSV_OK = ("brand,brand_type,machine_type,location,year,KM_1,KM_2,price,listing__type\n"
          "Honda,City 1.5 E Sedan,Automatic,DKI Jakarta,2021,45000,45000,285000000,Bekas\n"
          "Toyota,Avanza 1.3 G MPV,Manual,Jawa Barat,2019,60000,60000,150000000,Used\n")

CSV_ALL_BARU = ("brand,brand_type,machine_type,location,year,KM_1,KM_2,price,listing__type\n"
                "Honda,Brio 1.2 E,Manual,DKI Jakarta,2023,1000,1000,180000000,Baru\n")


def _upload(client, csv_text, mode="update", filename="data.csv"):
    return client.post("/api/v1/datasets/upload", data={"mode": mode},
                       files={"file": (filename, io.BytesIO(csv_text.encode()), "text/csv")})


def _snapshot(etl_job_id):
    db = SessionLocal()
    try:
        job = db.query(EtlJob).filter(EtlJob.id == uuid.UUID(etl_job_id)).one()
        with Path(job.snapshot_path).open(encoding="utf-8", newline="") as fp:
            return job.dataset_revision, list(csv.DictReader(fp))
    finally:
        db.close()


def test_upload_update_then_replace(client):
    r1 = _upload(client, CSV_OK, mode="update")
    assert r1.status_code == 200, r1.text
    assert r1.json()["mode"] == "append"
    assert r1.json()["valid_rows"] == 2
    total_after_append = r1.json()["dataset_total"]

    r2 = _upload(client, CSV_OK, mode="update")
    assert r2.status_code == 200, r2.text
    assert r2.json()["dataset_total"] == total_after_append + 2

    r3 = _upload(client, CSV_OK, mode="replace")
    assert r3.status_code == 200, r3.text
    assert r3.json()["replaced"] is True
    assert r3.json()["dataset_total"] == 2


def test_each_successful_upload_snapshots_its_dataset_revision(client):
    first = _upload(client, CSV_OK, mode="update").json()
    assert first["model_version"] == "xgb-v2"
    assert first["training_status"] == "PENDING"
    first_revision, first_rows = _snapshot(first["etl_job_id"])
    assert len(first_rows) == 2

    second = _upload(client, CSV_OK, mode="update").json()
    assert second["model_version"] == "xgb-v3"
    second_revision, second_rows = _snapshot(second["etl_job_id"])
    assert second_revision == first_revision + 1
    assert len(second_rows) == 4

    replaced = _upload(client, CSV_OK, mode="replace").json()
    assert replaced["model_version"] == "xgb-v4"
    replace_revision, replace_rows = _snapshot(replaced["etl_job_id"])
    assert replace_revision == second_revision + 1
    assert len(replace_rows) == 2


def test_snapshot_excludes_zero_price_rows(client):
    csv_with_zero_price = CSV_OK + (
        "Toyota,Corolla,Manual,DKI Jakarta,2020,20000,20000,0,Bekas\n"
    )
    response = _upload(client, csv_with_zero_price, mode="replace")
    assert response.status_code == 200, response.text
    assert response.json()["rejected_rows"] == 1
    _, rows = _snapshot(response.json()["etl_job_id"])
    assert all(int(row["price"]) > 0 for row in rows)


def test_invalid_upload_does_not_create_training_job(client):
    response = _upload(client, CSV_ALL_BARU, mode="replace")
    assert response.status_code == 400
    db = SessionLocal()
    try:
        assert db.query(TrainingJob).count() == 0
    finally:
        db.close()


def test_validate_headers_accepts_required_columns_and_rejects_missing_columns():
    assert _validate_headers(sorted(REQUIRED)) is None
    with pytest.raises(ValueError, match="kolom wajib hilang"):
        _validate_headers(["brand", "year"])


def test_upload_rejects_bad_schema(client):
    r = _upload(client, "brand,year\nHonda,2021\n", mode="update")
    assert r.status_code == 400


def test_upload_rejects_bad_mode_and_type(client):
    r = _upload(client, CSV_OK, mode="hapus-semua")
    assert r.status_code == 400
    r = client.post("/api/v1/datasets/upload", data={"mode": "update"},
                    files={"file": ("data.txt", io.BytesIO(b"x"), "text/plain")})
    assert r.status_code == 400


def test_upload_all_baru_rejected(client):
    r = _upload(client, CSV_ALL_BARU, mode="update")
    assert r.status_code == 400


def test_list_datasets(client):
    _upload(client, CSV_OK, mode="replace")
    r = client.get("/api/v1/datasets")
    assert r.status_code == 200
    assert len(r.json()["datasets"]) >= 1
