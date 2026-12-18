import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="NeuroDetect — Synthetic Prototype",
    layout="wide",
)

# Prominent disclaimer required for Teammate 2 synthetic-first prototype
st.error(
    "**Research Prototype Only — Not a Medical Diagnosis:** "
    "This dashboard currently uses **synthetic placeholder data only**. "
    "No trained model results or real patient/participant predictions are shown yet."
)

with st.sidebar:
    st.info(
        "**App Scope:** This dashboard is the **synthetic-first, zero-checkpoint** "
        "research demo (no `torch.load` required). For trained Mendeley checkpoint "
        "inference (`cnn` / `resnet18`), run `app/streamlit_app.py` instead."
    )

st.title("NeuroDetect — Synthetic-First Dashboard Prototype")
st.caption("Synthetic data only (no raw or participant data)")

# Project workflow overview
st.header("Project Workflow Overview")
workflow_df = pd.DataFrame(
    [
        {"Phase": "1–2", "Stage": "Foundation & Data Contract", "Status": "Complete"},
        {"Phase": "3–4", "Stage": "OASIS-2 Verification & Participant Splits", "Status": "Pending Dataset"},
        {"Phase": "5–8", "Stage": "CNN / ResNet18, Evaluation, Longitudinal & Grad-CAM", "Status": "Planned"},
        {"Phase": "9–10", "Stage": "Dashboard Demo & Final Report", "Status": "Prototype In Progress"},
    ]
)
st.dataframe(workflow_df, width="stretch", hide_index=True)

# Synthetic sample explorer
st.header("Synthetic Sample Explorer (Placeholder)")
rng = np.random.default_rng(42)

col1, col2 = st.columns([1, 2])
with col1:
    sample_id = st.selectbox("Select synthetic sample", ["SYN-001", "SYN-002", "SYN-003", "SYN-004"])
    noise_level = st.slider("Synthetic slice noise level", min_value=0.0, max_value=1.0, value=0.25, step=0.05)
    st.info(
        "Placeholder status: **No trained model loaded**. "
        "Any scores or heatmaps shown here are purely synthetic mockups for UI testing."
    )

with col2:
    # Generate a synthetic 2D grayscale-style slice + fake overlay
    y, x = np.mgrid[-1:1:128j, -1:1:128j]
    ring = np.exp(-((np.sqrt(x**2 + y**2) - 0.55) ** 2) / 0.04)
    synthetic_slice = np.clip(ring + rng.normal(0, noise_level * 0.3, size=(128, 128)), 0, 1)

    st.image(
        synthetic_slice,
        caption=f"Synthetic placeholder slice for {sample_id} (not real MRI data)",
        clamp=True,
        width="stretch",
    )