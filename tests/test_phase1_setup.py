"""Synthetic-only tests for the Phase 1 project foundation."""

from __future__ import annotations

import json
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PhaseOneSetupTests(unittest.TestCase):
    def test_synthetic_fixture_has_variable_visits_and_unmapped_targets(self) -> None:
        fixture_path = ROOT / "tests" / "fixtures" / "synthetic_metadata.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        self.assertEqual(fixture["data_origin"], "synthetic")
        participants = fixture["participants"]
        self.assertGreaterEqual(len(participants), 2)
        self.assertTrue(
            all(item["participant_key"].startswith("SYNTH-") for item in participants)
        )

        visit_counts = set()
        for participant in participants:
            visits = participant["visits"]
            visit_counts.add(len(visits))
            for visit in visits:
                self.assertIsNone(visit["project_target"])
                self.assertEqual(visit["diagnosis_mapping_status"], "not_mapped")
                self.assertTrue(visit["image_reference"].startswith("synthetic://"))

        self.assertGreater(len(visit_counts), 1)

    def test_configuration_keeps_data_and_output_roots_external(self) -> None:
        config = (ROOT / "configs" / "config.yaml").read_text(encoding="utf-8")
        self.assertIn('"${NEURODETECT_DATA_ROOT}"', config)
        self.assertIn('"${NEURODETECT_OUTPUT_DIR}"', config)
        self.assertIn("source: \"Mendeley Alzheimer's MRI 4-Classes Dataset\"", config)
        self.assertIn("target_mapping_status: directory_verified", config)
        self.assertNotIn("D:\\NeuroDetect_Data", config)

    def test_project_declares_supported_python_and_setup_dependencies(self) -> None:
        project_file = ROOT / "pyproject.toml"
        project = tomllib.loads(project_file.read_text(encoding="utf-8"))["project"]

        self.assertEqual(project["name"], "neurodetect")
        self.assertEqual(project["requires-python"], ">=3.11")
        self.assertIn("torch>=2.2", project["dependencies"])
        self.assertIn("nibabel>=5.2", project["dependencies"])
        self.assertIn("pytest>=8.0", project["optional-dependencies"]["dev"])

    def test_environment_script_can_validate_foundation_without_data_access(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "validate_environment.py"),
                "--skip-dependencies",
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: Initial project files are present.", result.stdout)
        self.assertIn("does not inspect data directories", result.stdout)


if __name__ == "__main__":
    unittest.main()
