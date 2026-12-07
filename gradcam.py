"""
Grad-CAM (Gradient-weighted Class Activation Mapping) for MobileNetV2 architecture
and visual attention explanation.
"""
import cv2
import numpy as np


def _find_backbone(model):
    """
    Finds the MobileNet backbone submodel inside the full classifier.
    """
    import tensorflow as tf
    for layer in model.layers:
        name_lower = layer.name.lower()
        if isinstance(layer, tf.keras.Model) and ("mobilenet" in name_lower or "base" in name_lower):
            return layer
    # Fallback: check if the model itself is the MobileNet backbone
    if "mobilenet" in model.name.lower():
        return model
    raise ValueError(
        f"MobileNet backbone not found in model layers: {[l.name for l in model.layers]}. "
        "Ensure the architecture created by train_disease.py is used."
    )


def _find_last_conv_layer(base, preferred_name="out_relu"):
    """
    Finds the last convolutional or activation feature map layer in the backbone.
    """
    # Check if preferred name exists
    for layer in reversed(base.layers):
        if layer.name == preferred_name:
            return layer.name
    # Fallback to the last layer that outputs a 4D tensor (batch, H, W, channels)
    for layer in reversed(base.layers):
        if "relu" in layer.name.lower() or "conv" in layer.name.lower():
            return layer.name
    return base.layers[-1].name


def make_gradcam(model, last_conv="out_relu"):
    """
    Builds a Grad-CAM function for the trained MobileNetV2 model.
    Expects layers:
      - MobileNetV2 backbone (containing last_conv e.g. 'out_relu')
      - 'gap' (GlobalAveragePooling2D)
      - 'head' (Dense layer with softmax activation)
    """
    import tensorflow as tf

    base = _find_backbone(model)
    target_conv_name = _find_last_conv_layer(base, preferred_name=last_conv)

    conv_model = tf.keras.Model(
        inputs=base.input,
        outputs=[base.get_layer(target_conv_name).output, base.output]
    )

    try:
        gap = model.get_layer("gap")
    except ValueError:
        gap = tf.keras.layers.GlobalAveragePooling2D(name="gap")

    try:
        head = model.get_layer("head")
    except ValueError:
        # Fallback to last dense layer
        head = [l for l in model.layers if isinstance(l, tf.keras.layers.Dense)][-1]

    def run(img_rgb_224):
        """
        img_rgb_224: float32 (224, 224, 3) in range 0-255.
        Returns:
            heatmap: (224, 224) float32 in range [0, 1]
            idx: int predicted class index
            probs: 1D np.ndarray of class probabilities
        """
        # Preprocess for MobileNetV2: [-1, 1]
        x = tf.convert_to_tensor(img_rgb_224[None] / 127.5 - 1.0, dtype=tf.float32)

        with tf.GradientTape() as tape:
            conv_out, feats = conv_model(x)
            tape.watch(conv_out)
            pooled = gap(feats)
            preds = head(pooled)
            idx = int(tf.argmax(preds[0]))
            score = preds[:, idx]

        grads = tape.gradient(score, conv_out)
        if grads is None:
            # Fallback if gradient could not be traced
            w = tf.reduce_mean(conv_out, axis=(0, 1, 2))
        else:
            w = tf.reduce_mean(grads, axis=(0, 1, 2))

        cam = tf.reduce_sum(conv_out[0] * w, axis=-1).numpy()
        cam = np.maximum(cam, 0)
        max_val = float(cam.max())
        if max_val > 1e-8:
            cam /= max_val
        else:
            cam = np.zeros_like(cam)

        cam_resized = cv2.resize(cam, (224, 224))
        return cam_resized, idx, preds[0].numpy()

    return run


def generate_saliency_heatmap(img_rgb_224):
    """
    Heuristic visual saliency and lesion focus generator for environments
    running in lightweight mode or when deep gradient tracing is unavailable.
    Highlights high-frequency edge and chlorotic/necrotic lesion clusters.
    """
    img = np.uint8(np.clip(img_rgb_224, 0, 255))
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    # Edge and texture density
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(grad_x, grad_y)

    # Color deviation from healthy green
    h = hsv[..., 0].astype(np.float32)
    s = hsv[..., 1].astype(np.float32)
    # Healthy green is around hue 60
    dist_from_green = np.abs(h - 60.0) / 60.0
    saliency = (mag * 0.4) + (dist_from_green * s * 0.6)

    # Blur to create smooth heatmap similar to Grad-CAM feature map
    cam = cv2.GaussianBlur(saliency, (25, 25), 0)
    cam = np.maximum(cam - np.percentile(cam, 40), 0)
    max_val = float(cam.max())
    if max_val > 1e-8:
        cam /= max_val
    else:
        cam = np.zeros_like(cam)
    return cv2.resize(cam.astype(np.float32), (224, 224))


def overlay(img_rgb_224, cam, alpha=0.45):
    """
    Overlays a Grad-CAM or saliency heatmap (0-1) onto the RGB image.
    Returns uint8 RGB array (224, 224, 3).
    """
    cam_clipped = np.clip(cam, 0.0, 1.0)
    heat = cv2.applyColorMap(np.uint8(255 * cam_clipped), cv2.COLORMAP_JET)
    heat = cv2.cvtColor(heat, cv2.COLOR_BGR2RGB)
    img_uint8 = np.uint8(np.clip(img_rgb_224, 0, 255))
    blended = np.uint8((1.0 - alpha) * img_uint8 + alpha * heat)
    return blended
