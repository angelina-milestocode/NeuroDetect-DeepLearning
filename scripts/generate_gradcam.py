"""Generate ResNet18 Grad-CAM examples from the held-out test manifest."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.dataset import MendeleySplitDataset
from neurodetect.data.transforms import build_transforms
from neurodetect.explainability.gradcam import ResNet18GradCAM
from neurodetect.models.resnet_model import build_resnet18

CLASS_NAMES = (
    "NonDemented",
    "VeryMildDemented",
    "MildDemented",
    "ModerateDemented",
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--dataset-root")
    parser.add_argument("--manifest")
    parser.add_argument("--output-dir")
    parser.add_argument("--examples-per-class", type=int, default=1)
    arguments = parser.parse_args()

    dataset_root = arguments.dataset_root or os.getenv("NEURODETECT_DATA_ROOT")
    manifest = arguments.manifest or (
        str(Path(os.getenv("NEURODETECT_OUTPUT_DIR")) / "split_manifest.csv")
        if os.getenv("NEURODETECT_OUTPUT_DIR") else None
    )
    output_root = arguments.output_dir or os.getenv("NEURODETECT_OUTPUT_DIR")
    if not dataset_root or not manifest or not output_root:
        print("FAIL: configure external data, manifest, and output roots.", file=sys.stderr)
        return 1

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, _ = build_resnet18(num_classes=4, pretrained=False, freeze_features=False)
    try:
        payload = torch.load(arguments.checkpoint, map_location=device)
        model.load_state_dict(payload["state_dict"])
    except (OSError, RuntimeError, KeyError) as error:
        print(f"FAIL: checkpoint could not be loaded: {error.__class__.__name__}", file=sys.stderr)
        return 1
    model.to(device)
    model.eval()

    test_dataset = MendeleySplitDataset(dataset_root, manifest, "test", build_transforms(224, "evaluation"))
    output = Path(output_root) / "gradcam"
    output.mkdir(parents=True, exist_ok=True)

    examples: dict[int, int] = {index: 0 for index in range(4)}
    cam = ResNet18GradCAM(model)
    try:
        for index, (tensor, true_label) in enumerate(test_dataset):
            if all(examples[label] >= arguments.examples_per_class for label in range(4)):
                break
            if examples[int(true_label)] >= arguments.examples_per_class:
                continue

            heatmap, probabilities, predicted = cam.generate(tensor.unsqueeze(0).to(device))
            original_path, _ = test_dataset.samples[index]
            original = Image.open(original_path).convert("RGB")
            original = original.resize((224, 224))

            figure, axes = plt.subplots(1, 2, figsize=(7, 3.5))
            axes[0].imshow(original)
            axes[0].set_title(f"True: {CLASS_NAMES[int(true_label)]}")
            axes[0].axis("off")
            axes[1].imshow(original)
            axes[1].imshow(heatmap.numpy(), cmap="jet", alpha=0.45)
            axes[1].set_title(f"Predicted: {CLASS_NAMES[predicted]}")
            axes[1].axis("off")
            figure.tight_layout()

            destination = output / f"{CLASS_NAMES[int(true_label)]}_example_{examples[int(true_label)] + 1}.jpg"
            figure.savefig(destination, dpi=150, bbox_inches="tight")
            plt.close(figure)
            examples[int(true_label)] += 1
    finally:
        cam.close()

    print(f"PASS: generated Grad-CAM examples at {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
