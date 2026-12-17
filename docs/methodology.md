# NeuroDetect Methodology

## Scope

NeuroDetect performs four-class image classification on the supplied Mendeley Alzheimer's MRI 4-Classes Dataset. It does not establish independent-patient generalization or future disease progression.

## Dataset

The verified extraction is outside the Git repository and contains 12,800 readable 176×208 grayscale JPEG images:

- 3,200 `NonDemented`
- 3,200 `VeryMildDemented`
- 3,200 `MildDemented`
- 3,200 `ModerateDemented`

The audit found no unreadable files or exact SHA-256 duplicates. It found no source-patient or source-image identifiers. The supplied data is already preprocessed and augmented, so augmentation relationships may remain across an image-level split.

## Dataset splitting

`scripts/prepare_dataset.py` creates a seed-42 reproducible 70/15/15 image-level split using stratified train/test/validation assignment. The generated manifest contains only relative image paths, class labels, split assignment, SHA-256 hashes, duplicate-group identifiers, and the random seed.

The verified real split contains:

- Training: 8,959 images.
- Validation: 1,920 images.
- Test: 1,921 images.
- All four classes represented in every split.
- Zero exact duplicate groups in the extracted data.

No source-patient or source-image identifiers exist in the supplied directory structure. Therefore, this is not patient-level splitting and does not establish patient-independent generalization. Hidden augmented relationships may remain across splits.

Generate the manifest with:

```powershell
python scripts/prepare_dataset.py --seed 42
```

## Preprocessing

`src/neurodetect/data/dataset.py` resolves the external class-directory dataset, verifies readability, maps stable class names to labels 0–3, and skips corrupted files by default.

`src/neurodetect/data/transforms.py` creates 224×224 three-channel tensors:

1. Resize to 224×224.
2. Convert grayscale to three RGB channels.
3. For training, apply small ±5-degree rotation, 2% translations, 0.98–1.02 scaling, and 5% brightness jitter.
4. Convert to a float tensor.
5. Normalize with ImageNet mean and standard deviation for compatibility with pretrained ResNet18.

Training augmentation is modest because the source images are already augmented. Validation and test transforms contain no random operations.

The same preprocessing must be used during training, evaluation, and application inference.

## Demonstration

Run:

```powershell
python scripts/demo_preprocessing.py --dataset-root "$env:NEURODETECT_DATA_ROOT\augmented_data" --output "C:\NeuroDetect_Dataset\NeuroDetect_Outputs\preprocessing_demo.jpg"
```

The demonstration prints tensor shape and dtype and saves one original/transformed pair for each class when Matplotlib is available.
