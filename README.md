# EchoTag — GPS-Free Smart BLE and Multi-Anchor LoRa Lost-Device Tracker

EchoTag is a student engineering project exploring lost-device tracking without relying on GPS. The supplied implementation combines BLE proximity interaction, LoRa telemetry observed by three ESP32 anchors, a Raspberry Pi UDP/MQTT gateway, and machine-learning models for RF-based zone, obstacle, and distance estimation.

> **Repository status:** The anchor firmware snapshots, Raspberry Pi gateway, UDP test sender, and ML source scripts from ECHO_TAG.zip are now committed. The dataset, saved result CSV, plot images, and model binaries have been reviewed locally but are **not yet committed**. The archive did not contain the final ESP32-S3 LoRa tag firmware, Android app source, or editable schematic/PCB project. See Documentation/PROJECT_AUDIT.md for the full audit and Documentation/UPLOAD_STATUS.md for the exact committed/pending file list.

## System flow represented by the supplied source

1. A tag is expected to broadcast LoRa packets at 433 MHz. BLE is intended for nearby phone interaction.
2. Anchors A, B, and C measure received RSSI, SNR, and packet-delivery information.
3. The supplied Anchor A firmware acts as the aggregator. It switches to a 434 MHz relay channel, receives B/C measurements, builds a JSON packet, and sends it over Wi-Fi UDP to the Raspberry Pi on port 5005.
4. The Raspberry Pi gateway derives rolling RF features, invokes the zone, obstacle, and log-distance estimators, and publishes MQTT telemetry.

The code currently identifies **Anchor A as the master**. One separate architecture image and the poster instead show Anchor C as master. The source code and main presentation agree on Anchor A; the contradictory reference diagram is not treated as the implemented topology.

## Repository structure

- Firmware/ — Anchor A master, configurable B/C relay, and a separate BLE captive-portal prototype.
- Gateway/ — Raspberry Pi UDP/MQTT gateway and a local UDP test sender.
- Machine_Learning/ — zone and obstacle classifiers, distance regressors, inference helpers, and plotting scripts.
- Dataset/ — preparation helper and audit notes; the actual CSV data file is still pending upload.
- Results/ — result interpretation notes; the prediction CSV and plot images are still pending upload.
- Documentation/ — the archive audit and architecture notes.

## Dataset summary

The two dataset files were inspected locally but are not yet in this repository. The Excel workbook contains 2,268 rows and 23 columns. The CSV has those 2,268 populated rows plus 198 fully blank trailing rows. Both versions contain only ANCHOR_A observations and distances of 1, 3, 5, 10, 50, 150, 350, and 400 metres.

The CSV and workbook disagree on 250 zone labels: rows at 5 m with condition OBSTRUCTED_MID are MID in the CSV and NEAR in the workbook. Neither version is silently treated as final ground truth. The two versions should be retained separately when the dataset is added. Review Documentation/PROJECT_AUDIT.md before training.

## Results available in the supplied artifacts

| Evaluation artifact | Result derived from that artifact |
|---|---:|
| Zone confusion matrix | 452 / 454 correct = 99.56% |
| Obstacle confusion matrix | 378 / 454 correct = 83.26% |
| Saved log-distance predictions | MAE 3.62 m, RMSE 17.07 m, R² 0.97696 |

These are calculations from the archived confusion-matrix image and prediction CSV. They are not a fresh training run or independent field validation. The presentation states other headline figures (88.2% zone accuracy, 75% RSSI-variance reduction, and 93.4% live-sample confidence); those refer to presentation content and should not be merged with the saved-matrix/prediction figures without identifying their respective experiment runs. The maximum absolute distance error in the saved prediction CSV is about 204.71 m at an actual distance of 350 m, so the aggregate R² does not imply uniformly accurate estimates at every range.

## Getting started

Python dependencies are listed in requirements.txt. Use a virtual environment, then run:

    python -m venv .venv
    # Windows: .venv\Scripts\activate
    # Linux/Raspberry Pi: source .venv/bin/activate
    pip install -r requirements.txt
    python Dataset/prepare_dataset.py

The dataset helper expects Dataset/master_dataset.csv.gz and writes Machine_Learning/master_dataset.csv. **The compressed dataset is not currently in the repository**, so this step will fail until the data file is added.

Generate the three model files required by the gateway by running these scripts from Machine_Learning:

    cd Machine_Learning
    python example.py
    python train_obstacle_classifier.py
    python log_distance_model.py

Then start the gateway from the repository root:

    python Gateway/echotag_gateway.py

The gateway expects the generated model files in Machine_Learning. The supplied trained pickle files are intentionally not included in this initial import: the archive does not pin the Python/scikit-learn versions, pickle/joblib files can execute code when loaded, and the training scripts can recreate the estimators from the included dataset.

## Firmware notes

Open the Arduino sketches with ESP32 board support and the Arduino LoRa library installed. The Anchor A Wi-Fi SSID/password and Raspberry Pi address are examples/placeholders and must be set locally. The BLE_Prototype sketch is a standalone BLE scanner and captive portal; it is not the missing main ESP32-S3 LoRa + MPU6050 tag firmware.

The relay sketch defaults to Anchor B with a 700 ms delay. For an Anchor C build, change the anchor ID to C and the forwarding delay to 1,200 ms, then verify timing and packet reception with the Anchor A 1,800 ms backhaul window.

## Security and publication

Do not commit real Wi-Fi credentials, private network addresses, broker credentials, or access tokens. The public firmware copies replace the Wi-Fi values and private Pi address from the archive. The gateway publishes to the public HiveMQ broker over unencrypted MQTT port 1883; treat the topic and messages as public. Use an authenticated TLS-enabled broker for any non-demo deployment.

The original poster and PowerPoint contain team members' names and student IDs. They are not copied into this public repository. Check with every contributor before publishing redacted versions. No license was included in the archive, so no license has been added.