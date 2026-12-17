# NeuroDetect Model Architecture

## Custom CNN

`NeuroDetectCNN` is a compact PyTorch CNN for four supplied image categories.

### Input

- Tensor shape: `[batch_size, 3, 224, 224]`
- The three channels are created from grayscale MRI images.
- Values are normalized with ImageNet mean and standard deviation.

### Feature extractor

The model has four convolution stages:

1. 3→32 channels, ReLU, max pooling.
2. 32→64 channels, ReLU, max pooling.
3. 64→128 channels, ReLU, max pooling.
4. 128→256 channels, ReLU, adaptive average pooling to 7×7.

Batch normalization stabilizes training. ReLU introduces non-linear feature detection. Max pooling reduces spatial size and retains important responses.

### Classifier

The 256×7×7 feature map is flattened into a 512-unit fully connected layer. Dropout reduces overfitting. A final four-unit linear layer produces logits for:

- 0: `NonDemented`
- 1: `VeryMildDemented`
- 2: `MildDemented`
- 3: `ModerateDemented`

### Output

A forward pass returns logits shaped `[batch_size, 4]`. CrossEntropyLoss compares these logits with integer class labels during training.

## ResNet18

`build_resnet18()` loads pretrained ImageNet weights when torchvision can download or locate them. If weights are unavailable, it explicitly reports a random initialization fallback instead of silently pretending pretrained transfer learning occurred.

Initially, the feature extractor is frozen and only the new four-unit `fc` classification layer is trainable. Optional fine-tuning can later unfreeze selected ResNet layers with a smaller learning rate.

The output shape is `[batch_size, 4]`, matching the custom CNN and CrossEntropyLoss.

## Scientific scope

This architecture performs supplied-image category classification. It does not predict future progression or provide a clinical diagnosis.
