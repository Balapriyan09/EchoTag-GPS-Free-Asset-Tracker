# Firmware

- Anchor_A_Master/Anchor_A_echotag_updated.ino: Anchor A master, tag packet reception, relay collection, JSON aggregation and UDP forwarding.
- Anchor_BC_Relay/Anchor_BC_echotag.ino: common relay sketch configured for B or C.
- BLE_Prototype/ECHO_TAG_FINAL.ino: BLE scanner and captive-portal prototype with buzzer/LED/sleep controls.

The main ESP32-S3 tag firmware that transmits the LoRa packet format expected by the anchors was not present in the ZIP. The BLE prototype is not that firmware.

Install the ESP32 Arduino board package and Arduino LoRa library. Exact Arduino core and library versions were not recorded in the source archive.

The public Anchor A copy has placeholder Wi-Fi credentials and an example Pi address. Set local network values before flashing. Do not commit actual credentials.

For the relay sketch, the checked-in default is Anchor B with a 700 ms forwarding delay. For Anchor C, set ANCHOR_ID to C and FORWARD_DELAY to 1200, then verify the radio timing in a hardware test.