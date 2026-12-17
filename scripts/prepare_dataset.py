"""Create the reproducible 70/15/15 image-level split manifest."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.split import create_image_level_split, write_split_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root")
    parser.add_argument("--output-dir")
    parser.add_argument("--seed", type=int, default=42)
    arguments = parser.parse_args()

    dataset_root = arguments.dataset_root or os.getenv("NEURODETECT_DATA_ROOT")
    output_root = arguments.output_dir or os.getenv("NEURODETECT_OUTPUT_DIR")
    if not dataset_root:
        print("FAIL: set NEURODETECT_DATA_ROOT or pass --dataset-root.", file=sys.stderr)
        return 1
    if not output_root:
        print("FAIL: set NEURODETECT_OUTPUT_DIR or pass --output-dir.", file=sys.stderr)
        return 1

    try:
        records, audit = create_image_level_split(dataset_root, seed=arguments.seed)
        manifest, audit_path = write_split_manifest(records, audit, output_root)
    except (ValueError, OSError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print("PASS: split manifest created.")
    print(f"NOTE: train={audit['actual_counts']['train']}, validation={audit['actual_counts']['validation']}, test={audit['actual_counts']['test']}.")
    print(f"NOTE: exact_duplicate_groups={audit['exact_duplicate_groups']}.")
    print("NOTE: image-level split; patient-independent generalization is not established.")
    print(f"NOTE: manifest={manifest}")
    print(f"NOTE: audit={audit_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
