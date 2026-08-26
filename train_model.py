"""Train a gesture model from collected hand landmark data."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from ai_arm.ml_model import HandGestureClassifier


def load_dataset(csv_path: str = "datasets/labels.csv") -> tuple[np.ndarray, np.ndarray]:
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"Dataset file not found: {csv_file}")

    rows = []
    with csv_file.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if not row:
                continue
            label = row[0]
            features = [float(v) for v in row[1:]]
            rows.append((label, features))

    label_to_index = {
        "idle": 0,
        "left": 1,
        "right": 2,
        "near": 3,
        "far": 4,
        "grip": 5,
    }

    X = []
    y = []
    for label, features in rows:
        X.append(features)
        y.append(label_to_index[label])

    return np.asarray(X, dtype=np.float32), np.asarray(y, dtype=np.int32)


def main() -> None:
    X, y = load_dataset()
    model = HandGestureClassifier()
    model.train(X, y)
    model.save()
    accuracy = model.evaluate(X, y)
    print(f"Training complete. Accuracy on training set: {accuracy:.4f}")


if __name__ == "__main__":
    main()
