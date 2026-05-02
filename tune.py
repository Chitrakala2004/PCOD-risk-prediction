import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, GradientBoostingClassifier, StackingClassifier
from xgboost import XGBClassifier
from imblearn.pipeline import Pipeline
from imblearn.over_sampling import SMOTE
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression

df = pd.read_csv('pcod_dataset.csv')
df.columns = df.columns.str.strip().str.lower()
df = df.rename(columns={
    'cycle length': 'cycle_length', 
    'weight gain': 'weight_gain', 
    'hair growth': 'hair_growth', 
    'skin darkening': 'skin_darkening', 
    'hair loss': 'hair_loss', 
    'fast food': 'fast_food', 
    'reg.exercise': 'exercise'
})

for col in df.select_dtypes(include='object').columns:
    df[col] = pd.to_numeric(df[col], errors='coerce')

if 'bmi' not in df.columns or df['bmi'].isna().any():
    df['bmi'] = df['weight'] / ((df['height'] / 100) ** 2)

if 'cycle' in df.columns:
    df['cycle'] = df['cycle'].apply(lambda x: 0 if x == 2 else 1)

features_to_keep = [
    "age", "height", "weight", "bmi",
    "cycle", "cycle_length", "weight_gain",
    "hair_growth", "skin_darkening", "hair_loss",
    "pimples", "fast_food", "exercise"
]

X = df[features_to_keep]
y = df['pcod']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print("Original Data Size:", df.shape)
print("X_train Size:", X_train.shape, "y_train = 1 distribution:", sum(y_train==1)/len(y_train))

models = {
    'RF (Default)': RandomForestClassifier(random_state=42),
    'RF (Tuned)': RandomForestClassifier(random_state=42, n_estimators=100, max_depth=7, min_samples_split=5, class_weight='balanced'),
    'GB': GradientBoostingClassifier(random_state=42, n_estimators=100, learning_rate=0.1, max_depth=3),
    'XGB (Default)': XGBClassifier(random_state=42, eval_metric='logloss'),
    'XGB (Tuned)': XGBClassifier(random_state=42, eval_metric='logloss', max_depth=4, learning_rate=0.05, n_estimators=100, subsample=0.8, colsample_bytree=0.8),
    'ET (Default)': ExtraTreesClassifier(random_state=42),
    'LR': LogisticRegression(random_state=42, max_iter=1000)
}

for name, model in models.items():
    p = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler()),
        ('model', model)
    ])
    p.fit(X_train, y_train)
    acc = p.score(X_test, y_test)
    print(f"No SMOTE - {name}: {acc*100:.2f}%")

    p_smote = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('smote', SMOTE(random_state=42)),
        ('scaler', StandardScaler()),
        ('model', model)
    ])
    p_smote.fit(X_train, y_train)
    acc_smote = p_smote.score(X_test, y_test)
    print(f"SMOTE    - {name}: {acc_smote*100:.2f}%")
