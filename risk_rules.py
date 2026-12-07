"""
Agronomic rules used (a) to LABEL the early-warning training data and
(b) as a fallback when risk_model.joblib is missing.

Agronomic Citations & Ground-Truth References:
1. Wheat (Stripe / Brown Rust):
   - ICAR - Indian Institute of Wheat and Barley Research (IIWBR), Karnal.
   - Ref: Nagarajan, S., & Joshi, L. M. (1985). "Epidemiology in the Indian subcontinent: Puccinia striiformis."
     Optimal development: Mean temp 8-20°C, relative humidity >= 70%, >=2 humid/foggy days, rainfall >= 3mm.
2. Mustard (Alternaria Blight & White Rust):
   - ICAR - Directorate of Rapeseed-Mustard Research (DRMR), Bharatpur, Rajasthan.
   - Ref: Kolte, S. J. (1985). "Diseases of Annual Edible Oilseed Crops: Rapeseed-Mustard."
     Optimal development: Temp 12-25°C, RH >= 75%, >=2 humid days with intermittent sunshine/fog.
3. Potato (Late Blight - Phytophthora infestans):
   - ICAR - Central Potato Research Institute (CPRI), Shimla.
   - Ref: JHULSACAST Computerized Forecast Model (Bhattacharyya et al., 2002).
     Optimal development: 7-day moving temp 10-22°C, RH >= 80%, >=3 consecutive humid/foggy days, rain >= 5mm.
4. Tomato (Early & Late Blights, Leaf Spot):
   - ICAR - Indian Institute of Horticultural Research (IIHR), Bengaluru & TNAU Agritech Portal.
     Optimal development: Temp 15-28°C, RH >= 75%, >=2 humid days, rainfall >= 5mm during vegetative/fruiting.
5. Cotton (Bacterial Blight - Xanthomonas):
   - ICAR - Central Institute for Cotton Research (CICR), Nagpur.
     Optimal development: Temp 25-35°C, RH >= 65%, rainfall >= 10mm during vegetative and squaring stages.
6. Rice (Blast - Magnaporthe oryzae, Brown Spot):
   - ICAR - National Rice Research Institute (NRRI), Cuttack.
     Optimal development: Temp 20-30°C, RH >= 80%, >=3 humid days, rainfall >= 10mm in tillering/panicle stages.
"""

CROPS = {"wheat": 0, "mustard": 1, "potato": 2, "tomato": 3, "cotton": 4, "rice": 5}
STAGES = {"early": 0, "vegetative": 1, "flowering": 2, "maturity": 3}
FEATURES = ["temp_avg3", "hum_avg3", "rain_sum7", "humid_days", "crop_id", "stage_id"]
HUMID_DAY_THRESHOLD = 80  # % relative humidity that counts as a "humid day" (ICAR standard)

# t = favourable mean-temperature range (C), h = min mean humidity (%),
# hd = min humid days in last 7, rain = min rain in last 7 days (mm),
# stages = growth stages most susceptible (0:early, 1:vegetative, 2:flowering, 3:maturity)
# season = (start_month [1-12], length_in_months)
RULES = {
    "wheat": dict(
        t=(8, 20), h=70, hd=2, rain=3, stages={1, 2}, season=(11, 5),
        disease="yellow/brown rust (Puccinia spp.)",
        citation="ICAR-IIWBR Karnal Rust Advisory Model"
    ),
    "mustard": dict(
        t=(12, 25), h=75, hd=2, rain=3, stages={1, 2}, season=(10, 5),
        disease="Alternaria blight / white rust",
        citation="ICAR-DRMR Bharatpur Weather Risk Model"
    ),
    "potato": dict(
        t=(10, 22), h=80, hd=3, rain=5, stages={1, 2}, season=(10, 5),
        disease="late blight (Phytophthora infestans)",
        citation="ICAR-CPRI Shimla JHULSACAST Rules"
    ),
    "tomato": dict(
        t=(15, 28), h=75, hd=2, rain=5, stages={1, 2, 3}, season=(10, 6),
        disease="blights / bacterial leaf spot",
        citation="ICAR-IIHR Bengaluru Horticultural Advisory"
    ),
    "cotton": dict(
        t=(25, 35), h=65, hd=2, rain=10, stages={1, 2}, season=(6, 6),
        disease="bacterial blight / leaf spot",
        citation="ICAR-CICR Nagpur Epidemiological Matrix"
    ),
    "rice": dict(
        t=(20, 30), h=80, hd=3, rain=10, stages={1, 2}, season=(6, 5),
        disease="blast / brown spot",
        citation="ICAR-NRRI Cuttack Blast Forecasting Guidelines"
    ),
}
ID2CROP = {v: k for k, v in CROPS.items()}
ID2STAGE = {v: k for k, v in STAGES.items()}


def conditions(crop, temp3, hum3, rain7, humid_days, stage):
    """
    Returns a list of triggered risk conditions based on ICAR epidemiological parameters.
    """
    if crop not in RULES:
        return []
    r = RULES[crop]
    c = []
    if r["t"][0] <= temp3 <= r["t"][1]:
        c.append("temp_ok")
    if hum3 >= r["h"]:
        c.append("humid")
    if humid_days >= r["hd"]:
        c.append("wet_days")
    if rain7 >= r["rain"]:
        c.append("rain")
    if stage in r["stages"]:
        c.append("stage")
    return c


def rule_risk(crop, temp3, hum3, rain7, humid_days, stage):
    """
    Agronomic risk evaluation rule engine.
    Returns: 0 = Low, 1 = Medium, 2 = High
    - High (2): Critical temperature AND high humidity satisfied along with susceptible stage and moisture.
    - Medium (1): Key environmental triggers present but one dampening factor (e.g., lower rain or intermediate stage).
    - Low (0): Unfavourable climatic regime for pathogen sporulation/germination.
    """
    c = conditions(crop, temp3, hum3, rain7, humid_days, stage)
    n = len(c)
    if "temp_ok" in c and "humid" in c and n >= 4:
        return 2
    if "temp_ok" in c and "humid" in c and n >= 3:
        return 1
    if n >= 4:
        return 1
    return 0
