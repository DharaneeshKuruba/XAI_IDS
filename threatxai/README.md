ThreatXAI - XGBoost IDS with SHAP explainability (scaffold)

Structure:
- data/: place CIC-IDS2017 CSV here (CIC-IDS2017.csv)
- artifacts/: produced model artifacts after training
- python_services/train/: training & export scripts
- python_services/explain_service/: Python SHAP explain service (FastAPI)
- python_services/flow_agent/: live capture agent (Scapy) that POSTS flows to Rust server
- rust_server/: Rust ONNX inference server (Actix-web)
- tauri_frontend/: minimal React app to call the Rust server and display SHAP

Quick start (Linux/macOS):
1. Create Python venv and install dependencies:
   python -m venv venv
   source venv/bin/activate
   pip install -r python_services/train/requirements.txt
2. Place CIC-IDS2017 CSV at data/CIC-IDS2017.csv
3. Train and export ONNX:
   python python_services/train/train_xgb.py
   python python_services/train/export_onnx.py
4. Start SHAP explain service:
   uvicorn python_services.explain_service.explain_service:app --host 127.0.0.1 --port 8700
5. Build and run Rust server:
   cd rust_server
   cargo build --release
   ./target/release/rust_server
6. (Optional) run flow agent as root to send live flows:
   sudo python python_services/flow_agent/flow_agent.py
7. Start frontend:
   cd tauri_frontend
   npm install
   npm start

Note:
- This scaffold provides working core scripts. The React/Tauri frontend is minimal and intended to run in dev mode.
- You must adjust feature mapping in flow_agent.py to match the exact features used for training.
- See individual files in python_services/train for training hyperparams and model behavior.
