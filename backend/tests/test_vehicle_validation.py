from app.db.models import Dataset, Listing
from app.db.session import SessionLocal


def test_unknown_brand_type_still_reaches_prediction(client):
    response = client.post("/api/v1/predictions", json={
        "brand": "Toyota", "brand_type": "New model", "machine_type": "Automatic",
        "location": "DKI Jakarta", "year": 2020, "km_1": 30000, "km_2": None,
    })
    assert response.status_code == 200


def test_brand_type_compatibility_rejects_whitespace_only_values(client):
    assert client.get("/api/v1/brand-types/compatibility", params={"brand": " ", "brand_type": "Brio"}).status_code == 422
    assert client.get("/api/v1/brand-types/compatibility", params={"brand": "Honda", "brand_type": " "}).status_code == 422


def test_brand_type_check_distinguishes_mismatch_from_unknown_model(client):
    db = SessionLocal()
    dataset = db.query(Dataset).first()
    if dataset is None:
        dataset = Dataset(name="test", source="test", version="test")
        db.add(dataset)
        db.flush()
    db.add_all([
        Listing(dataset_id=dataset.id, listing_type="Bekas", brand="Honda", brand_type="Brio",
                machine_type="Automatic", location="DKI Jakarta", year=2020,
                km_1=30000, km_2=30000, price=150000000),
        Listing(dataset_id=dataset.id, listing_type="Bekas", brand="Honda", brand_type="City 1.5 E Sedan",
                machine_type="Automatic", location="DKI Jakarta", year=2020,
                km_1=30000, km_2=30000, price=150000000),
        Listing(dataset_id=dataset.id, listing_type="Bekas", brand="smart", brand_type="Fortwo City Coupe",
                machine_type="Automatic", location="DKI Jakarta", year=2020,
                km_1=30000, km_2=30000, price=150000000),
        Listing(dataset_id=dataset.id, listing_type="Bekas", brand="Mercedes-Benz", brand_type="C-Class 2.0 AMG Line Sedan",
                machine_type="Automatic", location="DKI Jakarta", year=2020,
                km_1=30000, km_2=30000, price=150000000),
        Listing(dataset_id=dataset.id, listing_type="Bekas", brand="Toyota", brand_type="Avanza 1.3 G MPV",
                machine_type="Automatic", location="DKI Jakarta", year=2020,
                km_1=30000, km_2=30000, price=150000000),
    ])
    db.commit()
    db.close()

    try:
        matched = client.get("/api/v1/brand-types/compatibility", params={"brand": "Honda", "brand_type": "Brio"})
        mismatched = client.get("/api/v1/brand-types/compatibility", params={"brand": "Toyota", "brand_type": "Brio"})
        partial_match = client.get("/api/v1/brand-types/compatibility", params={"brand": "Toyota", "brand_type": "Avanza"})
        partial_mismatch = client.get("/api/v1/brand-types/compatibility", params={"brand": "Geely", "brand_type": "Avanza"})
        prefixed_mismatch = client.get("/api/v1/brand-types/compatibility", params={"brand": "Datsun", "brand_type": "Honda City"})
        punctuated_mismatch = client.get("/api/v1/brand-types/compatibility", params={"brand": "Datsun", "brand_type": "HONDA-CITY"})
        prefixed_match = client.get("/api/v1/brand-types/compatibility", params={"brand": "Honda", "brand_type": "Honda City"})
        city_suffix_mismatch = client.get("/api/v1/brand-types/compatibility", params={"brand": "smart", "brand_type": "City"})
        normalized_brand_match = client.get("/api/v1/brand-types/compatibility", params={"brand": "Mercedes Benz", "brand_type": "Mercedes-Benz C-Class"})
        unknown = client.get("/api/v1/brand-types/compatibility", params={"brand": "Toyota", "brand_type": "New model"})

        assert matched.json() == {"is_known": True, "matches_brand": True}
        assert mismatched.json() == {"is_known": True, "matches_brand": False}
        assert partial_match.json() == {"is_known": True, "matches_brand": True}
        assert partial_mismatch.json() == {"is_known": True, "matches_brand": False}
        assert prefixed_mismatch.json() == {"is_known": True, "matches_brand": False}
        assert punctuated_mismatch.json() == {"is_known": True, "matches_brand": False}
        assert prefixed_match.json() == {"is_known": True, "matches_brand": True}
        assert city_suffix_mismatch.json() == {"is_known": True, "matches_brand": False}
        assert normalized_brand_match.json() == {"is_known": True, "matches_brand": True}
        assert unknown.json() == {"is_known": False, "matches_brand": False}
    finally:
        db = SessionLocal()
        db.query(Listing).delete()
        db.commit()
        db.close()
