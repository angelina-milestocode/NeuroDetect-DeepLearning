"""Synthetic forward-pass tests for the custom CNN."""

from __future__ import annotations

import unittest

import torch

from neurodetect.models.cnn_model import NeuroDetectCNN


class CustomCNNTests(unittest.TestCase):
    def test_output_shape_is_batch_by_four_classes(self) -> None:
        model = NeuroDetectCNN(num_classes=4)
        model.eval()
        with torch.no_grad():
            output = model(torch.randn(2, 3, 224, 224))

        self.assertEqual(tuple(output.shape), (2, 4))

    def test_invalid_class_count_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            NeuroDetectCNN(num_classes=1)


if __name__ == "__main__":
    unittest.main()
