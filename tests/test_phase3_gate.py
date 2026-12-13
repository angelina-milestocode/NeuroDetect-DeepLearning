"""Synthetic and synthetic-only tests for the Phase 3 safety gate."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.phase3_gate import assess_phase3_readiness


class PhaseThreeGateTests(unittest.TestCase):
    def test_missing_environment_is_blocked(self) -> None:
        readiness = assess_phase3_readiness("", "")

        self.assertFalse(readiness.ready)
        self.assertIn("NEURODETECT_DATA_ROOT is not configured", readiness.blockers)
        self.assertIn("NEURODETECT_OUTPUT_DIR is not configured", readiness.blockers)

    def test_external_existing_data_and_output_roots_are_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as data_dir, tempfile.TemporaryDirectory() as output_dir:
            readiness = assess_phase3_readiness(data_dir, output_dir)

        self.assertTrue(readiness.ready)

    def test_project_internal_roots_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as data_dir:
            readiness = assess_phase3_readiness(data_dir, ROOT / "results")

        self.assertFalse(readiness.ready)
        self.assertTrue(
            any("NEURODETECT_DATA_ROOT must be outside the project" in item for item in readiness.blockers)
        )
        self.assertTrue(
            any("NEURODETECT_OUTPUT_DIR must be outside the project" in item for item in readiness.blockers)
        )

    def test_cli_does_not_open_data_or_print_paths(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_phase3.py")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            env={**__import__("os").environ, "NEURODETECT_DATA_ROOT": "", "NEURODETECT_OUTPUT_DIR": ""},
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("BLOCKED: preprocessing is not ready", result.stdout)
        self.assertIn("has not inspected OASIS-2 files", result.stdout)


if __name__ == "__main__":
    unittest.main()
