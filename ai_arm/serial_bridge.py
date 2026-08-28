"""Serial bridge for sending commands to an Arduino UNO."""

from __future__ import annotations

import time
from typing import Dict, Optional

import serial
import serial.tools.list_ports as list_ports


class SerialBridge:
    """Connect to an Arduino Uno and send normalized servo commands."""

    def __init__(self, port: Optional[str] = None, baudrate: int = 9600, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None
        self.last_sent_status: Optional[str] = None
        self.last_status_at = 0.0

        if self.port is None:
            self.port = self._find_port()

        if self.port:
            self.connect()

    def _find_port(self) -> Optional[str]:
        ports = list_ports.comports()
        candidates = []
        for port in ports:
            name = port.device.lower()
            if any(token in name for token in [
                "arduino",
                "usbserial",
                "tty.usb",
                "ttyacm",
                "tty.usbmodem",
                "cu.usbmodem",
                "com",
            ]):
                candidates.append(port.device)

        if not candidates:
            return None

        return candidates[0]

    def connect(self) -> bool:
        if not self.port:
            return False

        try:
            self.serial_conn = serial.Serial(
                self.port,
                self.baudrate,
                timeout=self.timeout,
                write_timeout=1,
            )
            time.sleep(2)
            self.serial_conn.reset_input_buffer()
            self.serial_conn.reset_output_buffer()
            return True
        except (serial.SerialException, OSError):
            self.serial_conn = None
            return False

    def send_command(self, command: Dict[int, int]) -> bool:
        if self.serial_conn is None or not self.serial_conn.is_open:
            return False

        payload = ",".join(f"{servo_id}:{angle}" for servo_id, angle in sorted(command.items()))
        try:
            self.serial_conn.write((payload + "\n").encode("utf-8"))
            self.serial_conn.flush()
            return True
        except (serial.SerialException, OSError):
            return False

    def send_status(self, status: str) -> bool:
        if self.serial_conn is None or not self.serial_conn.is_open:
            return False

        normalized = str(status).strip().upper()
        now = time.monotonic()

        if normalized == self.last_sent_status and (now - self.last_status_at) < 0.5:
            return True

        try:
            self.serial_conn.write(f"STATUS:{normalized}\n".encode("utf-8"))
            self.serial_conn.flush()
            self.last_sent_status = normalized
            self.last_status_at = now
            return True
        except (serial.SerialException, OSError):
            return False
