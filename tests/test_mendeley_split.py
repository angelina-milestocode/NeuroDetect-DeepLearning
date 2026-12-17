"""Synthetic tests for Mendeley 70/15/15 split safeguards."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from neurodetect.data.split import CLASS_NAMES, create_image_level_split, find_exact_duplicate_groups


class MendeleySplitTests(unittest.TestCase):
    def make_dataset(self, root: Path, images_per_class: int = 20) -> None:
        for class_name in CLASS_NAMES:
            directory = root / "augmented_data" / class_name
            directory.mkdir(parents=True)
            for index in range(images_per_class):
                image = Image.new("L", (16, 16), color=(index * 7) % 256)
                image.save(directory / f"image_{index:03d}.jpg")

    def test_split_assigns_every_image_once_with_class_presence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_dataset(root)
            records, audit = create_image_level_split(root, seed=42)

        relative_paths = [record["relative_path"] for record in records]
        self.assertEqual(len(relative_paths), 80)
        self.assertEqual(len(set(relative_paths)), 80)
        total = sum(audit["actual_counts"].values())
        self.assertAlmostEqual(audit["actual_counts"]["train"] / total, 0.70, delta=0.05)
        self.assertAlmostEqual(audit["actual_counts"]["validation"] / total, 0.15, delta=0.05)
        self.assertAlmostEqual(audit["actual_counts"]["test"] / total, 0.15, delta=0.06)
        for split_name in ("train", "validation", "test"):
            self.assertEqual(set(audit["class_counts"][split_name]), set(CLASS_NAMES))

    def test_repeated_runs_are_identifiable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_dataset(root)
            first, _ = create_image_level_split(root, seed=123)
            second, _ = create_image_level_split(root, seed=123)

        first_map = {record["relative_path"]: record["split"] for record in first}
        second_map = {record["relative_path"]: record["split"] for record in second}
        self.assertEqual(first_map, second_map)

    def test_exact_duplicates_stay_in_same_split(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_dataset(root, 20)
            source = root / "augmented_data" / "NonDemented" / "image_000.jpg"
            duplicate = root / "augmented_data" / "VeryMildDemented" / "duplicate.jpg"
            duplicate.write_bytes(source.read_bytes())

            records, audit = create_image_level_split(root, seed=42)
            groups = find_exact_duplicate_groups([
                source,
                duplicate,
            ])

        duplicate_records = [
            record for record in records
            if record["relative_path"].endswith(("NonDemented/image_000.jpg", "VeryMildDemented/duplicate.jpg"))
        ]
        self.assertEqual(len(groups), 1)
        self.assertGreaterEqual(audit["exact_duplicate_groups"], 1)
        self.assertEqual(len({record["split"] for record in duplicate_records}), 1)

    def test_audit_discloses_image_level_limitations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.make_dataset(root)
            _, audit = create_image_level_split(root)

        self.assertTrue(audit["image_level_split"])
        self.assertFalse(audit["patient_independent_claim_supported"])


if __name__ == "__main__":
    unittest.main()
