"""
Automated Unit and Integration Tests for KisanDrishti Flask API.
Run via:
  python -m unittest tests/test_api.py
"""
import io
import json
import unittest
from pathlib import Path
from PIL import Image

import app as flask_app

BASE_DIR = Path(__file__).parent.parent


class TestKisanDrishtiAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        flask_app.app.config["TESTING"] = True
        cls.client = flask_app.app.test_client()

    def test_01_home_page(self):
        """Verify the index page renders with HTTP 200 and bilingual content."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("किसान दृष्टि", html)
        self.assertIn("KisanDrishti", html)

    def test_02_health_endpoint(self):
        """Verify the health endpoint reports active models and classes."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["disease_classifier"])
        self.assertGreater(data["classes_count"], 0)
        self.assertTrue(data["risk_model"])
        self.assertIn("wheat", data["supported_crops"])

    def test_03_api_info(self):
        """Verify the API metadata and ICAR citations endpoint."""
        response = self.client.get("/api/info")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("citations", data)
        self.assertGreater(len(data["citations"]), 0)

    def test_04_predict_missing_image(self):
        """Verify /predict returns HTTP 400 when no image is provided."""
        response = self.client.post("/predict", data={})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertEqual(data["status"], "error")

    def test_05_predict_invalid_image_file(self):
        """Verify /predict returns HTTP 400 for corrupted non-image bytes."""
        data = {"image": (io.BytesIO(b"not-a-real-image-payload"), "fake.jpg")}
        response = self.client.post("/predict", data=data, content_type="multipart/form-data")
        self.assertEqual(response.status_code, 400)

    def test_06_predict_valid_sample_leaf(self):
        """Verify /predict correctly diagnoses a leaf, producing severity and heatmap."""
        sample_path = BASE_DIR / "data/sample_leaves/healthy_leaf.jpg"
        if not sample_path.exists():
            # Create a quick fallback image for test isolation
            img = Image.new("RGB", (224, 224), color=(46, 125, 50))
            buf = io.BytesIO()
            img.save(buf, format="JPEG")
            img_bytes = buf.getvalue()
        else:
            img_bytes = sample_path.read_bytes()

        data = {
            "image": (io.BytesIO(img_bytes), "leaf.jpg"),
            "lang": "hi",
            "crop": "wheat"
        }
        response = self.client.post("/predict", data=data, content_type="multipart/form-data")
        self.assertIn(response.status_code, [200])
        res = response.get_json()
        self.assertIn(res["status"], ["ok", "uncertain"])
        if res["status"] == "ok":
            self.assertIn("class", res)
            self.assertIn("confidence", res)
            self.assertIn("heatmap", res)
            self.assertTrue(res["heatmap"].startswith("data:image/png;base64,"))
            self.assertIn("action", res)

    def test_07_weather_risk_valid_query(self):
        """Verify /risk returns a 7-day risk forecast with ICAR conditions."""
        payload = {
            "crop": "wheat",
            "location": "Jaipur",
            "stage": "vegetative",
            "lang": "hi"
        }
        response = self.client.post("/risk", data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        res = response.get_json()
        self.assertEqual(res["status"], "ok")
        self.assertIn(res["overall"], ["Low", "Medium", "High"])
        self.assertEqual(len(res["days"]), 7)
        self.assertIn("message", res)
        self.assertIn("disease", res)

    def test_08_weather_risk_invalid_selection(self):
        """Verify /risk rejects unknown crop or location with HTTP 400."""
        payload = {"crop": "invalid_crop_xyz", "location": "Unknown_City", "stage": "early"}
        response = self.client.post("/risk", data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_09_chatbot_greeting(self):
        """Verify /ask responds politely to greetings in Hindi and English."""
        for text in ["नमस्ते", "Hello"]:
            response = self.client.post("/ask", data=json.dumps({"text": text, "lang": "hi"}), content_type="application/json")
            self.assertEqual(response.status_code, 200)
            res = response.get_json()
            self.assertIn("answer", res)

    def test_10_chatbot_spray_and_irrigation(self):
        """Verify /ask answers spray timing and irrigation questions correctly."""
        resp_spray = self.client.post("/ask", data=json.dumps({"text": "दवा का छिड़काव कब करें?", "lang": "hi"}), content_type="application/json")
        self.assertEqual(resp_spray.status_code, 200)
        self.assertIn("छिड़काव", resp_spray.get_json()["answer"])

        resp_water = self.client.post("/ask", data=json.dumps({"text": "how to water?", "lang": "en"}), content_type="application/json")
        self.assertEqual(resp_water.status_code, 200)
        self.assertIn("irrigation", resp_water.get_json()["answer"].lower())

    def test_11_chatbot_with_disease_context(self):
        """Verify /ask integrates context from the leaf scan into its answer."""
        ctx = {"disease": {"name": "पछेती झुलसा", "cause": "ठंडे नम मौसम में फैलता है।", "action": "मैंकोजेब का छिड़काव करें।"}}
        response = self.client.post(
            "/ask",
            data=json.dumps({"text": "इस बीमारी में क्या करें?", "lang": "hi", "context": ctx}),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        ans = response.get_json()["answer"]
        self.assertIn("पछेती झुलसा", ans)
        self.assertIn("मैंकोजेब", ans)

    def test_12_predict_all_sample_leaves_with_instructions_and_fertilizer(self):
        """Verify all 4 sample leaves return accurate disease, crop, type, instructions, and fertilizer."""
        cases = [
            ("healthy_leaf.jpg", "auto", True, "healthy"),
            ("rust_leaf.jpg", "wheat", False, "rust"),
            ("blight_leaf.jpg", "potato", False, "blight"),
            ("leaf_spot.jpg", "tomato", False, "spot"),
        ]
        for fname, crop_hint, exp_healthy, exp_substr in cases:
            sample_path = BASE_DIR / "data/sample_leaves" / fname
            self.assertTrue(sample_path.exists(), f"Missing sample file {fname}")
            data = {
                "image": (io.BytesIO(sample_path.read_bytes()), fname),
                "lang": "en",
                "crop": crop_hint,
            }
            response = self.client.post("/predict", data=data, content_type="multipart/form-data")
            self.assertEqual(response.status_code, 200)
            res = response.get_json()
            self.assertEqual(res["status"], "ok", f"{fname} returned {res}")
            self.assertEqual(res["healthy"], exp_healthy, f"{fname} predicted {res['class']}")
            self.assertIn(exp_substr, res["class"].lower(), f"{fname} predicted {res['class']}")
            self.assertTrue(res.get("crop"))
            self.assertTrue(res.get("disease_type"))
            self.assertIsInstance(res.get("instructions"), list)
            self.assertGreater(len(res["instructions"]), 0)
            self.assertTrue(res.get("fertilizer"))

    def test_13_weather_report_district_accuracy_and_fields(self):
        """Verify /risk returns rich weather_summary, per-day min/max/condition, and distinct district weather."""
        results = {}
        for loc in ("Bikaner", "Udaipur"):
            payload = {"crop": "wheat", "location": loc, "stage": "vegetative", "lang": "en"}
            resp = self.client.post("/risk", data=json.dumps(payload), content_type="application/json")
            self.assertEqual(resp.status_code, 200)
            res = resp.get_json()
            self.assertEqual(res["status"], "ok")
            self.assertIn("weather_summary", res)
            ws = res["weather_summary"]
            for field in ("temp", "temp_min", "temp_max", "humidity", "rain", "wind_speed", "condition", "source_label"):
                self.assertIn(field, ws)
            self.assertEqual(len(res["days"]), 7)
            for day in res["days"]:
                self.assertIn("temp_min", day)
                self.assertIn("temp_max", day)
                self.assertIn("condition", day)
            results[loc] = ws
        # Bikaner (arid) and Udaipur (semi-humid) should not produce identical weather normals
        self.assertNotEqual(
            (results["Bikaner"]["temp"], results["Bikaner"]["humidity"]),
            (results["Udaipur"]["temp"], results["Udaipur"]["humidity"]),
        )

    def test_14_chatbot_fertilizer_and_weather_context(self):
        """Verify /ask uses disease fertilizer context and weather_summary context."""
        ctx = {
            "disease": {
                "crop": "Potato",
                "name": "Late Blight",
                "disease_type": "Oomycete",
                "cause": "Cool wet weather",
                "action": "Apply Mancozeb",
                "instructions": ["Remove blighted leaves", "Avoid overhead irrigation"],
                "fertilizer": "Stop Urea and apply MOP Potash.",
            },
            "risk": {
                "message": "Medium Risk",
                "weather_summary": {
                    "temp": 18.5,
                    "temp_min": 12.0,
                    "temp_max": 25.0,
                    "humidity": 68,
                    "rain": 0.0,
                    "condition": "Clear Sky",
                    "source_label": "Live Weather",
                },
            },
        }
        r_fert = self.client.post(
            "/ask",
            data=json.dumps({"text": "Which fertilizer should I use?", "lang": "en", "context": ctx}),
            content_type="application/json",
        )
        self.assertEqual(r_fert.status_code, 200)
        self.assertIn("MOP Potash", r_fert.get_json()["answer"])

        r_wx = self.client.post(
            "/ask",
            data=json.dumps({"text": "What is today's weather report?", "lang": "en", "context": ctx}),
            content_type="application/json",
        )
        self.assertEqual(r_wx.status_code, 200)
        self.assertIn("18.5", r_wx.get_json()["answer"])

    def test_15_open_meteo_hourly_fallback_and_null_safety(self):
        """Verify Open-Meteo 400 fallback with hourly RH and null values produces valid /risk JSON."""
        from unittest.mock import patch, MagicMock
        import pandas as pd

        today = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).normalize()
        dates = [(today + pd.Timedelta(days=d)).strftime("%Y-%m-%d") for d in range(-3, 7)]

        resp_400 = MagicMock(status_code=400)
        resp_200 = MagicMock(status_code=200)
        resp_200.raise_for_status = MagicMock()
        resp_200.json.return_value = {
            "daily": {
                "time": dates,
                "temperature_2m_max": [22.0] * 9 + [None],
                "temperature_2m_min": [10.0] * 10,
                "precipitation_sum": [0.0, 0.0, 2.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                "weather_code": [45] * 10,
                "wind_speed_10m_max": [7.5] * 10,
            },
            "hourly": {"relative_humidity_2m": [86.0] * (10 * 24)},
            "current": {"temperature_2m": 15.5, "relative_humidity_2m": 88, "precipitation": 1.2, "weather_code": 45, "wind_speed_10m": 6.0},
        }

        with patch("app.requests.get", side_effect=[resp_400, resp_200]):
            resp = self.client.post(
                "/risk",
                data=json.dumps({"crop": "potato", "location": "Jaipur", "stage": "vegetative", "lang": "en"}),
                content_type="application/json",
            )
        self.assertEqual(resp.status_code, 200)
        res = resp.get_json()
        self.assertEqual(res["source"], "open_meteo")
        self.assertEqual(res["overall"], "High")
        self.assertEqual(res["weather_summary"]["temp"], 15.5)
        self.assertEqual(len(res["days"]), 7)


if __name__ == "__main__":
    unittest.main()
