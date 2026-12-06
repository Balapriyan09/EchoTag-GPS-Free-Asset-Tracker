import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


df = pd.read_csv("master_dataset.csv")

print("Dataset shape:", df.shape)
print(df.head())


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

target_col = "distance_m"

df = df.dropna(subset=feature_cols + [target_col])

X = df[feature_cols]

# Predict log10(distance), not direct distance
y = np.log10(df[target_col])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    shuffle=True
)

model = RandomForestRegressor(
    n_estimators=500,
    max_depth=12,
    random_state=42
)

model.fit(X_train, y_train)

# Predict log distance
y_pred_log = model.predict(X_test)

# Convert log distance back to metres
y_pred_distance = 10 ** y_pred_log
y_test_distance = 10 ** y_test

mae = mean_absolute_error(y_test_distance, y_pred_distance)
rmse = np.sqrt(mean_squared_error(y_test_distance, y_pred_distance))
r2 = r2_score(y_test_distance, y_pred_distance)

print("\nMAE in metres:", mae)
print("RMSE in metres:", rmse)
print("R2 Score:", r2)

result_df = pd.DataFrame({
    "actual_distance": y_test_distance.values,
    "predicted_distance": y_pred_distance,
    "error": abs(y_test_distance.values - y_pred_distance)
})

print("\nSample Predictions:")
print(result_df.head(20))


# Shuffled cross-validation
cv = KFold(n_splits=5, shuffle=True, random_state=42)

cv_scores = cross_val_score(
    model,
    X,
    y,
    cv=cv,
    scoring="neg_mean_absolute_error"
)

cv_log_mae_scores = -cv_scores

print("\n5-Fold CV MAE in log10 distance:", cv_log_mae_scores)
print("Mean CV log MAE:", cv_log_mae_scores.mean())


importance_df = pd.DataFrame({
    "feature": feature_cols,
    "importance": model.feature_importances_
}).sort_values(by="importance", ascending=False)

print("\nFeature Importance:")
print(importance_df)

joblib.dump(model, "log_distance_regressor_model.pkl")

print("\nLog-distance regression model saved successfully.")