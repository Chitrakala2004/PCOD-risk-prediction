import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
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

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler()),
    ('model', XGBClassifier(random_state=42, eval_metric="logloss"))
])

pipeline.fit(X_train, y_train)
print("XGB Train:", pipeline.score(X_train, y_train))
print("XGB Test:", pipeline.score(X_test, y_test))
