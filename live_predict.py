"""Real-time hand gesture inference and serial control for Arduino UNO."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from ai_arm.feature_extractor import extract_landmark_features
from ai_arm.gesture_controller import GestureController
from ai_arm.ml_model import HandGestureClassifier
from ai_arm.serial_bridge import SerialBridge
from ai_arm.servo_control import ServoArmController


PARKING_POSITION = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 30}

LABEL_TO_COMMAND = {
    "idle": PARKING_POSITION.copy(),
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
        self.gesture_controller = GestureController()
        self.arm = ServoArmController()
        self.arm.current = PARKING_POSITION.copy()
        self.arm.target = self.arm.current.copy()
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.bridge = SerialBridge(serial_port) if serial_port else SerialBridge()
        self.min_confidence = 0.65
        self.last_valid_prediction = "idle"
        self.last_valid_command = self.arm.current.copy()
        self.last_command_time = 0.0
        if self.bridge.serial_conn is None:
            print("Arduino not connected. Running camera prediction only. Use --port /dev/ttyUSB0 or COM3 to enable control.")
        else:
            print(f"Arduino connected on {self.bridge.port}")
            self.bridge.send_command(self.arm.current.copy())
            print(f"Arm initialized to parking pose: {self.arm.current}")

    @staticmethod
    def _now() -> float:
        return time.monotonic()

    def _predict_gesture(self, features: np.ndarray) -> str:
        prediction = self.model.predict(features)
        try:
            probabilities = self.model.model.predict_proba(features.reshape(1, -1))[0]
            max_prob = float(np.max(probabilities))
            if max_prob < self.min_confidence:
                return "idle"
        except Exception:
            pass
        return prediction

    def _resolve_runtime_command(self, prediction: str, fallback_command: dict, has_hand: bool):
        if has_hand and prediction != "idle":
            self.last_valid_prediction = prediction
            self.last_valid_command = fallback_command.copy()
            self.last_command_time = self._now()
            return prediction, fallback_command

        if has_hand and prediction == "idle":
            self.last_valid_prediction = "idle"
            self.last_valid_command = PARKING_POSITION.copy()
            self.last_command_time = self._now()
            return "idle", PARKING_POSITION.copy()

        now = self._now()
        if (now - self.last_command_time) < 0.35:
            return self.last_valid_prediction, self.last_valid_command.copy()

        return "idle", PARKING_POSITION.copy()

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
                wrist = points[0]
                index_tip = points[8]
                thumb_tip = points[4]
                middle_tip = points[9]
                pinky_tip = points[20]

                hand = {
                    "wrist": (wrist[0] * frame.shape[1], wrist[1] * frame.shape[0]),
                    "index_tip": (index_tip[0] * frame.shape[1], index_tip[1] * frame.shape[0]),
                    "thumb_tip": (thumb_tip[0] * frame.shape[1], thumb_tip[1] * frame.shape[0]),
                    "middle_tip": (middle_tip[0] * frame.shape[1], middle_tip[1] * frame.shape[0]),
                    "pinky_tip": (pinky_tip[0] * frame.shape[1], pinky_tip[1] * frame.shape[0]),
                }

                features = extract_landmark_features(points)
                prediction = self._predict_gesture(features)
                if prediction == "idle":
                    command = self.arm.hold()
                else:
                    continuous = self.gesture_controller.continuous_command(hand, frame.shape[1], frame.shape[0])
                    command = self.arm.apply_continuous_position(
                        base_angle=continuous["base_angle"],
                        elbow_angle=continuous["elbow_angle"],
                        gripper_angle=continuous["gripper_angle"],
                    )

                prediction, command = self._resolve_runtime_command(
                    prediction=prediction,
                    fallback_command=command,
                    has_hand=True,
                )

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
                    f"Base={command[1]} Elbow={command[3]} Grip={command[6]}",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 0),
                    2,
                )
            else:
                prediction, command = self._resolve_runtime_command(
                    prediction="idle",
                    fallback_command=self.last_valid_command.copy() if self.last_valid_command else PARKING_POSITION.copy(),
                    has_hand=False,
                )
                if self.bridge.serial_conn is not None:
                    self.bridge.send_command(command)
                    self.bridge.send_status(prediction)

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
