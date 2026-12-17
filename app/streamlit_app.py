"""Local Streamlit demonstration for NeuroDetect."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.transforms import build_transforms
from neurodetect.explainability.gradcam import ResNet18GradCAM
from neurodetect.models.cnn_model import NeuroDetectCNN
from neurodetect.models.resnet_model import build_resnet18


CLASS_NAMES = (
    "NonDemented",
    "VeryMildDemented",
    "MildDemented",
    "ModerateDemented",
)
DISCLAIMER = "This application is an educational research prototype for classifying images from a supplied dataset. It is not a medical diagnostic system and must not be used to make healthcare decisions."


@st.cache_data
def load_audit() -> dict | None:
    repository_audit = ROOT / "reports" / "dataset_audit.json"
    if repository_audit.is_file():
        return json.loads(repository_audit.read_text(encoding="utf-8"))
    return None


def load_checkpoint(model_name: str) -> tuple[object | None, str | None]:
    output_root = os.getenv("NEURODETECT_OUTPUT_DIR")
    if not output_root:
        return None, "NEURODETECT_OUTPUT_DIR is not configured."
    checkpoint = Path(output_root) / "models" / model_name / f"{model_name}_best.pt"
    if not checkpoint.is_file():
        return None, f"No trained checkpoint found at {checkpoint.name}."

    if model_name == "cnn":
        model = NeuroDetectCNN(num_classes=4)
    else:
        model, _ = build_resnet18(num_classes=4, pretrained=False, freeze_features=False)
    try:
        payload = torch.load(checkpoint, map_location="cpu")
        model.load_state_dict(payload["state_dict"])
    except (OSError, RuntimeError, KeyError) as error:
        return None, f"Checkpoint could not be loaded: {error.__class__.__name__}."
    model.eval()
    return model, None


def main() -> None:
    st.set_page_config(page_title="NeuroDetect", layout="wide")
    st.title("NeuroDetect")
    st.warning(DISCLAIMER)

    page = st.sidebar.radio(
        "Section",
        ("Home", "Dataset Overview", "Model Performance", "MRI Classification", "About"),
    )

    if page == "Home":
        st.header("Project Overview")
        st.write("Explainable four-class classification of supplied Mendeley Alzheimer's MRI images.")
        st.write("The project does not predict future disease progression or provide clinical diagnosis.")
        st.subheader("Technology")
        st.write("Python, PyTorch, torchvision, scikit-learn, Pillow, Matplotlib, and Streamlit")

    elif page == "Dataset Overview":
        audit = load_audit()
        if audit is None:
            st.info("Dataset audit report is unavailable.")
        else:
            st.metric("Verified readable images", audit["total_image_files"])
            st.write(audit["class_counts"])
            st.write("Image format:", audit["extension_counts"])
            st.write("Dimensions:", audit["dimension_counts"])
            st.write("Corrupted/unreadable:", audit["corrupted_count"])
            st.warning("This is an image-level dataset split. Patient-independent generalization is not established.")

    elif page == "Model Performance":
        output_root = os.getenv("NEURODETECT_OUTPUT_DIR")
        if not output_root:
            st.info("NEURODETECT_OUTPUT_DIR is not configured.")
            return
        output = Path(output_root) / "evaluation"
        if not output.is_dir():
            st.info("No held-out evaluation results are available yet.")
            return
        for model_name in ("cnn", "resnet18"):
            metrics_path = output / model_name / "metrics.json"
            if metrics_path.is_file():
                st.subheader(model_name)
                metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
                st.write({key: metrics[key] for key in ("accuracy", "macro_precision", "macro_recall", "macro_f1")})

    elif page == "MRI Classification":
        model_name = st.selectbox("Model", ("resnet18", "cnn"))
        model, error = load_checkpoint(model_name)
        if error:
            st.info(error)
            return
        uploaded = st.file_uploader("Upload a compatible MRI image", type=("jpg", "jpeg", "png"))
        if uploaded is None:
            return

        image = Image.open(uploaded).convert("RGB")
        st.image(image, caption="Uploaded image", width=224)
        transform = build_transforms(224, "evaluation")
        tensor = transform(image.convert("L")).unsqueeze(0)

        with torch.no_grad():
            logits = model(tensor)
            probabilities = torch.softmax(logits, dim=1)[0]
        predicted = int(probabilities.argmax().item())
        st.subheader(f"Predicted category: {CLASS_NAMES[predicted]}")
        st.bar_chart({CLASS_NAMES[index]: float(probabilities[index]) for index in range(4)})

        if model_name == "resnet18":
            try:
                model.eval()
                cam = ResNet18GradCAM(model)
                heatmap, _, _ = cam.generate(tensor)
                cam.close()
                figure, axis = plt.subplots(figsize=(5, 5))
                axis.imshow(image, cmap="gray")
                axis.imshow(heatmap.numpy(), cmap="jet", alpha=0.45)
                axis.axis("off")
                st.pyplot(figure)
                plt.close(figure)
            except (RuntimeError, ValueError) as error:
                st.info(f"Grad-CAM unavailable: {error.__class__.__name__}.")

    else:
        st.header("About and Methodology")
        st.write("The implementation uses the Mendeley Alzheimer's MRI 4-Classes Dataset and is limited to supplied-image category classification.")
        st.write("Grad-CAM identifies model attention patterns; it does not prove medical pathology or clinical correctness.")


if __name__ == "__main__":
    main()
