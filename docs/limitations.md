# NeuroDetect Limitations

- The active Mendeley dataset is preprocessed and already augmented.
- No source-patient or source-image identifiers are supplied in the extracted directory structure.
- The 70/15/15 split is image-level, not patient-independent.
- Hidden augmented variants may be related across splits.
- Exact SHA-256 duplicate detection found no duplicate files in the extracted dataset.
- Coarse perceptual-hash collisions are not reliable and were not used for splitting.
- Training has CPU and memory constraints.
- The application classifies supplied image categories only.
- It does not diagnose Alzheimer's disease or predict future progression.
- Grad-CAM heatmaps explain model attention patterns and do not prove clinical reasoning.
- Actual metrics are valid only after completed held-out evaluation.
