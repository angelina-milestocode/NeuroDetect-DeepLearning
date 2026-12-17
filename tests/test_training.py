"""Synthetic tests for NeuroDetect training utilities."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from neurodetect.training.trainer import EarlyStopping, accuracy_from_logits, run_epoch, train_model


class TrainingTests(unittest.TestCase):
    def test_accuracy_and_epoch_run(self) -> None:
        logits = torch.tensor([[3.0, 0.0, 0.0, 0.0], [0.0, 2.0, 0.0, 0.0]])
        targets = torch.tensor([0, 1])
        self.assertAlmostEqual(accuracy_from_logits(logits, targets), 1.0)

        dataset = TensorDataset(torch.randn(8, 3, 224, 224), torch.randint(0, 4, (8,)))
        loader = DataLoader(dataset, batch_size=4)
        model = nn.Sequential(nn.Flatten(), nn.Linear(3 * 224 * 224, 4))
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
        loss, accuracy = run_epoch(model, loader, nn.CrossEntropyLoss(), optimizer, torch.device("cpu"))

        self.assertGreaterEqual(loss, 0.0)
        self.assertGreaterEqual(accuracy, 0.0)
        self.assertLessEqual(accuracy, 1.0)

    def test_early_stopping_triggers_after_patience(self) -> None:
        stopping = EarlyStopping(patience=2)
        self.assertFalse(stopping.should_stop(1.0))
        self.assertFalse(stopping.should_stop(1.1))
        self.assertTrue(stopping.should_stop(1.2))

    def test_training_saves_checkpoint_history_and_returns_result(self) -> None:
        train_dataset = TensorDataset(torch.randn(8, 3, 224, 224), torch.randint(0, 4, (8,)))
        validation_dataset = TensorDataset(torch.randn(8, 3, 224, 224), torch.randint(0, 4, (8,)))
        model = nn.Sequential(nn.Flatten(), nn.Linear(3 * 224 * 224, 4))

        with tempfile.TemporaryDirectory() as temporary:
            result = train_model(
                model=model,
                train_loader=DataLoader(train_dataset, batch_size=4),
                validation_loader=DataLoader(validation_dataset, batch_size=4),
                criterion=nn.CrossEntropyLoss(),
                optimizer=torch.optim.AdamW(model.parameters(), lr=1e-3),
                scheduler=None,
                device=torch.device("cpu"),
                output_directory=temporary,
                model_name="synthetic_cnn",
                epochs=2,
                patience=2,
            )

            self.assertTrue(Path(result["checkpoint"]).is_file())
            self.assertTrue(Path(result["history_json"]).is_file())
            self.assertTrue(Path(result["history_csv"]).is_file())


if __name__ == "__main__":
    unittest.main()
