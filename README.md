# NeuroDetect

NeuroDetect is an academic research prototype for studying structural MRI patterns and longitudinal cognitive status in Alzheimer's disease. It is not a medical diagnostic device.

# NeuroDetect-DeepLearning
Deep Learning based Early Detection and Progression Prediction of Neurodegenerative Diseases using Brain MRI and Clinical Data.

## Current phase

Mendeley dataset audit complete. The extracted data contains 12,800 readable JPEG files across four balanced class folders, with 3,200 images per class. Every image is 176×208 and grayscale. No exact duplicate files or unreadable images were found, and no source/participant identifiers were found in the extracted structure. Preprocessing and model training have not started.

## Local setup (Windows PowerShell in VS Code)

From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts\validate_environment.py
python -m unittest discover -s tests -v
python scripts\validate_dataset.py --metadata-json tests\fixtures\synthetic_metadata.json
python scripts\validate_dataset.py --scan-records-json tests\fixtures\synthetic_scan_metadata.json --known-group-label SYNTH_GROUP_A --known-group-label SYNTH_GROUP_B
python scripts\validate_phase3.py
```

If PowerShell blocks virtual-environment activation, use the Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\validate_environment.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts\validate_dataset.py --metadata-json tests\fixtures\synthetic_metadata.json
.\.venv\Scripts\python.exe scripts\validate_dataset.py --scan-records-json tests\fixtures\synthetic_scan_metadata.json --known-group-label SYNTH_GROUP_A --known-group-label SYNTH_GROUP_B
.\.venv\Scripts\python.exe scripts\validate_phase3.py
```

PyTorch wheels depend on the operating system and hardware. If the default installation does not match the intended CPU/GPU environment, select the appropriate command from the official [PyTorch installation guide](https://pytorch.org/get-started/locally/) before installing the remaining requirements.

The configuration expects data and output roots to be supplied through `NEURODETECT_DATA_ROOT` and `NEURODETECT_OUTPUT_DIR`. Keep both outside this repository. Phase 1 does not read or validate either directory.

## Data and results

The synthetic fixture in `tests/fixtures/synthetic_metadata.json` contains no OASIS-2 records and is not an MRI dataset. The exact OASIS-2 image format, metadata fields, and any defensible label mapping must be verified from official documentation before data-specific processing is implemented.

The metadata validation commands accept only the project's canonical JSON schema or normalized scan-record JSON; they do not parse the OASIS workbook or open image files. See [the dataset documentation review](docs/dataset_documentation.md) for documented field meanings, NIfTI-1 evidence, and unresolved questions.

Never commit raw MRI, participant-level metadata, model checkpoints, secrets, or participant-level outputs. See [Copilot.md](Copilot.md) and [docs/data_contract.md](docs/data_contract.md) for project rules and the initial data contract.

## Current status

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for completed work, pending phases, and limitations.
