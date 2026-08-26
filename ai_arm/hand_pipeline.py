"""End-to-end pipeline for hand detection and Arduino control."""

from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

from ai_arm.camera_tracker import HandTracker
from ai_arm.serial_bridge import SerialBridge
from ai_arm.servo_control import ServoArmController


class HandControlPipeline:
    """Combine vision, gesture logic, and serial control into one control pipeline."""

    def __init__(self, camera_index: int = 0, serial_port: Optional[str] = None):
        self.tracker = HandTracker()
        self.arm = ServoArmController()
        self.serial_bridge = SerialBridge(serial_port) if serial_port else SerialBridge()
        self.camera_index = camera_index

    def run(self) -> None:
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            raise RuntimeError("Unable to open camera. Please verify the webcam is connected.")

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            result = self.tracker.process_frame(frame)
            if result:
                gesture = result["gesture"]
                command = self.arm.command_from_gesture(gesture)
                if self.serial_bridge.serial_conn is not None:
                    self.serial_bridge.send_command(command)

                cv2.putText(
                    frame,
                    f"TURN={gesture['turn']} APPROACH={gesture['approach']} GRIP={gesture['grip']}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )

            cv2.imshow("AI Hand Controlled Robot Arm", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()
