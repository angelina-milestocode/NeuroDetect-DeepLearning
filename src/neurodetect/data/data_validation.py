"""Validation for NeuroDetect's canonical metadata manifest.

This module validates the project schema only. It does not infer OASIS-2 source
columns, inspect image files, or establish clinical label semantics.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any


_ALLOWED_ORIGINS = {"synthetic", "authorized_local"}
_ALLOWED_MAPPING_STATES = {"not_mapped", "unverified", "verified"}


def _is_finite_number(value: object) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _is_json_scalar(value: object) -> bool:
    if value is None or isinstance(value, (str, int, bool)):
        return True
    return isinstance(value, float) and math.isfinite(value)


def validate_metadata_document(document: object) -> list[str]:
    """Return schema issues without including participant values in messages.

    The accepted document is the canonical project schema, not an OASIS
    workbook. Source-specific metadata must be mapped separately after its
    official definitions have been verified.
    """
    errors: list[str] = []
    if not isinstance(document, Mapping):
        return ["$: expected an object"]

    if document.get("schema_version") != "1":
        errors.append("$.schema_version: expected supported version '1'")

    origin = document.get("data_origin")
    if not isinstance(origin, str) or origin not in _ALLOWED_ORIGINS:
        errors.append("$.data_origin: expected 'synthetic' or 'authorized_local'")

    participants = document.get("participants")
    if not isinstance(participants, list) or not participants:
        errors.append("$.participants: expected a non-empty list")
        return errors

    participant_keys: set[str] = set()
    visit_keys: set[str] = set()

    for participant_index, participant in enumerate(participants):
        participant_path = f"$.participants[{participant_index}]"
        if not isinstance(participant, Mapping):
            errors.append(f"{participant_path}: expected an object")
            continue

        participant_key = participant.get("participant_key")
        if not isinstance(participant_key, str) or not participant_key.strip():
            errors.append(f"{participant_path}.participant_key: expected a non-empty string")
        elif participant_key in participant_keys:
            errors.append(f"{participant_path}.participant_key: duplicate participant key")
        else:
            participant_keys.add(participant_key)

        visits = participant.get("visits")
        if not isinstance(visits, list) or not visits:
            errors.append(f"{participant_path}.visits: expected a non-empty list")
            continue

        previous_order = 0
        for visit_index, visit in enumerate(visits):
            visit_path = f"{participant_path}.visits[{visit_index}]"
            if not isinstance(visit, Mapping):
                errors.append(f"{visit_path}: expected an object")
                continue

            visit_key = visit.get("visit_key")
            if not isinstance(visit_key, str) or not visit_key.strip():
                errors.append(f"{visit_path}.visit_key: expected a non-empty string")
            elif visit_key in visit_keys:
                errors.append(f"{visit_path}.visit_key: duplicate visit key")
            else:
                visit_keys.add(visit_key)

            visit_order = visit.get("visit_order")
            if (
                not isinstance(visit_order, int)
                or isinstance(visit_order, bool)
                or visit_order < 1
            ):
                errors.append(f"{visit_path}.visit_order: expected a positive integer")
            elif visit_order <= previous_order:
                errors.append(f"{visit_path}.visit_order: visits must be in increasing order")
            else:
                previous_order = visit_order

            age = visit.get("age_years")
            if age is not None and (
                not _is_finite_number(age) or age <= 0
            ):
                errors.append(f"{visit_path}.age_years: expected a positive finite number or null")

            for field in ("recorded_sex", "source_diagnosis"):
                value = visit.get(field)
                if value is not None and (not isinstance(value, str) or not value.strip()):
                    errors.append(f"{visit_path}.{field}: expected a non-empty string or null")

            mapping_state = visit.get("diagnosis_mapping_status")
            if not isinstance(mapping_state, str) or mapping_state not in _ALLOWED_MAPPING_STATES:
                errors.append(f"{visit_path}.diagnosis_mapping_status: unsupported mapping state")

            target = visit.get("project_target")
            if not _is_json_scalar(target):
                errors.append(f"{visit_path}.project_target: expected a JSON scalar or null")
            elif target is not None and mapping_state != "verified":
                errors.append(f"{visit_path}.project_target: requires a verified label mapping")

            measurements = visit.get("clinical_measurements")
            if not isinstance(measurements, Mapping):
                errors.append(f"{visit_path}.clinical_measurements: expected an object")
            else:
                for name, value in measurements.items():
                    if not isinstance(name, str) or not name.strip():
                        errors.append(f"{visit_path}.clinical_measurements: keys must be non-empty strings")
                    elif not _is_json_scalar(value):
                        errors.append(
                            f"{visit_path}.clinical_measurements: values must be finite JSON scalars"
                        )

            image_reference = visit.get("image_reference")
            if image_reference is not None and (
                not isinstance(image_reference, str) or not image_reference.strip()
            ):
                errors.append(f"{visit_path}.image_reference: expected a non-empty string or null")

    return errors


def metadata_summary(document: Mapping[str, Any]) -> dict[str, int | str]:
    """Return only origin and aggregate counts from an already validated document."""
    participants = document["participants"]
    return {
        "data_origin": str(document["data_origin"]),
        "participant_count": len(participants),
        "visit_count": sum(len(participant["visits"]) for participant in participants),
    }
