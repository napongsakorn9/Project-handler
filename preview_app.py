"""Live hand preview app for UX/UI inspection before dataset collection."""

from __future__ import annotations

import argparse

import cv2
import mediapipe as mp
import numpy as np

from ai_arm.gesture_controller import GestureController
from ai_arm.serial_bridge import SerialBridge


class PreviewApp:
    def __init__(self, serial_port: str | None = None):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.controller = GestureController()
        self.bridge = SerialBridge(serial_port) if serial_port else SerialBridge()
        self.current_base = 90
        self.current_elbow = 90
        self.current_gripper = 40

    @staticmethod
    def _smooth(current: int, target: int, step: int = 3) -> int:
        if abs(target - current) <= 2:
            return target
        direction = 1 if target > current else -1
        return current + direction * min(step, abs(target - current))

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
                points = {
                    "wrist": self._to_xy(landmarks[self.mp_hands.HandLandmark.WRIST]),
                    "index_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]),
                    "thumb_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.THUMB_TIP]),
                    "middle_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]),
                    "pinky_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.PINKY_TIP]),
                }
                gesture = self.controller.analyze(points, frame.shape[1], frame.shape[0])
                target = self.controller.continuous_command(points, frame.shape[1], frame.shape[0])

                self.current_base = self._smooth(self.current_base, target["base_angle"], step=4)
                self.current_elbow = self._smooth(self.current_elbow, target["elbow_angle"], step=3)
                self.current_gripper = self._smooth(self.current_gripper, target["gripper_angle"], step=3)

                cv2.putText(
                    frame,
                    f"Gesture: {gesture['turn']} | {gesture['approach']} | {gesture['grip']} | base={self.current_base}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )

                if self.bridge.serial_conn is not None:
                    command = {
                        1: self.current_base,
                        2: 90,
                        3: self.current_elbow,
                        4: 90,
                        5: 90,
                        6: self.current_gripper,
                    }
                    self.bridge.send_command(command)

                cv2.line(frame, (frame.shape[1] // 2, 0), (frame.shape[1] // 2, frame.shape[0]), (255, 255, 255), 1)
                cv2.line(frame, (0, frame.shape[0] // 2), (frame.shape[1], frame.shape[0] // 2), (255, 255, 255), 1)
            else:
                self.current_base = 90
                self.current_elbow = 90
                self.current_gripper = 40
                cv2.putText(frame, "No hand detected", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            cv2.imshow("Live Hand Preview", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()

    @staticmethod
    def _to_xy(point):
        return (float(point.x * 1000), float(point.y * 1000))


def run_preview(camera_index: int = 0, serial_port: str | None = None):
    app = PreviewApp(serial_port)
    app.run(camera_index)


def main():
    parser = argparse.ArgumentParser(description="Preview hand detection and gesture logic before dataset collection")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--port", type=str, default=None)
    args = parser.parse_args()
    run_preview(camera_index=args.camera, serial_port=args.port)


if __name__ == "__main__":
    main()
