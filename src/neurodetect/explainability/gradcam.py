"""ResNet18 Grad-CAM implementation for NeuroDetect."""

from __future__ import annotations

import torch
from torch import Tensor, nn


class ResNet18GradCAM:
    """Calculate a Grad-CAM heatmap for the final ResNet18 bottleneck."""

    def __init__(self, model: nn.Module) -> None:
        if not hasattr(model, "layer4"):
            raise ValueError("Grad-CAM target model must expose a ResNet layer4")
        self.model = model
        self.activations: Tensor | None = None
        self.gradients: Tensor | None = None
        self.forward_hook = model.layer4[-1].register_forward_hook(self._save_activation)
        self.backward_hook = model.layer4[-1].register_full_backward_hook(self._save_gradient)

    def _save_activation(self, module, inputs, output: Tensor) -> None:
        self.activations = output

    def _save_gradient(self, module, grad_input, grad_output) -> None:
        self.gradients = grad_output[0]

    def generate(self, image_tensor: Tensor, target_class: int | None = None) -> tuple[Tensor, Tensor, int]:
        self.model.zero_grad(set_to_none=True)
        logits = self.model(image_tensor)
        probabilities = torch.softmax(logits, dim=1)
        predicted_class = int(probabilities.argmax(dim=1).item())
        selected_class = predicted_class if target_class is None else target_class
        logits[0, selected_class].backward()

        if self.activations is None or self.gradients is None:
            raise RuntimeError("Grad-CAM hooks did not capture activations and gradients")

        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        heatmap = (weights * self.activations).sum(dim=1, keepdim=True)
        heatmap = torch.relu(heatmap)
        heatmap -= heatmap.min()
        if heatmap.max() > 0:
            heatmap /= heatmap.max()
        heatmap = torch.nn.functional.interpolate(
            heatmap,
            size=(image_tensor.shape[-2], image_tensor.shape[-1]),
            mode="bilinear",
            align_corners=False,
        )[0, 0]
        return heatmap.detach().cpu(), probabilities.detach().cpu()[0], predicted_class

    def close(self) -> None:
        self.forward_hook.remove()
        self.backward_hook.remove()
