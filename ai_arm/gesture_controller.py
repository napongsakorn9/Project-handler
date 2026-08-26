"""Hand tracking logic for a robotic arm.

This module contains the high-level behavior for translating hand motion into
arm actions such as turning left, lowering toward the target, and gripping.
"""

from __future__ import annotations

import math
from typing import Dict, Tuple


class GestureController:
    """Translate a detected hand into robotic arm commands."""

    @staticmethod
    def clamp(value: float, low: float, high: float) -> float:
        return max(low, min(high, value))

    def analyze(self, hand: Dict[str, Tuple[float, float]], frame_width: int, frame_height: int) -> Dict[str, str]:
        wrist = hand.get("wrist", (0.0, 0.0))
        index_tip = hand.get("index_tip", wrist)
        thumb_tip = hand.get("thumb_tip", wrist)
        middle_tip = hand.get("middle_tip", wrist)
        pinky_tip = hand.get("pinky_tip", wrist)

        center_x = frame_width / 2.0
        center_y = frame_height / 2.0

        turn = "center"
        if wrist[0] <= center_x * 0.75:
            turn = "left"
        elif wrist[0] >= center_x * 1.25:
            turn = "right"

        wrist_to_index = self.distance(wrist, index_tip)
        wrist_to_thumb = self.distance(wrist, thumb_tip)
        avg_hand_size = (wrist_to_index + wrist_to_thumb) / 2.0
        approach = "far"
        if wrist[1] >= center_y * 1.15 and avg_hand_size > 30:
            approach = "near"
        elif wrist[1] <= center_y * 0.85:
            approach = "far"

        grip = "open"
        if self.distance(thumb_tip, index_tip) < 35:
            grip = "close"

        return {
            "turn": turn,
            "approach": approach,
            "grip": grip,
        }

    def continuous_command(self, hand: Dict[str, Tuple[float, float]], frame_width: int, frame_height: int) -> Dict[str, int]:
        wrist = hand.get("wrist", (0.0, 0.0))
        index_tip = hand.get("index_tip", wrist)
        thumb_tip = hand.get("thumb_tip", wrist)

        center_x = frame_width / 2.0
        center_y = frame_height / 2.0
        dead_zone_x = frame_width * 0.08
        dead_zone_y = frame_height * 0.08

        delta_x = wrist[0] - center_x
        if abs(delta_x) < dead_zone_x:
            base_angle = 90
        else:
            normalized = self.clamp(delta_x / (frame_width * 0.5), -1.0, 1.0)
            base_angle = 90 + normalized * 60

        delta_y = wrist[1] - center_y
        if abs(delta_y) < dead_zone_y:
            elbow_angle = 90
        else:
            normalized = self.clamp((center_y - wrist[1]) / (frame_height * 0.5), -1.0, 1.0)
            elbow_angle = 90 + normalized * 35

        grip_distance = self.distance(thumb_tip, index_tip)
        if grip_distance < 35:
            gripper_angle = 0
        else:
            gripper_angle = 40

        return {
            "base_angle": int(round(self.clamp(base_angle, 30, 150))),
            "elbow_angle": int(round(self.clamp(elbow_angle, 60, 120))),
            "gripper_angle": int(round(self.clamp(gripper_angle, 0, 40))),
        }

    @staticmethod
    def distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])
