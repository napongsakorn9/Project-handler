"""Real-time hand gesture inference and serial control for Arduino UNO."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from ai_arm.feature_extractor import extract_landmark_features
from ai_arm.ml_model import HandGestureClassifier
from ai_arm.serial_bridge import SerialBridge


LABEL_TO_COMMAND = {
    "idle": {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30},
    "left": {1: 30, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30},
    "right": {1: 150, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30},
    "near": {1: 90, 2: 100, 3: 110, 4: 90, 5: 120, 6: 30},
    "far": {1: 90, 2: 80, 3: 75, 4: 90, 5: 60, 6: 30},
    "grip": {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 0},
}


class LivePredictor:
    def __init__(self, model_path: str = "models/hand_gesture_model.joblib", serial_port: str | None = None):
        self.model = HandGestureClassifier(model_path)
        self.model.load()
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.bridge = SerialBridge(serial_port) if serial_port else SerialBridge()
        if self.bridge.serial_conn is None:
            print("Arduino not connected. Running camera prediction only. Use --port /dev/ttyUSB0 or COM3 to enable control.")
        else:
            print(f"Arduino connected on {self.bridge.port}")

    def run(self, camera_index: int = 0):
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            raise RuntimeError("Unable to open webcam.")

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
                prediction = self.model.predict(features)
                command = LABEL_TO_COMMAND.get(prediction, LABEL_TO_COMMAND["idle"])

                if self.bridge.serial_conn is not None:
                    self.bridge.send_command(command)
                    self.bridge.send_status(prediction)

                cv2.putText(
                    frame,
                    f"Gesture: {prediction}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                )
                cv2.putText(
                    frame,
                    f"Send: {command}",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 0),
                    2,
                )

            cv2.imshow("Live Hand Gesture Control", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Live prediction and Arduino control from webcam hand gestures")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--port", type=str, default=None)
    args = parser.parse_args()

    predictor = LivePredictor(serial_port=args.port)
    predictor.run(camera_index=args.camera)


if __name__ == "__main__":
    main()
