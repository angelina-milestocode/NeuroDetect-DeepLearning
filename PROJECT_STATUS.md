# Project Status

**Project:** NeuroDetect  
**Current phase:** Mendeley Phase 1 — Dataset Audit Complete; Phase 2 Preprocessing Pending
**Status:** The Mendeley audit is complete; preprocessing and model training remain pending

## Phase 1 completed

- [x] Confirmed the workspace was empty before creating project files.
- [x] Recorded the initial architecture, privacy boundaries, and schema intent in project documentation.
- [x] Created a synthetic-only metadata fixture. It contains no OASIS-2 participant data or MRI image.
- [x] Added initial dependency, configuration, and environment-check scaffolding.
- [x] Added setup tests that use only Python's standard library.

## Phase 1 verification

- `python -m unittest discover -s tests -v`: **4 tests passed**.
- `python -m py_compile scripts\validate_environment.py tests\test_phase1_setup.py src\neurodetect\__init__.py`: **passed**.
- `python scripts\validate_environment.py --skip-dependencies`: **passed** on Python 3.11.
- `python scripts\validate_environment.py`: correctly reported that `nibabel`, `streamlit`, `torch`, `torchvision`, and `PyYAML` are not installed; the environment check returned **1**. Install project dependencies before running data/model/dashboard phases.
- No dependencies were installed as part of this phase. No data directory was inspected.

## Phase 2 completed work

- [x] Reviewed the official OASIS-2 summary/access pages and Marcus et al. (2010), including its public full text.
- [x] Documented published cohort facts, field names/definitions available in the paper, and the published NIfTI-1 distribution description.
- [x] Clearly separated published information from details that still require verification against the authorized downloaded files.
- [x] Added canonical participant/visit validation and normalized scan-record validation with configurable required fields and optional verified Group allow-list. No diagnosis mapping is performed.
- [x] Added tests for missing fields, invalid values, unknown labels, duplicate MRI IDs, and inconsistent participant/visit relationships.
- [x] Tested only with synthetic JSON fixtures; no OASIS workbook, archive, or external data directory was opened.
- [x] Updated README, data-contract documentation, environment validation, and project status for Phase 2.

## Phase 2 verification

- `python -m unittest discover -s tests -v`: **22 tests passed**.
- `python -m py_compile scripts\validate_dataset.py scripts\validate_environment.py src\neurodetect\data\data_validation.py src\neurodetect\data\metadata_parser.py src\neurodetect\data\source_metadata_validation.py tests\test_source_metadata_validation.py`: **passed**.
- `python scripts\validate_dataset.py --scan-records-json tests\fixtures\synthetic_scan_metadata.json --known-group-label SYNTH_GROUP_A --known-group-label SYNTH_GROUP_B`: **passed**; reported 7 synthetic scan rows, 2 synthetic participants, 3 synthetic visits, and optional-field missing counts. No MRI images were opened.
- `python scripts\validate_environment.py --skip-dependencies`: **passed** on Python 3.11.
- An initial test run exposed two test defects (missing `subprocess` import and a case that did not actually duplicate an MRI ID); both were corrected and the full suite then passed.

## Phase 3 preparation completed

- [x] Added a preprocessing safety gate that requires external `NEURODETECT_DATA_ROOT` and `NEURODETECT_OUTPUT_DIR` locations.
- [x] Added a Phase 3 validation script that performs no MRI or participant-file inspection.
- [x] Added synthetic tests for missing roots and project-internal path rejection.
- [x] Kept source-to-target mapping, image variant selection, preprocessing, and training disabled until OASIS-2 files are verified.

## Phase 3 preparation verification

- `python -m unittest discover -s tests -v`: **26 tests passed**.
- `python scripts\validate_phase3.py`: correctly blocked because external OASIS-2 data and output roots are not configured.
- The verification scripts did not open OASIS-2 metadata, MRI files, or participant-level directories.

## Phase 3 blockers

- [ ] Obtain approval and download the authorized OASIS-2 files.
- [ ] Store the raw files outside the repository and outside the coding agent's third-party data sharing scope.
- [ ] Verify the actual workbook schema and scan-to-visit mapping locally.
- [ ] Verify the NIfTI variant and only then define preprocessing and grouping rules.

## Later phases

- Mendeley preprocessing and split implementation.
- Custom CNN and ResNet18 training.
- Held-out evaluation and actual metrics.
- Grad-CAM explainability.
- Streamlit demonstration.
- Final documentation and privacy review.

## Known limitations and decisions

- No OASIS-2 data has been downloaded, opened, or inspected.
- The canonical project schema is not an OASIS source data dictionary.
- OASIS source field availability, values, missingness, and row granularity remain unverified.
- The paper describes distribution in NIfTI-1 format; the user's actual archive contents and file-to-visit mapping remain unverified.
- No model has been trained; no predictions or experimental metrics exist.
- The progression model is conditional on a future eligible-sequence and sample-size audit; descriptive analysis may be the defensible outcome.

## Next step

Start Mendeley Phase 2: preprocessing and a reproducible stratified 70/15/15 image-level split. Preserve the OASIS work as historical documentation. Do not claim patient-independent generalization because source/patient identifiers are unavailable.

## Mendeley Phase 1 — Dataset Audit

- [x] Located the original archive and extracted dataset without modifying or moving the archive.
- [x] Verified 12,800 readable JPEG files in four class folders.
- [x] Verified 3,200 images per class.
- [x] Verified all images are 176×208 grayscale JPEGs.
- [x] Verified zero corrupted/unreadable files.
- [x] Verified zero byte-for-byte duplicate files.
- [x] Found no participant, source-image, or scan identifiers in the extracted structure.
- [x] Added an aggregate audit script and synthetic audit tests.
- [ ] Implement preprocessing and a defensible split after documenting provenance limitations.

## Mendeley Phase 1 verification

- Synthetic audit tests: **2 tests passed**.
- Complete synthetic suite: **28 tests passed**.
- Real audit: **12,800 images**, **0 corrupted**, **0 exact duplicates**.
- Aggregate reports: `reports/dataset_audit.txt` and `reports/dataset_audit.json`.
