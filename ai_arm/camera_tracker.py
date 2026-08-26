"""Hand detection and tracking using MediaPipe."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np

from ai_arm.gesture_controller import GestureController


class HandTracker:
    """Track hands with MediaPipe and convert to robotic-arm commands."""

    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.gesture_controller = GestureController()

    def process_frame(self, frame: np.ndarray) -> Optional[Dict[str, object]]:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        if not results.multi_hand_landmarks:
            return None

        landmarks = results.multi_hand_landmarks[0].landmark
        points = {
            "wrist": self._to_xy(landmarks[self.mp_hands.HandLandmark.WRIST]),
            "index_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]),
            "thumb_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.THUMB_TIP]),
            "middle_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]),
            "pinky_tip": self._to_xy(landmarks[self.mp_hands.HandLandmark.PINKY_TIP]),
        }

        gesture = self.gesture_controller.analyze(points, frame.shape[1], frame.shape[0])
        return {
            "points": points,
            "gesture": gesture,
        }

    @staticmethod
    def _to_xy(point) -> Tuple[float, float]:
        return (float(point.x * 1000), float(point.y * 1000))
