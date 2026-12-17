"""Reusable training and validation loop for NeuroDetect models."""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
from typing import Iterable

import torch
from torch import Tensor, nn
from torch.utils.data import DataLoader


class EarlyStopping:
    def __init__(self, patience: int = 5, minimum_delta: float = 0.0) -> None:
        self.patience = patience
        self.minimum_delta = minimum_delta
        self.best_loss = float("inf")
        self.bad_epochs = 0

    def should_stop(self, validation_loss: float) -> bool:
        if validation_loss < self.best_loss - self.minimum_delta:
            self.best_loss = validation_loss
            self.bad_epochs = 0
            return False
        self.bad_epochs += 1
        return self.bad_epochs >= self.patience


def accuracy_from_logits(logits: Tensor, targets: Tensor) -> float:
    predictions = logits.argmax(dim=1)
    return (predictions == targets).float().mean().item()


def run_epoch(
    model: nn.Module,
    loader: Iterable,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer | None,
    device: torch.device,
) -> tuple[float, float]:
    training = optimizer is not None
    model.train(training)
    loss_total = 0.0
    accuracy_total = 0.0
    count = 0

    context = torch.enable_grad() if training else torch.no_grad()
    with context:
        for images, targets in loader:
            images = images.to(device)
            targets = targets.to(device)
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = criterion(logits, targets)
            if training:
                loss.backward()
                optimizer.step()

            batch_size = targets.size(0)
            loss_total += loss.item() * batch_size
            accuracy_total += accuracy_from_logits(logits, targets) * batch_size
            count += batch_size

    if count == 0:
        return 0.0, 0.0
    return loss_total / count, accuracy_total / count


def train_model(
    model: nn.Module,
    train_loader: DataLoader,
    validation_loader: DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    scheduler: torch.optim.lr_scheduler.LRScheduler | None,
    device: torch.device,
    output_directory: str | Path,
    model_name: str,
    epochs: int = 30,
    patience: int = 5,
) -> dict:
    output = Path(output_directory).expanduser()
    output.mkdir(parents=True, exist_ok=True)

    history: list[dict] = []
    early_stopping = EarlyStopping(patience=patience)
    best_validation_loss = float("inf")
    best_state = copy.deepcopy(model.state_dict())

    for epoch in range(1, epochs + 1):
        train_loss, train_accuracy = run_epoch(model, train_loader, criterion, optimizer, device)
        validation_loss, validation_accuracy = run_epoch(model, validation_loader, criterion, None, device)

        if scheduler is not None:
            scheduler.step(validation_loss)

        row = {
            "epoch": epoch,
            "train_loss": train_loss,
            "train_accuracy": train_accuracy,
            "validation_loss": validation_loss,
            "validation_accuracy": validation_accuracy,
            "learning_rate": optimizer.param_groups[0]["lr"],
        }
        history.append(row)
        print(
            f"Epoch {epoch}/{epochs} - "
            f"train_loss={train_loss:.4f}, train_acc={train_accuracy:.4f}, "
            f"val_loss={validation_loss:.4f}, val_acc={validation_accuracy:.4f}"
        )

        if validation_loss < best_validation_loss:
            best_validation_loss = validation_loss
            best_state = copy.deepcopy(model.state_dict())

        if early_stopping.should_stop(validation_loss):
            print(f"Early stopping triggered at epoch {epoch}")
            break

    checkpoint_path = output / f"{model_name}_best.pt"
    history_path = output / f"{model_name}_history.json"
    history_csv_path = output / f"{model_name}_history.csv"

    model.load_state_dict(best_state)
    torch.save({"model_name": model_name, "state_dict": best_state}, checkpoint_path)

    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    with history_csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=history[0].keys() if history else ["epoch"])
        writer.writeheader()
        writer.writerows(history)

    return {
        "checkpoint": str(checkpoint_path),
        "history_json": str(history_path),
        "history_csv": str(history_csv_path),
        "best_validation_loss": best_validation_loss,
        "history": history,
    }
