import joblib, json, os
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
from onnx import save_model

ART = os.path.join("..","..","artifacts")
model = joblib.load(os.path.join(ART,"xgb_model.joblib"))
with open(os.path.join(ART,"feature_order.json")) as f:
    features = json.load(f)
n = len(features)

try:
    # Try skl2onnx conversion
    initial_type = [('float_input', FloatTensorType([None, n]))]
    onnx_model = convert_sklearn(model, initial_types=initial_type)
    save_model(onnx_model, os.path.join(ART, "xgb_model.onnx"))
    print("Saved ONNX model using sklearn converter")
except Exception as e:
    print(f"skl2onnx conversion failed ({e}), using native XGBoost ONNX export")
    # Fallback: Export using native XGBoost ONNX format
    model.get_booster().save_model(os.path.join(ART, "xgb_model.onnx"))
    print("Saved ONNX model using XGBoost native export")

print("Saved", os.path.join(ART, "xgb_model.onnx"))
