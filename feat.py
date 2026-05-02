import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
import numpy as np

df = pd.read_csv("pcod_dataset.csv")
df.columns = df.columns.str.strip().str.lower()
df = df.rename(columns={
    "cycle length": "cycle_length", "weight gain": "weight_gain",
    "hair growth": "hair_growth", "skin darkening": "skin_darkening",
    "hair loss": "hair_loss", "fast food": "fast_food",
    "reg.exercise": "exercise"
})
df["bmi"] = df["weight"] / ((df["height"] / 100) ** 2)

features = [
    "age", "height", "weight", "bmi",
    "cycle", "cycle_length", "weight_gain",
    "hair_growth", "skin_darkening", "hair_loss",
    "pimples", "fast_food", "exercise"
]

X = df[features]
y = df["pcod"]
X = SimpleImputer(strategy="median").fit_transform(X)

rf = RandomForestClassifier(random_state=42)
rf.fit(X, y)

importances = rf.feature_importances_
for name, importance in sorted(zip(features, importances), key=lambda x: x[1], reverse=True):
    print(f"{name}: {importance:.4f}")
