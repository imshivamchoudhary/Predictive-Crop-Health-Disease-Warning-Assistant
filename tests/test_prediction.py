"""
Automated Unit Tests for Computer Vision, Severity Estimation, and Agronomic Rules.
Run via:
  python -m unittest tests/test_prediction.py
"""
import unittest
import numpy as np
from PIL import Image
from pathlib import Path

from disease_classifier import DiseaseClassifier
from gradcam import overlay, generate_saliency_heatmap
from risk_rules import CROPS, RULES, STAGES, conditions, rule_risk
from severity import estimate_severity, get_severity_details

BASE_DIR = Path(__file__).parent.parent


class TestPredictionAndAgronomics(unittest.TestCase):
    def setUp(self):
        self.classifier = DiseaseClassifier()

    def test_01_severity_healthy_canopy(self):
        """Test that a healthy green leaf produces low severity (< 10%)."""
        sample_path = BASE_DIR / "data/sample_leaves/healthy_leaf.jpg"
        if sample_path.exists():
            img = np.array(Image.open(sample_path).convert("RGB").resize((224, 224)))
        else:
            # Synthetic green leaf
            img = np.zeros((224, 224, 3), dtype=np.uint8)
            img[50:180, 50:180] = [46, 125, 50]

        pct, label = estimate_severity(img)
        self.assertIsNotNone(pct)
        self.assertLess(pct, 10.0)
        self.assertEqual(label, "low")

    def test_02_severity_diseased_canopy(self):
        """Test that a leaf with necrotic/chlorotic lesions produces higher severity."""
        sample_path = BASE_DIR / "data/sample_leaves/blight_leaf.jpg"
        if sample_path.exists():
            img = np.array(Image.open(sample_path).convert("RGB").resize((224, 224)))
        else:
            # Synthetic necrotic leaf
            img = np.zeros((224, 224, 3), dtype=np.uint8)
            img[50:180, 50:180] = [46, 125, 50]
            img[80:150, 80:150] = [80, 40, 15]

        pct, label = estimate_severity(img)
        self.assertIsNotNone(pct)
        self.assertGreater(pct, 5.0)
        self.assertIn(label, ["moderate", "high", "low"])

    def test_03_severity_empty_or_background_only(self):
        """Test that an image with no leaf tissue returns None, 'unknown'."""
        empty_img = np.zeros((224, 224, 3), dtype=np.uint8)
        pct, label = estimate_severity(empty_img)
        self.assertIsNone(pct)
        self.assertEqual(label, "unknown")

    def test_04_severity_details_dictionary(self):
        """Test get_severity_details outputs disclaimer and methodology."""
        img = np.zeros((224, 224, 3), dtype=np.uint8)
        img[50:180, 50:180] = [46, 125, 50]
        details = get_severity_details(img)
        self.assertIn("severity_pct", details)
        self.assertIn("severity_grade", details)
        self.assertIn("disclaimer", details)
        self.assertIn("methodology", details)

    def test_05_icar_rules_wheat_rust_high_risk(self):
        """
        Verify that Wheat in cool, foggy weather (14°C, 88% RH, 4 foggy days, 8mm rain, vegetative)
        triggers ICAR high risk level (2).
        """
        c = conditions("wheat", temp3=14.0, hum3=88.0, rain7=8.0, humid_days=4, stage=1)
        self.assertIn("temp_ok", c)
        self.assertIn("humid", c)
        self.assertIn("wet_days", c)
        self.assertIn("rain", c)
        self.assertIn("stage", c)

        risk = rule_risk("wheat", temp3=14.0, hum3=88.0, rain7=8.0, humid_days=4, stage=1)
        self.assertEqual(risk, 2)

    def test_06_icar_rules_wheat_rust_low_risk(self):
        """Verify that Wheat in arid heat (34°C, 30% RH, 0 rain) triggers Low risk (0)."""
        risk = rule_risk("wheat", temp3=34.0, hum3=30.0, rain7=0.0, humid_days=0, stage=1)
        self.assertEqual(risk, 0)

    def test_07_all_crops_rule_coverage(self):
        """Verify every registered crop has complete, valid ICAR agronomic rules."""
        for crop_name, crop_id in CROPS.items():
            self.assertIn(crop_name, RULES)
            r = RULES[crop_name]
            self.assertIn("citation", r)
            self.assertIn("disease", r)
            # Evaluate across each growth stage
            for stage_name, stage_id in STAGES.items():
                risk = rule_risk(crop_name, temp3=22.0, hum3=85.0, rain7=6.0, humid_days=3, stage=stage_id)
                self.assertIn(risk, [0, 1, 2])

    def test_08_classifier_prediction_contract(self):
        """Verify DiseaseClassifier returns valid shapes and calibrated probabilities."""
        self.assertTrue(self.classifier.is_ready())
        img = np.zeros((224, 224, 3), dtype=np.float32)
        img[50:180, 50:180] = [46, 125, 50]
        cam, idx, probs, engine = self.classifier.predict(img)

        self.assertEqual(cam.shape, (224, 224))
        self.assertGreaterEqual(cam.min(), 0.0)
        self.assertLessEqual(cam.max(), 1.0)
        self.assertGreaterEqual(idx, 0)
        self.assertLess(idx, len(self.classifier.classes))
        self.assertAlmostEqual(float(np.sum(probs)), 1.0, places=2)
        self.assertIn(engine, ["tensorflow", "opencv_diagnostic"])

    def test_09_gradcam_overlay_contract(self):
        """Verify heatmap overlay blending produces correct dimensions and range."""
        img = np.full((224, 224, 3), 120, dtype=np.uint8)
        cam = np.linspace(0, 1, 224 * 224).reshape((224, 224)).astype(np.float32)
        blended = overlay(img, cam, alpha=0.45)
        self.assertEqual(blended.shape, (224, 224, 3))
        self.assertEqual(blended.dtype, np.uint8)

    def test_10_all_42_classes_have_kb_instructions_and_fertilizer(self):
        """Verify every class in models/classes.txt maps to a specific KB entry with instructions & fertilizer."""
        import app as flask_app
        for cls in self.classifier.classes:
            entry = flask_app.lookup_disease(cls)
            self.assertIsNot(entry, flask_app.KB["generic"], f"{cls} fell back to generic KB")
            self.assertIn("category", entry)
            for lang in ("en", "hi"):
                self.assertTrue(entry[lang].get("instructions"), f"Missing {lang} instructions for {cls}")
                self.assertTrue(entry[lang].get("fertilizer"), f"Missing {lang} fertilizer for {cls}")

    def test_11_crop_constrained_diagnosis(self):
        """Verify preferred_crop constrains diagnosis to that crop and detects powdery mildew."""
        # Synthetic leaf with white powdery mildew patches inside green blade
        img = np.full((224, 224, 3), 240, dtype=np.uint8)
        img[40:190, 40:190] = [46, 125, 50]
        img[75:155, 75:155] = [235, 235, 235]
        _, idx, probs, _ = self.classifier.predict(img.astype(np.float32), preferred_crop="mustard")
        self.assertIn("mustard", self.classifier.classes[idx].lower())
        self.assertGreater(float(probs[idx]), 0.35)

    def test_12_risk_model_predicts_all_crops_and_levels_accurately(self):
        """Verify trained Random Forest risk_model matches ICAR rules across all 6 crops."""
        import app as flask_app
        high_cases = [
            ("wheat",   (14.0, 88.0,  8.0, 4), 1),
            ("mustard", (17.0, 82.0,  5.0, 3), 2),
            ("potato",  (16.0, 85.0,  6.0, 4), 1),
            ("tomato",  (22.0, 80.0,  8.0, 3), 1),
            ("cotton",  (30.0, 76.0, 18.0, 3), 1),
            ("rice",    (27.0, 86.0, 25.0, 5), 1),
        ]
        for crop, feats, stage in high_cases:
            self.assertEqual(flask_app.predict_risk_level(crop, feats, stage), 2, f"Expected High risk for {crop}")
            # Hot arid weather should predict Low (0)
            self.assertEqual(flask_app.predict_risk_level(crop, (40.0, 22.0, 0.0, 0), stage), 0, f"Expected Low risk for {crop}")


if __name__ == "__main__":
    unittest.main()
