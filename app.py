"""
KisanDrishti 2.0 - Predictive Crop Health Assistant
Flask Backend Application
"""
import base64
import hashlib
import io
import json
import math
import os
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import requests
from flask import Flask, jsonify, render_template, request
from PIL import Image

from disease_classifier import DiseaseClassifier
from gradcam import overlay
from risk_rules import (
    CROPS,
    FEATURES,
    HUMID_DAY_THRESHOLD,
    STAGES,
    conditions,
    rule_risk,
)
from severity import estimate_severity

BASE = Path(__file__).parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB maximum upload

# Load Agricultural Knowledge Base
KB_PATH = BASE / "knowledge_base.json"
with open(KB_PATH, encoding="utf-8") as _kb_file:
    KB = json.load(_kb_file)

# Rajasthan Agro-Climatic Target Locations: (lat, lon, temp_offset, hum_offset, rain_factor, winter_cool_offset)
LOCATIONS = {
    "Jaipur":         (26.91, 75.79,  0.0,   0.0, 1.00,  0.0),
    "Jodhpur":        (26.29, 73.02,  1.6,  -9.0, 0.55,  0.5),
    "Bikaner":        (28.02, 73.31,  1.8, -11.0, 0.45, -1.5),
    "Kota":           (25.18, 75.83, -0.4,   8.0, 1.35,  0.8),
    "Udaipur":        (24.58, 73.71, -1.2,  10.0, 1.30,  0.5),
    "Alwar":          (27.55, 76.61, -0.2,   2.0, 1.05, -0.8),
    "Sri Ganganagar": (29.92, 73.88,  0.5,  -4.0, 0.50, -2.5),
    "Bharatpur":      (27.22, 77.49, -0.2,   5.0, 1.15, -0.5),
    "Ajmer":          (26.45, 74.64,  0.2,  -2.0, 0.90,  0.0),
    "Sikar":          (27.61, 75.14,  0.1,  -3.0, 0.85, -1.5),
}
LEVELS = ["Low", "Medium", "High"]

# WMO Weather Code descriptions (bilingual)
WMO_CONDITIONS = {
    0:  {"en": "Clear Sky",       "hi": "साफ आसमान",       "icon": "☀️"},
    1:  {"en": "Mainly Clear",    "hi": "मुख्यतः साफ",     "icon": "🌤️"},
    2:  {"en": "Partly Cloudy",   "hi": "आंशिक बादल",      "icon": "⛅"},
    3:  {"en": "Overcast",        "hi": "घने बादल",        "icon": "☁️"},
    45: {"en": "Fog / Mist",      "hi": "कोहरा / धुंध",     "icon": "🌫️"},
    48: {"en": "Dense Fog",       "hi": "घना कोहरा",       "icon": "🌫️"},
    51: {"en": "Light Drizzle",   "hi": "हल्की बूंदाबांदी",  "icon": "🌦️"},
    53: {"en": "Moderate Drizzle","hi": "मध्यम बूंदाबांदी", "icon": "🌦️"},
    55: {"en": "Dense Drizzle",   "hi": "तेज़ बूंदाबांदी",   "icon": "🌧️"},
    61: {"en": "Light Rain",      "hi": "हल्की बारिश",     "icon": "🌦️"},
    63: {"en": "Moderate Rain",   "hi": "मध्यम बारिश",     "icon": "🌧️"},
    65: {"en": "Heavy Rain",      "hi": "भारी बारिश",      "icon": "⛈️"},
    80: {"en": "Rain Showers",    "hi": "बारिश की बौछारें", "icon": "🌧️"},
    95: {"en": "Thunderstorm",    "hi": "आंधी-तूफान",      "icon": "⛈️"},
}

# ---------- Initialize Models ----------
classifier = DiseaseClassifier(
    model_path=BASE / "models/disease_model.keras",
    classes_path=BASE / "models/classes.txt"
)
classes = classifier.classes
print(f"Disease Classifier Engine: {classifier.engine} ({len(classes)} classes registered)")

# Load Early-Warning Weather Risk ML Model (Random Forest)
risk_model_file = BASE / "models/risk_model.joblib"
risk_model = None
if risk_model_file.exists():
    try:
        risk_model = joblib.load(risk_model_file)
        print("Weather Risk Model: Loaded Trained Random Forest (models/risk_model.joblib)")
    except Exception as e:
        print(f"Failed to load risk model ({e}), falling back to ICAR agronomic rules.")
else:
    print("Weather Risk Model: Using ICAR Agronomic Rule Engine (rule-based fallback)")


# ---------- Helper Functions ----------
def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def lookup_disease(class_name):
    s = slug(class_name)
    if "healthy" in s:
        return KB["healthy"]
    keys = sorted((k for k in KB["diseases"] if k in s), key=len, reverse=True)
    return KB["diseases"][keys[0]] if keys else KB["generic"]


def parse_crop_from_class(class_name, lang="hi"):
    raw_crop = class_name.split("___")[0] if "___" in class_name else ""
    s = slug(raw_crop)
    crop_key = "auto"
    for key in KB.get("scan_crops", {}):
        if key == "auto":
            continue
        if key in s or s in key:
            crop_key = key
            break
    if crop_key in KB.get("scan_crops", {}):
        return crop_key, KB["scan_crops"][crop_key][lang]
    pretty_crop = raw_crop.replace("_", " ").strip() or ("Crop" if lang == "en" else "फसल")
    return s or "unknown", pretty_crop


def pretty_name(class_name):
    return class_name.replace("___", " - ").replace("_", " ").strip()


def describe_wmo(code, lang="hi", rain=0.0, hum=50.0):
    if code is not None:
        try:
            c_int = int(code)
            if c_int in WMO_CONDITIONS:
                entry = WMO_CONDITIONS[c_int]
                return f"{entry['icon']} {entry[lang]}"
        except (ValueError, TypeError):
            pass
    # Infer condition from rain & humidity if WMO code missing
    if rain >= 10.0:
        entry = WMO_CONDITIONS[65]
    elif rain >= 2.0:
        entry = WMO_CONDITIONS[63]
    elif rain > 0.2:
        entry = WMO_CONDITIONS[61]
    elif hum >= 82.0:
        entry = WMO_CONDITIONS[45]
    elif hum >= 65.0:
        entry = WMO_CONDITIONS[2]
    else:
        entry = WMO_CONDITIONS[0]
    return f"{entry['icon']} {entry[lang]}"


def _clean_series(values, default_val):
    arr = np.array([np.nan if v is None else float(v) for v in values], dtype=float)
    if np.isnan(arr).all():
        return np.full(len(arr), float(default_val), dtype=float)
    s = pd.Series(arr).ffill().bfill()
    return s.fillna(float(default_val)).to_numpy(dtype=float)


def get_weather_forecast(lat, lon, location_name="Jaipur"):
    """
    Fetches real 7-day forecast + current conditions from Open-Meteo API.
    Includes an hourly-aggregation fallback if daily mean fields are unavailable,
    and falls back to deterministic district-calibrated IMD Rajasthan normals offline.
    """
    base_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&forecast_days=7&past_days=3&timezone=auto"
    )
    primary_url = (
        base_url
        + "&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min,"
        "relative_humidity_2m_mean,precipitation_sum,weather_code,wind_speed_10m_max"
        "&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m"
    )
    fallback_api_url = (
        base_url
        + "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,wind_speed_10m_max"
        "&hourly=relative_humidity_2m"
        "&current=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m"
    )
    try:
        r = requests.get(primary_url, timeout=8, headers={"User-Agent": "KisanDrishti/2.0"})
        if r.status_code == 400:
            r = requests.get(fallback_api_url, timeout=8, headers={"User-Agent": "KisanDrishti/2.0"})
        r.raise_for_status()
        payload = r.json()
        daily = payload.get("daily", {})
        if not daily or not daily.get("time"):
            raise ValueError("Empty daily forecast from Open-Meteo")
        current = payload.get("current", {})

        n = len(daily["time"])
        tmax = _clean_series(daily.get("temperature_2m_max", [30.0] * n), 30.0)
        tmin = _clean_series(daily.get("temperature_2m_min", [18.0] * n), 18.0)
        if "temperature_2m_mean" in daily and not all(v is None for v in daily["temperature_2m_mean"]):
            tmean = _clean_series(daily["temperature_2m_mean"], 25.0)
        else:
            tmean = (tmax + tmin) / 2.0

        if "relative_humidity_2m_mean" in daily and not all(v is None for v in daily["relative_humidity_2m_mean"]):
            hmean = _clean_series(daily["relative_humidity_2m_mean"], 50.0)
        elif "hourly" in payload and "relative_humidity_2m" in payload["hourly"]:
            hr_vals = _clean_series(payload["hourly"]["relative_humidity_2m"], 50.0)
            hmean = np.array(
                [float(np.mean(hr_vals[idx * 24:(idx + 1) * 24])) if len(hr_vals) >= (idx + 1) * 24 else 50.0 for idx in range(n)],
                dtype=float,
            )
        else:
            hmean = np.full(n, 50.0, dtype=float)

        daily["temperature_2m_mean"] = [round(float(x), 1) for x in tmean]
        daily["temperature_2m_max"] = [round(float(x), 1) for x in tmax]
        daily["temperature_2m_min"] = [round(float(x), 1) for x in tmin]
        daily["relative_humidity_2m_mean"] = [round(float(np.clip(x, 5.0, 100.0)), 1) for x in hmean]
        daily["precipitation_sum"] = [round(float(max(0.0, x)), 1) for x in _clean_series(daily.get("precipitation_sum", [0.0] * n), 0.0)]
        daily["wind_speed_10m_max"] = [round(float(max(0.0, x)), 1) for x in _clean_series(daily.get("wind_speed_10m_max", [8.0] * n), 8.0)]
        daily["weather_code"] = [int(x) if x is not None else 0 for x in daily.get("weather_code", [0] * n)]

        return {"daily": daily, "current": current}, "open_meteo"
    except Exception as e:
        print(f"Weather API notice ({e}): Using district-calibrated agro-climatic forecast for {location_name}.")
        loc_meta = LOCATIONS.get(location_name, (26.91, 75.79, 0.0, 0.0, 1.0, 0.0))
        _, _, t_off, h_off, r_fac, w_cool = loc_meta

        today = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).normalize()
        dates = pd.date_range(today - pd.Timedelta(days=3), periods=10, freq="D")
        day_of_year = dates.dayofyear.values

        # Deterministic MD5-seeded generator stable across restarts
        seed_bytes = hashlib.md5(f"{location_name}:{today.date()}".encode("utf-8")).digest()
        rng = np.random.default_rng(int.from_bytes(seed_bytes[:8], "little"))
        synoptic_t = rng.normal(0.0, 1.1, size=10)
        synoptic_h = rng.normal(0.0, 3.5, size=10)

        # Seasonal temperature curve + winter cooling adjustment
        winter_weight = np.exp(-((np.minimum(day_of_year, 365 - day_of_year)) ** 2) / (2 * 45 ** 2))
        temps_mean = (
            26.5
            - 12.0 * np.cos(2 * np.pi * (day_of_year - 15) / 365.25)
            + t_off
            + w_cool * winter_weight
            + synoptic_t
        )
        temps_mean = np.clip(temps_mean, 5.0, 46.0)
        diurnal_half = np.where((day_of_year >= 175) & (day_of_year <= 265), 4.5, 6.8)
        temps_max = np.round(temps_mean + diurnal_half, 1)
        temps_min = np.round(temps_mean - diurnal_half, 1)

        # Seasonal humidity: monsoon peak (Jul-Sep) + winter fog peak (Dec-Feb)
        monsoon_h = 36.0 * np.exp(-((day_of_year - 225) ** 2) / (2 * 32 ** 2))
        winter_h = 24.0 * np.exp(-((np.minimum(day_of_year, 365 - day_of_year)) ** 2) / (2 * 40 ** 2))
        hums = np.clip(38.0 + monsoon_h + winter_h + h_off + synoptic_h, 18.0, 96.0)

        # Seasonal rainfall probability (Monsoon Jul-Sep + Western Disturbance Dec-Feb)
        rains = np.zeros(10, dtype=float)
        codes = []
        winds = np.round(np.clip(8.0 + rng.normal(0, 2.5, size=10), 3.0, 24.0), 1)
        for idx, (doy, hm) in enumerate(zip(day_of_year, hums)):
            is_monsoon = 175 <= doy <= 265
            is_winter_wd = (doy <= 45) or (doy >= 340)
            if is_monsoon and rng.random() < (0.30 * min(1.3, r_fac)):
                rains[idx] = round(float(rng.exponential(10.0) * r_fac), 1)
            elif is_winter_wd and rng.random() < 0.10:
                rains[idx] = round(float(rng.exponential(3.5) * r_fac), 1)

            if rains[idx] >= 10.0:
                codes.append(65)
            elif rains[idx] >= 2.0:
                codes.append(63)
            elif rains[idx] > 0.2:
                codes.append(61)
            elif hm >= 80.0:
                codes.append(45)
            elif hm >= 60.0:
                codes.append(2)
            else:
                codes.append(0)

        daily = {
            "time": [d.strftime("%Y-%m-%d") for d in dates],
            "temperature_2m_mean": [round(float(t), 1) for t in temps_mean],
            "temperature_2m_max": [float(t) for t in temps_max],
            "temperature_2m_min": [float(t) for t in temps_min],
            "relative_humidity_2m_mean": [round(float(h), 1) for h in hums],
            "precipitation_sum": [float(x) for x in rains],
            "wind_speed_10m_max": [float(w) for w in winds],
            "weather_code": codes,
        }
        current = {
            "temperature_2m": daily["temperature_2m_mean"][3],
            "relative_humidity_2m": daily["relative_humidity_2m_mean"][3],
            "precipitation": daily["precipitation_sum"][3],
            "wind_speed_10m": daily["wind_speed_10m_max"][3],
            "weather_code": daily["weather_code"][3],
        }
        return {"daily": daily, "current": current}, "climatology_fallback"


def compute_window_features(w, i):
    """
    Calculates 3-day average temp/humidity, 7-day cumulative rainfall,
    and count of high-humidity days up to index i.
    """
    t = _clean_series(w["temperature_2m_mean"], 25.0)
    h = _clean_series(w["relative_humidity_2m_mean"], 50.0)
    p = _clean_series(w["precipitation_sum"], 0.0)
    lo3 = max(0, i - 2)
    lo7 = max(0, i - 6)
    temp_avg3 = float(np.mean(t[lo3: i + 1]))
    hum_avg3 = float(np.mean(h[lo3: i + 1]))
    rain_sum7 = float(np.sum(p[lo7: i + 1]))
    humid_days = int((h[lo7: i + 1] >= HUMID_DAY_THRESHOLD).sum())
    return (temp_avg3, hum_avg3, rain_sum7, humid_days)


def predict_risk_level(crop, feats, stage):
    if risk_model is not None:
        try:
            row = pd.DataFrame([list(feats) + [CROPS[crop], stage]], columns=FEATURES)
            return int(risk_model.predict(row)[0])
        except Exception as e:
            print(f"Risk model prediction error ({e}), falling back to rules.")
    return rule_risk(crop, *feats, stage)


# ---------- Application Routes ----------
@app.route("/")
def home():
    return render_template(
        "index.html",
        locations=list(LOCATIONS),
        kb_crops=KB["crops"],
        kb_scan_crops=KB["scan_crops"],
        kb_stages=KB["stages"],
        kb_diseases=KB["diseases"]
    )


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "disease_classifier": classifier.is_ready(),
        "disease_engine": classifier.engine,
        "classes_count": len(classifier.classes),
        "risk_model": risk_model is not None,
        "locations_count": len(LOCATIONS),
        "supported_crops": list(CROPS.keys()),
    })


@app.route("/predict", methods=["POST"])
def predict():
    lang = request.form.get("lang", "hi")
    if lang not in ("hi", "en"):
        lang = "hi"
    crop_hint = request.form.get("crop", None)

    if not classifier.is_ready():
        return jsonify({
            "status": "error",
            "message": "Disease model classes not configured. Run training setup."
        }), 503

    if "image" not in request.files or not request.files["image"].filename:
        return jsonify({
            "status": "error",
            "message": "No leaf image uploaded. Please select or capture an image."
        }), 400

    file = request.files["image"]
    try:
        img_pil = Image.open(file.stream).convert("RGB")
        img_resized = img_pil.resize((224, 224))
    except Exception:
        return jsonify({
            "status": "error",
            "message": "Invalid or corrupted image format. Please upload a clear JPG/PNG photo."
        }), 400

    img_arr = np.array(img_resized, dtype="float32")

    # Run inference via unified classifier
    cam, idx, probs, engine = classifier.predict(img_arr, preferred_crop=crop_hint)
    conf = float(probs[idx])

    # Top-3 predictions
    top_indices = np.argsort(probs)[::-1][:3]
    top3 = [
        {"name": pretty_name(classes[i]), "p": round(float(probs[i]) * 100.0, 1)}
        for i in top_indices
    ]

    # Uncertainty rejection threshold (standard multi-class threshold)
    if conf < 0.35:
        return jsonify({
            "status": "uncertain",
            "confidence": round(conf * 100.0, 1),
            "top3": top3,
            "message": KB["ask"]["no_disease"][lang]
        })

    cls = classes[idx]
    entry = lookup_disease(cls)
    healthy = "healthy" in cls.lower()
    crop_key, crop_name = parse_crop_from_class(cls, lang=lang)

    # Severity analysis
    if healthy:
        sev_pct, sev_label = 0.0, "low"
    else:
        sev_pct, sev_label = estimate_severity(np.array(img_resized))
        if sev_pct is None:
            sev_pct, sev_label = 15.0, "moderate"

    # Grad-CAM / Attention heatmap overlay
    heatmap_img = overlay(np.array(img_resized), cam, alpha=0.45)
    buf = io.BytesIO()
    Image.fromarray(heatmap_img).save(buf, format="PNG")
    b64_heat = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    # Localized disease name, category, instructions & fertilizer advice
    display_name = entry["name"][lang] if entry is not KB["generic"] else pretty_name(cls)
    disease_type = entry.get("category", KB["generic"]["category"])[lang]
    lang_block = entry.get(lang, KB["generic"][lang])
    instructions = lang_block.get("instructions", KB["generic"][lang]["instructions"])
    fertilizer = lang_block.get("fertilizer", KB["generic"][lang]["fertilizer"])

    return jsonify({
        "status": "ok",
        "class": cls,
        "crop_key": crop_key,
        "crop": crop_name,
        "healthy": healthy,
        "name": display_name,
        "disease_type": disease_type,
        "confidence": round(conf * 100.0, 1),
        "top3": top3,
        "severity_pct": sev_pct,
        "severity": sev_label,
        "cause": lang_block["cause"],
        "action": lang_block["action"],
        "instructions": instructions,
        "fertilizer": fertilizer,
        "disclaimer": KB["disclaimer"][lang],
        "heatmap": b64_heat,
        "engine": engine
    })


@app.route("/risk", methods=["POST"])
def risk():
    d = request.get_json(force=True, silent=True) or {}
    lang = d.get("lang", "hi")
    if lang not in ("hi", "en"):
        lang = "hi"

    crop = d.get("crop", "wheat")
    loc = d.get("location", "Jaipur")
    stage_key = d.get("stage", "vegetative")

    if crop not in CROPS or loc not in LOCATIONS or stage_key not in STAGES:
        return jsonify({
            "status": "error",
            "message": "Invalid crop, location, or growth stage selection."
        }), 400

    stage_id = STAGES[stage_key]
    lat, lon = LOCATIONS[loc][0], LOCATIONS[loc][1]

    forecast_bundle, src = get_weather_forecast(lat, lon, location_name=loc)
    w = forecast_bundle["daily"]
    cur = forecast_bundle.get("current", {})

    today_str = pd.Timestamp.now(tz="Asia/Kolkata").strftime("%Y-%m-%d")
    if today_str in w["time"]:
        today_idx = w["time"].index(today_str)
    else:
        today_idx = max(0, len(w["time"]) - 7)

    days = []
    for i in range(today_idx, min(len(w["time"]), today_idx + 7)):
        f = compute_window_features(w, i)
        risk_code = predict_risk_level(crop, f, stage_id)

        day_temp = float(w["temperature_2m_mean"][i])
        day_tmax = float(w["temperature_2m_max"][i])
        day_tmin = float(w["temperature_2m_min"][i])
        day_hum = float(w["relative_humidity_2m_mean"][i])
        day_rain = float(w["precipitation_sum"][i])
        day_wind = float(w["wind_speed_10m_max"][i])
        day_code = w["weather_code"][i] if i < len(w["weather_code"]) else None

        days.append({
            "date": w["time"][i],
            "level": LEVELS[risk_code],
            "temp": round(day_temp, 1) if math.isfinite(day_temp) else 25.0,
            "temp_max": round(day_tmax, 1) if math.isfinite(day_tmax) else 30.0,
            "temp_min": round(day_tmin, 1) if math.isfinite(day_tmin) else 18.0,
            "humidity": round(day_hum) if math.isfinite(day_hum) else 50,
            "rain": round(day_rain, 1) if math.isfinite(day_rain) else 0.0,
            "wind_speed": round(day_wind, 1) if math.isfinite(day_wind) else 8.0,
            "condition": describe_wmo(day_code, lang=lang, rain=day_rain, hum=day_hum),
        })

    worst_day = max(days, key=lambda x: LEVELS.index(x["level"]))
    worst_idx = w["time"].index(worst_day["date"])
    f_worst = compute_window_features(w, worst_idx)

    # Reason tags from ICAR condition triggers
    cond_keys = conditions(crop, *f_worst, stage_id)
    reasons = [KB["reasons"][c][lang] for c in cond_keys if c in KB["reasons"]]
    overall_level = worst_day["level"]

    today_day = days[0]
    cur_temp = cur.get("temperature_2m")
    cur_hum = cur.get("relative_humidity_2m")
    cur_rain = cur.get("precipitation")
    cur_wind = cur.get("wind_speed_10m")
    cur_code = cur.get("weather_code")

    weather_summary = {
        "temp": round(float(cur_temp), 1) if cur_temp is not None else today_day["temp"],
        "temp_max": today_day["temp_max"],
        "temp_min": today_day["temp_min"],
        "humidity": round(float(cur_hum)) if cur_hum is not None else today_day["humidity"],
        "rain": round(float(cur_rain), 1) if cur_rain is not None else today_day["rain"],
        "wind_speed": round(float(cur_wind), 1) if cur_wind is not None else today_day["wind_speed"],
        "condition": describe_wmo(
            cur_code,
            lang=lang,
            rain=float(cur_rain) if cur_rain is not None else today_day["rain"],
            hum=float(cur_hum) if cur_hum is not None else today_day["humidity"],
        ),
        "source": src,
        "source_label": (
            ("लाइव मौसम (Open-Meteo)" if lang == "hi" else "Live Weather (Open-Meteo)")
            if src == "open_meteo"
            else ("क्षेत्रीय औसत मौसम (ऑफ़लाइन अनुमान)" if lang == "hi" else "Regional Climate Normals (Offline Fallback)")
        ),
    }

    return jsonify({
        "status": "ok",
        "overall": overall_level,
        "days": days,
        "weather_summary": weather_summary,
        "reasons": reasons,
        "message": KB["risk"][overall_level][lang],
        "disease": KB["risk_disease"].get(crop, {}).get(lang, "Crop Foliar Disease"),
        "worst_date": worst_day["date"],
        "disclaimer": KB["disclaimer"][lang],
        "source": src
    })


@app.route("/ask", methods=["POST"])
def ask():
    d = request.get_json(force=True, silent=True) or {}
    q = d.get("text", "").strip().lower()
    lang = d.get("lang", "hi")
    if lang not in ("hi", "en"):
        lang = "hi"
    ctx = d.get("context", {})

    A = KB["ask"]

    def has_any(*words):
        return any(w in q for w in words)

    # 1. Weather and Risk queries
    if has_any("risk", "weather", "forecast", "rain", "fog", "dew", "mausam", "wheather", "report",
               "खतरा", "मौसम", "बारिश", "जोखिम", "कोहरा", "नमी", "पानी गिरेगा", "रिपोर्ट"):
        r = ctx.get("risk")
        if r and "message" in r:
            ws = r.get("weather_summary")
            if ws:
                if lang == "hi":
                    ans = (
                        f"आज का मौसम ({ws.get('condition', '')}): तापमान {ws.get('temp')}°C "
                        f"(न्यूनतम {ws.get('temp_min')}°C / अधिकतम {ws.get('temp_max')}°C), "
                        f"नमी {ws.get('humidity')}%, बारिश {ws.get('rain')}mm। "
                        f"[{ws.get('source_label', '')}] — {r['message']}"
                    )
                else:
                    ans = (
                        f"Today's Weather ({ws.get('condition', '')}): Temp {ws.get('temp')}°C "
                        f"(Min {ws.get('temp_min')}°C / Max {ws.get('temp_max')}°C), "
                        f"Humidity {ws.get('humidity')}%, Rain {ws.get('rain')}mm. "
                        f"[{ws.get('source_label', '')}] — {r['message']}"
                    )
            else:
                ans = f"{r['message']}"
        else:
            ans = A["no_risk"][lang]

    # 2. Fertilizer / Nutrition (prioritizes scanned disease context if available)
    elif has_any("fertilizer", "fertilization", "urea", "nitrogen", "potash", "dap", "khad", "nutrient", "npk", "zinc",
                 "खाद", "यूरिया", "पोटाश", "उर्वरक", "जिंक", "पोषक"):
        dz = ctx.get("disease")
        if dz and dz.get("fertilizer"):
            ans = f"{dz.get('crop', '')} - {dz['name']}: {dz['fertilizer']}"
        else:
            ans = A["fertilizer"][lang]

    # 3. Spray / Medicine / Chemical Fungicide
    elif has_any("spray", "medicine", "fungicide", "dawa", "insecticide", "chemical", "dosage",
                 "दवा", "छिड़काव", "स्प्रे", "दवाई", "कीटनाशक", "फफूंदनाशी", "कितनी मात्रा"):
        ans = A["spray"][lang]

    # 4. Irrigation / Watering
    elif has_any("water", "irrigation", "sinchai", "moisture", "pani",
                 "पानी", "सिंचाई", "कितना पानी", "पानी देना"):
        ans = A["irrigation"][lang]

    # 5. KVK Helpline / Official Support
    elif has_any("call", "helpline", "phone", "kvk", "officer", "toll free", "contact",
                 "हेल्पलाइन", "फोन", "संपर्क", "अधिकारी", "नंबर", "बात"):
        ans = A["kvk_help"][lang]

    # 6. Disease specific questions & step-by-step instructions
    elif has_any("disease", "what", "why", "cause", "do", "cure", "treatment", "symptom", "blight", "rust",
                 "instruction", "step", "solve", "crop",
                 "बीमारी", "रोग", "क्यों", "क्या", "इलाज", "उपाय", "लक्षण", "झुलसा", "रतुआ", "निर्देश", "कैसे", "फसल"):
        dz = ctx.get("disease")
        if dz and "name" in dz:
            parts = [f"{dz.get('crop', '')} — {dz['name']} ({dz.get('disease_type', '')}): {dz.get('cause', '')} {dz.get('action', '')}"]
            if dz.get("instructions"):
                steps_txt = " ".join(f"{idx+1}) {st}" for idx, st in enumerate(dz["instructions"]))
                parts.append(steps_txt)
            if dz.get("fertilizer"):
                parts.append(dz["fertilizer"])
            ans = " ".join(p for p in parts if p).strip()
        else:
            ans = A["no_disease"][lang]

    # 7. Greetings
    elif has_any("hello", "namaste", "hi", "hey", "ram ram", "kisan",
                 "नमस्ते", "नमस्कार", "राम राम", "प्रणाम"):
        ans = A["hello"][lang]

    # 8. Default fallback
    else:
        ans = A["default"][lang]

    return jsonify({"answer": ans, "status": "ok"})


@app.route("/api/info")
def api_info():
    return jsonify({
        "project": "KisanDrishti 2.0 - Predictive Crop Health Assistant",
        "description": "Deep Learning Leaf Diagnosis (MobileNetV2 + Grad-CAM) & 7-Day Weather Disease Risk Warning System",
        "supported_crops": list(CROPS.keys()),
        "supported_locations": list(LOCATIONS.keys()),
        "citations": [
            "ICAR-IIWBR Karnal (Wheat Rust Advisory Guidelines)",
            "ICAR-CPRI Shimla (JHULSACAST Late Blight Model)",
            "ICAR-DRMR Bharatpur (Mustard Alternaria & White Rust Risk)",
            "ICAR-IIHR Bengaluru (Horticultural Crop Disease Management)",
            "ICAR-CICR Nagpur (Cotton Disease Management Matrix)"
        ]
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting KisanDrishti on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
