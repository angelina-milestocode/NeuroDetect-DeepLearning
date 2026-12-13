"""Synthetic-only tests for published-field metadata validation."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.metadata_parser import load_scan_records_json
from neurodetect.data.source_metadata_validation import validate_scan_records


FIXTURE_PATH = ROOT / "tests" / "fixtures" / "synthetic_scan_metadata.json"
SYNTHETIC_GROUPS = {"SYNTH_GROUP_A", "SYNTH_GROUP_B"}


class SourceMetadataValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.document = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        self.records = self.document["records"]

    def test_synthetic_records_validate_with_explicit_synthetic_group_values(self) -> None:
        report = validate_scan_records(
            self.records,
            known_group_labels=SYNTHETIC_GROUPS,
        )

        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(report.scan_record_count, 7)
        self.assertEqual(report.participant_count, 2)
        self.assertEqual(report.visit_count, 3)

    def test_scan_manifest_loader_accepts_only_explicitly_synthetic_fixture(self) -> None:
        origin, records = load_scan_records_json(FIXTURE_PATH)

        self.assertEqual(origin, "synthetic")
        self.assertEqual(records, self.records)

    def test_missing_optional_published_fields_are_reported_not_assumed_required(self) -> None:
        report = validate_scan_records(self.records)

        self.assertTrue(report.is_valid, report.errors)
        self.assertGreater(report.missing_field_counts["MR Delay"], 0)
        self.assertGreater(report.missing_field_counts["eTIV"], 0)

    def test_missing_explicitly_required_field_is_rejected(self) -> None:
        records = copy.deepcopy(self.records)
        del records[0]["Visit"]

        report = validate_scan_records(records)

        self.assertFalse(report.is_valid)
        self.assertTrue(any("Visit: required field is missing" in error for error in report.errors))

    def test_invalid_numeric_values_are_rejected_without_echoing_values(self) -> None:
        records = copy.deepcopy(self.records)
        records[0]["Age"] = -1
        records[1]["MMSE"] = "not-a-score"

        report = validate_scan_records(records)

        self.assertTrue(any("Age: expected a positive value" in error for error in report.errors))
        self.assertTrue(any("MMSE: expected a finite number" in error for error in report.errors))
        self.assertFalse(any("not-a-score" in error for error in report.errors))

    def test_unknown_group_value_is_rejected_when_allowed_values_are_supplied(self) -> None:
        records = copy.deepcopy(self.records)
        records[0]["Group"] = "UNRECOGNIZED_SYNTHETIC_GROUP"

        report = validate_scan_records(
            records,
            known_group_labels=SYNTHETIC_GROUPS,
        )

        self.assertTrue(any("Group: unknown label" in error for error in report.errors))
        self.assertFalse(any("UNRECOGNIZED_SYNTHETIC_GROUP" in error for error in report.errors))

    def test_duplicate_scan_record_is_rejected(self) -> None:
        records = copy.deepcopy(self.records)
        records.append(copy.deepcopy(records[0]))

        report = validate_scan_records(records)

        self.assertTrue(any("MRI ID: duplicate scan record" in error for error in report.errors))

    def test_scan_id_cannot_be_reassigned_to_another_participant_or_visit(self) -> None:
        records = copy.deepcopy(self.records)
        reassigned = copy.deepcopy(records[0])
        reassigned["Subject ID"] = "SYNTH-S02"
        reassigned["Visit"] = 2
        records.append(reassigned)

        report = validate_scan_records(records)

        self.assertTrue(
            any("MRI ID: inconsistent participant/visit relationship" in error for error in report.errors)
        )

    def test_conflicting_visit_attributes_are_rejected(self) -> None:
        records = copy.deepcopy(self.records)
        records[1]["Group"] = "SYNTH_GROUP_B"

        report = validate_scan_records(records)

        self.assertTrue(
            any("Group: inconsistent value within participant visit" in error for error in report.errors)
        )

    def test_visit_scan_count_is_not_hard_coded(self) -> None:
        report = validate_scan_records(self.records[:1])

        self.assertTrue(report.is_valid, report.errors)
        self.assertEqual(report.visit_count, 1)

    def test_cli_validates_scan_fixture_without_printing_identifiers(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "validate_dataset.py"),
                "--scan-records-json",
                str(FIXTURE_PATH),
                "--known-group-label",
                "SYNTH_GROUP_A",
                "--known-group-label",
                "SYNTH_GROUP_B",
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("origin=synthetic, scan_records=7, participants=2, visits=3", result.stdout)
        self.assertNotIn("SYNTH-S01", result.stdout)
        self.assertIn("MRI images were opened", result.stdout)


if __name__ == "__main__":
    unittest.main()
