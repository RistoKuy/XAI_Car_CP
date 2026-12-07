# Layanan prediksi yang mengorkestrasi inferensi, penjelasan SHAP, dan pencatatan best-effort.

import uuid

from sqlalchemy.orm import Session

from app.core.logging import logger
from app.repositories import model_repository, prediction_repository
from app.schemas.prediction import Explanation, FeatureContribution, PredictionRequest, PredictionResponse
from app.services.model_manager import get_manager


def predict(payload: PredictionRequest, db: Session) -> PredictionResponse:
    # Jalankan prediksi harga dengan penjelasan SHAP dan catat hasil jika model aktif tersedia.
    row = {"year": payload.year, "km_1": payload.effective_km_1, "brand": payload.brand,
           "machine_type": payload.machine_type, "location": payload.location,
           "brand_type": payload.brand_type}
    mv = model_repository.get_active(db)
    if mv is None:
        raise RuntimeError("no active model")
    state = get_manager().state_for(mv.version, mv.artifact_path, mv.preprocessing_path)
    price, base, features = state.predict_row(row)
    predicted_price = max(0, int(round(price)))
    prediction_id = uuid.uuid4()
    input_payload = payload.model_dump() | {"km_1_effective": row["km_1"]}
    shap_payload = {"base_value": base, "features": features}
    # Penyimpanan bersifat best-effort agar kegagalan tulis DB tidak menghalangi respons inferensi.
    try:
        prediction_repository.create(db, prediction_id, mv.id, predicted_price, input_payload, shap_payload)
    except Exception as e:
        logger.warning("prediction log skipped: %s", e)
        db.rollback()
    return PredictionResponse(prediction_id=prediction_id, model_version=mv.version,
                              predicted_price=predicted_price,
                              explanation=Explanation(base_value=base,
                                                      features=[FeatureContribution(**f) for f in features]))
