import pandas as pd
import joblib

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder


# ==============================
# 1. Load dataset
# ==============================
df = pd.read_csv("master_dataset.csv")

print("Dataset shape:", df.shape)
print(df.head())


# ==============================
# 2. Input RF features
# ==============================
feature_cols = [
    # "rssi_mean",
    # "rssi_min",
    # "rssi_max",
    "rssi_std",
    "rssi_variance",
    "rssi_range",
     "snr_mean",
    # "snr_min",
    # "snr_max",
    "snr_std",
    "snr_variance",
    "snr_range",
    "window_pdr_percent",
    "packet_loss_burst",
    "window_missed_packets"
]

target_col = "obstacle_present"


# ==============================
# 3. Clean dataset
# ==============================
df = df.dropna(subset=feature_cols + [target_col])

X = df[feature_cols]
y = df[target_col]


# ==============================
# 4. Encode YES / NO labels
# ==============================
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print("Obstacle Classes:", list(label_encoder.classes_))


# ==============================
# 5. Train-test split
# ==============================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y_encoded,
    test_size=0.2,
    random_state=42,
    shuffle=True,
    stratify=y_encoded
)


# ==============================
# 6. Train Random Forest obstacle classifier
# ==============================
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)


# ==============================
# 7. Evaluate
# ==============================
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print("\nObstacle Detection Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=label_encoder.classes_
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# ==============================
# 8. Cross-validation
# ==============================
cv_scores = cross_val_score(model, X, y_encoded, cv=5)
print("\n5-Fold CV Scores:", cv_scores)
print("Mean CV Accuracy:", cv_scores.mean())


# ==============================
# 9. Feature importance
# ==============================
importance_df = pd.DataFrame({
    "feature": feature_cols,
    "importance": model.feature_importances_
}).sort_values(by="importance", ascending=False)

print("\nFeature Importance:")
print(importance_df)


# ==============================
# 10. Save model
# ==============================
joblib.dump(model, "obstacle_classifier_model.pkl")
joblib.dump(label_encoder, "obstacle_label_encoder.pkl")

print("\nObstacle classifier saved successfully.")