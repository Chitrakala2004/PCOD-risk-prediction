import pickle
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, StackingClassifier
from xgboost import XGBClassifier
from imblearn.pipeline import Pipeline
from imblearn.over_sampling import SMOTE

# ---------------- LOAD AND CLEAN DATA ----------------
df = pd.read_csv("pcod_dataset.csv")
df.columns = df.columns.str.strip().str.lower()
df = df.rename(columns={
    "cycle length": "cycle_length",
    "weight gain": "weight_gain",
    "hair growth": "hair_growth",
    "skin darkening": "skin_darkening",
    "hair loss": "hair_loss",
    "fast food": "fast_food",
    "reg.exercise": "exercise"
})

# Convert any string-like numeric columns to numeric values
for col in df.select_dtypes(include="object").columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Compute BMI and drop useless identifier columns
if "bmi" not in df.columns or df["bmi"].isna().any():
    df["bmi"] = df["weight"] / ((df["height"] / 100) ** 2)

# Map cycle to 0 for Regular (was 2) and 1 for Irregular (was 4 or others)
if "cycle" in df.columns:
    df["cycle"] = df["cycle"].apply(lambda x: 0 if x == 2 else 1)

features_to_keep = [
    "age", "height", "weight", "bmi",
    "cycle", "cycle_length", "weight_gain",
    "hair_growth", "skin_darkening", "hair_loss",
    "pimples", "fast_food", "exercise"
]

X = df[features_to_keep]
y = df["pcod"]

# ---------------- SPLIT DATA ----------------
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

# ---------------- MODEL PIPELINE ----------------
stacking_model = StackingClassifier(
    estimators=[
        (
            "xgb",
            XGBClassifier(
                random_state=42,
                eval_metric="logloss",
                use_label_encoder=False,
                n_estimators=250,
                max_depth=8,
                learning_rate=0.05,
                subsample=0.85,
                colsample_bytree=0.8,
                scale_pos_weight=2,
                n_jobs=-1,
            ),
        ),
        (
            "rf",
            RandomForestClassifier(
                random_state=42,
                n_estimators=250,
                max_depth=12,
                class_weight="balanced",
                n_jobs=-1,
            ),
        ),
        (
            "et",
            ExtraTreesClassifier(
                random_state=42,
                n_estimators=250,
                max_depth=12,
                class_weight="balanced",
                n_jobs=-1,
            ),
        ),
    ],
    final_estimator=LogisticRegression(random_state=42, max_iter=2000),
    cv=5,
    stack_method="predict_proba",
    n_jobs=-1,
    passthrough=False,
)

pipeline = Pipeline(
    [
        ("imputer", SimpleImputer(strategy="median")),
        ("smote", SMOTE(random_state=42)),
        ("scaler", StandardScaler()),
        ("model", stacking_model),
    ]
)

pipeline.fit(X_train, y_train)

train_acc = pipeline.score(X_train, y_train)
test_acc = pipeline.score(X_test, y_test)

with open("pcod_model.pkl", "wb") as f:
    pickle.dump(pipeline, f)

print("Model trained successfully")
print("Total features used:", X.shape[1])
print(f"Training Accuracy: {train_acc * 100:.2f}%")
print(f"Testing Accuracy: {test_acc * 100:.2f}%")