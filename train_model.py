"""Train a gesture model from collected hand landmark data."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from ai_arm.ml_model import HandGestureClassifier


LABELS = ["idle", "left", "right", "near", "far", "grip"]
LABEL_TO_INDEX = {label: index for index, label in enumerate(LABELS)}


def load_dataset(csv_path: str = "datasets/labels.csv") -> tuple[np.ndarray, np.ndarray]:
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"Dataset file not found: {csv_file}")

    rows: list[tuple[str, list[float]]] = []
    with csv_file.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"Dataset is empty or missing a header: {csv_file}")

        for row in reader:
            if not row:
                continue

            label = str(row.get("label", "")).strip().lower()
            if label not in LABEL_TO_INDEX:
                continue

            features = [float(value) for key, value in row.items() if key != "label"]
            if len(features) != 63:
                raise ValueError(
                    f"Expected 63 feature columns for label '{label}', got {len(features)} in {csv_file}"
                )

            rows.append((label, features))

    if not rows:
        raise ValueError(f"No valid gesture rows found in dataset: {csv_file}")

    X = []
    y = []
    for label, features in rows:
        X.append(features)
        y.append(LABEL_TO_INDEX[label])

    return np.asarray(X, dtype=np.float32), np.asarray(y, dtype=np.int32)


def main() -> None:
    X, y = load_dataset()
    X_train, X_val, y_train, y_val = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = HandGestureClassifier()
    model.train(X_train, y_train)
    model.save()

    train_accuracy = model.evaluate(X_train, y_train)
    val_accuracy = model.evaluate(X_val, y_val)

    print(f"Training complete.")
    print(f"Train accuracy: {train_accuracy:.4f}")
    print(f"Validation accuracy: {val_accuracy:.4f}")
    print(f"Saved model to: {model.model_path}")


if __name__ == "__main__":
    main()
