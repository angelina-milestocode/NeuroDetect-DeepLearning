"""Check that Phase 3 is safe to start without opening OASIS-2 data."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurodetect.data.phase3_gate import assess_phase3_readiness


def main() -> int:
    readiness = assess_phase3_readiness()

    if readiness.ready:
        print("READY: external OASIS-2 data and output roots are configured.")
        print("BLOCKED: source metadata mapping and MRI variant verification are still required.")
        print("NOTE: This check has not inspected OASIS-2 files or opened MRI images.")
        return 2

    print("BLOCKED: preprocessing is not ready to start.")
    for blocker in readiness.blockers:
        print(f"- {blocker}")
    print("NOTE: This check has not inspected OASIS-2 files or opened MRI images.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
