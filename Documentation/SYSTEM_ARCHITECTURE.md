# System architecture based on the supplied code

The main presentation and the supplied Anchor A firmware identify Anchor A as the master. This is the topology described here. A separate Architecture.jpeg and the poster workflow label Anchor C as master; that reference discrepancy is noted in PROJECT_AUDIT.md.

## Data path

Tag transmitter (main LoRa tag sketch was not included)
    -> LoRa 433 MHz broadcast
    -> Anchor A, Anchor B, Anchor C measure RSSI/SNR/packet delivery
    -> B/C relay packets over LoRa 434 MHz to Anchor A
    -> Anchor A aggregates A/B/C fields into JSON
    -> Wi-Fi UDP to Raspberry Pi on port 5005
    -> rolling RF feature extraction and ML inference
    -> MQTT publish to HiveMQ public broker
    -> dashboard/application layer (application source not included)

## Anchor firmware settings

- Anchor A / relay LoRa SPI: SCK 18, MISO 19, MOSI 23, NSS 5, RESET 14, DIO0 26.
- Tag observation frequency: 433 MHz.
- B/C relay frequency: 434 MHz.
- Anchor A relay collection window: 1,800 ms.
- Anchor A UDP destination port: 5005.

## Raspberry Pi gateway

The gateway binds UDP to 0.0.0.0:5005, retains up to 30 packets, and calculates RSSI/SNR summary statistics, mean PDR, maximum missed count and total missed count. It then invokes zone, obstacle and log-distance models. The current model input is built by pooling available values across A/B/C observations. The included training dataset is only from Anchor A, so this input mismatch needs validation.

## Not included in the supplied archive

- The tag-side ESP32-S3 LoRa transmitter and MPU6050 motion firmware.
- The Android application source.
- Editable schematic/PCB CAD files and manufacturing outputs.

The BLE captive-portal sketch in Firmware/BLE_Prototype is a separate prototype and is not a substitute for the missing tag-side LoRa firmware.