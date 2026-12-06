# ECHO_TAG.zip — source archive audit

This document records what was supplied in the ZIP, what has actually been committed, and issues to resolve before describing the repository as a complete release. The anchor/gateway/ML text sources have been committed. Dataset binaries, result CSV/images, and model binaries were reviewed locally but are not yet committed. This is a static review; the hardware was not flashed, the LoRa link was not exercised, and the saved pickle files were not loaded.

## 1. Archive inventory

| Archive content | Review outcome | Repository treatment |
|---|---|---|
| Anchor_A_echotag_updated.ino | ESP32 LoRa master/aggregator; receives tag and relay packets, forwards JSON by UDP | Included after replacing Wi-Fi credentials and private Pi IP |
| Anchor_BC_echotag.ino | Configurable LoRa relay for B or C | Included; default adjusted to B with the 700 ms delay stated in its source comment |
| ECHO_TAG_FINAL.ino | BLE scanner, Wi-Fi captive portal, RSSI display, buzzer/LED and sleep controls | Included as a separate prototype; fixed AP password replaced with a placeholder |
| echotag_gateway.py | Raspberry Pi UDP listener, rolling RF features, model inference and MQTT publication | Included; model loading path changed to sibling Machine_Learning directory |
| udp_test_sender.py | Local UDP test packet generator | Included |
| Eight ML scripts | Classifier/regressor training, testing, inference and plotting | Included; log-distance model output name aligned with gateway's expected name |
| master_dataset.csv | 2,466 rows including 198 blank trailing rows; 23 columns | Reviewed locally; cleaned copy prepared but not yet committed |
| master_Dataset1.xlsx | 2,268 data rows; disagrees with CSV on 250 zone labels | Reviewed locally; not yet committed; discrepancy is documented below |
| distance_plot_prediction_results.csv | 454 saved actual/predicted distance rows | Reviewed locally; not yet committed |
| Seven .pkl files | Trained model and label-encoder artifacts | Not copied; see model safety/version note below |
| Architecture.jpeg | Architecture/flow diagram labels Anchor C as master | Not copied pending correction; contradicts firmware and main presentation |
| CSRC-POSTER.pdf | One-page poster; poster workflow also labels Anchor C as master | Not copied; includes team names and student IDs |
| EchoTag_Final_CSRC_Presentation(up).pptx | Eight-slide presentation; identifies Anchor A as master and includes team names/student IDs | Not copied in this public import to avoid exposing personal student identifiers without team consent |
| Result PNG files | Zone and obstacle confusion matrices, and two distance-regression plots | Inspected locally; original images are not yet committed |

## 2. Firmware review

### Anchor A

- LoRa SPI mapping in the sketch: SCK 18, MISO 19, MOSI 23, NSS 5, RESET 14, DIO0 26.
- Tag receive frequency is 433 MHz; relay/backhaul frequency is 434 MHz.
- Anchor A listens for relay reports for 1,800 ms after receiving a tag packet.
- The sketch packages A/B/C status fields into JSON and sends UDP to the Raspberry Pi on port 5005.
- The archive had SSID rasp, a Wi-Fi password, and private Pi address 192.168.137.139 embedded in source. Those values are replaced by placeholders/example values in the checked-in copy.

### B/C relay

- The same sketch is configured at compile/edit time for B or C.
- The original default defined ANCHOR_ID as B and FORWARD_DELAY as 1,200 ms, while the comment said B = 700 ms and C = 1,200 ms. This import sets B to 700 ms and documents changing both settings for C.
- Confirm B/C transmissions do not collide and arrive inside Anchor A's 1,800 ms collection window. This requires an over-the-air test; it is not verified by static inspection.

### BLE prototype

- ECHO_TAG_FINAL.ino starts an AP named BLETracker, runs a local web server/captive portal, scans for a configured BLE service UUID, reports RSSI/rough RSSI-derived distance, and allows buzzer/sleep controls.
- It does not contain the LoRa packet transmitter, MPU6050 motion integration, or the tag-side sleep/wake behavior described in the project presentation. Do not label this sketch as the complete ECHOTAG tag firmware.
- Its original fixed AP password was replaced with a required-to-change placeholder.

## 3. Gateway review

The gateway binds UDP to 0.0.0.0:5005, stores up to 30 received packets, pools readings from anchors A/B/C where seen, derives RSSI/SNR/PDR/missed-packet statistics, runs three estimators, and publishes MQTT messages to broker.hivemq.com:1883.

Important code/data alignment issues:

1. The training CSV contains only ANCHOR_A rows, while the live gateway pools measurements from all seen anchors into one feature vector. The live multi-anchor feature distribution is not represented by the current training set.
2. The gateway labels the maximum per-sample missed-packet count as packet_loss_burst; the supplied code does not calculate a temporal burst/run-length feature.
3. The gateway sums missed-packet counts over the rolling history and averages PDR across all seen anchors. Those combined features do not directly match one-anchor dataset rows.
4. The gateway loads log_distance_regressor_model.pkl. The archive's log_distance_model.py originally wrote log_distance_regressor_model_500.pkl. The imported training script is adjusted to write the gateway's expected filename.
5. The gateway's get_distance_range() labels are thresholded at 3, 10 and 150 m, but the presentation describes NEAR 1–3 m, MID 3–7 m, FAR 7–15 m, and VERY_FAR above 15 m. The dataset's class labels are based on its own sampled-distance/condition labels. Standardize the zone definitions before claiming that distance bins map exactly to the class output.
6. recommended_action() accepts distance_m and obstacle_confidence parameters but does not use them in its decision branches. The PDR < 60 fallback is after early returns for the normal recognized RF states, so low PDR does not override those returned actions.
7. MQTT uses public, unencrypted port 1883 without broker authentication in the supplied gateway. Its topic is not a security boundary.

## 4. Dataset audit

The CSV has 2,466 data rows plus its header. The final 198 rows are completely blank. After removing those fully empty rows, it has 2,268 records and 23 columns, with no empty data cells in those 2,268 records.

- Anchor IDs: only ANCHOR_A.
- Distance counts: 1 m: 250; 3 m: 250; 5 m: 500; 10 m: 250; 50 m: 500; 150 m: 250; 350 m: 250; 400 m: 18.
- Zone labels in CSV: NEAR 500; MID 750; FAR 750; VERY_FAR 268.
- Obstacle labels: NO 1,250; YES 1,018.
- There are 15 numeric RF features: six RSSI metrics, six SNR metrics, and three packet-delivery/loss metrics, plus metadata and target columns.

### CSV / Excel mismatch

The workbook master_Dataset1.xlsx has the same 2,268 records, but 250 zone_label cells differ. Specifically, 250 rows at 5 m with condition_label OBSTRUCTED_MID are NEAR in Excel and MID in the CSV. Other compared values match. The checked-in gzip dataset uses the CSV labels because they align with the CSV training source and the zone confusion-matrix row supports. This does not establish that the CSV labels are physically correct; reconcile the source-of-truth label rule with the project team.

## 5. Saved evaluation artifacts

### Zone classifier confusion matrix

The supplied zone matrix contains 454 test examples: FAR 150 correct, MID 150 correct, NEAR 98 correct plus 2 classified as MID, VERY_FAR 54 correct. Total correct = 452, giving 452/454 = 99.56% for that saved matrix.

The PowerPoint slide 5 instead reports 88.2% (97/110). These figures represent different saved/test-run outputs or versions; the archive does not establish which is the final approved test result. Do not replace one with the other without verifying the experiment record.

### Obstacle classifier confusion matrix

The supplied matrix is NO: 210 correct, 40 false positives; YES: 168 correct, 36 false negatives. Correct = 378/454 = 83.26%. For the YES class, precision = 168/(168+40) = 80.77%, and recall = 168/(168+36) = 82.35%.

The PowerPoint does not state this same confusion-matrix-derived accuracy as its headline result, so retain the artifact attribution.

### Distance regression saved predictions

The supplied prediction CSV has 454 rows with actual_distance, predicted_distance and absolute_error. Recalculation from the stored pairs gives:

- MAE = 3.6186 m.
- RMSE = 17.0724 m.
- R² = 0.97696.
- Median absolute error is effectively zero in this particular file; 90th percentile absolute error is about 4.37 m; 95th percentile is about 20.33 m.
- Largest absolute error = 204.7132 m for an actual distance of 350 m predicted as about 145.29 m.

This shows the importance of reporting errors by range. The saved predictions include many near-exact rows and a smaller number of very large errors; aggregate MAE/R² should not be read as uniform range accuracy.

### Other presentation-only claims

The presentation also states 75% RSSI variance reduction (raw ±8.4 dBm to filtered ±2.1 dBm) and a 93.4% live-sample zone confidence. The archive includes plotted raw/filtered RSSI and live-screen images in the presentation, but the source code and separate result CSVs supplied here do not provide enough raw measurement detail to independently reproduce those figures. The gateway source shown in the ZIP does not implement the moving-average/EWMA filtering flow described by the presentation.

## 6. Model artifacts and validation

The archive contains seven joblib/pickle files: zone classifier and encoder, obstacle classifier and encoder, direct-distance regressor, log-distance regressor, and a second log-distance regressor named with a _500 suffix. They were not deserialized during this review because loading pickle/joblib files can execute arbitrary code. The original Python/scikit-learn versions are also not specified.

The training scripts use random row-level train/test splits. Zone and obstacle splits are stratified; the distance split is shuffled but not grouped. Repeated or adjacent RF measurement windows from the same collection sequence can therefore be divided between train and test. A stronger evaluation should hold out entire sessions, locations, tags, and anchors.

## 7. Publication / release gaps

1. Add the actual ESP32-S3 LoRa + BLE + MPU6050 tag firmware.
2. Add Android application source and a build/readme guide if it is part of the deliverable.
3. Supply native electrical schematic, PCB source, BOM, Gerbers and wiring tables. The architecture illustration is not an electrical schematic.
4. Standardize Anchor A versus Anchor C master identity across all diagrams and poster material.
5. Confirm the B/C forwarding delays and test for RF collisions.
6. Reconcile the 250 Excel/CSV label differences and publish the dataset collection protocol.
7. Add multi-anchor training data or separate per-anchor models, and validate the pooled gateway feature construction.
8. Re-run grouped cross-validation and independent field trials; report per-range distance errors and per-class precision/recall.
9. Align the distance-bin definitions, presentation numbers and saved test artifacts.
10. Record Arduino core/library and Python package versions; add repeatable setup instructions.
11. Confirm team consent before publishing poster/slides containing student IDs and names. Choose a license only after all contributors agree on the licensing terms.