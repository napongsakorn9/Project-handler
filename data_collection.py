"""Collect hand landmark dataset from webcam for training."""

from __future__ import annotations

import csv
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from ai_arm.feature_extractor import extract_landmark_features


LABELS = {
    "i": "idle",
    "l": "left",
    "r": "right",
    "n": "near",
    "f": "far",
    "g": "grip",
}


class DatasetCollector:
    def __init__(self, output_dir: str = "datasets"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

    def run(self, camera_index: int = 0):
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            raise RuntimeError("Unable to open webcam.")

        print("Press keys: i=idle, l=left, r=right, n=near, f=far, g=grip, q=quit")

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb)

            if results.multi_hand_landmarks:
                landmarks = results.multi_hand_landmarks[0].landmark
                points = [(lm.x, lm.y, lm.z) for lm in landmarks]
                features = extract_landmark_features(points)
                cv2.putText(
                    frame,
                    "Hand detected",
                    (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )
                cv2.imshow("Dataset Collection", frame)
            else:
                cv2.putText(
                    frame,
                    "No hand detected",
                    (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2,
                )
                cv2.imshow("Dataset Collection", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key in [ord(k) for k in LABELS.keys()]:
                label = LABELS[chr(key)]
                self.save_sample(label, features if results.multi_hand_landmarks else None)
                print(f"Saved sample for label: {label}")

        cap.release()
        cv2.destroyAllWindows()

    def save_sample(self, label: str, features):
        label_dir = self.output_dir / label
        label_dir.mkdir(parents=True, exist_ok=True)

        csv_path = self.output_dir / "labels.csv"
        file_exists = csv_path.exists()

        with csv_path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["label", *[f"f{i}" for i in range(63)]])
            if features is not None:
                writer.writerow([label, *[float(v) for v in features]])

        if features is not None:
            np.save(label_dir / f"sample_{len(list(label_dir.glob('*.npy'))) + 1}.npy", features)


if __name__ == "__main__":
    collector = DatasetCollector()
    collector.run()
