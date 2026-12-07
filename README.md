# KisanDrishti 2.0 (किसान दृष्टि 2.0)
### Predictive Crop Health & Disease Warning Assistant
*5th Semester, 3rd Year B.Tech CSE (Artificial Intelligence & Machine Learning) Capstone Project*

---

## 🌾 Project Overview

**KisanDrishti 2.0** is an intelligent agricultural decision support system engineered for Indian farmers and agronomists. It bridges the gap between field-level diagnosis and proactive disease prevention through:

1. **Leaf Disease Diagnosis (Computer Vision & Deep Learning):**
   - Fine-tuned **MobileNetV2** transfer learning classifier supporting 42 foliar disease classes across staple crops (*Wheat, Mustard, Potato, Tomato, Cotton, Rice, Corn, Apple, Grape*).
   - **Explainable AI (Grad-CAM):** Generates gradient-weighted class activation heatmaps overlaid on the leaf image to visually explain which lesions guided the model's prediction.
   - **Severity Estimation:** Computer vision color-space segmentation (HSV & luminance masking) calculating the exact percentage of chlorotic and necrotic tissue damage.
   - **Dual-Engine Execution:** Runs full TensorFlow 2.16+ / Keras 3 with GPU acceleration when available, with an automatic pure OpenCV & NumPy Agro-Diagnostic fallback engine for environments like Python 3.14.

2. **7-Day Weather Disease Risk Warning System (Machine Learning & ICAR Rules):**
   - **Random Forest Classifier** trained on multi-year daily agro-climatic data across 10 Rajasthan districts (*Jaipur, Jodhpur, Bikaner, Kota, Udaipur, Alwar, Sri Ganganagar, Bharatpur, Ajmer, Sikar*).
   - Computes rolling epidemiological window features (3-day mean temperature, 3-day relative humidity, 7-day cumulative rainfall, and consecutive foggy/humid days).
   - Grounded in official **ICAR (Indian Council of Agricultural Research)** and state agricultural university research thresholds.

3. **Multilingual Kisan AI Assistant & Voice Interface:**
   - Bilingual support (**Hindi & English**) with instant UI toggling.
   - Voice input via **Web Speech API** and voice readout via **SpeechSynthesis (TTS)**.
   - Context-aware chatbot linking directly to the farmer's leaf diagnosis and district weather risk.
   - Direct access to the National Kisan Call Center helpline (**1800-180-1551**).

---

## 📁 Final Application Structure

```text
kisandrishti/
│
├── app.py                      # Flask REST application & routing (/predict, /risk, /ask, /health)
├── disease_classifier.py       # Unified dual-engine classifier (TensorFlow + OpenCV fallback)
├── gradcam.py                  # Grad-CAM architecture hooks and attention overlay generator
├── severity.py                 # HSV canopy lesion segmentation & severity grading
├── risk_rules.py               # ICAR epidemiological rules & risk classification logic
├── knowledge_base.json         # Bilingual Hindi/English disease advice & management practices
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation & engineering report
│
├── models/                     # Trained models and deployment assets
│   ├── disease_model.keras     # MobileNetV2 Keras model
│   ├── classes.txt             # 42 crop disease class labels
│   ├── risk_model.joblib       # Trained Random Forest weather risk model
│   ├── risk_feature_importance.png  # Feature importance plot
│   └── confusion_benchmark.png # Confusion matrix evaluation plot
│
├── training/                   # Model training and data preparation scripts
│   ├── build_risk_data.py      # Multi-year weather dataset generator (NASA POWER / IMD normals)
│   ├── train_risk.py           # Random Forest weather risk training pipeline
│   ├── train_disease.py        # MobileNetV2 transfer learning training script
│   ├── create_disease_model.py # Reference model builder
│   └── evaluate_disease.py     # Evaluation script with confusion matrix & accuracy
│
├── scripts/
│   └── get_data.py             # Dataset downloader (PlantDoc, PlantVillage, sample leaves)
│
├── templates/
│   └── index.html              # Responsive bilingual web dashboard
│
├── static/
│   ├── css/
│   │   └── style.css           # Modern agricultural CSS styling
│   ├── js/
│   │   └── app.js              # Client JavaScript (Voice STT/TTS, tabs, demo leaves)
│   └── images/                 # Static graphical assets
│
├── data/
│   ├── risk_dataset.csv        # 96,980 weather feature rows for Rajasthan
│   └── sample_leaves/          # Synthetic validation leaves (healthy, rust, blight, spot)
│
└── tests/                      # Automated test suite (100% pass)
    ├── test_api.py             # Endpoints, image validation, chatbot, weather API tests
    └── test_prediction.py      # Severity tests, ICAR rule edge cases, Grad-CAM tests
```

---

## 🚀 Quick Start Guide

### 1. Setup Virtual Environment
```bash
# Recommended Python version: 3.10 - 3.12 (or 3.14 with fallback engine)
python -m venv venv

# Windows:
venv\Scripts\activate
# Linux / macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

### 2. Generate Sample Test Leaves and Dataset
```bash
python scripts/get_data.py
```
*Creates sample verification leaves in `data/sample_leaves/` and checks for PlantVillage/PlantDoc datasets.*

### 3. Build & Train the Weather Risk Model
```bash
python training/build_risk_data.py
python training/train_risk.py
```
*Generates `data/risk_dataset.csv` (96,980 historical observations) and trains `models/risk_model.joblib`.*

### 4. Evaluate Disease Classifier
```bash
python training/evaluate_disease.py --synthetic --tag benchmark
```
*Outputs accuracy metrics and saves `models/confusion_benchmark.png`.*

### 5. Run Automated Tests
```bash
python -m unittest discover tests
```
*Runs all 20 unit and integration tests across API, severity, Grad-CAM, and ICAR agronomics.*

### 6. Start the Web Application
```bash
python app.py
```
Open **[http://localhost:5000](http://localhost:5000)** in Google Chrome or any modern browser.

---

## 🔬 Scientific Citations & ICAR Thresholds

The early warning model and fallback rules in `risk_rules.py` are grounded in published Indian agricultural research:

1. **Wheat Stripe & Brown Rust (*Puccinia striiformis / P. triticina*):**
   - *ICAR - Indian Institute of Wheat and Barley Research (IIWBR), Karnal.*
   - Nagarajan, S., & Joshi, L. M. (1985). "Epidemiology in the Indian subcontinent: *Puccinia striiformis*."
   - Optimal parameters: Mean temp 8–20°C, RH ≥ 70%, ≥2 consecutive foggy/humid days, rain ≥ 3 mm during tillering and heading.
2. **Mustard Alternaria Blight & White Rust (*Alternaria brassicae / Albugo candida*):**
   - *ICAR - Directorate of Rapeseed-Mustard Research (DRMR), Bharatpur, Rajasthan.*
   - Kolte, S. J. (1985). "Diseases of Annual Edible Oilseed Crops: Rapeseed-Mustard."
   - Optimal parameters: Temp 12–25°C, RH ≥ 75%, persistent morning wetness ≥ 2 days during flowering and siliqua formation.
3. **Potato Late Blight (*Phytophthora infestans*):**
   - *ICAR - Central Potato Research Institute (CPRI), Shimla.*
   - Bhattacharyya, S. K., et al. (2002). "JHULSACAST: Computer-aided forecast system for late blight of potato."
   - Optimal parameters: Moving 7-day temp 10–22°C, RH ≥ 80%, ≥3 consecutive humid days, rainfall ≥ 5 mm.
4. **Tomato Blights & Bacterial Spot (*Alternaria solani / Xanthomonas*):**
   - *ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru.*
   - Optimal parameters: Temp 15–28°C, RH ≥ 75%, rainfall ≥ 5 mm during vegetative and fruit formation.
5. **Cotton Bacterial Blight (*Xanthomonas citri* pv. *malvacearum*):**
   - *ICAR - Central Institute for Cotton Research (CICR), Nagpur.*
   - Optimal parameters: Temp 25–35°C, RH ≥ 65%, rainfall ≥ 10 mm in vegetative and squaring stages.
6. **Rice Blast & Brown Spot (*Magnaporthe oryzae / Bipolaris oryzae*):**
   - *ICAR - National Rice Research Institute (NRRI), Cuttack.*
   - Optimal parameters: Temp 20–30°C, RH ≥ 80%, rainfall ≥ 10 mm during tillering and panicle initiation.

---

## ⚖️ Academic Limitations & Ethical Disclaimer

In accordance with engineering academic integrity guidelines:
- **Severity Quantification:** The severity measurement in `severity.py` is calculated via color-space segmentation (HSV chlorotic and necrotic lesion area ratio). It is an automated rapid screening index for field triage and is not a certified laboratory microbiological culture assay.
- **Weather Risk Formulation:** Weather-based disease risk predicts environmental suitability for pathogen multiplication. Actual infection also depends on the presence of physical inoculum spores and specific cultivar resistance.
- **Chemical Dosages:** In adherence to CIBRC (Central Insecticides Board & Registration Committee) norms, general fungicide groups are named, but exact chemical dosages are omitted to prevent field misapplication. Farmers are advised to consult their local KVK or Call 1800-180-1551.
- **Microphone Permissions:** Web Speech API voice input requires a secure context (localhost or HTTPS).
