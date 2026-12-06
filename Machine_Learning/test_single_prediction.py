import pandas as pd
import joblib

# Load saved model and label encoder
model = joblib.load("zone_classifier_model.pkl")
label_encoder = joblib.load("zone_label_encoder.pkl")

# Same feature columns used during training
feature_cols = [
    "rssi_mean",
    "rssi_min",
    "rssi_max",
    "rssi_std",
    "rssi_variance",
    "rssi_range",
    "snr_mean",
    "snr_min",
    "snr_max",
    "snr_std",
    "snr_variance",
    "snr_range",
    "window_pdr_percent",
    "packet_loss_burst",
    "window_missed_packets"
]

# Example test data
test_sample = {
    "rssi_mean": -110.0,
    "rssi_min": -111.0,
    "rssi_max": -109.0,
    "rssi_std": 0.707,
    "rssi_variance": 0.5,
    "rssi_range": 2.0,

    "snr_mean": 2.45,
    "snr_min": 1.5,
    "snr_max": 3.5,
    "snr_std": 0.798,
    "snr_variance": 0.637,
    "snr_range": 2,

    "window_pdr_percent": 95.43,
    "packet_loss_burst": 0,
    "window_missed_packets": 0
}

# Convert dictionary to DataFrame
test_df = pd.DataFrame([test_sample])

# Predict encoded class
pred_encoded = model.predict(test_df[feature_cols])

# Convert encoded class back to label
pred_label = label_encoder.inverse_transform(pred_encoded)

print("Predicted Zone:", pred_label[0])

# Optional: prediction probabilities
probabilities = model.predict_proba(test_df[feature_cols])[0]

print("\nPrediction Probabilities:")
for label, prob in zip(label_encoder.classes_, probabilities):
    print(f"{label}: {prob * 100:.2f}%")

actual_label = "FAR"

print("\nActual Zone:", actual_label)

if pred_label[0] == actual_label:
    print("Prediction is CORRECT")
else:
    print("Prediction is WRONG")
    print("Actual:", actual_label)
    print("Predicted:", pred_label[0])