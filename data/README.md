# Dataset

This project expects a YOLO object-detection dataset.

- `images/train` and `images/val`: JPG/PNG images
- `labels/train` and `labels/val`: matching YOLO `.txt` annotation files

Each annotation row is:

`class_id x_center y_center width height`

Coordinates must be normalized to 0–1. Class IDs must match `waste.yaml`.
Do not commit private, copyrighted, or unlicensed datasets. Large datasets are
usually better stored outside Git or through Git LFS.
