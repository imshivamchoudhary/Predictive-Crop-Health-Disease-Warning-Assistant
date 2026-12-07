"""
Severity estimation module for plant leaf disease symptoms.

Methodology & Scientific Disclaimer:
- Severity is calculated using computer vision colour-space segmentation (HSV & Luminance masking).
- Diseased tissue is quantified as the ratio of chlorotic (yellow halo) and necrotic (brown/black dead tissue)
  pixels over the total active leaf blade canopy area.
- LIMITATION NOTICE:
  This metric serves as a rapid visual heuristic for screening and triage. It is not an ICAR-certified
  clinical assay (such as hemocytometer spore counting or lab spectrophotometry). Environmental lighting,
  dew, soil background, and flash reflection may influence the estimated percentage.
"""
import cv2
import numpy as np


def estimate_severity(rgb):
    """
    Estimates leaf disease severity from an RGB image.
    
    Parameters:
        rgb (np.ndarray): HxWx3 uint8 RGB image array.
        
    Returns:
        tuple: (percentage (float or None), label_key (str))
               label_key is one of: "low", "moderate", "high", "none", or "unknown".
    """
    if rgb is None or not isinstance(rgb, np.ndarray) or rgb.size == 0:
        return None, "unknown"

    # Convert to HSV color space
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]

    # Mask for healthy green canopy
    # Hue ~ 32 to 88 covers deep green to yellowish green
    green_mask = (h >= 32) & (h <= 88) & (s >= 35) & (v >= 35)

    # Mask for chlorotic (yellowing) symptoms
    # Hue ~ 18 to 32 with moderate to high saturation
    chlorotic_mask = (h >= 18) & (h < 32) & (s >= 40) & (v >= 40)

    # Mask for necrotic / rust / blight symptoms (brown, orange, dark reddish)
    necrotic_mask = ((h >= 5) & (h < 18) & (s >= 45) & (v >= 35)) | \
                    ((h < 35) & (s >= 35) & (v < 85) & (v >= 20))

    # Clean masks using morphological operations
    kernel = np.ones((3, 3), np.uint8)
    green_cleaned = cv2.morphologyEx(green_mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
    chlorotic_cleaned = cv2.morphologyEx(chlorotic_mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
    necrotic_cleaned = cv2.morphologyEx(necrotic_mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)

    diseased_pixels = int(chlorotic_cleaned.sum() + necrotic_cleaned.sum())
    healthy_pixels = int(green_cleaned.sum())
    total_leaf_pixels = healthy_pixels + diseased_pixels

    # If too few leaf pixels are detected, background likely dominates or lighting is insufficient
    if total_leaf_pixels < 400:
        return None, "unknown"

    pct = (100.0 * diseased_pixels) / float(total_leaf_pixels)
    pct = max(0.0, min(100.0, pct))

    # Standard agricultural severity grading:
    # Grade 1 (Low): < 10% leaf area damaged (mild onset / early spot)
    # Grade 2 (Moderate): 10% - 30% leaf area damaged (expanding lesions)
    # Grade 3 (High): > 30% leaf area damaged (severe blight / defoliation threat)
    if pct < 10.0:
        label = "low"
    elif pct < 30.0:
        label = "moderate"
    else:
        label = "high"

    return round(float(pct), 1), label


def get_severity_details(rgb):
    """
    Returns extended severity metrics and binary lesion mask for visualization.
    """
    pct, label = estimate_severity(rgb)
    disclaimer = (
        "Severity is estimated via automated color segmentation of leaf canopy lesions. "
        "Intended for decision support, not certified laboratory diagnosis."
    )
    return {
        "severity_pct": pct,
        "severity_grade": label,
        "methodology": "HSV-Canopy-Segmentation",
        "disclaimer": disclaimer
    }
