# NeuroDetect Project Guide

## Purpose and scope

NeuroDetect is a five-credit undergraduate deep-learning research prototype focused exclusively on Alzheimer's disease. It explores structural MRI classification, longitudinal status, model explainability, and subgroup performance. It is not a medical device and must not be presented as a clinical diagnostic or validated early-detection system.

Parkinson's disease is out of scope. Do not claim clinical validity, invent results, or imply that a model's visual explanation establishes pathology.

## Research and dataset rules

- The proposed dataset is OASIS-2 only. Do not combine it with OASIS-1, ADNI, or another dataset.
- Never bypass access requirements or download data without the user's independent authorization.
- The coding agent must not read, enumerate, ingest, or upload the external participant-level data directory. Develop and test with synthetic fixtures only.
- Do not infer metadata columns, units, diagnosis meanings, or class labels. Confirm them against official OASIS documentation before implementing a parser or label mapping.
- OASIS-2's published cohort summary is not a substitute for inspecting the official field definitions in the user's authorized environment. In particular, do not assume that it supplies a complete CN/MCI/AD label set.
- Keep MRI files, participant-level clinical records, derived participant-level data, checkpoints, and private outputs outside Git and outside third-party services.
- Follow the applicable OASIS data-use agreement, including restrictions on re-identification and generating representations that could identify participants.
- Use only synthetic metadata and generated synthetic image fixtures during agent development.
- Do not fabricate predictions, metrics, sample counts, or experimental findings. Clearly label synthetic demonstrations.
- Prefer aggregate reporting; review every output for participant-level information before sharing.

## Architecture

The intended pipeline is:

1. Verify official dataset documentation and define a traceable metadata/label contract.
2. Validate local files and metadata without sending participant data outside the authorized environment.
3. Preprocess MRI scans into a reproducible 2D representation after confirming their actual file format.
4. Split by participant before training; keep all visits, scans, and slices for a participant in one split.
5. Compare a compact custom CNN with ResNet18 using only verified target labels.
6. Evaluate classification and recorded-sex subgroups with suitable metrics and uncertainty.
7. Explore longitudinal progression only with a precise target, time horizon, and leakage-safe baseline. Use an LSTM/GRU only if eligible sample counts support it; otherwise report descriptive analysis and a simple exploratory baseline.
8. Apply Grad-CAM to a validated trained model and describe it as a model explanation, not a pathology map.
9. Run a synthetic-first Streamlit dashboard. Do not show a real prediction unless a trained model is available.

Planned package areas:

- `src/neurodetect/data/`: metadata, validation, MRI loading, preprocessing, and dataset abstractions.
- `src/neurodetect/models/`: custom CNN, ResNet18 classifier, and optional progression model.
- `src/neurodetect/training/`: configuration-driven, reproducible training.
- `src/neurodetect/evaluation/`: participant-aware metrics and subgroup analysis.
- `src/neurodetect/explainability/`: Grad-CAM.
- `src/neurodetect/utils/`: reproducibility, logging, and visualization helpers.
- `dashboard/`: research demonstration UI.
- `tests/`: synthetic-only tests.
- `configs/`: project and model settings; sensitive paths are environment-variable references.

Only directories with implemented, meaningful files need to exist. Do not add empty placeholder modules to make the tree look complete.

## Data contract and label governance

The initial schema is described in `docs/data_contract.md`; the fixture is `tests/fixtures/synthetic_metadata.json`. It is a project-internal contract, not a claim about OASIS column names.

- Preserve the source diagnosis/status value separately from any project target.
- Store target mapping provenance and leave the target unset until the source field and mapping are reviewed.
- Represent participants, visits, image references, and clinical measurements separately.
- Permit unequal visit counts.
- Record image format, dimensions, spacing, affine/orientation, and QC only when actually available.
- Do not treat scans, repeated acquisitions, visits, or slices as independent participants.
- Fit data-derived preprocessing parameters on training data only.
- Keep participant-level splits fixed while comparing models; do not tune on test data.
- For progression, use only information available at prediction time and explicitly define the eligible cohort, target, and horizon.

## Coding standards

- Use Python 3.11 or later, type hints for public functions, focused docstrings, and clear domain names.
- Prefer small, single-purpose modules and explicit configuration over hidden global state.
- Keep PyTorch as the deep-learning framework. Add dependencies only when required and document why.
- Fail clearly on invalid or unsupported inputs. Do not silently substitute labels, paths, or success-shaped defaults.
- Keep CPU execution supported and avoid loading all scans into memory.
- Keep preprocessing choices explicit and auditable; do not claim registration, skull stripping, or segmentation unless implemented and validated.
- Write tests with synthetic fixtures; tests must never require the external dataset.
- Follow existing formatting and naming conventions. Avoid unrelated changes.

## Privacy and Git rules

- `NEURODETECT_DATA_ROOT` and `NEURODETECT_OUTPUT_DIR` must resolve outside the repository.
- Do not put raw data, processed participant data, clinical exports, model weights, secrets, or private logs in tracked files.
- The `.gitignore` excludes common imaging, tabular, checkpoint, and environment files as a safety layer; verify Git status before committing.
- Do not push to GitHub without the user's explicit approval.
- Do not commit any output until it has been checked for participant-level information and dataset licensing/data-use compliance.

## Working phases

Implement only the phase the user has approved. At each phase:

1. State the objective and intended files before significant changes.
2. Use synthetic fixtures for agent-run tests.
3. Run focused tests and report their actual output.
4. Update `PROJECT_STATUS.md` with completed work, pending work, failures, and next steps.
5. Stop at the phase boundary and wait for approval before continuing.

Do not train models or report experimental results until the relevant phase is approved and the data/label contract has been verified.
