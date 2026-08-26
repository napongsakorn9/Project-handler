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
    """Maps high-level commands to servo angles for the robot arm."""

    def __init__(self):
        self.servos = {
            1: ServoConfig(1, "base_yaw", 0, 180, 90),
            2: ServoConfig(2, "shoulder", 0, 180, 90),
            3: ServoConfig(3, "elbow", 0, 180, 90),
            4: ServoConfig(4, "wrist_yaw", 0, 180, 90),
            5: ServoConfig(5, "wrist_pitch", 0, 180, 90),
            6: ServoConfig(6, "gripper", 0, 180, 20),
        }

    def command_from_gesture(self, gesture: dict) -> dict:
        turn = gesture.get("turn", "center")
        approach = gesture.get("approach", "far")
        grip = gesture.get("grip", "open")

        command = {
            1: self.servos[1].neutral,
            2: self.servos[2].neutral,
            3: self.servos[3].neutral,
            4: self.servos[4].neutral,
            5: self.servos[5].neutral,
            6: self.servos[6].neutral,
        }

        if turn == "left":
            command[1] = 30
        elif turn == "right":
            command[1] = 150

        if approach == "near":
            command[5] = 120
            command[3] = 110
        else:
            command[5] = 60
            command[3] = 75

        if grip == "close":
            command[6] = 0
        else:
            command[6] = 40

        return command
