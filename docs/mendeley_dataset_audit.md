# Mendeley Alzheimer's MRI 4-Classes Dataset Audit

## Active dataset status

The Mendeley Alzheimer's MRI 4-Classes Dataset is the active training dataset. The earlier OASIS-2 documentation remains historical and OASIS-2 was not used for training.

## Verified directly from extracted files

- 12,800 readable JPEG image files.
- 3,200 images in `NonDemented`.
- 3,200 images in `VeryMildDemented`.
- 3,200 images in `MildDemented`.
- 3,200 images in `ModerateDemented`.
- Every readable image is 176×208 pixels.
- Every readable image is grayscale.
- Zero unreadable/corrupted files were found.
- Zero byte-for-byte duplicate files were found.
- No source-image, scan, or participant identifiers were found in the extracted folder structure.

## Dataset-description facts, not independently verified file facts

The Mendeley description reports preprocessed and augmented images, approximately 12,800 samples, four categories with 3,200 samples each, ADNI as the original MRI context, and random rotations, translations, and brightness adjustments. Those statements are not treated as proof that every image represents an independent patient or original scan.

## Leakage and splitting limitations

The dataset is already augmented and source relationships are not available. Exact SHA-256 duplicate detection found no duplicates. Coarse perceptual-hash collisions are not reliable near-duplicate evidence and are not used for splitting.

Until a reliable source grouping mechanism is verified, any split must be described as an image-level split, not as patient-independent generalization. The implementation must group exact duplicates if later introduced by preprocessing or repeated source data.

## Audit artifacts

- `scripts/inspect_mendeley_dataset.py`
- `reports/dataset_audit.txt`
- `reports/dataset_audit.json`
- `tests/test_mendeley_dataset_audit.py`
