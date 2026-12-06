import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay


# =========================================================
# 1. Load dataset
# =========================================================
df = pd.read_csv("master_dataset.csv")

print("Dataset shape:", df.shape)
print(df.head())


# =========================================================
# 2. Feature columns for Zone Classifier
#    This must match your zone classifier training features
# =========================================================
zone_feature_cols = [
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


# =========================================================
# 3. Feature columns for Distance Regressor
#    Same as your log-distance regression training features
# =========================================================
distance_feature_cols = [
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


# =========================================================
# 4. Feature columns for Obstacle Classifier
#    This must match your latest obstacle classifier training
# =========================================================
obstacle_feature_cols = [
    "rssi_std",
    "rssi_variance",
    "rssi_range",

    "snr_mean",
    "snr_std",
    "snr_variance",
    "snr_range",

    "window_pdr_percent",
    "packet_loss_burst",
    "window_missed_packets"
]


# =========================================================
# 5. Zone Classifier Confusion Matrix
# =========================================================
zone_model = joblib.load("zone_classifier_model.pkl")
zone_encoder = joblib.load("zone_label_encoder.pkl")

df_zone = df.dropna(subset=zone_feature_cols + ["zone_label"])

X_zone = df_zone[zone_feature_cols]
y_zone = df_zone["zone_label"]

# Convert text labels to encoded labels using saved encoder
y_zone_encoded = zone_encoder.transform(y_zone)

X_train_z, X_test_z, y_train_z, y_test_z = train_test_split(
    X_zone,
    y_zone_encoded,
    test_size=0.2,
    random_state=42,
    shuffle=True,
    stratify=y_zone_encoded
)

y_zone_pred = zone_model.predict(X_test_z)

cm_zone = confusion_matrix(y_test_z, y_zone_pred)

disp_zone = ConfusionMatrixDisplay(
    confusion_matrix=cm_zone,
    display_labels=zone_encoder.classes_
)

disp_zone.plot(values_format="d")
plt.title("Zone Classifier Confusion Matrix")
plt.xlabel("Predicted Zone")
plt.ylabel("Actual Zone")
plt.tight_layout()
plt.savefig("zone_confusion_matrix.png", dpi=300)
plt.show()


# =========================================================
# 6. Obstacle Classifier Confusion Matrix
# =========================================================
obstacle_model = joblib.load("obstacle_classifier_model.pkl")
obstacle_encoder = joblib.load("obstacle_label_encoder.pkl")

df_obs = df.dropna(subset=obstacle_feature_cols + ["obstacle_present"])

X_obs = df_obs[obstacle_feature_cols]
y_obs = df_obs["obstacle_present"]

# Convert YES/NO labels to encoded labels using saved encoder
y_obs_encoded = obstacle_encoder.transform(y_obs)

X_train_o, X_test_o, y_train_o, y_test_o = train_test_split(
    X_obs,
    y_obs_encoded,
    test_size=0.2,
    random_state=42,
    shuffle=True,
    stratify=y_obs_encoded
)

y_obs_pred = obstacle_model.predict(X_test_o)

cm_obs = confusion_matrix(y_obs_test := y_test_o, y_pred := y_obs_pred)

disp_obs = ConfusionMatrixDisplay(
    confusion_matrix=cm_obs,
    display_labels=obstacle_encoder.classes_
)

disp_obs.plot(values_format="d")
plt.title("Obstacle Classifier Confusion Matrix")
plt.xlabel("Predicted Obstacle")
plt.ylabel("Actual Obstacle")
plt.tight_layout()
plt.savefig("obstacle_confusion_matrix.png", dpi=300)
plt.show()


# =========================================================
# 7. Distance Regression: Actual vs Predicted
# =========================================================
distance_model = joblib.load("log_distance_regressor_model.pkl")

df_dist = df.dropna(subset=distance_feature_cols + ["distance_m"])

X_dist = df_dist[distance_feature_cols]

# The model was trained on log10(distance)
y_distance_log = np.log10(df_dist["distance_m"])

X_train_d, X_test_d, y_train_d, y_test_d = train_test_split(
    X_dist,
    y_distance_log,
    test_size=0.2,
    random_state=42,
    shuffle=True
)

# Predict log10(distance)
y_pred_log = distance_model.predict(X_test_d)

# Convert log10(distance) back to metres
actual_distance = 10 ** y_test_d
predicted_distance = 10 ** y_pred_log

# Error in metres
error = np.abs(actual_distance.values - predicted_distance)


# =========================================================
# 8. Plot: Actual Distance vs Predicted Distance
# =========================================================
plt.figure(figsize=(7, 6))

plt.scatter(actual_distance, predicted_distance, alpha=0.7)

# Ideal line: predicted = actual
min_val = min(actual_distance.min(), predicted_distance.min())
max_val = max(actual_distance.max(), predicted_distance.max())

plt.plot(
    [min_val, max_val],
    [min_val, max_val],
    linestyle="--"
)

plt.xlabel("Actual Distance (m)")
plt.ylabel("Predicted Distance (m)")
plt.title("Actual vs Predicted Distance")
plt.grid(True)
plt.tight_layout()
plt.savefig("actual_vs_predicted_distance.png", dpi=300)
plt.show()


# =========================================================
# 9. Plot: Regression Error vs Actual Distance
# =========================================================
plt.figure(figsize=(7, 6))

plt.scatter(actual_distance, error, alpha=0.7)

plt.xlabel("Actual Distance (m)")
plt.ylabel("Absolute Error (m)")
plt.title("Regression Error vs Actual Distance")
plt.grid(True)
plt.tight_layout()
plt.savefig("regression_error_vs_actual_distance.png", dpi=300)
plt.show()


# =========================================================
# 10. Save distance prediction result as CSV
# =========================================================
distance_result_df = pd.DataFrame({
    "actual_distance": actual_distance.values,
    "predicted_distance": predicted_distance,
    "absolute_error": error
})

distance_result_df.to_csv("distance_plot_prediction_results.csv", index=False)


print("\nPlots saved successfully:")
print("1. zone_confusion_matrix.png")
print("2. obstacle_confusion_matrix.png")
print("3. actual_vs_predicted_distance.png")
print("4. regression_error_vs_actual_distance.png")
print("\nDistance prediction values saved as:")
print("distance_plot_prediction_results.csv")