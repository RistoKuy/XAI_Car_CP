# Query repositori dan helper seeding massal untuk listing mobil.

import csv
import re

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import Listing

CHUNK = 2000


def count(db: Session) -> int:
    # Kembalikan jumlah total listing tersimpan.
    return db.query(func.count(Listing.id)).scalar() or 0


def _base(db: Session, f: dict | None = None):
    # Bangun query Listing terfilter dari parameter filter opsional.
    q = db.query(Listing)
    if not f:
        return q
    if f.get("brand"):
        q = q.filter(Listing.brand == f["brand"])
    if f.get("location"):
        q = q.filter(Listing.location == f["location"])
    if f.get("machine_type"):
        q = q.filter(Listing.machine_type == f["machine_type"])
    if f.get("year_min") is not None:
        q = q.filter(Listing.year >= f["year_min"])
    if f.get("year_max") is not None:
        q = q.filter(Listing.year <= f["year_max"])
    return q


def seed_from_csv(db: Session, dataset_id, path: str) -> int:
    # Insert massal baris mobil bekas (Bekas/Used) dari file CSV per chunk.
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("listing__type") in ("Bekas", "Used")]
    batch, total = [], 0
    for r in rows:
        batch.append(Listing(dataset_id=dataset_id, listing_type=r["listing__type"], brand=r["brand"],
                             brand_type=r["brand_type"], machine_type=r["machine_type"], location=r["location"],
                             year=int(r["year"]), km_1=int(float(r["KM_1"])), km_2=int(float(r["KM_2"])),
                             price=int(float(r["price"]))))
        if len(batch) >= CHUNK:
            db.bulk_save_objects(batch)
            total += len(batch)
            batch = []
    if batch:
        db.bulk_save_objects(batch)
        total += len(batch)
    db.commit()
    return total


def overview(db: Session, f: dict | None = None) -> dict:
    # Kembalikan statistik agregat jumlah, harga, tahun, kilometer, merek, dan lokasi.
    row = _base(db, f).with_entities(func.count(Listing.id), func.min(Listing.price), func.avg(Listing.price),
                   func.max(Listing.price), func.min(Listing.year), func.avg(Listing.year),
                   func.max(Listing.year), func.avg(Listing.km_1),
                   func.count(func.distinct(Listing.brand)),
                   func.count(func.distinct(Listing.location))).first()
    return {"total": row[0] or 0, "price_min": row[1], "price_avg": row[2], "price_max": row[3],
            "year_min": row[4], "year_avg": row[5], "year_max": row[6], "km_avg": row[7],
            "brands": row[8] or 0, "locations": row[9] or 0}


def top_brands(db: Session, n: int = 10, f: dict | None = None) -> list[dict]:
    # Kembalikan n merek teratas berdasarkan jumlah listing beserta rata-rata harga.
    rows = _base(db, f).with_entities(Listing.brand, func.count(Listing.id), func.avg(Listing.price)).group_by(
        Listing.brand).order_by(func.count(Listing.id).desc()).limit(n).all()
    return [{"brand": b, "count": c, "avg_price": float(a)} for b, c, a in rows]


def by_column(db: Session, col, f: dict | None = None) -> list[dict]:
    # Kembalikan jumlah nilai yang dikelompokkan berdasarkan kolom Listing.
    return [{"value": v, "count": c} for v, c in
            _base(db, f).with_entities(col, func.count(Listing.id)).group_by(col).order_by(col).all()]


def normalize_name(value: str) -> str:
    # Lakukan casefold dan rapikan tanda baca/spasi menjadi spasi tunggal untuk pencocokan.
    return " ".join(re.sub(r"[\W_]+", " ", value.casefold()).split())


def brands_for_type(db: Session, brand_type: str) -> set[str]:
    # Kembalikan merek yang dikenal dengan brand_type cocok atau diawali input.
    pairs = {(brand, normalize_name(model)) for brand, model in
             db.query(Listing.brand, Listing.brand_type).distinct().all()}
    name = normalize_name(brand_type)
    if not name:
        return set()
    # Hapus prefiks merek di awal (dari yang terpanjang) jika pengguna mengetik mis. 'Honda Brio'.
    brands = sorted({normalize_name(brand) for brand, _ in pairs}, key=len, reverse=True)
    for known_brand in brands:
        if name.startswith(f"{known_brand} "):
            name = name[len(known_brand) + 1:]
            break
    return {brand for brand, model in pairs if model == name or model.startswith(f"{name} ")}


def prices(db: Session, f: dict | None = None) -> list[int]:
    # Kembalikan seluruh harga listing yang sesuai dengan filter opsional.
    return [p for (p,) in _base(db, f).with_entities(Listing.price).all()]
