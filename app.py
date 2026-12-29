"""Streamlit image inference interface for SMART SORT."""

from pathlib import Path
import yaml
import streamlit as st
from PIL import Image
import numpy as np

from src.classifier import WasteClassifier
from src.commands import command_for_label, destination_for_label
from src.serial_controller import ArduinoController


st.set_page_config(page_title="SMART SORT", page_icon="♻️", layout="wide")
st.title("♻️ SMART SORT")
st.caption("AI-assisted waste detection and segregation — YOLOv8 + optional Arduino control")

with open("config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

uploaded = st.file_uploader("Upload a waste image", type=["jpg", "jpeg", "png"])
with st.sidebar:
    st.header("Inference settings")
    model_path = st.text_input("Model weights", config.get("model_path", "models/best.pt"))
    confidence = st.slider("Confidence threshold", 0.05, 0.95,
                           float(config.get("confidence_threshold", 0.5)), 0.05)
    st.divider()
    st.subheader("Optional Arduino")
    enable_serial = st.checkbox("Send sorting command to Arduino")
    serial_port = st.text_input("Serial port", "COM5")
    st.caption("Only enable after testing the unloaded mechanism and calibrating servo positions.")

if uploaded:
    image = Image.open(uploaded).convert("RGB")
    st.image(image, caption="Input image", use_container_width=True)
    try:
        classifier = WasteClassifier(model_path, confidence, config.get("image_size", 640))
        detections = classifier.predict(np.array(image))
        annotated = classifier.annotated(np.array(image))
        st.subheader("Detection output")
        st.image(annotated, channels="BGR", use_container_width=True)

        if not detections:
            st.warning("No supported objects detected above the confidence threshold.")
        else:
            for det in detections:
                label = det["label"]
                command = command_for_label(label)
                destination = destination_for_label(label)
                c1, c2, c3 = st.columns(3)
                c1.metric("Detected item", label.title())
                c2.metric("Confidence", f'{det["confidence"]:.1%}')
                c3.metric("Suggested destination", destination)
                if command:
                    st.code(f"Serial command: {command}")
                else:
                    st.warning("This model label has no configured actuator mapping. Manual review required.")

            if enable_serial:
                best = max(detections, key=lambda item: item["confidence"])
                command = command_for_label(best["label"])
                if command:
                    try:
                        with ArduinoController(
                            serial_port,
                            int(config.get("serial", {}).get("baudrate", 9600)),
                            float(config.get("serial", {}).get("timeout", 1.0)),
                        ) as controller:
                            controller.send(command)
                        st.success(f"Command {command!r} sent for {best['label']}.")
                    except Exception as exc:
                        st.error(f"Serial communication failed: {exc}")
                else:
                    st.warning("No actuator command is configured for the highest-confidence label.")
    except Exception as exc:
        st.error(str(exc))
else:
    st.info("Upload an image to run detection. Add your trained weights at models/best.pt first.")
