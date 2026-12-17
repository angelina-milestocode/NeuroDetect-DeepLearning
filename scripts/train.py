"""Train the custom CNN or ResNet18 on the Mendeley split manifest."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.dataset import MendeleySplitDataset
from neurodetect.data.transforms import build_transforms
from neurodetect.models.cnn_model import NeuroDetectCNN
from neurodetect.models.resnet_model import build_resnet18
from neurodetect.training.trainer import train_model
from neurodetect.utils.reproducibility import seed_everything


def resolve_device(requested: str) -> torch.device:
    if requested == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if requested == "cuda":
        print("NOTE: CUDA requested but unavailable; using CPU.")
        return torch.device("cpu")
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return torch.device(requested)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("cnn", "resnet18"), default="cnn")
    parser.add_argument("--dataset-root")
    parser.add_argument("--manifest")
    parser.add_argument("--output-dir")
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--no-pretrained", action="store_true")
    parser.add_argument("--smoke-steps", type=int, default=0, help="Run only this many batches per split for a training smoke test.")
    arguments = parser.parse_args()

    dataset_root = arguments.dataset_root or os.getenv("NEURODETECT_DATA_ROOT")
    output_dir = arguments.output_dir or os.getenv("NEURODETECT_OUTPUT_DIR")
    manifest = arguments.manifest
    if manifest is None and output_dir:
        manifest = str(Path(output_dir) / "split_manifest.csv")

    if not dataset_root:
        print("FAIL: set NEURODETECT_DATA_ROOT or pass --dataset-root.", file=sys.stderr)
        return 1
    if not manifest:
        print("FAIL: set NEURODETECT_OUTPUT_DIR or pass --manifest.", file=sys.stderr)
        return 1
    if not output_dir:
        print("FAIL: set NEURODETECT_OUTPUT_DIR or pass --output-dir.", file=sys.stderr)
        return 1

    seed_everything(arguments.seed)
    device = resolve_device(arguments.device)
    print(f"NOTE: device={device}")

    train_transform = build_transforms(224, "train")
    evaluation_transform = build_transforms(224, "evaluation")
    train_dataset = MendeleySplitDataset(dataset_root, manifest, "train", train_transform)
    validation_dataset = MendeleySplitDataset(dataset_root, manifest, "validation", evaluation_transform)

    if len(train_dataset) == 0 or len(validation_dataset) == 0:
        print("FAIL: train or validation manifest split is empty.", file=sys.stderr)
        return 1

    if arguments.smoke_steps > 0:
        train_dataset = torch.utils.data.Subset(train_dataset, range(min(len(train_dataset), arguments.smoke_steps * arguments.batch_size)))
        validation_dataset = torch.utils.data.Subset(validation_dataset, range(min(len(validation_dataset), arguments.smoke_steps * arguments.batch_size)))
        arguments.epochs = 1
        print(f"NOTE: smoke test requested with {arguments.smoke_steps} batches per split.")

    train_loader = DataLoader(train_dataset, batch_size=arguments.batch_size, shuffle=True, num_workers=0)
    validation_loader = DataLoader(validation_dataset, batch_size=arguments.batch_size, shuffle=False, num_workers=0)

    if arguments.model == "cnn":
        model = NeuroDetectCNN(num_classes=4)
        pretrained_loaded = None
    else:
        model, pretrained_loaded = build_resnet18(num_classes=4, pretrained=not arguments.no_pretrained)
        print("NOTE: pretrained weights loaded." if pretrained_loaded else "NOTE: pretrained weights unavailable; random initialization used.")

    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=arguments.learning_rate, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=2)

    output_directory = Path(output_dir) / "models" / arguments.model
    result = train_model(
        model=model,
        train_loader=train_loader,
        validation_loader=validation_loader,
        criterion=criterion,
        optimizer=optimizer,
        scheduler=scheduler,
        device=device,
        output_directory=output_directory,
        model_name=arguments.model,
        epochs=arguments.epochs,
        patience=arguments.patience,
    )
    print(f"PASS: training completed; checkpoint={result['checkpoint']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
