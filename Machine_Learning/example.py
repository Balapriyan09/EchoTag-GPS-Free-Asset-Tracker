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

target_col = "zone_label"

# Remove rows with missing values
df = df.dropna(subset=feature_cols + [target_col])

X = df[feature_cols]
y = df[target_col]


# ==============================
# 3. Encode labels
# ==============================
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print("Classes:", list(label_encoder.classes_))


# ==============================
# 4. Train-test split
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
# 5. Train Random Forest Classifier
# ==============================
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    random_state=42,
    class_weight="balanced"
)

model.fit(X_train, y_train)


# ==============================
# 6. Test model
# ==============================
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print("\nAccuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=label_encoder.classes_
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# ==============================
# 7. Cross-validation
# ==============================
cv_scores = cross_val_score(model, X, y_encoded, cv=5)
print("\n5-Fold CV Scores:", cv_scores)
print("Mean CV Accuracy:", cv_scores.mean())


# ==============================
# 8. Feature importance
# ==============================
importance_df = pd.DataFrame({
    "feature": feature_cols,
    "importance": model.feature_importances_
}).sort_values(by="importance", ascending=False)

print("\nFeature Importance:")
print(importance_df)


# ==============================
# 9. Save model
# ==============================
joblib.dump(model, "zone_classifier_model.pkl")
joblib.dump(label_encoder, "zone_label_encoder.pkl")

print("\nModel saved successfully.")