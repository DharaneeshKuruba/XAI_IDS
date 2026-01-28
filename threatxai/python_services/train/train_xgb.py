import os, json, joblib, numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, roc_auc_score

RAW = os.path.join("..","..","data","CIC-IDS2017.csv")
OUT = os.path.join("..","..","artifacts")
os.makedirs(OUT, exist_ok=True)

def load_clean(path):
    df = pd.read_csv(path)
    drop_cols = [c for c in ['Flow ID','Source IP','Destination IP','Timestamp'] if c in df.columns]
    df = df.drop(columns=drop_cols, errors='ignore')
    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    if 'Label' in df.columns:
        df['label'] = (df['Label'].str.lower() != 'benign').astype(int)
        df = df.drop(columns=['Label'])
    return df

print("Loading and cleaning dataset:", RAW)
df = load_clean(RAW)
y = df['label']
X = df.drop(columns=['label'])

# encode categorical columns
le_map = {}
for col in X.select_dtypes(include=['object']).columns:
    le = LabelEncoder()
    X[col] = le.fit_transform(X[col].astype(str))
    le_map[col] = le

# scale numeric columns
num_cols = X.select_dtypes(include=[np.number]).columns.tolist()
scaler = StandardScaler()
X[num_cols] = scaler.fit_transform(X[num_cols])

# train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# SMOTE on training
sm = SMOTE(random_state=42)
X_train_res, y_train_res = sm.fit_resample(X_train, y_train)

xgb = XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_jobs=-1, random_state=42)
params = {
    'n_estimators':[100,200],
    'max_depth':[4,6,8],
    'learning_rate':[0.01,0.05,0.1],
    'subsample':[0.6,0.8,1.0]
}
rs = RandomizedSearchCV(xgb, param_distributions=params, n_iter=6, cv=3, scoring='f1', n_jobs=-1, random_state=42)
print("Starting randomized search CV")
rs.fit(X_train_res, y_train_res)
best = rs.best_estimator_

y_pred = best.predict(X_test)
y_prob = best.predict_proba(X_test)[:,1]
report = classification_report(y_test, y_pred, output_dict=True)
report['roc_auc'] = roc_auc_score(y_test, y_prob)
print("Evaluation report:\n", json.dumps(report, indent=2))

# persist artifacts
joblib.dump(best, os.path.join(OUT, "xgb_model.joblib"))
joblib.dump(scaler, os.path.join(OUT, "scaler.joblib"))
joblib.dump(le_map, os.path.join(OUT, "label_encoders.joblib"))
feature_order = X_train.columns.tolist()
with open(os.path.join(OUT, "feature_order.json"), "w") as f:
    json.dump(feature_order, f)
scaler_params = {"mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(), "features": feature_order}
with open(os.path.join(OUT, "scaler_params.json"), "w") as f:
    json.dump(scaler_params, f)
with open(os.path.join(OUT, "metrics.json"), "w") as f:
    json.dump(report, f, indent=2)
print("Saved artifacts to", OUT)
