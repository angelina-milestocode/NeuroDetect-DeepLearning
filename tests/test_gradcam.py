"""Synthetic test for Grad-CAM output shape."""

from __future__ import annotations

import unittest

import torch

from neurodetect.explainability.gradcam import ResNet18GradCAM
from neurodetect.models.resnet_model import build_resnet18


class GradCAMTests(unittest.TestCase):
    def test_heatmap_shape_and_probabilities(self) -> None:
        model, _ = build_resnet18(num_classes=4, pretrained=False, freeze_features=False)
        model.eval()
        cam = ResNet18GradCAM(model)
        try:
            heatmap, probabilities, predicted = cam.generate(torch.randn(1, 3, 224, 224))
        finally:
            cam.close()

        self.assertEqual(tuple(heatmap.shape), (224, 224))
        self.assertEqual(tuple(probabilities.shape), (4,))
        self.assertGreaterEqual(predicted, 0)
        self.assertLess(predicted, 4)


if __name__ == "__main__":
    unittest.main()
