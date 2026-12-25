"""
Model registry and tracking.
"""
import joblib
import os
from typing import Any

class ModelRegistry:
    """Saves and loads trained models."""

    def __init__(self, storage_path: str = "models/"):
        """Initialize registry path."""
        self.storage_path = storage_path
        os.makedirs(storage_path, exist_ok=True)

    def save(self, model: Any, name: str) -> None:
        """Save a model to disk."""
        joblib.dump(model, os.path.join(self.storage_path, f"{name}.joblib"))

    def load(self, name: str) -> Any:
        """Load a model from disk."""
        return joblib.load(os.path.join(self.storage_path, f"{name}.joblib"))
