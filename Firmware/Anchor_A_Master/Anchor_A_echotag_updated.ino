#include <SPI.h>
#include <LoRa.h>
#include <WiFi.h>
#include <WiFiUdp.h>

// =======================
// WiFi Credentials
// =======================
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Raspberry Pi IP and UDP port
const char* pi_ip = "YOUR_RASPBERRY_PI_IP";
const int pi_port = 5005;

WiFiUDP udp;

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
// Timing
// =======================
const unsigned long BACKHAUL_LISTEN_WINDOW = 1800; // ms

// =======================
// Anchor data structure
// =======================
struct AnchorData {
  bool seen;
  String tagID;
  uint32_t packetNumber;
  int rssi;
  float snr;
  uint32_t missed;
  float pdr;
  uint32_t timeMs;
};

AnchorData dataA;
AnchorData dataB;
AnchorData dataC;

bool backhaulMode = false;
unsigned long backhaulStartTime = 0;

String currentTagID = "";
uint32_t currentPacketNumber = 0;
String currentMotion = "UNKNOWN";

// =======================
// Clear Anchor Data
// =======================
void clearAnchorData() {
  dataA.seen = false;
  dataB.seen = false;
  dataC.seen = false;

  dataA.tagID = "";
  dataB.tagID = "";
  dataC.tagID = "";

  dataA.packetNumber = 0;
  dataB.packetNumber = 0;
  dataC.packetNumber = 0;

  dataA.rssi = 0;
  dataB.rssi = 0;
  dataC.rssi = 0;

  dataA.snr = 0;
  dataB.snr = 0;
  dataC.snr = 0;

  dataA.missed = 0;
  dataB.missed = 0;
  dataC.missed = 0;

  dataA.pdr = 0;
  dataB.pdr = 0;
  dataC.pdr = 0;

  dataA.timeMs = 0;
  dataB.timeMs = 0;
  dataC.timeMs = 0;
}

// =======================
// Switch LoRa Frequency
// =======================
void switchToFrequency(long freq) {
  LoRa.idle();
  LoRa.setFrequency(freq);
  delay(10);
  LoRa.receive();
}

// =======================
// Parse TAG Packet
// Expected:
// TAG,ECHO_001,packet_no,timestamp,motion,battery,mode
// =======================
bool parseTagPacket(String packet) {
  int c1 = packet.indexOf(',');
  int c2 = packet.indexOf(',', c1 + 1);
  int c3 = packet.indexOf(',', c2 + 1);
  int c4 = packet.indexOf(',', c3 + 1);
  int c5 = packet.indexOf(',', c4 + 1);
  int c6 = packet.indexOf(',', c5 + 1);

  if (c1 < 0 || c2 < 0 || c3 < 0) {
    return false;
  }

  String type = packet.substring(0, c1);

  if (type != "TAG") {
    return false;
  }

  currentTagID = packet.substring(c1 + 1, c2);
  currentPacketNumber = packet.substring(c2 + 1, c3).toInt();

  // Motion field is optional-safe
  if (c4 > 0 && c5 > 0) {
    currentMotion = packet.substring(c4 + 1, c5);
  } else {
    currentMotion = "UNKNOWN";
  }

  return true;
}

// =======================
// Parse Relay Anchor Packet
// Expected:
// ANCHOR,B,ECHO_001,25,-72,8.50,0,100.00,76200
// =======================
bool parseAnchorPacket(String packet) {
  int c1 = packet.indexOf(',');
  int c2 = packet.indexOf(',', c1 + 1);
  int c3 = packet.indexOf(',', c2 + 1);
  int c4 = packet.indexOf(',', c3 + 1);
  int c5 = packet.indexOf(',', c4 + 1);
  int c6 = packet.indexOf(',', c5 + 1);
  int c7 = packet.indexOf(',', c6 + 1);
  int c8 = packet.indexOf(',', c7 + 1);

  if (c1 < 0 || c2 < 0 || c3 < 0 || c4 < 0 || c5 < 0 || c6 < 0 || c7 < 0 || c8 < 0) {
    return false;
  }

  String type = packet.substring(0, c1);

  if (type != "ANCHOR") {
    return false;
  }

  String anchorID = packet.substring(c1 + 1, c2);
  String tagID = packet.substring(c2 + 1, c3);
  uint32_t pktNo = packet.substring(c3 + 1, c4).toInt();
  int rssi = packet.substring(c4 + 1, c5).toInt();
  float snr = packet.substring(c5 + 1, c6).toFloat();
  uint32_t missed = packet.substring(c6 + 1, c7).toInt();
  float pdr = packet.substring(c7 + 1, c8).toFloat();
  uint32_t timeMs = packet.substring(c8 + 1).toInt();

  AnchorData *target = nullptr;

  if (anchorID == "B") {
    target = &dataB;
  } else if (anchorID == "C") {
    target = &dataC;
  } else {
    return false;
  }

  target->seen = true;
  target->tagID = tagID;
  target->packetNumber = pktNo;
  target->rssi = rssi;
  target->snr = snr;
  target->missed = missed;
  target->pdr = pdr;
  target->timeMs = timeMs;

  return true;
}

// =======================
// Print Anchor Data
// =======================
void printAnchorData(String id, AnchorData d) {
  Serial.print("Anchor ");
  Serial.print(id);
  Serial.print(": ");

  if (!d.seen) {
    Serial.println("NO DATA");
    return;
  }

  Serial.print("RSSI=");
  Serial.print(d.rssi);
  Serial.print(" dBm | SNR=");
  Serial.print(d.snr, 2);
  Serial.print(" dB | Missed=");
  Serial.print(d.missed);
  Serial.print(" | PDR=");
  Serial.print(d.pdr, 2);
  Serial.println("%");
}

// =======================
// Convert Anchor Data to JSON
// =======================
String anchorToJSON(String id, AnchorData d) {
  String json = "";

  json += "\"";
  json += id;
  json += "\":{";

  json += "\"seen\":";
  json += d.seen ? "true" : "false";
  json += ",";

  json += "\"rssi\":";
  json += String(d.rssi);
  json += ",";

  json += "\"snr\":";
  json += String(d.snr, 2);
  json += ",";

  json += "\"pdr\":";
  json += String(d.pdr, 2);
  json += ",";

  json += "\"missed\":";
  json += String(d.missed);

  json += "}";

  return json;
}

// =======================
// Send Combined Data to Raspberry Pi
// =======================
void sendCombinedDataToPi() {
  String json = "{";

  json += "\"tag_id\":\"";
  json += currentTagID;
  json += "\",";

  json += "\"packet_number\":";
  json += String(currentPacketNumber);
  json += ",";

  json += "\"motion\":\"";
  json += currentMotion;
  json += "\",";

  json += "\"timestamp\":";
  json += String(millis());
  json += ",";

  json += "\"anchors\":{";
  json += anchorToJSON("A", dataA);
  json += ",";
  json += anchorToJSON("B", dataB);
  json += ",";
  json += anchorToJSON("C", dataC);
  json += "}";

  json += "}";

  Serial.println("[UDP TO RASPBERRY PI]");
  Serial.println(json);

  udp.beginPacket(pi_ip, pi_port);
  udp.print(json);
  udp.endPacket();
}

// =======================
// Print Combined Result + Send to Pi
// =======================
void printCombinedResult() {
  Serial.println();
  Serial.println("========== COMBINED ANCHOR RESULT ==========");
  Serial.print("Tag ID: ");
  Serial.println(currentTagID);
  Serial.print("Packet Number: ");
  Serial.println(currentPacketNumber);
  Serial.print("Motion: ");
  Serial.println(currentMotion);

  printAnchorData("A", dataA);
  printAnchorData("B", dataB);
  printAnchorData("C", dataC);

  String strongest = "NONE";
  int bestRSSI = -999;

  if (dataA.seen && dataA.rssi > bestRSSI) {
    bestRSSI = dataA.rssi;
    strongest = "A";
  }

  if (dataB.seen && dataB.rssi > bestRSSI) {
    bestRSSI = dataB.rssi;
    strongest = "B";
  }

  if (dataC.seen && dataC.rssi > bestRSSI) {
    bestRSSI = dataC.rssi;
    strongest = "C";
  }

  Serial.print("Strongest Anchor: ");
  Serial.println(strongest);

  if (strongest != "NONE") {
    Serial.print("Estimated Zone: NEAR_ANCHOR_");
    Serial.println(strongest);
  } else {
    Serial.println("Estimated Zone: NO_DATA");
  }

  Serial.println("============================================");
  Serial.println();

  // New addition: send same combined data to Raspberry Pi
  sendCombinedDataToPi();
}

// =======================
// Setup WiFi
// =======================
void setupWiFi() {
  Serial.println("Connecting Anchor A to WiFi...");
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  int retryCount = 0;

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    retryCount++;

    if (retryCount > 40) {
      Serial.println();
      Serial.println("WiFi connection failed. Restarting...");
      ESP.restart();
    }
  }

  Serial.println();
  Serial.println("WiFi connected.");
  Serial.print("Anchor A IP: ");
  Serial.println(WiFi.localIP());

  Serial.print("Raspberry Pi IP: ");
  Serial.println(pi_ip);
  Serial.print("Raspberry Pi UDP Port: ");
  Serial.println(pi_port);
}

// =======================
// Setup LoRa
// =======================
void setupLoRa() {
  SPI.begin(LORA_SCK, LORA_MISO, LORA_MOSI, LORA_SS);
  LoRa.setPins(LORA_SS, LORA_RST, LORA_DIO0);

  Serial.println("Initializing Anchor A LoRa...");

  if (!LoRa.begin(TAG_FREQ)) {
    Serial.println("LoRa init failed!");
    while (1) {
      delay(1000);
    }
  }

  LoRa.setTxPower(17);
  LoRa.setSpreadingFactor(7);
  LoRa.setSignalBandwidth(125E3);
  LoRa.setCodingRate4(5);
  LoRa.enableCrc();

  LoRa.receive();

  Serial.println("Anchor A ready on TAG frequency.");
}

// =======================
// Setup
// =======================
void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println();
  Serial.println("===================================");
  Serial.println("ECHO Tag - Anchor A Master Gateway");
  Serial.println("F1: Receive Tag");
  Serial.println("F2: Receive Anchor B/C");
  Serial.println("WiFi UDP: Send to Raspberry Pi");
  Serial.println("===================================");

  clearAnchorData();

  setupWiFi();
  setupLoRa();
}

// =======================
// Main Loop
// =======================
void loop() {
  int packetSize = LoRa.parsePacket();

  if (packetSize) {
    String received = "";

    while (LoRa.available()) {
      received += (char)LoRa.read();
    }

    int packetRSSI = LoRa.packetRssi();
    float packetSNR = LoRa.packetSnr();

    if (!backhaulMode) {
      // Listening on TAG frequency
      if (parseTagPacket(received)) {
        clearAnchorData();

        dataA.seen = true;
        dataA.tagID = currentTagID;
        dataA.packetNumber = currentPacketNumber;
        dataA.rssi = packetRSSI;
        dataA.snr = packetSNR;
        dataA.missed = 0;
        dataA.pdr = 100.0;
        dataA.timeMs = millis();

        Serial.println("--------------------------------");
        Serial.print("[A RX TAG] ");
        Serial.println(received);
        Serial.print("A RSSI=");
        Serial.print(packetRSSI);
        Serial.print(" dBm | SNR=");
        Serial.println(packetSNR, 2);

        Serial.println("[A] Switching to BACKHAUL frequency to receive B/C...");

        switchToFrequency(BACKHAUL_FREQ);
        backhaulMode = true;
        backhaulStartTime = millis();
      }
    } else {
      // Listening on BACKHAUL frequency
      if (parseAnchorPacket(received)) {
        Serial.print("[A RX RELAY] ");
        Serial.println(received);
      }
    }
  }

  if (backhaulMode && millis() - backhaulStartTime >= BACKHAUL_LISTEN_WINDOW) {
    printCombinedResult();

    Serial.println("[A] Switching back to TAG frequency.");
    switchToFrequency(TAG_FREQ);

    backhaulMode = false;
  }
}