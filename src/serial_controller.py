"""USB serial controller. Import is safe when pyserial is not connected."""

import time


class ArduinoController:
    def __init__(self, port: str, baudrate: int = 9600, timeout: float = 1.0):
        try:
            import serial
        except ImportError as exc:
            raise RuntimeError("pyserial is required for Arduino control. Install requirements.txt.") from exc

        self.connection = serial.Serial(port, baudrate=baudrate, timeout=timeout)
        time.sleep(2.0)  # Allow common Arduino boards to reset after serial open.

    def send(self, command: str):
        if command not in {"a", "b", "c", "d", "x"}:
            raise ValueError(f"Unsupported command: {command}")
        self.connection.write((command + "\n").encode("ascii"))
        self.connection.flush()

    def close(self):
        if getattr(self, "connection", None) and self.connection.is_open:
            self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
