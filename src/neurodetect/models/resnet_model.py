"""ResNet18 transfer-learning model for four-class MRI classification."""

from __future__ import annotations

from torch import nn
from torchvision import models


def build_resnet18(
    num_classes: int = 4,
    pretrained: bool = True,
    freeze_features: bool = True,
) -> tuple[nn.Module, bool]:
    """Build ResNet18 and return (model, pretrained_weights_loaded)."""
    if num_classes < 2:
        raise ValueError("num_classes must be at least 2")

    loaded = False
    weights = None
    if pretrained:
        try:
            weights = models.ResNet18_Weights.DEFAULT
            model = models.resnet18(weights=weights)
            loaded = True
        except Exception:
            model = models.resnet18(weights=None)
    else:
        model = models.resnet18(weights=None)

    if freeze_features:
        for parameter in model.parameters():
            parameter.requires_grad = False

    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)
    for parameter in model.fc.parameters():
        parameter.requires_grad = True

    return model, loaded
