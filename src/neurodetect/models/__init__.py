"""NeuroDetect deep-learning model implementations."""

from neurodetect.models.cnn_model import NeuroDetectCNN
from neurodetect.models.resnet_model import build_resnet18

__all__ = ["NeuroDetectCNN", "build_resnet18"]
