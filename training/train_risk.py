"""Train the early-warning model.  python training/train_risk.py"""
import os, sys, joblib, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from risk_rules import FEATURES

df = pd.read_csv("data/risk_dataset.csv", parse_dates=["date"])
# split by YEAR so the test set is genuinely unseen weather (more honest than a random split)
train, test = df[df.date.dt.year < 2023], df[df.date.dt.year >= 2023]
rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, class_weight="balanced", random_state=42, n_jobs=-1)
rf.fit(train[FEATURES], train.risk)
pred = rf.predict(test[FEATURES])
print(classification_report(test.risk, pred, zero_division=0))
print(confusion_matrix(test.risk, pred))
os.makedirs("models", exist_ok=True)
joblib.dump(rf, "models/risk_model.joblib")
pd.Series(rf.feature_importances_, FEATURES).sort_values().plot.barh(title="Risk model feature importance")
plt.tight_layout(); plt.savefig("models/risk_feature_importance.png", dpi=150)
print("Saved models/risk_model.joblib")
