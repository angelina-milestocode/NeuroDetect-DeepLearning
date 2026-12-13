"""Validate a normalized scan-level metadata table without reading image files."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass


PUBLISHED_METADATA_FIELDS = (
    "Subject ID",
    "MRI ID",
    "Group",
    "Visit",
    "MR Delay",
    "M/F",
    "Hand",
    "Age",
    "EDUC",
    "SES",
    "MMSE",
    "CDR",
    "eTIV",
    "nWBV",
    "ASF",
)
REQUIRED_SCAN_FIELDS = ("Subject ID", "MRI ID", "Visit")
_NUMERIC_FIELDS = {
    "MR Delay",
    "Age",
    "EDUC",
    "SES",
    "MMSE",
    "CDR",
    "eTIV",
    "nWBV",
    "ASF",
}
_CATEGORICAL_FIELDS = {"Group", "M/F", "Hand"}
_PARTICIPANT_FIELDS = ("M/F", "Hand", "EDUC", "SES")
_VISIT_FIELDS = ("Group", "Age", "MMSE", "CDR")


@dataclass(frozen=True)
class ScanMetadataValidationReport:
    """Validation results containing only field names, row indexes, and counts."""

    errors: tuple[str, ...]
    missing_field_counts: dict[str, int]
    scan_record_count: int
    participant_count: int
    visit_count: int

    @property
    def is_valid(self) -> bool:
        """Return whether the records satisfy the configured validation rules."""
        return not self.errors


def _is_missing(value: object) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _is_finite_number(value: object) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def validate_scan_records(
    records: object,
    *,
    required_fields: Sequence[str] = REQUIRED_SCAN_FIELDS,
    known_group_labels: set[str] | None = None,
) -> ScanMetadataValidationReport:
    """Validate normalized scan rows and their participant/visit relationships.

    Only the three identity/linkage fields are required by default. Published
    clinical and demographic fields remain optional unless a caller explicitly
    adds them to ``required_fields``. Group labels are checked only when the
    caller supplies an explicit allowed set; no label mapping is performed.
    """
    errors: list[str] = []
    field_counts = {field: 0 for field in PUBLISHED_METADATA_FIELDS}
    if not isinstance(records, list) or not records:
        return ScanMetadataValidationReport(
            errors=("records: expected a non-empty list",),
            missing_field_counts=field_counts,
            scan_record_count=0,
            participant_count=0,
            visit_count=0,
        )

    required = set(required_fields)
    scan_ids: dict[str, tuple[str, str | int]] = {}
    participant_values: dict[str, dict[str, object]] = {}
    visit_values: dict[tuple[str, str | int], dict[str, object]] = {}
    participants: set[str] = set()
    visits: set[tuple[str, str | int]] = set()

    for row_index, record in enumerate(records):
        row_path = f"records[{row_index}]"
        if not isinstance(record, Mapping):
            errors.append(f"{row_path}: expected an object")
            for field in PUBLISHED_METADATA_FIELDS:
                field_counts[field] += 1
            continue

        for field in PUBLISHED_METADATA_FIELDS:
            if field not in record or _is_missing(record[field]):
                field_counts[field] += 1
                if field in required:
                    errors.append(f"{row_path}.{field}: required field is missing")

        for field in _NUMERIC_FIELDS:
            value = record.get(field)
            if not _is_missing(value) and not _is_finite_number(value):
                errors.append(f"{row_path}.{field}: expected a finite number or null")

        age = record.get("Age")
        if not _is_missing(age) and _is_finite_number(age) and age <= 0:
            errors.append(f"{row_path}.Age: expected a positive value")

        for field in _CATEGORICAL_FIELDS:
            value = record.get(field)
            if not _is_missing(value) and not isinstance(value, str):
                errors.append(f"{row_path}.{field}: expected a string or null")

        group = record.get("Group")
        if (
            not _is_missing(group)
            and known_group_labels is not None
            and isinstance(group, str)
            and group not in known_group_labels
        ):
            errors.append(f"{row_path}.Group: unknown label")

        subject_id = record.get("Subject ID")
        if not isinstance(subject_id, str) or not subject_id.strip():
            if not _is_missing(subject_id):
                errors.append(f"{row_path}.Subject ID: expected a non-empty string")
            continue

        visit = record.get("Visit")
        if (
            not isinstance(visit, (str, int))
            or isinstance(visit, bool)
            or _is_missing(visit)
            or (isinstance(visit, int) and visit < 1)
        ):
            if not _is_missing(visit):
                errors.append(f"{row_path}.Visit: expected a positive integer or non-empty string")
            continue

        participants.add(subject_id)
        visit_key = (subject_id, visit)
        visits.add(visit_key)

        for field in _PARTICIPANT_FIELDS:
            value = record.get(field)
            if _is_missing(value):
                continue
            prior = participant_values.setdefault(subject_id, {}).get(field)
            if prior is not None and prior != value:
                errors.append(f"{row_path}.{field}: inconsistent value for participant")
            else:
                participant_values[subject_id][field] = value

        for field in _VISIT_FIELDS:
            value = record.get(field)
            if _is_missing(value):
                continue
            prior = visit_values.setdefault(visit_key, {}).get(field)
            if prior is not None and prior != value:
                errors.append(f"{row_path}.{field}: inconsistent value within participant visit")
            else:
                visit_values[visit_key][field] = value

        mri_id = record.get("MRI ID")
        if not isinstance(mri_id, str) or not mri_id.strip():
            if not _is_missing(mri_id):
                errors.append(f"{row_path}.MRI ID: expected a non-empty string")
            continue

        scan_parent = (subject_id, visit)
        previous_parent = scan_ids.get(mri_id)
        if previous_parent is not None:
            errors.append(f"{row_path}.MRI ID: duplicate scan record")
            if previous_parent != scan_parent:
                errors.append(f"{row_path}.MRI ID: inconsistent participant/visit relationship")
        else:
            scan_ids[mri_id] = scan_parent

    return ScanMetadataValidationReport(
        errors=tuple(errors),
        missing_field_counts={field: count for field, count in field_counts.items() if count},
        scan_record_count=len(records),
        participant_count=len(participants),
        visit_count=len(visits),
    )
