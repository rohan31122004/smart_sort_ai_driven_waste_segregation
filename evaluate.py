"""Evaluate a trained YOLO model on the validation split."""

import argparse
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/best.pt")
    parser.add_argument("--data", default="data/waste.yaml")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--split", default="val", choices=["train", "val", "test"])
    args = parser.parse_args()

    model = YOLO(args.model)
    metrics = model.val(data=args.data, imgsz=args.imgsz, split=args.split)
    print(metrics.results_dict)


if __name__ == "__main__":
    main()
