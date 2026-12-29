"""Train a YOLOv8 waste detector on a YOLO-format dataset."""

import argparse
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/waste.yaml")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default=None, help="e.g. 0, cpu; omit for automatic selection")
    args = parser.parse_args()

    model = YOLO(args.model)
    train_args = dict(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project="runs/detect",
        name="smart_sort",
        patience=20,
        plots=True,
    )
    if args.device:
        train_args["device"] = args.device

    results = model.train(**train_args)
    print("Training finished. Inspect runs/detect/smart_sort/ for metrics and weights.")
    print(f"Best checkpoint: runs/detect/smart_sort/weights/best.pt")
    return results


if __name__ == "__main__":
    main()
