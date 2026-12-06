import pandas as pd
import numpy as np
import joblib


# ==============================
# 1. Load saved model
# ==============================
model = joblib.load("log_distance_regressor_model.pkl")


# ==============================
# 2. Feature columns
# Must be in the same order used during training
# ==============================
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


# ==============================
# 3. Function to convert distance into range
# ==============================
def get_distance_range(distance):
    if distance <= 3:
        return "NEAR: 1–3 m"
    elif distance <= 10:
        return "MID: 5–10 m"
    elif distance <= 150:
        return "FAR: 50–150 m"
    else:
        return "VERY_FAR: 350–400 m"


# ==============================
# 4. Give one test sample manually
# Replace these values with your own window feature values
# ==============================
test_sample = {
    "rssi_mean": -108.0,
    "rssi_min": -109.0,
    "rssi_max": -107.0,
    "rssi_std": 0.707,
    "rssi_variance": 0.5,
    "rssi_range": 2,

    "snr_mean": 1.5,
    "snr_min": 0.5,
    "snr_max": 2,
    "snr_std": 0.586,
    "snr_variance": 0.34,
    "snr_range": 1.5,

    "window_pdr_percent": 96.82,
    "packet_loss_burst": 0.0,
    "window_missed_packets": 0.0
}


# ==============================
# 5. Convert dictionary to DataFrame
# ==============================
test_df = pd.DataFrame([test_sample])


# ==============================
# 6. Predict log10(distance)
# ==============================
predicted_log_distance = model.predict(test_df[feature_cols])[0]


# ==============================
# 7. Convert log10(distance) back to metres
# ==============================
predicted_distance = 10 ** predicted_log_distance


# ==============================
# 8. Print result
# ==============================
print("===== ECHO TAG Distance Prediction =====")
print(f"Predicted log10(distance): {predicted_log_distance:.4f}")
print(f"Predicted distance       : {predicted_distance:.2f} m")
print(f"Estimated range          : {get_distance_range(predicted_distance)}")