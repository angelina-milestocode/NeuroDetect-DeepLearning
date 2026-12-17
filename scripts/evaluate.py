"""Evaluate one trained CNN or ResNet18 checkpoint on the held-out test split."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.metrics import roc_auc_score, roc_curve
from torch import nn
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.dataset import MendeleySplitDataset
from neurodetect.data.transforms import build_transforms
from neurodetect.evaluation.metrics import CLASS_NAMES, evaluate_predictions
from neurodetect.models.cnn_model import NeuroDetectCNN
from neurodetect.models.resnet_model import build_resnet18


def load_model(model_name: str, checkpoint: str, device: torch.device) -> nn.Module:
    if model_name == "cnn":
        model = NeuroDetectCNN(num_classes=4)
    elif model_name == "resnet18":
        model, _ = build_resnet18(num_classes=4, pretrained=False, freeze_features=False)
    else:
        raise ValueError("Unsupported model name")

    checkpoint_data = torch.load(checkpoint, map_location=device)
    model.load_state_dict(checkpoint_data["state_dict"])
    model.to(device)
    model.eval()
    return model


def save_confusion_matrix(matrix: list[list[int]], class_names: list[str], output: Path) -> None:
    figure, axis = plt.subplots(figsize=(7, 6))
    image = axis.imshow(matrix, cmap="Blues")
    axis.figure.colorbar(image, ax=axis)
    axis.set_xticks(range(len(class_names)), labels=class_names, rotation=30, ha="right")
    axis.set_yticks(range(len(class_names)), labels=class_names)
    axis.set_xlabel("Predicted")
    axis.set_ylabel("True")
    for row in range(len(matrix)):
        for column in range(len(matrix[row])):
            axis.text(column, row, str(matrix[row][column]), ha="center", va="center")
    figure.tight_layout()
    figure.savefig(output, dpi=150, bbox_inches="tight")
    plt.close(figure)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("cnn", "resnet18"), required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--dataset-root")
    parser.add_argument("--manifest")
    parser.add_argument("--output-dir")
    parser.add_argument("--batch-size", type=int, default=8)
    arguments = parser.parse_args()

    dataset_root = arguments.dataset_root or os.getenv("NEURODETECT_DATA_ROOT")
    manifest = arguments.manifest or (
        str(Path(os.getenv("NEURODETECT_OUTPUT_DIR")) / "split_manifest.csv")
        if os.getenv("NEURODETECT_OUTPUT_DIR") else None
    )
    output_root = arguments.output_dir or os.getenv("NEURODETECT_OUTPUT_DIR")
    if not dataset_root or not manifest or not output_root:
        print("FAIL: configure NEURODETECT_DATA_ROOT/NEURODETECT_OUTPUT_DIR or pass all paths.", file=sys.stderr)
        return 1

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = load_model(arguments.model, arguments.checkpoint, device)
    test_dataset = MendeleySplitDataset(dataset_root, manifest, "test", build_transforms(224, "evaluation"))
    if len(test_dataset) == 0:
        print("FAIL: test split is empty.", file=sys.stderr)
        return 1

    targets: list[int] = []
    predictions: list[int] = []
    probabilities: list[list[float]] = []
    loader = DataLoader(test_dataset, batch_size=arguments.batch_size, shuffle=False, num_workers=0)

    with torch.no_grad():
        for images, labels in loader:
            logits = model(images.to(device))
            probability_rows = torch.softmax(logits, dim=1).cpu().numpy()
            targets.extend(labels.tolist())
            predictions.extend(logits.argmax(dim=1).cpu().tolist())
            probabilities.extend(probability_rows.tolist())

    metrics = evaluate_predictions(targets, predictions)
    output = Path(output_root) / "evaluation" / arguments.model
    output.mkdir(parents=True, exist_ok=True)

    matrix_path = output / "confusion_matrix.png"
    save_confusion_matrix(metrics["confusion_matrix"], list(CLASS_NAMES), matrix_path)

    y_true = np.asarray(targets)
    probability_array = np.asarray(probabilities)
    try:
        roc_auc = float(roc_auc_score(np.eye(4)[y_true], probability_array, average="macro", multi_class="ovr"))
    except ValueError:
        roc_auc = None

    metrics["multiclass_roc_auc_macro_ovr"] = roc_auc
    metrics_path = output / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    csv_path = output / "per_class_metrics.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["class_name", "precision", "recall", "f1", "support"])
        writer.writeheader()
        for class_name, values in metrics["per_class"].items():
            writer.writerow({"class_name": class_name, **values})

    print(f"PASS: evaluated {len(test_dataset)} held-out images.")
    print(f"NOTE: accuracy={metrics['accuracy']:.4f}, macro_f1={metrics['macro_f1']:.4f}")
    print(f"NOTE: metrics={metrics_path}")
    print(f"NOTE: confusion_matrix={matrix_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
