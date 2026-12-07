# Latih model baseline XGBoost untuk prediksi harga mobil bekas dan simpan artifact per versi.
import json
import hashlib
import os
import sys

from pathlib import Path

# Tambahkan direktori backend ke sys.path agar modul CategoricalPreprocessor dapat diimpor.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

import joblib
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor

from app.ml.categorical_preprocessor import CategoricalPreprocessor

DATASET_PATH = os.getenv("DATASET_PATH", "./dataset.csv")
ARTIFACT_ROOT = os.getenv("ARTIFACT_ROOT", "./artifacts/models/xgboost")
MODEL_VERSION = os.getenv("MODEL_VERSION", "xgb-v1")
SEED = int(os.getenv("RANDOM_SEED", "42"))
DATASET_REVISION = os.getenv("DATASET_REVISION")
ETL_JOB_ID = os.getenv("ETL_JOB_ID")
DATASET_SHA256 = hashlib.sha256(Path(DATASET_PATH).read_bytes()).hexdigest()

NUM = ["year", "km_1"]
CATEGORICAL = ["brand", "machine_type", "location", "brand_type"]
FEATURES = NUM + CATEGORICAL

# Muat dataset, saring listing Bekas/Used, normalkan nama kolom km_1, dan buang baris kosong.
df = pd.read_csv(DATASET_PATH)
df = df[df["listing__type"].isin(["Bekas", "Used"])].copy()
df = df.rename(columns={"KM_1": "km_1"})
df = df.drop_duplicates()
df = df[FEATURES + ["price"]].dropna()
print(f"train rows={len(df)} features={FEATURES}")

# Bagi data menjadi train (80%) dan test (20%) secara deterministik menggunakan SEED.
X_train, X_test, y_train, y_test = train_test_split(df[FEATURES], df["price"], test_size=0.2, random_state=SEED)

# Bangun pipeline preprocessing kategorikal native + regressor XGBoost lalu latih pada data train.
pre = CategoricalPreprocessor(FEATURES, CATEGORICAL)
model = XGBRegressor(n_estimators=300, max_depth=6, learning_rate=0.05,
                     subsample=0.8, colsample_bytree=0.8, random_state=SEED,
                     n_jobs=-1, enable_categorical=True)
pipe = Pipeline([("pre", pre), ("model", model)])
pipe.fit(X_train, y_train)

# Evaluasi performa model pada data test menggunakan MAE, RMSE, MAPE, dan R2.
pred = pipe.predict(X_test)
mae = float(mean_absolute_error(y_test, pred))
rmse = float(mean_squared_error(y_test, pred) ** 0.5)
mape = float((abs(y_test - pred) / y_test).mean() * 100)
r2 = float(r2_score(y_test, pred))
print(f"MAE={mae:,.0f} RMSE={rmse:,.0f} MAPE={mape:.2f}% R2={r2:.4f}")

# Simpan seluruh artifact model, preprocessor, skema fitur, metrik, dan konfigurasi per versi.
out = f"{ARTIFACT_ROOT}/{MODEL_VERSION}"
os.makedirs(out, exist_ok=False)
pipe.named_steps["model"].get_booster().save_model(f"{out}/model.json")
joblib.dump(pipe.named_steps["pre"], f"{out}/preprocessing.joblib")
json.dump({"features": FEATURES, "categorical_features": CATEGORICAL, "target": "price",
           "km_choice": "km_1 (KM_2 dropped, corr~0.999)", "encoding": "native_xgboost_categorical"},
          open(f"{out}/feature_schema.json", "w"), indent=2)
json.dump({"test": {"mae": mae, "rmse": rmse, "mape": mape, "r2": r2, "n_test": len(X_test)}},
          open(f"{out}/metrics.json", "w"), indent=2)
json.dump({"model_version": MODEL_VERSION, "seed": SEED, "dataset": DATASET_PATH,
           "dataset_sha256": DATASET_SHA256,
           "dataset_revision": int(DATASET_REVISION) if DATASET_REVISION else None,
           "etl_job_id": ETL_JOB_ID,
           "params": model.get_params(), "enable_categorical": True,
           "filters": ["Bekas", "Used"]},
          open(f"{out}/training_config.json", "w"), indent=2)
json.dump({"explainer": "TreeExplainer", "background_n": 100, "note": "SHAP run di backend saat inference"},
          open(f"{out}/shap_config.json", "w"), indent=2)
print(f"saved {out}/")

# Verifikasi cepat kompatibilitas TreeExplainer SHAP pada sampel data test.
try:
    import shap
    Xt = pipe.named_steps["pre"].transform(X_test.iloc[:200])
    sv = shap.TreeExplainer(pipe.named_steps["model"])(Xt)
    print(f"SHAP ok: values shape={sv.values.shape} base={float(sv.base_values[0]):,.0f}")
except Exception as e:
    print(f"SHAP skipped: {e}")
