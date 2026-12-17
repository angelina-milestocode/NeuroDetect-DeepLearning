# NeuroDetect Evaluation

No performance claim is valid until both trained models are evaluated on the held-out test manifest.

## Metrics

The evaluation pipeline uses accuracy, macro precision, macro recall, macro F1, per-class precision/recall/F1, and a four-by-four confusion matrix. Macro F1 gives every class equal weight and is useful even if class counts differ.

Multiclass ROC-AUC is reported with one-vs-rest averaging where probabilities support it.

## Leakage limitations

The test set is drawn from the image-level split and is not a patient-independent test set. No source-patient or source-image identifiers are available. Already-augmented images may have hidden relationships across splits.

## Results

Actual metrics must be added only after completed training and held-out evaluation. A one-batch training smoke run is not evidence of performance.

## Actual one-epoch CPU baseline results

Both models were trained for one epoch on the 8,959-image training split and evaluated on the 1,921-image test split.

| Metric | Custom CNN | ResNet18 |
|---|---:|---:|
| Accuracy | 49.97% | 69.18% |
| Macro precision | 54.96% | 70.93% |
| Macro recall | 49.97% | 69.19% |
| Macro F1 | 49.30% | 69.63% |
| Macro ROC-AUC OVR | 81.76% | 90.14% |

ResNet18 performed better in this bounded baseline. The ModerateDemented class had the highest CNN F1 (72.51%) while VeryMildDemented had the lowest (30.36%). For ResNet18, ModerateDemented had the highest F1 (84.46%) and VeryMildDemented the lowest (59.51%).

These values are not final optimized results. They should not be presented as clinical accuracy or patient-independent generalization.
