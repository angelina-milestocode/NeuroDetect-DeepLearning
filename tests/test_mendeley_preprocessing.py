"""Synthetic tests for Mendeley preprocessing utilities."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from neurodetect.data.dataset import (
    CLASS_NAMES,
    CLASS_TO_INDEX,
    MendeleyMRIDataset,
    resolve_mendeley_root,
)
from neurodetect.data.transforms import build_transforms


class MendeleyPreprocessingTests(unittest.TestCase):
    def make_synthetic_dataset(self, root: Path) -> None:
        for class_name in CLASS_NAMES:
            class_directory = root / "augmented_data" / class_name
            class_directory.mkdir(parents=True)
            Image.new("L", (176, 208), color=128).save(class_directory / "sample.jpg")

    def test_class_mapping_is_stable(self) -> None:
        self.assertEqual(CLASS_TO_INDEX["NonDemented"], 0)
        self.assertEqual(CLASS_TO_INDEX["ModerateDemented"], 3)

    def test_resolver_accepts_nested_augmented_data_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_synthetic_dataset(root)
            resolved = resolve_mendeley_root(root)

        self.assertEqual(resolved.name, "augmented_data")

    def test_dataset_loads_and_resizes_grayscale_to_rgb_tensor(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_synthetic_dataset(root)
            dataset = MendeleyMRIDataset(root, transform=build_transforms(224, "evaluation"))
            tensor, label = dataset[0]

        self.assertEqual(len(dataset), 4)
        self.assertEqual(tuple(tensor.shape), (3, 224, 224))
        self.assertEqual(tensor.dtype.__str__(), "torch.float32")
        self.assertGreaterEqual(label, 0)
        self.assertLess(label, 4)

    def test_corrupted_image_is_skipped_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_synthetic_dataset(root)
            broken = root / "augmented_data" / "NonDemented" / "broken.jpg"
            broken.write_bytes(b"not an image")

            dataset = MendeleyMRIDataset(root)

        self.assertEqual(len(dataset), 4)
        self.assertEqual(len(dataset.corrupted_files), 1)

    def test_training_and_evaluation_transforms_are_different(self) -> None:
        training = build_transforms(224, "train")
        evaluation = build_transforms(224, "evaluation")
        self.assertNotEqual(training, evaluation)

    def test_evaluation_transform_is_deterministic_across_calls(self) -> None:
        transform = build_transforms(224, "evaluation")
        image = Image.new("L", (176, 208), color=128)
        first = transform(image)
        second = transform(image)
        self.assertTrue(first.equal(second))


if __name__ == "__main__":
    unittest.main()
