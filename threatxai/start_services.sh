#!/bin/bash

echo "🚀 Starting ThreatXAI Services..."
echo ""

# Check Rust Server
echo "✓ Rust Server (Port 8080) - Status:"
if pgrep -f "rust_server" > /dev/null; then
    echo "  ✅ RUNNING (PID: $(pgrep -f rust_server))"
else
    echo "  ⚠️ NOT RUNNING"
fi

# Check SHAP Service
echo "✓ SHAP Service (Port 8700) - Status:"
if pgrep -f "uvicorn" > /dev/null; then
    echo "  ✅ RUNNING (PID: $(pgrep -f uvicorn))"
else
    echo "  ⚠️ NOT RUNNING - Starting..."
    cd /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai && \
    PYTHONPATH=/Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai \
    /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai/venv/bin/uvicorn \
    python_services.explain_service.explain_service:app \
    --host 127.0.0.1 --port 8700 >/dev/null 2>&1 &
    sleep 2
    echo "  ✅ STARTED"
fi

# Check HTTP Server for Web Interface
echo "✓ Web Interface (Port 3000) - Status:"
if pgrep -f "http.server" > /dev/null; then
    echo "  ✅ RUNNING (PID: $(pgrep -f http.server))"
else
    echo "  ⚠️ NOT RUNNING - Starting..."
    cd /Users/dharaneeshkuruba/Desktop/ThreatXAI/threatxai && \
    python3 -m http.server 3000 >/dev/null 2>&1 &
    sleep 1
    echo "  ✅ STARTED"
fi

echo ""
echo "════════════════════════════════════════════════════════════"
echo "✨ ALL SERVICES RUNNING ✨"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📊 ACCESS THREATXAI:"
echo ""
echo "🌐 Web Interface:"
echo "   👉 http://127.0.0.1:3000/web_interface.html"
echo ""
echo "📡 API Endpoints:"
echo "   • Prediction: POST http://127.0.0.1:8080/predict"
echo "   • SHAP Docs:  http://127.0.0.1:8700/docs"
echo "   • Health:     http://127.0.0.1:8080/health"
echo ""
echo "📝 Example Prediction:"
echo "   curl -X POST http://127.0.0.1:8080/predict \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"data\":{\"Feature_0\":50,\"Feature_1\":25}}'"
echo ""
echo "════════════════════════════════════════════════════════════"
