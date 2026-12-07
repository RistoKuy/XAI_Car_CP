# Manajer model singleton untuk memuat artefak XGBoost/preprocessor dan menjalankan inferensi.

import json
from dataclasses import dataclass
from pathlib import Path
from threading import RLock

import joblib
import pandas as pd
import xgboost as xgb

from app.core.config import get_settings

FEATURES = ["year", "km_1", "brand", "machine_type", "location", "brand_type"]


@dataclass(frozen=True)
class ModelState:
    version: str
    pre: object
    booster: xgb.Booster
    metrics: dict
    out_names: list[str]

    def transform(self, row: dict):
        df = pd.DataFrame([{column: row[column] for column in FEATURES}])
        return self.pre.transform(df)

    def predict_row(self, row: dict) -> tuple[float, float, list[dict]]:
        Xt = self.transform(row)
        dm = xgb.DMatrix(Xt, feature_names=self.out_names, enable_categorical=True)
        price = float(self.booster.predict(dm)[0])
        contrib = self.booster.predict(dm, pred_contribs=True)[0]
        base, vals = float(contrib[-1]), contrib[:-1]
        grouped: dict[str, float] = {}
        by_len = sorted(FEATURES, key=len, reverse=True)
        for name, value in zip(self.out_names, vals):
            feat = name.partition("__")[2] or name
            orig = feat if feat in FEATURES else next(column for column in by_len if feat.startswith(column + "_"))
            grouped[orig] = grouped.get(orig, 0.0) + float(value)
        features = [{"feature": feature, "value": row[feature],
                     "shap_value": grouped.get(feature, 0.0)} for feature in FEATURES]
        features.sort(key=lambda item: abs(item["shap_value"]), reverse=True)
        return price, base, features


class ModelManager:
    # Menyimpan booster XGBoost, preprocessor kategorikal, dan metrik di memori.

    def __init__(self) -> None:
        self._state: ModelState | None = None
        self._lock = RLock()

    def load(self) -> None:
        s = get_settings()
        self.load_version(s.MODEL_VERSION, f"{s.MODEL_DIR}/model.json",
                          f"{s.MODEL_DIR}/preprocessing.joblib")

    def load_version(self, version: str, artifact_path: str, preprocessing_path: str) -> ModelState:
        state = self.load_state(version, artifact_path, preprocessing_path)
        self.activate(state)
        return state

    @staticmethod
    def load_state(version: str, artifact_path: str, preprocessing_path: str) -> ModelState:
        pre = joblib.load(preprocessing_path)
        booster = xgb.Booster()
        booster.load_model(artifact_path)
        with (Path(artifact_path).parent / "metrics.json").open(encoding="utf-8") as fp:
            metrics = json.load(fp)
        return ModelState(version, pre, booster, metrics, list(pre.get_feature_names_out()))

    def activate(self, state: ModelState) -> None:
        with self._lock:
            self._state = state

    def state_for(self, version: str, artifact_path: str, preprocessing_path: str) -> ModelState:
        with self._lock:
            state = self._state
        if state is not None and state.version == version:
            return state
        return self.load_version(version, artifact_path, preprocessing_path)

    @property
    def loaded(self) -> bool:
        return self._state is not None

    @property
    def version(self) -> str | None:
        return self._state.version if self._state else None

    @property
    def metrics(self) -> dict:
        return self._state.metrics if self._state else {}

    def transform(self, row: dict):
        with self._lock:
            state = self._state
        if state is None:
            raise RuntimeError("model is not loaded")
        return state.transform(row)

    def predict_row(self, row: dict) -> tuple[float, float, list[dict]]:
        with self._lock:
            state = self._state
        if state is None:
            raise RuntimeError("model is not loaded")
        return state.predict_row(row)


_manager = ModelManager()


def get_manager() -> ModelManager:
    # Kembalikan singleton ModelManager untuk seluruh proses.
    return _manager
