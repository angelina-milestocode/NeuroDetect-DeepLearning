"""Check the Python runtime and project dependencies without reading project data."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MINIMUM_PYTHON = (3, 11)
REQUIRED_MODULES = {
    "matplotlib": "matplotlib",
    "nibabel": "nibabel",
    "numpy": "numpy",
    "pandas": "pandas",
    "PIL": "Pillow",
    "sklearn": "scikit-learn",
    "streamlit": "streamlit",
    "torch": "torch",
    "torchvision": "torchvision",
    "yaml": "PyYAML",
}
FOUNDATION_FILES = (
    "README.md",
    "CLAUDE.md",
    "PROJECT_STATUS.md",
    ".gitignore",
    "requirements.txt",
    "pyproject.toml",
    "configs/config.yaml",
    "configs/model_config.yaml",
    "docs/data_contract.md",
    "docs/dataset_documentation.md",
    "scripts/validate_dataset.py",
    "src/neurodetect/data/data_validation.py",
    "src/neurodetect/data/metadata_parser.py",
    "src/neurodetect/data/source_metadata_validation.py",
    "tests/fixtures/synthetic_scan_metadata.json",
)


def validate_python() -> bool:
    """Report whether this interpreter meets the project's minimum Python version."""
    version = sys.version_info[:2]
    if version < MINIMUM_PYTHON:
        print(
            f"FAIL: Python {MINIMUM_PYTHON[0]}.{MINIMUM_PYTHON[1]} or newer is required; "
            f"found {sys.version_info.major}.{sys.version_info.minor}."
        )
        return False
    print(f"PASS: Python {sys.version_info.major}.{sys.version_info.minor} is supported.")
    return True


def validate_foundation_files() -> bool:
    """Check that the initial project configuration files are present."""
    missing = [relative for relative in FOUNDATION_FILES if not (ROOT / relative).is_file()]
    if missing:
        print("FAIL: Missing project files: " + ", ".join(missing))
        return False
    print("PASS: Initial project files are present.")
    return True


def validate_dependencies() -> bool:
    """Report whether the declared runtime dependencies can be imported."""
    missing = [
        distribution
        for module, distribution in REQUIRED_MODULES.items()
        if importlib.util.find_spec(module) is None
    ]
    if missing:
        print("FAIL: Missing runtime dependencies: " + ", ".join(missing))
        print("Install them with: python -m pip install -r requirements.txt")
        return False
    print("PASS: Required runtime dependency modules are available.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-dependencies",
        action="store_true",
        help="Check Python and foundation files without requiring runtime packages.",
    )
    arguments = parser.parse_args()

    checks = [validate_python(), validate_foundation_files()]
    if not arguments.skip_dependencies:
        checks.append(validate_dependencies())

    print("NOTE: This script does not inspect data directories or participant-level files.")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
