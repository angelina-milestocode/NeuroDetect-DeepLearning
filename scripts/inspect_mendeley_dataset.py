"""Aggregate audit for the extracted Mendeley Alzheimer's MRI image dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

EXPECTED_CLASSES = (
    "NonDemented",
    "VeryMildDemented",
    "MildDemented",
    "ModerateDemented",
)
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def resolve_dataset_root(explicit: str | None = None) -> Path:
    value = explicit or os.getenv("NEURODETECT_DATA_ROOT")
    if not value:
        raise ValueError("Set NEURODETECT_DATA_ROOT or pass --dataset-root.")
    root = Path(value).expanduser()
    candidates = (root, root / "augmented_data")
    for candidate in candidates:
        if candidate.is_dir() and any((candidate / name).is_dir() for name in EXPECTED_CLASSES):
            return candidate
    raise ValueError("Could not locate the extracted augmented_data class directories.")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def difference_hash(image: Image.Image, size: int = 8) -> str:
    gray = ImageOps.grayscale(image).resize((size + 1, size), Image.Resampling.LANCZOS)
    pixels = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    rows = size
    width = size + 1
    bits = []
    for row in range(rows):
        for column in range(size):
            index = row * width + column
            bits.append("1" if pixels[index] > pixels[index + 1] else "0")
    return "".join(bits)


def hamming(left: str, right: str) -> int:
    return sum(a != b for a, b in zip(left, right))


def union_find_groups(items: list[str], threshold: int = 5) -> list[list[str]]:
    """Group perceptual hash matches conservatively by connected components."""
    parent = list(range(len(items)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(left: int, right: int) -> None:
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parent[right_root] = left_root

    for left in range(len(items)):
        for right in range(left + 1, len(items)):
            if hamming(items[left], items[right]) <= threshold:
                union(left, right)

    return [list(group) for group in {tuple(sorted(find(i) for i in range(len(items)) if find(i) == find(j))) for j in range(len(items))}]


def inspect_dataset(root: Path) -> dict:
    class_counts: dict[str, int] = {}
    extension_counts: Counter[str] = Counter()
    dimension_counts: Counter[tuple[int, int]] = Counter()
    mode_counts: Counter[str] = Counter()
    corrupted: list[str] = []
    hash_to_paths: dict[str, list[str]] = defaultdict(list)
    perceptual_entries: list[tuple[str, str]] = []

    for class_name in EXPECTED_CLASSES:
        class_dir = root / class_name
        if not class_dir.is_dir():
            continue
        class_count = 0
        for path in sorted(class_dir.rglob("*")):
            if not path.is_file():
                continue
            extension = path.suffix.lower()
            if extension not in IMAGE_EXTENSIONS:
                continue
            class_count += 1
            extension_counts[extension or "<none>"] += 1
            try:
                with Image.open(path) as image:
                    image.load()
                    dimension_counts[image.size] += 1
                    mode_counts[image.mode] += 1
                    digest = sha256(path)
                    hash_to_paths[digest].append(str(path.relative_to(root)))
                    perceptual_entries.append((str(path.relative_to(root)), difference_hash(image)))
            except (UnidentifiedImageError, OSError, ValueError):
                corrupted.append(str(path.relative_to(root)))
        class_counts[class_name] = class_count

    directories = sorted(path.name for path in root.iterdir() if path.is_dir())
    exact_duplicate_groups = [paths for paths in hash_to_paths.values() if len(paths) > 1]

    nearby_pair_count = 0
    bucket_candidates: dict[str, set[int]] = defaultdict(set)
    for index, (_, perceptual_hash) in enumerate(perceptual_entries):
        for segment in range(0, len(perceptual_hash), 8):
            bucket_candidates[f"{segment}:{perceptual_hash[segment:segment + 8]}"].add(index)

    compared_pairs: set[tuple[int, int]] = set()
    hashes = [entry[1] for entry in perceptual_entries]
    for candidates in bucket_candidates.values():
        ordered = sorted(candidates)
        for offset, left in enumerate(ordered):
            for right in ordered[offset + 1:]:
                pair = (left, right)
                if pair in compared_pairs:
                    continue
                compared_pairs.add(pair)
                if hamming(hashes[left], hashes[right]) <= 5:
                    nearby_pair_count += 1

    exact_duplicate_count = sum(len(group) - 1 for group in exact_duplicate_groups)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset_root": str(root),
        "expected_classes": list(EXPECTED_CLASSES),
        "actual_directories": directories,
        "missing_expected_classes": [name for name in EXPECTED_CLASSES if name not in directories],
        "unexpected_directories": [name for name in directories if name not in EXPECTED_CLASSES],
        "class_counts": class_counts,
        "total_image_files": sum(class_counts.values()),
        "extension_counts": dict(sorted(extension_counts.items())),
        "dimension_counts": {f"{width}x{height}": count for (width, height), count in sorted(dimension_counts.items())},
        "mode_counts": dict(sorted(mode_counts.items())),
        "corrupted_count": len(corrupted),
        "exact_duplicate_group_count": len(exact_duplicate_groups),
        "exact_duplicate_extra_count": exact_duplicate_count,
        "perceptual_hash_collision_extra_count": nearby_pair_count,
        "limitations": [
            "No source-image, scan, or participant identifiers were assumed.",
            "Exact and coarse perceptual-hash checks cannot prove all augmented relationships.",
            "Coarse perceptual-hash collisions are not reliable near-duplicate evidence and are not used for splitting.",
        ],
    }


def write_text_report(report: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "Mendeley Alzheimer's MRI 4-Class Dataset Audit",
        f"Generated (UTC): {report['generated_at']}",
        f"Verified extraction root: {report['dataset_root']}",
        "",
        "VERIFIED FROM FILES",
        f"Total image files: {report['total_image_files']}",
        "Class counts:",
    ]
    for name in report["expected_classes"]:
        lines.append(f"  {name}: {report['class_counts'].get(name, 0)}")
    lines.extend([
        f"Extensions: {report['extension_counts']}",
        f"Dimensions: {report['dimension_counts']}",
        f"Pillow modes: {report['mode_counts']}",
        f"Corrupted/unreadable files: {report['corrupted_count']}",
        f"Exact duplicate groups: {report['exact_duplicate_group_count']}",
        f"Exact duplicate extra files: {report['exact_duplicate_extra_count']}",
        f"Coarse perceptual-hash collision extra count (not used as duplicate evidence): {report['perceptual_hash_collision_extra_count']}",
        "",
        "DIRECTORY CHECK",
        f"Actual directories: {report['actual_directories']}",
        f"Missing expected classes: {report['missing_expected_classes']}",
        f"Unexpected directories: {report['unexpected_directories']}",
        "",
        "LIMITATIONS",
    ])
    lines.extend(f"- {item}" for item in report["limitations"])
    lines.extend([
        "",
        "PAGE/DATASET-DESCRIPTION FACTS",
        "- Mendeley description reports 12,800 preprocessed and augmented images across 4 classes.",
        "- It reports 3,200 images per class.",
        "- It names ADNI as the original MRI source and reports Kaggle/Mendeley acquisition context.",
        "- Random rotations, translations, and brightness adjustments are described as augmentation methods.",
        "",
        "NOT VERIFIED",
        "- Independent patient/scan provenance.",
        "- Participant identifiers or source-image identifiers.",
        "- Licensing beyond the Mendeley record until the supplied documentation is independently checked.",
    ])
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root", help="Extracted dataset root or parent containing augmented_data.")
    parser.add_argument("--report-dir", type=Path, default=Path("reports"))
    arguments = parser.parse_args()

    try:
        root = resolve_dataset_root(arguments.dataset_root)
        report = inspect_dataset(root)
        report_dir = arguments.report_dir
        report_dir.mkdir(parents=True, exist_ok=True)
        write_text_report(report, report_dir / "dataset_audit.txt")
        (report_dir / "dataset_audit.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(
        "PASS: dataset audit completed "
        f"(images={report['total_image_files']}, "
        f"exact_duplicate_groups={report['exact_duplicate_group_count']}, "
        f"perceptual_hash_collision_extra={report['perceptual_hash_collision_extra_count']})."
    )
    for name in report["expected_classes"]:
        print(f"NOTE: {name}={report['class_counts'].get(name, 0)}")
    print(f"NOTE: report directory={report_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
