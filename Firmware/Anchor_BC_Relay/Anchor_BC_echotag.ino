#include <SPI.h>
#include <LoRa.h>

// =======================
// Anchor Identity
// Change for B and C
// =======================
#define ANCHOR_ID "B"
#define FORWARD_DELAY 700    // B = 700 ms; set to 1200 ms for C

// =======================
// ESP32 LoRa Pins
// =======================
#define LORA_SCK   18
#define LORA_MISO  19
#define LORA_MOSI  23
#define LORA_SS    5
#define LORA_RST   14
#define LORA_DIO0  26

// =======================
// Frequencies
// =======================
#define TAG_FREQ      433E6
#define BACKHAUL_FREQ 434E6

// =======================
// Packet statistics
// =======================
uint32_t totalReceived = 0;
uint32_t totalMissed = 0;
uint32_t lastPacketNumber = 0;
bool firstPacket = true;

// =======================
// Stored tag data
// =======================
String tagID = "";
uint32_t packetNumber = 0;
uint32_t tagTimestamp = 0;
String motionStatus = "";
float batteryVoltage = 0.0;
String tagMode = "";

bool pendingForward = false;
unsigned long forwardStartTime = 0;

int lastTagRSSI = 0;
float lastTagSNR = 0.0;
uint32_t lastMissed = 0;
float currentPDR = 100.0;

void switchToFrequency(long freq) {
  LoRa.idle();
  LoRa.setFrequency(freq);
  delay(10);
  LoRa.receive();
}

bool parseTagPacket(String packet) {
  // Expected:
  // TAG,ECHO_001,packet_no,timestamp,motion,battery,mode

  int c1 = packet.indexOf(',');
  int c2 = packet.indexOf(',', c1 + 1);
  int c3 = packet.indexOf(',', c2 + 1);
  int c4 = packet.indexOf(',', c3 + 1);
  int c5 = packet.indexOf(',', c4 + 1);
  int c6 = packet.indexOf(',', c5 + 1);

  if (c1 < 0 || c2 < 0 || c3 < 0 || c4 < 0 || c5 < 0 || c6 < 0) {
    return false;
  }

  String type = packet.substring(0, c1);

  if (type != "TAG") {
    return false;
  }

  tagID = packet.substring(c1 + 1, c2);
  packetNumber = packet.substring(c2 + 1, c3).toInt();
  tagTimestamp = packet.substring(c3 + 1, c4).toInt();
  motionStatus = packet.substring(c4 + 1, c5);
  batteryVoltage = packet.substring(c5 + 1, c6).toFloat();
  tagMode = packet.substring(c6 + 1);

  return true;
}

uint32_t calculateMissedPackets(uint32_t currentPacketNumber) {
  uint32_t missed = 0;

  if (firstPacket) {
    firstPacket = false;
  } else {
    if (currentPacketNumber > lastPacketNumber + 1) {
      missed = currentPacketNumber - lastPacketNumber - 1;
    }
  }

  lastPacketNumber = currentPacketNumber;
  totalMissed += missed;

  return missed;
}

void forwardToAnchorA() {
  String relayPacket = "";
  relayPacket += "ANCHOR";
  relayPacket += ",";
  relayPacket += ANCHOR_ID;
  relayPacket += ",";
  relayPacket += tagID;
  relayPacket += ",";
  relayPacket += String(packetNumber);
  relayPacket += ",";
  relayPacket += String(lastTagRSSI);
  relayPacket += ",";
  relayPacket += String(lastTagSNR, 2);
  relayPacket += ",";
  relayPacket += String(lastMissed);
  relayPacket += ",";
  relayPacket += String(currentPDR, 2);
  relayPacket += ",";
  relayPacket += String(millis());

  Serial.print("[");
  Serial.print(ANCHOR_ID);
  Serial.print(" TX TO A] ");
  Serial.println(relayPacket);

  switchToFrequency(BACKHAUL_FREQ);

  LoRa.idle();
  LoRa.beginPacket();
  LoRa.print(relayPacket);
  LoRa.endPacket();

  delay(50);

  switchToFrequency(TAG_FREQ);

  Serial.print("[");
  Serial.print(ANCHOR_ID);
  Serial.println("] Back to TAG frequency.");
}

void setupLoRa() {
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_SS);
  LoRa.setPins(LORA_SS, LORA_RST, LORA_DIO0);

  Serial.println("Initializing LoRa relay anchor...");

  if (!LoRa.begin(TAG_FREQ)) {
    Serial.println("LoRa init failed!");
    while (1) delay(1000);
  }

  LoRa.setTxPower(17);
  LoRa.setSpreadingFactor(7);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.enableCrc();

  LoRa.receive();

  Serial.println("Relay anchor ready on TAG frequency.");
}

void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println();
  Serial.println("===================================");
  Serial.println("ECHO Tag - Relay Anchor B/C");
  Serial.print("Anchor ID: ");
  Serial.println(ANCHOR_ID);
  Serial.println("===================================");

  setupLoRa();
}

void loop() {
  int packetSize = LoRa.parsePacket();

  if (packetSize) {
    String received = "";

    while (LoRa.available()) {
      received += (char)LoRa.read();
    }

    int rssi = LoRa.packetRssi();
    float snr = LoRa.packetSnr();

    if (parseTagPacket(received)) {
      totalReceived++;

      lastTagRSSI = rssi;
      lastTagSNR = snr;
      lastMissed = calculateMissedPackets(packetNumber);

      uint32_t expected = totalReceived + totalMissed;
      if (expected > 0) {
        currentPDR = (totalReceived * 100.0) / expected;
      }

      Serial.println("--------------------------------");
      Serial.print("[");
      Serial.print(ANCHOR_ID);
      Serial.print(" RX TAG] ");
      Serial.println(received);

      Serial.print("RSSI: ");
      Serial.print(lastTagRSSI);
      Serial.print(" dBm | SNR: ");
      Serial.print(lastTagSNR);
      Serial.print(" dB | Missed: ");
      Serial.print(lastMissed);
      Serial.print(" | PDR: ");
      Serial.println(currentPDR);

      pendingForward = true;
      forwardStartTime = millis();
    }
  }

  if (pendingForward && millis() - forwardStartTime >= FORWARD_DELAY) {
    pendingForward = false;
    forwardToAnchorA();
  }
}