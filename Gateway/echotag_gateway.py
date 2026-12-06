import socket
import json
import time
import threading
from datetime import datetime
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import paho.mqtt.client as mqtt


# =========================================================
# CONFIG
# =========================================================

BROKER_ADDRESS = "broker.hivemq.com"
MQTT_PORT = 1883
GLOBAL_TOPIC = "echotag/cloud/topology/7a9f2b1d-9c4e"

UDP_IP = "0.0.0.0"
UDP_PORT = 5005

WINDOW_SIZE = 30

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR.parent / "Machine_Learning"


# =========================================================
# LOAD ML MODELS
# =========================================================

zone_model = joblib.load(MODEL_DIR / "zone_classifier_model.pkl")
zone_encoder = joblib.load(MODEL_DIR / "zone_label_encoder.pkl")

obstacle_model = joblib.load(MODEL_DIR / "obstacle_classifier_model.pkl")
obstacle_encoder = joblib.load(MODEL_DIR / "obstacle_label_encoder.pkl")

distance_model = joblib.load(MODEL_DIR / "log_distance_regressor_model.pkl")


# =========================================================
# FEATURE COLUMNS
# These must exactly match your training code.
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
# GLOBAL STATE
# =========================================================

history = deque(maxlen=WINDOW_SIZE)
latest_packet = None


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def confidence_level(confidence_percent):
    if confidence_percent >= 85:
        return "HIGH"
    elif confidence_percent >= 65:
        return "MEDIUM"
    else:
        return "LOW"


def get_distance_range(distance_m):
    if distance_m <= 3:
        return "NEAR: 1–3 m"
    elif distance_m <= 10:
        return "MID: 5–10 m"
    elif distance_m <= 150:
        return "FAR: 50–150 m"
    else:
        return "VERY_FAR: 350–400 m"


def final_rf_status(zone, obstacle, obstacle_confidence):
    obstacle_conf_level = confidence_level(obstacle_confidence)

    if obstacle == "YES" and obstacle_conf_level == "LOW":
        obstacle_text = "UNCERTAIN_OBSTRUCTION"
    elif obstacle == "YES":
        obstacle_text = "OBSTRUCTED"
    else:
        obstacle_text = "CLEAR"

    if zone == "NEAR":
        return "NEAR_OBSTRUCTED" if obstacle_text == "OBSTRUCTED" else "NEAR_CLEAR"

    elif zone == "MID":
        return "MID_OBSTRUCTED" if obstacle_text == "OBSTRUCTED" else "MID_CLEAR"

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

    return "UNKNOWN_RF_STATE"


def recommended_action(rf_status, distance_m, zone_confidence, obstacle_confidence, pdr):
    zone_conf_level = confidence_level(zone_confidence)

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
        return "Possible obstruction at far range. Collect more samples."

    if rf_status == "EDGE_OF_RANGE":
        return "Tag is near edge of range. Enter lost-mode monitoring."

    if rf_status == "EDGE_OBSTRUCTED":
        return "Very far with obstruction likelihood. Trigger lost-mode alert."

    if rf_status == "EDGE_UNCERTAIN":
        return "Very far and RF state uncertain. Collect more windows."

    if pdr < 60:
        return "Low PDR detected. Link reliability is poor. Trigger RF warning."

    return "Monitor RF link."


# =========================================================
# FEATURE EXTRACTION FROM LIVE ANCHOR DATA
# =========================================================

def calculate_features_from_history():
    if len(history) == 0:
        return None

    rssi_values = []
    snr_values = []
    pdr_values = []
    missed_values = []
    motion_values = []

    for packet in history:
        anchors = packet.get("anchors", {})

        for anchor_id in ["A", "B", "C"]:
            anchor = anchors.get(anchor_id, {})

            if anchor.get("seen", False):
                rssi_values.append(float(anchor.get("rssi", 0)))
                snr_values.append(float(anchor.get("snr", 0)))
                pdr_values.append(float(anchor.get("pdr", 0)))
                missed_values.append(float(anchor.get("missed", 0)))

        motion_values.append(packet.get("motion", "UNKNOWN"))

    if len(rssi_values) == 0:
        return None

    rssi_arr = np.array(rssi_values, dtype=float)
    snr_arr = np.array(snr_values, dtype=float)

    rssi_mean = float(np.mean(rssi_arr))
    rssi_min = float(np.min(rssi_arr))
    rssi_max = float(np.max(rssi_arr))
    rssi_std = float(np.std(rssi_arr, ddof=1)) if len(rssi_arr) > 1 else 0.0
    rssi_variance = float(np.var(rssi_arr, ddof=1)) if len(rssi_arr) > 1 else 0.0
    rssi_range = float(rssi_max - rssi_min)

    snr_mean = float(np.mean(snr_arr))
    snr_min = float(np.min(snr_arr))
    snr_max = float(np.max(snr_arr))
    snr_std = float(np.std(snr_arr, ddof=1)) if len(snr_arr) > 1 else 0.0
    snr_variance = float(np.var(snr_arr, ddof=1)) if len(snr_arr) > 1 else 0.0
    snr_range = float(snr_max - snr_min)

    if "THEFT_ALERT" in motion_values:
        motion = "THEFT_ALERT"
    elif "MOVING" in motion_values or "M" in motion_values:
        motion = "MOVING"
    else:
        motion = "STILL"

    features = {
        "rssi_mean": rssi_mean,
        "rssi_min": rssi_min,
        "rssi_max": rssi_max,
        "rssi_std": rssi_std,
        "rssi_variance": rssi_variance,
        "rssi_range": rssi_range,

        "snr_mean": snr_mean,
        "snr_min": snr_min,
        "snr_max": snr_max,
        "snr_std": snr_std,
        "snr_variance": snr_variance,
        "snr_range": snr_range,

        "window_pdr_percent": float(np.mean(pdr_values)) if pdr_values else 0.0,
        "packet_loss_burst": float(np.max(missed_values)) if missed_values else 0.0,
        "window_missed_packets": float(np.sum(missed_values)) if missed_values else 0.0,

        "motion": motion
    }

    return features


# =========================================================
# ML PREDICTION
# =========================================================

def predict_echo_tag(sample_dict):
    sample_df = pd.DataFrame([sample_dict])

    # Zone
    zone_pred_encoded = zone_model.predict(sample_df[zone_feature_cols])[0]
    zone_pred_label = zone_encoder.inverse_transform([zone_pred_encoded])[0]

    zone_probs = zone_model.predict_proba(sample_df[zone_feature_cols])[0]
    zone_confidence = float(np.max(zone_probs) * 100)

    zone_prob_dict = {
        str(label): float(prob * 100)
        for label, prob in zip(zone_encoder.classes_, zone_probs)
    }

    # Obstacle
    obs_pred_encoded = obstacle_model.predict(sample_df[obstacle_feature_cols])[0]
    obs_pred_label = obstacle_encoder.inverse_transform([obs_pred_encoded])[0]

    obs_probs = obstacle_model.predict_proba(sample_df[obstacle_feature_cols])[0]
    obs_confidence = float(np.max(obs_probs) * 100)

    obs_prob_dict = {
        str(label): float(prob * 100)
        for label, prob in zip(obstacle_encoder.classes_, obs_probs)
    }

    # Distance
    predicted_log_distance = distance_model.predict(sample_df[distance_feature_cols])[0]
    predicted_distance = float(10 ** predicted_log_distance)

    predicted_range = get_distance_range(predicted_distance)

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
        "predicted_zone": str(zone_pred_label),
        "zone_confidence_percent": zone_confidence,
        "zone_confidence_level": confidence_level(zone_confidence),
        "zone_probabilities": zone_prob_dict,

        "obstacle_likelihood": str(obs_pred_label),
        "obstacle_confidence_percent": obs_confidence,
        "obstacle_confidence_level": confidence_level(obs_confidence),
        "obstacle_probabilities": obs_prob_dict,

        "predicted_distance_m": predicted_distance,
        "predicted_distance_range": predicted_range,

        "final_rf_status": rf_status,
        "recommended_action": action
    }

    return result


def print_prediction(features, result):
    print("\n======================================")
    print("        ECHO TAG RF PREDICTION")
    print("======================================")

    print("\nInput RF Window Features:")
    print(f"RSSI Mean        : {features['rssi_mean']:.2f}")
    print(f"RSSI Min         : {features['rssi_min']:.2f}")
    print(f"RSSI Max         : {features['rssi_max']:.2f}")
    print(f"RSSI Std         : {features['rssi_std']:.2f}")
    print(f"SNR Mean         : {features['snr_mean']:.2f}")
    print(f"SNR Min          : {features['snr_min']:.2f}")
    print(f"SNR Max          : {features['snr_max']:.2f}")
    print(f"SNR Std          : {features['snr_std']:.2f}")
    print(f"PDR              : {features['window_pdr_percent']:.2f}%")
    print(f"Packet Loss Burst: {features['packet_loss_burst']:.2f}")
    print(f"Window Missed    : {features['window_missed_packets']:.2f}")

    print("\nZone Prediction:")
    print(f"Predicted Zone      : {result['predicted_zone']}")
    print(f"Zone Confidence     : {result['zone_confidence_percent']:.2f}%")
    print(f"Confidence Level    : {result['zone_confidence_level']}")

    print("\nObstacle Prediction:")
    print(f"Obstacle Likelihood : {result['obstacle_likelihood']}")
    print(f"Obstacle Confidence : {result['obstacle_confidence_percent']:.2f}%")
    print(f"Confidence Level    : {result['obstacle_confidence_level']}")

    print("\nDistance Prediction:")
    print(f"Estimated Distance  : {result['predicted_distance_m']:.2f} m")
    print(f"Estimated Range     : {result['predicted_distance_range']}")

    print("\nFinal Decision:")
    print(f"RF Status           : {result['final_rf_status']}")
    print(f"Recommended Action  : {result['recommended_action']}")

    print("======================================\n")


# =========================================================
# MQTT
# =========================================================

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Successfully connected to HiveMQ Global Cloud Broker!")
    else:
        print(f"❌ Failed to connect. Return code: {rc}")


def make_mqtt_client():
    # Works with both paho-mqtt v1 and v2
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id="Raspberry_Pi_ML_Gateway")
    except Exception:
        client = mqtt.Client(client_id="Raspberry_Pi_ML_Gateway")

    client.on_connect = on_connect
    return client


mqtt_client = make_mqtt_client()


def publish_to_cloud(packet, features, result):
    anchors = packet.get("anchors", {})

    # Publish one message per anchor for topology screen
    for anchor_id in ["A", "B", "C"]:
        anchor = anchors.get(anchor_id, {})

        payload = {
            "tagId": packet.get("tag_id", "ECHOTAG_01"),
            "name": "ECHOTAG",
            "uuid": "0000ffe0-0000-1000-8000-00805f9b34fb",

            "anchor": f"ANCHOR_{anchor_id}",
            "seen": bool(anchor.get("seen", False)),

            "rssi": float(anchor.get("rssi", 0)),
            "snr": float(anchor.get("snr", 0)),
            "pdr": float(anchor.get("pdr", 0)),

            "distance": result["predicted_distance_m"],
            "range": result["predicted_distance_range"],
            "zone": result["predicted_zone"],
            "confidence": result["zone_confidence_percent"],

            "obstacle": result["obstacle_likelihood"],
            "obstacleConfidence": result["obstacle_confidence_percent"],

            "rfStatus": result["final_rf_status"],
            "recommendedAction": result["recommended_action"],

            "motion": features["motion"],

            "features": {
                "rssiMean": features["rssi_mean"],
                "rssiMin": features["rssi_min"],
                "rssiMax": features["rssi_max"],
                "rssiStd": features["rssi_std"],
                "snrMean": features["snr_mean"],
                "snrMin": features["snr_min"],
                "snrMax": features["snr_max"],
                "snrStd": features["snr_std"],
                "pdr": features["window_pdr_percent"],
                "packetLossBurst": features["packet_loss_burst"],
                "windowMissed": features["window_missed_packets"]
            },

            "timestamp": datetime.now().isoformat()
        }

        json_string = json.dumps(payload)
        mqtt_client.publish(GLOBAL_TOPIC, json_string)

        print(f"[MQTT] Published {payload['anchor']} | "
              f"RSSI={payload['rssi']} | "
              f"Zone={payload['zone']} | "
              f"Distance={payload['distance']:.2f} m")


# =========================================================
# UDP LISTENER
# =========================================================

def udp_listener():
    global latest_packet

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))

    print(f"UDP listener started on port {UDP_PORT}")
    print("Waiting for Anchor A data...")

    while True:
        data, addr = sock.recvfrom(8192)

        try:
            packet = json.loads(data.decode())
            latest_packet = packet
            history.append(packet)

            print("\n[UDP] Received from Anchor A")
            print(json.dumps(packet, indent=2))

            features = calculate_features_from_history()

            if features is None:
                print("No valid features yet.")
                continue

            result = predict_echo_tag(features)

            print_prediction(features, result)

            publish_to_cloud(packet, features, result)

        except Exception as e:
            print("❌ UDP processing error:", e)
            print("Raw data:", data)


# =========================================================
# MAIN
# =========================================================

def main():
    print("Connecting to cloud...")
    mqtt_client.connect(BROKER_ADDRESS, MQTT_PORT, 60)
    mqtt_client.loop_start()

    udp_thread = threading.Thread(target=udp_listener, daemon=True)
    udp_thread.start()

    print("ECHO Tag Raspberry Pi ML Cloud Gateway running.")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nDisconnecting from Cloud...")
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        print("System Shutdown.")


if __name__ == "__main__":
    main()