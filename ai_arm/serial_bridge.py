"""Serial bridge for sending commands to an Arduino UNO."""

from __future__ import annotations

import time
from typing import Dict, Optional

import serial
import serial.tools.list_ports as list_ports


class SerialBridge:
    """Connect to an Arduino Uno and send normalized servo commands."""

    def __init__(self, port: Optional[str] = None, baudrate: int = 115200, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None

        if port is None:
            self.port = self._find_port()

        if self.port:
            self.connect()

    def _find_port(self) -> Optional[str]:
        ports = list_ports.comports()
        for port in ports:
            name = port.device.lower()
            if "arduino" in name or "usbserial" in name or "tty.usb" in name or "ttyacm" in name:
                return port.device
        return None

    def connect(self) -> bool:
        if not self.port:
            return False

        try:
            self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            time.sleep(2)
            return True
        except serial.SerialException:
            return False

    def send_command(self, command: Dict[int, int]) -> bool:
        if self.serial_conn is None or not self.serial_conn.is_open:
            return False

        payload = ",".join(f"{servo_id}:{angle}" for servo_id, angle in sorted(command.items()))
        try:
            self.serial_conn.write((payload + "\n").encode("utf-8"))
            self.serial_conn.flush()
            return True
        except serial.SerialException:
            return False
