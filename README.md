# SMART SORT — AI-Driven Automated Waste Segregation

A reproducible software + embedded-control starter project based on the uploaded final-year report.

The system:
1. Captures an image/video frame from a webcam or uploaded image.
2. Runs YOLOv8 object detection.
3. Recognizes the report's four detector labels: `food waste`, `paper`, `metal`, and `plastic cover`.
4. Sends a one-character command over USB serial to an Arduino.
5. The Arduino actuates three servo outputs using configurable positions.

> **Important scope note:** The report describes the architecture and gives the YOLOv8/serial integration pattern, but it does not include the trained `best.pt` weights, the original labeled dataset, exact servo angles, or a complete pin-level circuit diagram. Those are intentionally not fabricated or bundled. Train your own weights or place your team's trained weights at `models/best.pt`, then calibrate the servo angles for your physical mechanism before connecting it.

## Project structure

```text
smart_sort_ai/
├── app.py                    # Streamlit image inference UI
├── run_camera.py             # Live webcam/video inference + optional Arduino serial
├── train.py                  # YOLOv8 training entry point
├── evaluate.py               # Evaluate a trained model on a dataset split
├── config.yaml               # Labels, thresholds, camera and serial settings
├── requirements.txt
├── .gitignore
├── README.md
├── LICENSE
├── data/
│   ├── README.md
│   └── waste.yaml            # YOLO dataset configuration template
├── models/
│   └── README.md             # Put best.pt here (not included)
├── src/
│   ├── __init__.py
│   ├── classifier.py          # Model loading and detection normalization
│   ├── commands.py            # Waste label -> serial command mapping
│   └── serial_controller.py   # Safe serial transport wrapper
├── arduino/
│   └── smart_sort_controller/
│       └── smart_sort_controller.ino
└── tests/
    ├── test_commands.py
    └── test_config.py
```

## 1. Requirements

- Python 3.10 or 3.11 recommended
- USB webcam (or a video file)
- Arduino Uno/Nano compatible board
- Up to three hobby servo motors, suitable external 5V supply, and common ground
- Optional: labeled YOLO-format dataset for training

## 2. Install

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## 3. Add a trained model

Copy your trained Ultralytics YOLO weights to:

```text
models/best.pt
```

The Python code expects the four class names in this order by default:

0. `food waste`
1. `paper`
2. `metal`
3. `plastic cover`

If your model uses different names or class IDs, update `class_names` in `config.yaml` and ensure the class names match your dataset YAML. The runtime uses the model's own class-name metadata when available.

## 4. Dataset layout and training

Prepare images and YOLO detection labels. Every image needs a matching `.txt` file with rows in this format:

```text
class_id x_center y_center width height
```

All coordinates are normalized to the range 0–1.

Expected layout:

```text
data/waste_dataset/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

Update paths in `data/waste.yaml`, then run:

```bash
python train.py --data data/waste.yaml --model yolov8n.pt --epochs 100 --imgsz 640
```

The best checkpoint is normally written under `runs/detect/smart_sort/weights/best.pt`. Copy it to `models/best.pt` or set `model_path` in `config.yaml`.

Do not claim the report's target accuracy or literature figures as your model's measured performance. Run evaluation on a held-out dataset and report the resulting metrics.

## 5. Run image application

```bash
streamlit run app.py
```

Upload a waste image. The app displays detections and the suggested segregation destination. Enable serial control only after the Arduino is connected and the servo mechanism has been calibrated.

## 6. Run live camera/video mode

Camera (default index 0):

```bash
python run_camera.py --source 0
```

Video file:

```bash
python run_camera.py --source path/to/video.mp4
```

Enable Arduino output:

```bash
python run_camera.py --source 0 --serial-port COM5
# Linux example:
python run_camera.py --source 0 --serial-port /dev/ttyACM0
```

Press `q` to quit. The program sends a command only when a recognized detection exceeds the configured confidence threshold and the class changes or the command cooldown expires.

## 7. Arduino setup and safety

1. Open `arduino/smart_sort_controller/smart_sort_controller.ino` in Arduino IDE.
2. Install the `Servo` library (usually bundled with Arduino IDE).
3. Adjust the servo signal pins and angle constants at the top of the sketch.
4. Upload the sketch.
5. Power servos from a separate regulated 5V supply sized for the motors. **Do not power multiple servos from the Arduino 5V pin.**
6. Connect external supply ground to Arduino GND.
7. Connect the Arduino to the computer over USB and choose its serial port.
8. Test with the mechanism unloaded. Calibrate all positions and add physical guards before handling waste.

Serial protocol (9600 baud, newline terminated):

| Command | Detector class | Destination |
|---|---|---|
| `a` | food waste | biodegradable |
| `b` | paper | non-biodegradable / recyclable |
| `c` | metal | non-biodegradable / recyclable |
| `d` | plastic cover | non-biodegradable / recyclable |
| `x` | unknown / stop | neutral / home |

The report describes the same `a`–`d` mapping and two/three-servo actuation concept. Exact motion angles below are safe starting placeholders only; calibrate them for your build.

## 8. Tests

```bash
pytest -q
```

## 9. Limitations and next steps

- Model weights and dataset are not included; provide your team's trained assets.
- The report mentions ESP32, Arduino, LCD, camera and servo hardware in different sections. This repository uses the report's Python-to-Arduino USB serial flow as the reference implementation. Adapt the firmware if your final circuit uses ESP32 instead.
- This software does not identify hazardous waste classes. Do not route batteries, chemicals, medical waste, or e-waste through the four-class mechanism.
- A detection is not proof that an item is safe to sort. Use human supervision and an emergency stop in physical deployments.
- Add bin-full sensors, telemetry, logging, and cloud monitoring only after the core sorting mechanism is validated.

## Acknowledgement

Project concept and four-class serial mapping are based on the supplied report, *SMART SORT AI-DRIVEN AUTOMATED WASTE SEGREGATION SYSTEM* (Sathyabama Institute of Science and Technology, April 2026). This repository is an implementation scaffold and should be updated to reflect the exact hardware and code your team built.
