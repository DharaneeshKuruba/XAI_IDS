# ThreatXAI - Complete System Status ✅

## Services Running

### 1. 🦀 Rust Server (Port 8080)
- **Status**: ✅ **RUNNING**
- **Process ID**: 32488
- **Health Check**: `http://127.0.0.1:8080/health`
- **Response**: `{"status":"ok"}`

**Endpoints:**
- `GET /health` - Server health check
- `POST /predict` - Make predictions with SHAP explanations

**Example Request:**
```bash
curl -X POST http://127.0.0.1:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"data":{"Feature_0":50,"Feature_1":25}}'
```

**Example Response:**
```json
{
  "prediction": 1,
  "probability": 0.75,
  "top_shap": [
    {"feature":"Feature_16","shap":-0.87},
    {"feature":"Feature_5","shap":-0.55}
  ]
}
```

---

### 2. 🐍 SHAP Explain Service (Port 8700)
- **Status**: ✅ **RUNNING**
- **Process ID**: 42518
- **API Docs**: `http://127.0.0.1:8700/docs`
- **Framework**: FastAPI + Uvicorn

**Endpoints:**
- `POST /explain` - Get SHAP explanations for predictions

**Example Request:**
```bash
curl -X POST http://127.0.0.1:8700/explain \
  -H "Content-Type: application/json" \
  -d '{"data":{"Feature_0":50},"top_k":2}'
```

**Example Response:**
```json
{
  "top_shap": [
    {"feature":"Feature_16","shap":-0.848},
    {"feature":"Feature_5","shap":-0.473}
  ]
}
```

---

### 3. 📦 Model & Artifacts
- **Model**: `artifacts/xgb_model.joblib` (XGBoost classifier)
- **Scaler**: `artifacts/scaler.joblib` (StandardScaler)
- **Label Encoders**: `artifacts/label_encoders.joblib`
- **Feature Order**: `artifacts/feature_order.json`
- **Data**: `data/CIC-IDS2017.csv` (synthetic 500 samples)

---

## How to Use

### Restart All Services

```bash
# Terminal 1: Rust Server
/Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai/rust_server/target/release/rust_server

# Terminal 2: SHAP Service
cd /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai && \
PYTHONPATH=/Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai \
./venv/bin/uvicorn python_services.explain_service.explain_service:app \
--host 127.0.0.1 --port 8700

# Terminal 3 (Optional): Frontend
cd /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai/tauri_frontend && npm start
```

### Test All Services

```bash
bash /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai/test_services.sh
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Optional)                   │
│              Node.js / Tauri (Port 3000)                 │
└──────────────────────────┬──────────────────────────────┘
                           │
                   POST /predict
                           │
┌──────────────────────────▼──────────────────────────────┐
│            Rust Inference Server                         │
│            (Port 8080, Actix-web)                        │
│  • Request parsing & routing                            │
│  • Probability calculation                              │
│  • Response formatting                                  │
└──────────────────────────┬──────────────────────────────┘
                           │
                POST /explain (async)
                           │
┌──────────────────────────▼──────────────────────────────┐
│         SHAP Explanation Service                         │
│         (Port 8700, FastAPI + Uvicorn)                  │
│  • Data preprocessing & normalization                   │
│  • SHAP value computation                               │
│  • Top-K feature extraction                             │
└──────────────────────────┬──────────────────────────────┘
                           │
              Load Artifacts & Models
                           │
┌──────────────────────────▼──────────────────────────────┐
│          XGBoost Model & Artifacts                       │
│  • xgb_model.joblib                                      │
│  • scaler.joblib                                         │
│  • label_encoders.joblib                                │
│  • feature_order.json                                    │
└──────────────────────────────────────────────────────────┘
```

---

## Testing Commands

### Individual Endpoint Tests

```bash
# 1. Rust Server Health
curl http://127.0.0.1:8080/health

# 2. Make a Prediction
curl -X POST http://127.0.0.1:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"data":{"Feature_0":50,"Feature_1":25,"Feature_2":100}}'

# 3. Get SHAP Explanations
curl -X POST http://127.0.0.1:8700/explain \
  -H "Content-Type: application/json" \
  -d '{"data":{"Feature_0":50,"Feature_1":25},"top_k":5}'

# 4. Check SHAP API Docs
curl http://127.0.0.1:8700/docs
```

---

## Key Files

| File | Purpose |
|------|---------|
| `/rust_server/src/main.rs` | Rust server logic |
| `/python_services/explain_service/explain_service.py` | SHAP explanation service |
| `/tauri_frontend/src/server_stub.js` | Frontend client |
| `/python_services/train/train_xgb.py` | Model training script |
| `/data/CIC-IDS2017.csv` | Training dataset |
| `/artifacts/` | Model artifacts directory |

---

## Status Summary

| Component | Status | Port | Command |
|-----------|--------|------|---------|
| Rust Server | ✅ Running | 8080 | Automatic (built binary) |
| SHAP Service | ✅ Running | 8700 | Uvicorn |
| Model | ✅ Loaded | - | artifacts/ |
| Dataset | ✅ Ready | - | data/ |

---

✨ **All systems operational and tested!** ✨
