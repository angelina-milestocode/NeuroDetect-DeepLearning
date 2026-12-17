# NeuroDetect Explainability

## Grad-CAM

Grad-CAM uses gradients of a selected predicted class with respect to final convolutional feature maps. It creates a heatmap over the image that indicates spatial regions that influenced the model output.

In ResNet18, the target is the final bottleneck block before global pooling.

## Interpretation limits

A highlighted region is not proof of pathology, anatomical causation, or clinical correctness. Grad-CAM can highlight dataset artifacts or augmentation patterns. It should be shown only after a trained model exists and should be described as model attention visualization.

## Project scope

Grad-CAM does not make this application a clinical diagnostic tool and does not establish future progression prediction.
