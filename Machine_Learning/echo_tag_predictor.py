import pandas as pd
import numpy as np
import joblib


# =========================================================
# 1. Load trained models
# =========================================================

zone_model = joblib.load("zone_classifier_model.pkl")
zone_encoder = joblib.load("zone_label_encoder.pkl")

obstacle_model = joblib.load("obstacle_classifier_model.pkl")
obstacle_encoder = joblib.load("obstacle_label_encoder.pkl")

distance_model = joblib.load("log_distance_regressor_model.pkl")


# =========================================================
# 2. Feature columns for each model
# =========================================================

# Zone classifier was trained using full RF feature set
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


# Distance regressor was also trained using full RF feature set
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


# Obstacle classifier was trained using instability-focused features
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
# 3. Helper functions
# =========================================================

def confidence_level(confidence_percent):
    """
    Converts numerical confidence into a readable confidence level.
    """
    if confidence_percent >= 85:
        return "HIGH"
    elif confidence_percent >= 65:
        return "MEDIUM"
    else:
        return "LOW"


def get_distance_range(distance_m):
    """
    Converts predicted numeric distance into practical range.
    This is safer than trusting exact metre-level RF distance.
    """
    if distance_m <= 3:
        return "NEAR: 1–3 m"
    elif distance_m <= 10:
        return "MID: 5–10 m"
    elif distance_m <= 150:
        return "FAR: 50–150 m"
    else:
        return "VERY_FAR: 350–400 m"


def final_rf_status(zone, obstacle, obstacle_confidence):
    """
    Combines zone + obstacle prediction into final RF status.
    """

    obstacle_conf_level = confidence_level(obstacle_confidence)

    if obstacle == "YES" and obstacle_conf_level == "LOW":
        obstacle_text = "UNCERTAIN_OBSTRUCTION"
    elif obstacle == "YES":
        obstacle_text = "OBSTRUCTED"
    else:
        obstacle_text = "CLEAR"

    if zone == "NEAR":
        if obstacle_text == "OBSTRUCTED":
            return "NEAR_OBSTRUCTED"
        return "NEAR_CLEAR"

    elif zone == "MID":
        if obstacle_text == "OBSTRUCTED":
            return "MID_OBSTRUCTED"
        return "MID_CLEAR"

    elif zone == "FAR":
        if obstacle_text == "OBSTRUCTED":
            return "FAR_OBSTRUCTED"
        elif obstacle_text == "UNCERTAIN_OBSTRUCTION":
            return "FAR_POSSIBLE_OBSTRUCTION"
        return "FAR_STABLE"

    elif zone == "VERY_FAR":
        if obstacle_text == "OBSTRUCTED":
            return "EDGE_OBSTRUCTED"
        elif obstacle_text == "UNCERTAIN_OBSTRUCTION":
            return "EDGE_UNCERTAIN"
        return "EDGE_OF_RANGE"

    else:
        return "UNKNOWN_RF_STATE"


def recommended_action(rf_status, distance_m, zone_confidence, obstacle_confidence, pdr):
    """
    Gives practical decision/action based on predicted RF state.
    """

    zone_conf_level = confidence_level(zone_confidence)
    obs_conf_level = confidence_level(obstacle_confidence)

    if zone_conf_level == "LOW":
        return "Prediction confidence is low. Collect more packets before decision."

    if rf_status in ["NEAR_CLEAR", "MID_CLEAR"]:
        return "Normal condition. Continue monitoring."

    if rf_status in ["NEAR_OBSTRUCTED", "MID_OBSTRUCTED"]:
        return "Obstacle likely but tag is still within usable range. Avoid false lost alert."

    if rf_status == "FAR_STABLE":
        return "Tag is far but link is stable. Trigger warning if distance increases."

    if rf_status == "FAR_OBSTRUCTED":
        return "Tag is far and obstruction is likely. Trigger warning and monitor PDR."

    if rf_status == "FAR_POSSIBLE_OBSTRUCTION":
        return "Possible obstruction at far range. Confidence is moderate/low; collect more samples."

    if rf_status == "EDGE_OF_RANGE":
        return "Tag is near edge of range. Enter lost-mode monitoring."

    if rf_status == "EDGE_OBSTRUCTED":
        return "Very far with obstruction likelihood. Trigger lost-mode alert."

    if rf_status == "EDGE_UNCERTAIN":
        return "Very far and RF state uncertain. Collect more windows or increase transmit interval."

    if pdr < 60:
        return "Low PDR detected. Link reliability is poor. Trigger RF warning."

    return "Monitor RF link."


def validate_input_features(sample_dict, required_features):
    """
    Checks whether all required features are present.
    """
    missing = []

    for feature in required_features:
        if feature not in sample_dict:
            missing.append(feature)

    if missing:
        raise ValueError(f"Missing required features: {missing}")


# =========================================================
# 4. Main prediction function
# =========================================================

def predict_echo_tag(sample_dict):
    """
    Takes one RF window sample as dictionary.
    Returns complete ECHO Tag RF prediction.
    """

    # Validate required features
    all_required_features = set(
        zone_feature_cols + obstacle_feature_cols + distance_feature_cols
    )

    validate_input_features(sample_dict, all_required_features)

    # Convert dictionary to DataFrame
    sample_df = pd.DataFrame([sample_dict])

    # ------------------------------
    # Zone prediction
    # ------------------------------
    zone_pred_encoded = zone_model.predict(sample_df[zone_feature_cols])[0]
    zone_pred_label = zone_encoder.inverse_transform([zone_pred_encoded])[0]

    zone_probs = zone_model.predict_proba(sample_df[zone_feature_cols])[0]
    zone_confidence = np.max(zone_probs) * 100

    zone_prob_dict = {
        label: prob * 100
        for label, prob in zip(zone_encoder.classes_, zone_probs)
    }

    # ------------------------------
    # Obstacle prediction
    # ------------------------------
    obs_pred_encoded = obstacle_model.predict(sample_df[obstacle_feature_cols])[0]
    obs_pred_label = obstacle_encoder.inverse_transform([obs_pred_encoded])[0]

    obs_probs = obstacle_model.predict_proba(sample_df[obstacle_feature_cols])[0]
    obs_confidence = np.max(obs_probs) * 100

    obs_prob_dict = {
        label: prob * 100
        for label, prob in zip(obstacle_encoder.classes_, obs_probs)
    }

    # ------------------------------
    # Distance prediction
    # ------------------------------
    predicted_log_distance = distance_model.predict(sample_df[distance_feature_cols])[0]
    predicted_distance = 10 ** predicted_log_distance

    predicted_range = get_distance_range(predicted_distance)

    # ------------------------------
    # Final RF decision
    # ------------------------------
    rf_status = final_rf_status(
        zone=zone_pred_label,
        obstacle=obs_pred_label,
        obstacle_confidence=obs_confidence
    )

    action = recommended_action(
        rf_status=rf_status,
        distance_m=predicted_distance,
        zone_confidence=zone_confidence,
        obstacle_confidence=obs_confidence,
        pdr=sample_dict["window_pdr_percent"]
    )

    result = {
        "predicted_zone": zone_pred_label,
        "zone_confidence_percent": zone_confidence,
        "zone_confidence_level": confidence_level(zone_confidence),
        "zone_probabilities": zone_prob_dict,

        "obstacle_likelihood": obs_pred_label,
        "obstacle_confidence_percent": obs_confidence,
        "obstacle_confidence_level": confidence_level(obs_confidence),
        "obstacle_probabilities": obs_prob_dict,

        "predicted_distance_m": predicted_distance,
        "predicted_distance_range": predicted_range,

        "final_rf_status": rf_status,
        "recommended_action": action
    }

    return result


# =========================================================
# 5. Pretty print output
# =========================================================

def print_prediction_result(result, sample_dict=None):
    """
    Prints the result in a clean terminal format.
    """

    print("\n======================================")
    print("        ECHO TAG RF PREDICTION")
    print("======================================")

    if sample_dict is not None:
        print("\nInput RF Window Features:")
        print(f"RSSI Mean        : {sample_dict['rssi_mean']}")
        print(f"RSSI Min         : {sample_dict['rssi_min']}")
        print(f"RSSI Max         : {sample_dict['rssi_max']}")
        print(f"RSSI Std         : {sample_dict['rssi_std']}")
        print(f"SNR Mean         : {sample_dict['snr_mean']}")
        print(f"SNR Min          : {sample_dict['snr_min']}")
        print(f"SNR Max          : {sample_dict['snr_max']}")
        print(f"SNR Std          : {sample_dict['snr_std']}")
        print(f"PDR              : {sample_dict['window_pdr_percent']}%")
        print(f"Packet Loss Burst: {sample_dict['packet_loss_burst']}")
        print(f"Window Missed    : {sample_dict['window_missed_packets']}")

    print("\nZone Prediction:")
    print(f"Predicted Zone      : {result['predicted_zone']}")
    print(f"Zone Confidence     : {result['zone_confidence_percent']:.2f}%")
    print(f"Confidence Level    : {result['zone_confidence_level']}")

    print("\nZone Probabilities:")
    for label, prob in result["zone_probabilities"].items():
        print(f"{label:10s}: {prob:.2f}%")

    print("\nObstacle Prediction:")
    print(f"Obstacle Likelihood : {result['obstacle_likelihood']}")
    print(f"Obstacle Confidence : {result['obstacle_confidence_percent']:.2f}%")
    print(f"Confidence Level    : {result['obstacle_confidence_level']}")

    print("\nObstacle Probabilities:")
    for label, prob in result["obstacle_probabilities"].items():
        print(f"{label:10s}: {prob:.2f}%")

    print("\nDistance Prediction:")
    print(f"Estimated Distance  : {result['predicted_distance_m']:.2f} m")
    print(f"Estimated Range     : {result['predicted_distance_range']}")

    print("\nFinal Decision:")
    print(f"RF Status           : {result['final_rf_status']}")
    print(f"Recommended Action  : {result['recommended_action']}")

    print("======================================\n")


# =========================================================
# 6. Example test sample
# =========================================================

if __name__ == "__main__":

    # Replace these values with real RF window features from your live/test data
    test_sample = {
        "rssi_mean": -72.5,
        "rssi_min": -79.0,
        "rssi_max": -68.0,
        "rssi_std": 3.2,
        "rssi_variance": 10.24,
        "rssi_range": 11.0,

        "snr_mean": 5.8,
        "snr_min": 4.2,
        "snr_max": 7.1,
        "snr_std": 1.0,
        "snr_variance": 1.0,
        "snr_range": 2.9,

        "window_pdr_percent": 84.0,
        "packet_loss_burst": 2.0,
        "window_missed_packets": 3.0
    }

    result = predict_echo_tag(test_sample)

    print_prediction_result(result, test_sample)