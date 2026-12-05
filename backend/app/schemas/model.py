# Skema respons Pydantic untuk metadata model aktif.

from typing import Any

from pydantic import BaseModel


class ModelActiveResponse(BaseModel):
    # Metadata dan metrik split untuk versi model yang sedang aktif.

    model_version: str
    model_name: str
    active: bool
    artifact_path: str
    metrics: dict[str, dict[str, Any]]
