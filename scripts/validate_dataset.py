"""Validate a canonical or normalized scan-metadata JSON manifest locally."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--metadata-json",
        type=Path,
        help="Explicit path to a canonical project-schema JSON manifest.",
    )
    input_group.add_argument(
        "--scan-records-json",
        type=Path,
        help="Explicit path to normalized scan-level JSON metadata (not an OASIS workbook).",
    )
    parser.add_argument(
        "--known-group-label",
        action="append",
        default=None,
        help="Optional verified Group value; may be supplied more than once. Performs no mapping.",
    )
    arguments = parser.parse_args()
    if arguments.metadata_json is not None and arguments.known_group_label:
        parser.error("--known-group-label can only be used with --scan-records-json.")

    sys.path.insert(0, str(ROOT / "src"))
    from neurodetect.data.data_validation import metadata_summary
    from neurodetect.data.metadata_parser import load_project_metadata
    from neurodetect.data.metadata_parser import load_scan_records_json
    from neurodetect.data.source_metadata_validation import validate_scan_records

    if arguments.scan_records_json is not None:
        try:
            origin, records = load_scan_records_json(arguments.scan_records_json)
        except ValueError as error:
            print(f"FAIL: {error}", file=sys.stderr)
            return 1

        report = validate_scan_records(
            records,
            known_group_labels=set(arguments.known_group_label)
            if arguments.known_group_label
            else None,
        )
        if not report.is_valid:
            print(
                f"FAIL: scan metadata validation found {len(report.errors)} issue(s): "
                + "; ".join(report.errors),
                file=sys.stderr,
            )
            return 1
        print(
            "PASS: scan metadata validated "
            f"(origin={origin}, scan_records={report.scan_record_count}, "
            f"participants={report.participant_count}, visits={report.visit_count})."
        )
        if report.missing_field_counts:
            missing = ", ".join(
                f"{field}={count}" for field, count in sorted(report.missing_field_counts.items())
            )
            print(f"NOTE: Missing published fields by record count: {missing}.")
        print("NOTE: No MRI images were opened; this report contains aggregate counts only.")
        return 0

    try:
        document = load_project_metadata(arguments.metadata_json)
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    summary = metadata_summary(document)
    print(
        "PASS: metadata contract validated "
        f"(origin={summary['data_origin']}, "
        f"participants={summary['participant_count']}, "
        f"visits={summary['visit_count']})."
    )
    print("NOTE: No MRI images were opened; this report contains aggregate counts only.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
