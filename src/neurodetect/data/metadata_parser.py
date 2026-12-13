"""Load canonical project metadata JSON without exposing record values."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from neurodetect.data.data_validation import validate_metadata_document
from neurodetect.data.source_metadata_validation import validate_scan_records


_ALLOWED_ORIGINS = {"synthetic", "authorized_local"}


def _read_json_document(path: str | Path) -> object:
    manifest_path = Path(path)
    try:
        with manifest_path.open("r", encoding="utf-8") as manifest_file:
            return json.load(manifest_file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Metadata manifest is invalid JSON at line {error.lineno}, column {error.colno}."
        ) from error
    except OSError as error:
        detail = error.strerror or "unable to read file"
        raise ValueError(f"Metadata manifest could not be read: {detail}.") from error


def load_project_metadata(path: str | Path) -> dict[str, Any]:
    """Read and validate a canonical JSON manifest.

    This does not parse the OASIS-2 workbook or inspect MRI files. The caller
    must provide an explicit manifest path. Errors omit record values.
    """
    document = _read_json_document(path)

    issues = validate_metadata_document(document)
    if issues:
        raise ValueError(
            f"Metadata manifest failed validation with {len(issues)} issue(s): "
            + "; ".join(issues)
        )
    return document


def load_scan_records_json(path: str | Path) -> tuple[str, list[dict[str, Any]]]:
    """Load synthetic or authorized-local normalized scan rows from JSON.

    This function does not read an OASIS workbook, infer source columns, or
    inspect referenced MRI paths.
    """
    document = _read_json_document(path)
    if not isinstance(document, dict):
        raise ValueError("Scan metadata manifest must be a JSON object.")

    origin = document.get("data_origin")
    if not isinstance(origin, str) or origin not in _ALLOWED_ORIGINS:
        raise ValueError("Scan metadata data_origin must be synthetic or authorized_local.")

    records = document.get("records")
    report = validate_scan_records(records)
    if not report.is_valid:
        raise ValueError(
            f"Scan metadata failed validation with {len(report.errors)} issue(s): "
            + "; ".join(report.errors)
        )
    return origin, records
