"""YOLOv8 inference wrapper."""

from pathlib import Path
from ultralytics import YOLO


class WasteClassifier:
    def __init__(self, model_path: str, confidence: float = 0.5, image_size: int = 640):
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Model weights not found: {path}. Train a model or place best.pt at this path."
            )
        self.model = YOLO(str(path))
        self.confidence = float(confidence)
        self.image_size = int(image_size)

    def predict(self, image):
        """Return normalized detections with label, confidence, box and class id."""
        result = self.model.predict(
            source=image,
            conf=self.confidence,
            imgsz=self.image_size,
            verbose=False,
        )[0]

        detections = []
        names = result.names
        if result.boxes is None:
            return detections

        for box in result.boxes:
            class_id = int(box.cls.item())
            label = names[class_id] if isinstance(names, dict) else names[class_id]
            detections.append({
                "class_id": class_id,
                "label": str(label),
                "confidence": float(box.conf.item()),
                "xyxy": [float(v) for v in box.xyxy[0].tolist()],
            })
        return detections

    def annotated(self, image):
        result = self.model.predict(
            source=image,
            conf=self.confidence,
            imgsz=self.image_size,
            verbose=False,
        )[0]
        return result.plot()
