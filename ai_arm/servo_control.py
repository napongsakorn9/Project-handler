"""Servo command mapping for a 6-axis robotic arm."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ServoConfig:
    id: int
    name: str
    min_angle: int = 0
    max_angle: int = 180
    neutral: int = 90


class ServoArmController:
    """Keeps an internal servo state and moves toward a new target smoothly."""

    def __init__(self):
        self.servos = {
            1: ServoConfig(1, "base_yaw", 0, 180, 90),
            2: ServoConfig(2, "shoulder", 0, 180, 90),
            3: ServoConfig(3, "elbow", 0, 180, 90),
            4: ServoConfig(4, "wrist_yaw", 0, 180, 90),
            5: ServoConfig(5, "wrist_pitch", 0, 180, 90),
            6: ServoConfig(6, "gripper", 0, 180, 30),
        }
        self.current = {
            1: 90,
            2: 90,
            3: 90,
            4: 90,
            5: 90,
            6: 30,
        }
        self.target = self.current.copy()
        self.step_size = 5

    def _clamp(self, servo_id: int, value: int) -> int:
        config = self.servos[servo_id]
        return max(config.min_angle, min(config.max_angle, value))

    def _step_toward(self, current: int, target: int) -> int:
        if current < target:
            return min(target, current + self.step_size)
        if current > target:
            return max(target, current - self.step_size)
        return current

    def step(self) -> dict:
        for servo_id in self.current:
            self.current[servo_id] = self._step_toward(self.current[servo_id], self.target[servo_id])
        return self.current.copy()

    def hold(self) -> dict:
        self.target = self.current.copy()
        return self.current.copy()

    def apply_continuous_position(self, base_angle: int, elbow_angle: int, gripper_angle: int) -> dict:
        target = self.current.copy()
        target[1] = self._clamp(1, base_angle)
        target[2] = self._clamp(2, 90)
        target[3] = self._clamp(3, elbow_angle)
        target[4] = self._clamp(4, 90)
        target[5] = self._clamp(5, 90)
        target[6] = self._clamp(6, gripper_angle)
        self.target = target
        return self.step()

    def command_from_gesture(self, gesture: str | dict) -> dict:
        if isinstance(gesture, dict):
            turn = gesture.get("turn", "center")
            approach = gesture.get("approach", "far")
            grip = gesture.get("grip", "open")
            gesture_name = turn if turn in {"left", "right"} else approach if approach in {"near", "far"} else grip if grip in {"close", "open"} else "idle"
        else:
            gesture_name = str(gesture).lower()

        target = self.current.copy()

        if gesture_name == "left":
            target[1] = self._clamp(1, self.current[1] - self.step_size)
        elif gesture_name == "right":
            target[1] = self._clamp(1, self.current[1] + self.step_size)
        elif gesture_name == "near":
            target[3] = self._clamp(3, self.current[3] + self.step_size)
            target[5] = self._clamp(5, self.current[5] + self.step_size)
        elif gesture_name == "far":
            target[3] = self._clamp(3, self.current[3] - self.step_size)
            target[5] = self._clamp(5, self.current[5] - self.step_size)
        elif gesture_name == "close":
            target[6] = 0
        elif gesture_name == "open":
            target[6] = 30
        else:
            target = self.current.copy()

        self.target = target

        for servo_id in self.current:
            self.current[servo_id] = self._step_toward(self.current[servo_id], self.target[servo_id])

        return self.current.copy()
