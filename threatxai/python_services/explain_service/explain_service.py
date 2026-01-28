from fastapi import FastAPI
from pydantic import BaseModel
import joblib, json, numpy as np
import uvicorn
import pandas as pd
import shap
import os

# Use absolute path to artifacts
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(base_dir, "artifacts")
model = joblib.load(os.path.join(ART, "xgb_model.joblib"))
scaler = joblib.load(os.path.join(ART, "scaler.joblib"))
le_map = joblib.load(os.path.join(ART, "label_encoders.joblib"))
with open(os.path.join(ART, "feature_order.json")) as f:
    FEATURE_ORDER = json.load(f)

explainer = shap.TreeExplainer(model)

app = FastAPI()

class Req(BaseModel):
    data: dict
    top_k: int = 8

def prepare_row(data):
    # Ensure all features are present, fill missing with 0
    full_data = {f: data.get(f, 0) for f in FEATURE_ORDER}
    row = pd.DataFrame([full_data], columns=FEATURE_ORDER)
    
    # Apply label encoding to categorical columns
    for c, le in (le_map.items() if isinstance(le_map, dict) else []):
        if c in row.columns and row[c].notna().all():
            try:
                row[c] = le.transform(row[c].astype(str))
            except:
                row[c] = 0  # Use default for unknown labels
    
    # Scale numeric columns
    num_cols = row.select_dtypes(include=['number']).columns.tolist()
    if len(num_cols) > 0:
        row[num_cols] = scaler.transform(row[num_cols])
    return row

@app.post("/explain")
def explain(req: Req):
    row = prepare_row(req.data)
    shap_vals = explainer.shap_values(row)
    shap_arr = np.array(shap_vals)[0]
    feat_shap = list(zip(FEATURE_ORDER, shap_arr.tolist()))
    feat_shap_sorted = sorted(feat_shap, key=lambda x: abs(x[1]), reverse=True)[:req.top_k]
    out = [{"feature": f, "shap": float(s)} for f, s in feat_shap_sorted]
    return {"top_shap": out}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8700)
