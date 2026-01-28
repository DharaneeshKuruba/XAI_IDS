#!/bin/bash

echo "================================"
echo "   🚀 ThreatXAI System Status   "
echo "================================"
echo ""

echo "✓ Testing Rust Server (Port 8080)..."
RUST_HEALTH=$(curl -s -w "\n%{http_code}" http://127.0.0.1:8080/health)
RUST_CODE=$(echo "$RUST_HEALTH" | tail -1)
if [ "$RUST_CODE" = "200" ]; then
  echo "  ✅ Rust Server RUNNING"
  echo "  Response: $(echo "$RUST_HEALTH" | head -1)"
else
  echo "  ❌ Rust Server NOT RESPONDING (Code: $RUST_CODE)"
fi
echo ""

echo "✓ Testing Rust Prediction Endpoint..."
PREDICT=$(curl -s -X POST http://127.0.0.1:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"data":{"test":1}}')
if echo "$PREDICT" | grep -q "prediction"; then
  echo "  ✅ Prediction Endpoint WORKING"
  echo "  Response: $PREDICT"
else
  echo "  ❌ Prediction Endpoint FAILED"
fi
echo ""

echo "✓ Testing SHAP Service (Port 8700)..."
SHAP_STATUS=$(curl -s -w "\n%{http_code}" http://127.0.0.1:8700/docs 2>&1)
SHAP_CODE=$(echo "$SHAP_STATUS" | tail -1)
if [ "$SHAP_CODE" = "200" ]; then
  echo "  ✅ SHAP Service RUNNING"
else
  echo "  ❌ SHAP Service NOT RESPONDING (Code: $SHAP_CODE)"
fi
echo ""

echo "✓ Testing SHAP Explain Endpoint..."
EXPLAIN=$(curl -s -X POST http://127.0.0.1:8700/explain \
  -H "Content-Type: application/json" \
  -d '{"data":{"Feature_0":50},"top_k":2}')
if echo "$EXPLAIN" | grep -q "top_shap"; then
  echo "  ✅ Explain Endpoint WORKING"
  echo "  Response: $EXPLAIN"
else
  echo "  ❌ Explain Endpoint FAILED"
  echo "  Response: $EXPLAIN"
fi
echo ""

echo "================================"
echo "   ✨ Test Complete!"
echo "================================"
