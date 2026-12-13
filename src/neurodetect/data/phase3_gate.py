"""Safeguards for the OASIS-2 preprocessing phase.

This module only checks configuration and external data-root placement. It does
not inspect participant metadata or open MRI files.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Phase3Readiness:
    ready: bool
    blockers: tuple[str, ...]


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def assess_phase3_readiness(
    data_root: str | os.PathLike[str] | None = None,
    output_root: str | os.PathLike[str] | None = None,
) -> Phase3Readiness:
    """Return aggregate readiness blockers without reading any data files."""
    resolved_data_root = data_root if data_root is not None else os.getenv("NEURODETECT_DATA_ROOT")
    resolved_output_root = output_root if output_root is not None else os.getenv("NEURODETECT_OUTPUT_DIR")

    blockers: list[str] = []

    if not resolved_data_root:
        blockers.append("NEURODETECT_DATA_ROOT is not configured")
    else:
        data_path = Path(resolved_data_root).expanduser()
        if not data_path.exists():
            blockers.append("NEURODETECT_DATA_ROOT does not exist")
        elif not data_path.is_dir():
            blockers.append("NEURODETECT_DATA_ROOT is not a directory")
        elif _is_within(data_path, PROJECT_ROOT):
            blockers.append("NEURODETECT_DATA_ROOT must be outside the project")

    if not resolved_output_root:
        blockers.append("NEURODETECT_OUTPUT_DIR is not configured")
    else:
        output_path = Path(resolved_output_root).expanduser()
        if _is_within(output_path, PROJECT_ROOT):
            blockers.append("NEURODETECT_OUTPUT_DIR must be outside the project")

    return Phase3Readiness(ready=not blockers, blockers=tuple(blockers))
