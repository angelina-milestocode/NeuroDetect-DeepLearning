"""Synthetic tests for the Mendeley dataset audit utilities."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts" / "inspect_mendeley_dataset.py"
SPEC = importlib.util.spec_from_file_location("inspect_mendeley_dataset", SCRIPT_PATH)
module = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(module)


class MendeleyDatasetAuditTests(unittest.TestCase):
    def test_audit_finds_expected_counts_duplicates_and_corruption(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for class_name in module.EXPECTED_CLASSES:
                (root / class_name).mkdir()

            first = root / "NonDemented" / "first.png"
            duplicate = root / "VeryMildDemented" / "duplicate.png"
            Image.new("RGB", (224, 224), "white").save(first)
            Image.new("RGB", (224, 224), "white").save(duplicate)
            corrupted = root / "MildDemented" / "broken.jpg"
            corrupted.write_bytes(b"not an image")

            report = module.inspect_dataset(root)

        self.assertEqual(report["total_image_files"], 3)
        self.assertEqual(report["class_counts"]["NonDemented"], 1)
        self.assertEqual(report["corrupted_count"], 1)
        self.assertEqual(report["exact_duplicate_group_count"], 1)
        self.assertEqual(report["exact_duplicate_extra_count"], 1)
        self.assertEqual(report["missing_expected_classes"], [])

    def test_resolver_accepts_explicit_augmented_data_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "augmented_data" / "NonDemented").mkdir(parents=True)
            resolved = module.resolve_dataset_root(str(root / "augmented_data"))

        self.assertTrue(resolved.name == "augmented_data")


if __name__ == "__main__":
    unittest.main()
