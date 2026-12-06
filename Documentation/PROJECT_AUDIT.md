# ECHO_TAG.zip — source archive audit

This document records the static review of the supplied ZIP and the repository publication decisions. The hardware was not flashed, the LoRa link was not exercised, and the saved pickle/joblib files were not loaded.

## 1. Source files reviewed

- Anchor A master/aggregator sketch, B/C relay sketch and a separate BLE captive-portal prototype
- Raspberry Pi UDP/MQTT gateway and UDP test sender
- Eight ML scripts
- Master CSV and Excel workbook
- Saved distance-prediction CSV, four result plots and architecture illustration
- Seven model binaries, poster and presentation

The firmware/gateway/ML source files are committed in their respective folders. This repository update adds the cleaned compressed master CSV and a vector redraw of the architecture illustration. The presentation and poster are not added because they contain contributor names and student IDs.

## 2. Firmware review

### Anchor A

- LoRa SPI mapping: SCK 18, MISO 19, MOSI 23, NSS 5, RESET 14, DIO0 26.
- Tag receive frequency is 433 MHz; relay/backhaul frequency is 434 MHz.
- Anchor A collects relay reports for 1,800 ms after receiving a tag packet.
- The sketch packages A/B/C status fields into JSON and sends UDP to the Raspberry Pi on port 5005.
- Wi-Fi credentials and the private Raspberry Pi address from the archive were replaced with placeholders in the committed source.

### B/C relay

- One sketch is configured at compile/edit time for B or C.
- The imported default is Anchor B with a 700 ms forwarding delay, following its source comment. For Anchor C, change the anchor ID and use the documented 1,200 ms delay.
- Verify B/C transmissions do not collide and arrive inside Anchor A's 1,800 ms collection window. Static inspection does not prove on-air timing.

### BLE prototype

The file `ECHO_TAG_FINAL.ino` is an earlier BLE scanner and Wi-Fi captive-portal prototype. It does not include the LoRa packet transmitter, MPU6050 motion integration or the tag-side wake/sleep behavior described in the project presentation. Do not present it as the complete final tag firmware.

## 3. Gateway and dataset alignment

The gateway binds UDP to port 5005, keeps a rolling packet history, derives RF features, invokes estimators and publishes MQTT to `broker.hivemq.com:1883`.

Important issues:

1. The training dataset contains only Anchor A rows, while the live gateway can pool measurements from A/B/C. The multi-anchor feature distribution is not represented in the available training data.
2. `packet_loss_burst` is the maximum per-sample missed count in the supplied code, not a temporal run-length burst.
3. Missed-packet counts and PDR are combined over rolling observations, which does not directly match a single-anchor dataset row.
4. The zone thresholds in the gateway differ from the presentation's described zone ranges. Standardize definitions before making a direct equivalence claim.
5. MQTT uses the public broker on unencrypted port 1883 without authentication. Treat messages as public.

## 4. Dataset review

The source CSV contains 2,466 data rows including 198 fully blank trailing rows. Removing only those blank rows leaves 2,268 records and 23 columns. The committed `Dataset/master_dataset.csv.xz` preserves that cleaned CSV content.

- Only `ANCHOR_A` appears in the dataset.
- Sampled distances: 1, 3, 5, 10, 50, 150, 350 and 400 m.
- CSV zone-label counts: NEAR 500, MID 750, FAR 750, VERY_FAR 268.
- Obstacle-label counts: NO 1,250, YES 1,018.

### CSV / Excel mismatch

The Excel workbook has the same 2,268 records but differs on 250 `zone_label` cells. Specifically, at 5 m and condition `OBSTRUCTED_MID`, the CSV says `MID` and the workbook says `NEAR`. The ML scripts use the CSV. This does not prove that the CSV's labeling is physically correct; reconcile the labeling rule with the team.

## 5. Saved results in the source archive

The source ZIP's saved zone confusion matrix contains 454 test examples and 452 correct predictions (99.56%). The obstacle matrix contains 454 examples and 378 correct predictions (83.26%). The saved distance prediction CSV gives MAE 3.6186 m, RMSE 17.0724 m and R² 0.97696, with a largest absolute error of about 204.71 m at an actual distance of 350 m.

The project presentation separately reports 88.2% zone accuracy (97/110). These are different archived test artifacts; do not conflate them. The source archive's result plots and prediction CSV are reviewed but not part of this dataset/architecture commit.

## 6. Architecture and release gaps

The supplied architecture illustration labels Anchor C as master. The checked-in Anchor A firmware and main presentation say Anchor A is master/aggregator. The committed vector redraw retains the source diagram's label but calls out the discrepancy. Correct it before using it as the verified final topology.

The archive did not contain:
1. The final ESP32-S3 LoRa + BLE + MPU6050 tag firmware
2. Android application source
3. Editable schematic, PCB source, BOM or Gerbers
4. Verified full wiring package

Seven joblib/pickle models are not included because the source did not specify dependency versions and untrusted pickle files can execute code when loaded. Recreate them with the checked-in training scripts and record the software environment. Choose a license only after all contributors agree.
