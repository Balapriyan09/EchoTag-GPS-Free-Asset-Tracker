import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ==============================
# 1. Load dataset
# ==============================
df = pd.read_csv("master_dataset.csv")

print("Dataset shape:", df.shape)
print(df.head())


# ==============================
# 2. Select input features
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

target_col = "distance_m"


# ==============================
# 3. Clean dataset
# ==============================
df = df.dropna(subset=feature_cols + [target_col])

X = df[feature_cols]
y = df[target_col]


# ==============================
# 4. Train-test split
# ==============================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    shuffle=True
)


# ==============================
# 5. Create regression model
# ==============================
model = RandomForestRegressor(
    n_estimators=500,
    random_state=42
)


# ==============================
# 6. Train model
# ==============================
model.fit(X_train, y_train)


# ==============================
# 7. Predict test samples
# ==============================
y_pred = model.predict(X_test)


# ==============================
# 8. Evaluate model
# ==============================
mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print("\nMean Absolute Error:", mae)
print("RMSE:", rmse)
print("R2 Score:", r2)


# ==============================
# 9. Show sample predictions
# ==============================
result_df = pd.DataFrame({
    "actual_distance": y_test.values,
    "predicted_distance": y_pred,
    "error": abs(y_test.values - y_pred)
})

print("\nSample Predictions:")
print(result_df.head(20))


# ==============================
# 10. Cross-validation using MAE
# ==============================
cv_scores = cross_val_score(
    model,
    X,
    y,
    cv=5,
    scoring="neg_mean_absolute_error"
)

cv_mae_scores = -cv_scores

print("\n5-Fold CV MAE Scores:", cv_mae_scores)
print("Mean CV MAE:", cv_mae_scores.mean())


# ==============================
# 11. Feature importance
# ==============================
importance_df = pd.DataFrame({
    "feature": feature_cols,
    "importance": model.feature_importances_
}).sort_values(by="importance", ascending=False)

print("\nFeature Importance:")
print(importance_df)


# ==============================
# 12. Save model
# ==============================
joblib.dump(model, "distance_regressor_model.pkl")

print("\nDistance regression model saved successfully.")