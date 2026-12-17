"""Display one original and transformed sample per Mendeley class."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

from neurodetect.data.dataset import CLASS_NAMES, MendeleyMRIDataset
from neurodetect.data.transforms import build_transforms


def denormalize_for_display(tensor):
    mean = tensor.new_tensor((0.485, 0.456, 0.406)).view(3, 1, 1)
    std = tensor.new_tensor((0.229, 0.224, 0.225)).view(3, 1, 1)
    display = (tensor * std + mean).clamp(0, 1)
    return display.permute(1, 2, 0).numpy()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()

    dataset_root = arguments.dataset_root or os.getenv("NEURODETECT_DATA_ROOT")
    if not dataset_root:
        print("FAIL: set NEURODETECT_DATA_ROOT or pass --dataset-root.", file=sys.stderr)
        return 1

    evaluation = MendeleyMRIDataset(dataset_root, transform=build_transforms(224, "evaluation"))
    training_transform = build_transforms(224, "train")

    print(f"PASS: loaded {len(evaluation)} readable dataset images.")
    selected: list[tuple[str, object, object]] = []
    found = set()
    for path, label in evaluation.samples:
        class_name = CLASS_NAMES[label]
        if class_name in found:
            continue
        found.add(class_name)
        _, source_label = evaluation.samples[evaluation.samples.index((path, label))]
        del source_label
        from PIL import Image
        with Image.open(path) as source_image:
            original = source_image.convert("RGB")
            transformed = training_transform(source_image.convert("L"))
        selected.append((class_name, original, transformed))
        if len(found) == len(CLASS_NAMES):
            break

    tensor = selected[0][2]
    print(f"NOTE: tensor_shape={tuple(tensor.shape)}, dtype={tensor.dtype}")

    if plt is None:
        print("NOTE: matplotlib is unavailable; tensor summary only.")
        return 0

    figure, axes = plt.subplots(4, 2, figsize=(8, 10))
    for row, (class_name, original, transformed) in enumerate(selected):
        axes[row, 0].imshow(original)
        axes[row, 0].set_title(f"Original: {class_name}")
        axes[row, 0].axis("off")
        axes[row, 1].imshow(denormalize_for_display(transformed))
        axes[row, 1].set_title("Training transform")
        axes[row, 1].axis("off")

    figure.tight_layout()
    if arguments.output:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(arguments.output, dpi=150, bbox_inches="tight")
        print(f"PASS: saved preprocessing demonstration={arguments.output}")
    else:
        print("NOTE: pass --output to save an image without opening an interactive window.")
    plt.close(figure)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
