"""
Unified Disease Classifier & Grad-CAM Inference Engine.
Supports:
1. TensorFlow 2.16+ / Keras 3 with MobileNetV2 + Grad-CAM (production/GPU mode).
2. Pure OpenCV & NumPy Computer Vision Diagnostic Engine (fallback mode for Python 3.14+).
"""
import cv2
import numpy as np
from pathlib import Path
from gradcam import make_gradcam, generate_saliency_heatmap

BASE_DIR = Path(__file__).parent

CROP_ALIASES = {
    "corn": "corn_(maize)",
    "maize": "corn_(maize)",
    "corn_(maize)": "corn_(maize)",
    "pepper": "pepper,_bell",
    "bell_pepper": "pepper,_bell",
    "pepper,_bell": "pepper,_bell",
}


class DiseaseClassifier:
    def __init__(self, model_path=None, classes_path=None):
        self.model_path = Path(model_path or (BASE_DIR / "models/disease_model.keras"))
        self.classes_path = Path(classes_path or (BASE_DIR / "models/classes.txt"))
        self.classes = []
        if self.classes_path.exists():
            self.classes = [
                c.strip()
                for c in self.classes_path.read_text(encoding="utf-8").splitlines()
                if c.strip()
            ]

        self.tf_model = None
        self.gradcam_fn = None
        self.engine = "none"

        # Try loading TensorFlow model
        try:
            import tensorflow as tf
            if self.model_path.exists():
                self.tf_model = tf.keras.models.load_model(str(self.model_path))
                self.gradcam_fn = make_gradcam(self.tf_model)
                self.engine = "tensorflow"
                print(f"[DiseaseClassifier] Loaded TensorFlow MobileNetV2 model ({len(self.classes)} classes)")
        except Exception as e:
            # Fallback to OpenCV Agro-Diagnostic Engine
            self.engine = "opencv_diagnostic"
            print(f"[DiseaseClassifier] Running OpenCV Diagnostic Engine ({e})")

    def is_ready(self):
        return len(self.classes) > 0

    @staticmethod
    def _matches_crop(crop_hint, class_name_lower):
        if not crop_hint:
            return False
        hint = crop_hint.strip().lower()
        if not hint or hint == "auto":
            return False
        hint = CROP_ALIASES.get(hint, hint)
        crop_prefix = class_name_lower.split("___")[0]
        return hint == crop_prefix or hint in crop_prefix or crop_prefix in hint

    def predict(self, img_rgb_224, preferred_crop=None):
        """
        img_rgb_224: np.ndarray shape (224, 224, 3) in range 0-255 RGB.
        preferred_crop (str, optional): hint for crop species e.g. 'wheat', 'tomato', or 'auto'
        Returns:
            heatmap (224x224 np.float32 [0, 1]),
            top_idx (int),
            probs (1D np.ndarray float),
            engine (str)
        """
        if preferred_crop and preferred_crop.strip().lower() in ("auto", "all", "none", ""):
            preferred_crop = None

        if self.engine == "tensorflow" and self.gradcam_fn is not None:
            try:
                cam, idx, probs = self.gradcam_fn(img_rgb_224)
                if preferred_crop:
                    mask = np.array(
                        [self._matches_crop(preferred_crop, c.lower()) for c in self.classes],
                        dtype=bool,
                    )
                    if mask.any():
                        masked = np.where(mask, probs, 0.0)
                        if masked.sum() > 0:
                            probs = masked / masked.sum()
                            idx = int(np.argmax(probs))
                return cam, idx, probs, "tensorflow"
            except Exception as e:
                print(f"[DiseaseClassifier] Grad-CAM forward pass failed ({e}), using fallback.")

        # OpenCV & Saliency Diagnostic Engine
        cam = generate_saliency_heatmap(img_rgb_224)
        probs = self._cv_diagnose(img_rgb_224, preferred_crop=preferred_crop)
        top_idx = int(np.argmax(probs))
        return cam, top_idx, probs, "opencv_diagnostic"

    def _cv_diagnose(self, img_rgb, preferred_crop=None):
        """
        Agro-heuristic feature matching based on:
        - Segmented leaf canopy vs background (uint8 HSV color space)
        - Chlorotic, rust-pustule, powdery-mildew, and necrotic lesion ratios
        - Connected-component lesion morphology (large blight vs discrete spots)
        - Leaf aspect ratio and optional farmer crop selection
        """
        num_classes = len(self.classes)
        if num_classes == 0:
            return np.array([1.0], dtype=np.float32)

        # OpenCV HSV requires uint8 (0..255) so H is [0,179] and S,V are [0,255]
        img_uint8 = np.uint8(np.clip(img_rgb, 0, 255))
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]

        # Color masks calibrated in OpenCV uint8 HSV space
        green_leaf = (h >= 32) & (h <= 95) & (s >= 28) & (v >= 25)
        orange_rust = (h >= 12) & (h < 25) & (s >= 95) & (v >= 90)
        yellow_chlorosis = (h >= 20) & (h < 34) & (s >= 40) & (v >= 50) & (~orange_rust)
        brown_necrosis = (
            ((h >= 0) & (h < 20) & (s >= 35) & (v >= 15) & (v < 155))
            | ((h < 35) & (s >= 28) & (v < 85) & (v >= 15))
        ) & (~orange_rust)

        base_leaf_mask = (green_leaf | yellow_chlorosis | orange_rust | brown_necrosis).astype(np.uint8)
        base_leaf_pixels = int(base_leaf_mask.sum())

        if base_leaf_pixels < 350:
            # Low contrast / non-leaf photo: return uniform uncertain distribution
            return np.ones(num_classes, dtype=np.float32) / num_classes

        # Reconstruct filled leaf silhouette to detect internal powdery mildew / white rust
        contours, _ = cv2.findContours(base_leaf_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filled_leaf = np.zeros_like(base_leaf_mask)
        is_slender = False
        if contours:
            significant = [c for c in contours if cv2.contourArea(c) > 100]
            if significant:
                cv2.drawContours(filled_leaf, significant, -1, 1, thickness=cv2.FILLED)
                largest = max(significant, key=cv2.contourArea)
                rect = cv2.minAreaRect(largest)
                w_box, h_box = rect[1]
                if w_box > 0 and h_box > 0:
                    aspect = max(w_box, h_box) / min(w_box, h_box)
                    is_slender = aspect > 2.2
            else:
                filled_leaf = base_leaf_mask.copy()
        else:
            filled_leaf = base_leaf_mask.copy()

        # Erode slightly so light background borders aren't mistaken for mildew
        inner_leaf = cv2.erode(filled_leaf, np.ones((5, 5), np.uint8), iterations=1)
        white_mildew = (inner_leaf > 0) & (s <= 50) & (v >= 165) & (~base_leaf_mask.astype(bool))

        total_leaf = max(base_leaf_pixels + int(white_mildew.sum()), 1)

        chlorosis_ratio = float(yellow_chlorosis.sum()) / total_leaf
        rust_ratio = float(orange_rust.sum()) / total_leaf
        necrosis_ratio = float(brown_necrosis.sum()) / total_leaf
        mildew_ratio = float(white_mildew.sum()) / total_leaf
        diseased_ratio = chlorosis_ratio + rust_ratio + necrosis_ratio + mildew_ratio

        # Connected-component analysis on necrotic lesions to separate large blight vs small spots
        num_labels, _, stats, _ = cv2.connectedComponentsWithStats(brown_necrosis.astype(np.uint8), connectivity=8)
        lesion_areas = [int(stats[idx, cv2.CC_STAT_AREA]) for idx in range(1, num_labels) if stats[idx, cv2.CC_STAT_AREA] >= 12]
        num_nec_lesions = len(lesion_areas)
        max_nec_area = max(lesion_areas) if lesion_areas else 0
        max_lesion_frac = max_nec_area / float(total_leaf)

        # Rust pustule count (small yellow-orange clusters)
        r_labels, _, r_stats, _ = cv2.connectedComponentsWithStats(orange_rust.astype(np.uint8), connectivity=8)
        rust_pustules = sum(1 for idx in range(1, r_labels) if 4 <= r_stats[idx, cv2.CC_STAT_AREA] <= 250)

        # Determine dominant symptom profile
        if diseased_ratio < 0.055 and necrosis_ratio < 0.02 and rust_ratio < 0.02 and mildew_ratio < 0.05:
            profile = "healthy"
        elif mildew_ratio >= 0.07 and mildew_ratio >= necrosis_ratio:
            profile = "mildew"
        elif (rust_ratio >= 0.02 and necrosis_ratio < 0.035 and rust_pustules >= 3) or (
            rust_ratio > necrosis_ratio * 1.5 and max_lesion_frac < 0.025 and rust_ratio >= 0.03
        ):
            profile = "rust"
        elif necrosis_ratio >= 0.015 and (
            max_lesion_frac >= 0.022 or (necrosis_ratio >= 0.08 and num_nec_lesions <= 3)
        ):
            profile = "blight"
        elif necrosis_ratio >= 0.012 and num_nec_lesions >= 2:
            profile = "spot"
        elif chlorosis_ratio >= 0.06:
            profile = "viral_yellowing"
        else:
            profile = "spot"

        crop_matches = [self._matches_crop(preferred_crop, c.lower()) for c in self.classes]
        has_crop_match = any(crop_matches)

        scores = np.full(num_classes, 1.5, dtype=np.float32)

        for i, c_name in enumerate(self.classes):
            name_lower = c_name.lower()
            crop_prefix = name_lower.split("___")[0]

            if has_crop_match:
                if crop_matches[i]:
                    scores[i] += 14.0
                else:
                    scores[i] -= 10.0

            if profile == "healthy":
                if "healthy" in name_lower:
                    scores[i] += 14.0
                    if not has_crop_match and ("wheat" in crop_prefix or "tomato" in crop_prefix):
                        scores[i] += 1.5
                else:
                    scores[i] -= 6.0

            elif profile == "mildew":
                if "powdery_mildew" in name_lower or "white_rust" in name_lower or "leaf_mold" in name_lower:
                    scores[i] += 14.0
                    if "powdery_mildew" in name_lower:
                        scores[i] += 1.5
                elif "healthy" in name_lower:
                    scores[i] -= 8.0

            elif profile == "rust":
                if "rust" in name_lower:
                    scores[i] += 14.0
                    if "yellow_rust" in name_lower:
                        scores[i] += 2.0
                    elif is_slender and "wheat" in crop_prefix:
                        scores[i] += 1.0
                elif "healthy" in name_lower:
                    scores[i] -= 8.0

            elif profile == "blight":
                if "late_blight" in name_lower or "early_blight" in name_lower or "blight" in name_lower or "black_rot" in name_lower:
                    scores[i] += 13.0
                    if "late_blight" in name_lower and "potato" in crop_prefix:
                        scores[i] += 2.0
                    elif "early_blight" in name_lower or "late_blight" in name_lower:
                        scores[i] += 1.0
                elif "blast" in name_lower:
                    scores[i] += 12.5
                elif "healthy" in name_lower:
                    scores[i] -= 8.0

            elif profile == "spot":
                if "spot" in name_lower or "scab" in name_lower or "scorch" in name_lower or "esca" in name_lower:
                    scores[i] += 13.0
                    if "bacterial_spot" in name_lower and "tomato" in crop_prefix:
                        scores[i] += 2.0
                elif "brown_spot" in name_lower:
                    scores[i] += 13.0
                elif "healthy" in name_lower:
                    scores[i] -= 8.0

            elif profile == "viral_yellowing":
                if "leaf_curl" in name_lower or "mosaic_virus" in name_lower or "spider_mites" in name_lower:
                    scores[i] += 13.5
                    if "leaf_curl" in name_lower:
                        scores[i] += 1.0
                elif "rust" in name_lower:
                    scores[i] += 6.0
                elif "healthy" in name_lower:
                    scores[i] -= 8.0

            # Subtle morphology tie-breaker when no crop was chosen
            if not has_crop_match:
                if is_slender and any(k in crop_prefix for k in ("wheat", "rice", "corn")):
                    scores[i] += 0.8
                elif (not is_slender) and any(k in crop_prefix for k in ("potato", "tomato", "mustard", "cotton")):
                    scores[i] += 0.4

        # Softmax with calibrated temperature
        t = 0.6
        shifted = (scores - scores.max()) / t
        exp_scores = np.exp(shifted)
        probs = exp_scores / np.sum(exp_scores)
        return probs.astype(np.float32)
