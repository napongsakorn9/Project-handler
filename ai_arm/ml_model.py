"""Simple machine learning classifier for hand gesture prediction."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


class HandGestureClassifier:
    """Train and predict basic hand gestures using landmark features."""

    def __init__(self, model_path: str = "models/hand_gesture_model.joblib"):
        self.model_path = Path(model_path)
        self.model = None
        self.label_to_index = {
            "idle": 0,
            "left": 1,
            "right": 2,
            "near": 3,
            "far": 4,
            "grip": 5,
        }
        self.index_to_label = {v: k for k, v in self.label_to_index.items()}

    def train(self, X: np.ndarray, y: np.ndarray):
        self.model = RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced",
        )
        self.model.fit(X, y)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        self._save_metadata()
        return self.model

    def predict(self, features: np.ndarray) -> str:
        if self.model is None:
            raise ValueError("Model is not trained yet.")
        prediction = self.model.predict(features.reshape(1, -1))[0]
        return self.index_to_label[int(prediction)]

    def _save_metadata(self):
        payload = {
            "label_to_index": self.label_to_index,
            "index_to_label": self.index_to_label,
        }
        self.model_path.with_suffix(".json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def save(self):
        if self.model is None:
            raise ValueError("No trained model to save.")
        import joblib

        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, self.model_path)

    def load(self):
        import joblib

        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        self.model = joblib.load(self.model_path)
        metadata_path = self.model_path.with_suffix(".json")
        if metadata_path.exists():
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            self.label_to_index = metadata["label_to_index"]
            self.index_to_label = {int(k): v for k, v in metadata["index_to_label"].items()}

    def evaluate(self, X: np.ndarray, y: np.ndarray):
        if self.model is None:
            raise ValueError("Model is not trained yet.")
        pred = self.model.predict(X)
        return accuracy_score(y, pred)
