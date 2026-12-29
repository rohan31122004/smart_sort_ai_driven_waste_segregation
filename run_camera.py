"""Live camera/video inference with optional Arduino serial output."""

import argparse
import time
import cv2
import yaml

from src.classifier import WasteClassifier
from src.commands import command_for_label
from src.serial_controller import ArduinoController


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="0", help="Camera index (0) or video path")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--serial-port", default=None, help="Optional Arduino serial port, e.g. COM5")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    source = int(args.source) if args.source.isdigit() else args.source
    classifier = WasteClassifier(
        config.get("model_path", "models/best.pt"),
        config.get("confidence_threshold", 0.5),
        config.get("image_size", 640),
    )

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video source: {args.source}")

    controller = None
    if args.serial_port:
        serial_cfg = config.get("serial", {})
        controller = ArduinoController(
            args.serial_port,
            int(serial_cfg.get("baudrate", 9600)),
            float(serial_cfg.get("timeout", 1.0)),
        )

    cooldown = float(config.get("serial", {}).get("cooldown_seconds", 2.0))
    last_command = None
    last_sent_at = 0.0

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            detections = classifier.predict(frame)
            display = frame.copy()

            for det in detections:
                x1, y1, x2, y2 = map(int, det["xyxy"])
                label = det["label"]
                confidence = det["confidence"]
                cv2.rectangle(display, (x1, y1), (x2, y2), (40, 220, 40), 2)
                cv2.putText(display, f"{label} {confidence:.2f}",
                            (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX,
                            0.6, (40, 220, 40), 2)

            if controller and detections:
                best = max(detections, key=lambda d: d["confidence"])
                command = command_for_label(best["label"])
                now = time.monotonic()
                if command and (command != last_command or now - last_sent_at >= cooldown):
                    controller.send(command)
                    last_command, last_sent_at = command, now
                    print(f"Sent {command!r} for {best['label']} ({best['confidence']:.2f})")

            cv2.imshow("SMART SORT - press q to quit", display)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        if controller:
            controller.close()


if __name__ == "__main__":
    main()
