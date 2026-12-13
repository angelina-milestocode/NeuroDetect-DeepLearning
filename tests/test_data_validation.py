"""Synthetic-only tests for the canonical metadata contract."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.data_validation import validate_metadata_document
from neurodetect.data.metadata_parser import load_project_metadata


FIXTURE_PATH = ROOT / "tests" / "fixtures" / "synthetic_metadata.json"


class MetadataValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.document = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def test_synthetic_fixture_passes_canonical_contract(self) -> None:
        self.assertEqual(validate_metadata_document(self.document), [])
        self.assertEqual(load_project_metadata(FIXTURE_PATH), self.document)

    def test_duplicate_participant_key_is_rejected_without_echoing_key(self) -> None:
        invalid = copy.deepcopy(self.document)
        invalid["participants"][1]["participant_key"] = invalid["participants"][0][
            "participant_key"
        ]

        issues = validate_metadata_document(invalid)

        self.assertTrue(any("duplicate participant key" in issue for issue in issues))
        self.assertFalse(any("SYNTH-001" in issue for issue in issues))

    def test_unverified_label_mapping_cannot_supply_a_project_target(self) -> None:
        invalid = copy.deepcopy(self.document)
        invalid["participants"][0]["visits"][0]["project_target"] = "invented-class"

        issues = validate_metadata_document(invalid)

        self.assertTrue(any("requires a verified label mapping" in issue for issue in issues))

    def test_non_increasing_visit_order_is_rejected(self) -> None:
        invalid = copy.deepcopy(self.document)
        invalid["participants"][0]["visits"][1]["visit_order"] = 1

        issues = validate_metadata_document(invalid)

        self.assertTrue(any("increasing order" in issue for issue in issues))

    def test_malformed_container_values_are_reported_instead_of_raising(self) -> None:
        invalid = copy.deepcopy(self.document)
        invalid["data_origin"] = []
        invalid["participants"][0]["visits"][0]["diagnosis_mapping_status"] = {}

        issues = validate_metadata_document(invalid)

        self.assertTrue(any("$.data_origin" in issue for issue in issues))
        self.assertTrue(any("diagnosis_mapping_status" in issue for issue in issues))

    def test_invalid_json_error_does_not_include_manifest_contents(self) -> None:
        secret_like_value = "SYNTHETIC-PRIVATE-TEST-VALUE"
        with tempfile.TemporaryDirectory() as temp_dir:
            invalid_path = Path(temp_dir) / "invalid.json"
            invalid_path.write_text(secret_like_value + "{", encoding="utf-8")

            with self.assertRaises(ValueError) as context:
                load_project_metadata(invalid_path)

        self.assertNotIn(secret_like_value, str(context.exception))

    def test_cli_reports_synthetic_aggregate_counts_without_participant_keys(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "validate_dataset.py"),
                "--metadata-json",
                str(FIXTURE_PATH),
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("origin=synthetic, participants=3, visits=6", result.stdout)
        self.assertNotIn("SYNTH-001", result.stdout)
        self.assertIn("No MRI images were opened", result.stdout)


if __name__ == "__main__":
    unittest.main()
