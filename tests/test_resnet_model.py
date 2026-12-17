"""Synthetic tests for ResNet18 transfer-learning setup."""

from __future__ import annotations

import unittest

import torch

from neurodetect.models.resnet_model import build_resnet18


class ResNet18Tests(unittest.TestCase):
    def test_random_fallback_output_shape_and_frozen_features(self) -> None:
        model, pretrained_loaded = build_resnet18(num_classes=4, pretrained=False, freeze_features=True)
        model.eval()
        with torch.no_grad():
            output = model(torch.randn(2, 3, 224, 224))

        self.assertFalse(pretrained_loaded)
        self.assertEqual(tuple(output.shape), (2, 4))
        self.assertFalse(all(parameter.requires_grad for parameter in model.parameters()))
        self.assertTrue(all(parameter.requires_grad for parameter in model.fc.parameters()))


if __name__ == "__main__":
    unittest.main()
