# EchoTag — GPS-Free Smart BLE and Multi-Anchor LoRa Lost-Device Tracker

EchoTag is a student engineering project exploring lost-device tracking without relying on GPS. The repository contains the supplied ESP32 anchor firmware snapshots, Raspberry Pi UDP/MQTT gateway, RF machine-learning scripts, and supporting documentation.

> **Repository status:** The cleaned master dataset and a vector redraw of the supplied architecture illustration are now included. The final ESP32-S3 LoRa tag firmware, Android app source, editable schematics/PCB design, and trained model binaries were not present in the supplied ZIP. See `Documentation/PROJECT_AUDIT.md` and `Documentation/UPLOAD_STATUS.md`.

## System flow represented by the source

1. A tag is expected to broadcast LoRa packets at 433 MHz. BLE is intended for nearby phone interaction.
2. Anchors A, B and C measure received RSSI, SNR and packet-delivery information.
3. The supplied Anchor A firmware acts as aggregator: it switches to a 434 MHz relay channel, receives B/C measurements, builds a JSON packet and sends it over Wi-Fi UDP to the Raspberry Pi on port 5005.
4. The Raspberry Pi gateway derives rolling RF features, invokes the zone, obstacle and log-distance estimators, and publishes MQTT telemetry.

**Master-node discrepancy:** the supplied high-level architecture diagram labels Anchor C as master. The checked-in Anchor A firmware and main project presentation identify Anchor A as master. The vector redraw in `Hardware/` is therefore marked as a reference, not a verified current topology. Resolve the discrepancy before presenting a final architecture.

## Repository structure

- `Firmware/` — Anchor A master, configurable B/C relay and BLE captive-portal prototype.
- `Gateway/` — Raspberry Pi UDP/MQTT gateway and local UDP test sender.
- `Machine_Learning/` — zone/obstacle classifiers, distance regressors and inference helpers.
- `Dataset/` — compressed cleaned master CSV and preparation helper.
- `Hardware/` — architecture reference illustration and notes.
- `Documentation/` — archive audit, system architecture and publication status.

## Dataset setup

The committed `Dataset/master_dataset.csv.xz` contains 2,268 populated records and 23 columns. It was prepared from the source CSV by removing only its 198 completely blank trailing rows. Extract it from the repository root:

```bash
python Dataset/prepare_dataset.py
```

This creates `Machine_Learning/master_dataset.csv` for the ML scripts. Python's built-in `lzma` module is used.

The source ZIP's CSV and Excel workbook differ on 250 `zone_label` values: rows at 5 m with condition `OBSTRUCTED_MID` are `MID` in the CSV and `NEAR` in the workbook. The training scripts use the CSV labels, but the team should confirm the intended label rule before treating them as approved ground truth. The dataset currently contains only Anchor A records.

## Train models and run gateway

Install dependencies listed in `requirements.txt` in a virtual environment, extract the dataset, then run the training scripts from `Machine_Learning`:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/Raspberry Pi: source .venv/bin/activate
pip install -r requirements.txt
python Dataset/prepare_dataset.py
cd Machine_Learning
python example.py
python train_obstacle_classifier.py
python log_distance_model.py
cd ..
python Gateway/echotag_gateway.py
```

The supplied trained pickle/joblib files are not included. The scripts can recreate the expected models, but historical reproduction is not guaranteed because the archive did not pin Python or scikit-learn versions. Only load model files that you have trained or otherwise trust.

## Security and publication

Do not commit real Wi-Fi credentials, private network addresses, broker credentials or access tokens. The public firmware copies replace credentials and private Pi address from the archive. The gateway publishes to the public HiveMQ broker over unencrypted MQTT port 1883; use an authenticated TLS-enabled broker for non-demo deployment.

The original poster and PowerPoint contain team names and student IDs and have not been added. Obtain contributor consent before publishing redacted versions. No license was supplied, so no license has been added.
