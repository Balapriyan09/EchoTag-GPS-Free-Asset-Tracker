#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include "esp_bt.h"

// ---------- Pins ----------
#define BUZZER_PIN 25
#define LED_PIN 27
#define BUTTON_PIN 14
#define BUZZER_FREQ 4000

// ---------- Wi-Fi AP ----------
const char* ssid = "BLETracker";
const char* password = "CHANGE_THIS_WIFI_AP_PASSWORD"; // Must be at least 8 characters

// ---------- Web server ----------
WebServer server(80);
DNSServer dnsServer;
const byte DNS_PORT = 53;

// ---------- BLE ----------
BLEScan* pBLEScan;
BLEUUID targetServiceUUID("12345678-1234-1234-1234-123456789abc");
int rssi = -70;

// ---------- Control ----------
bool buzzerState = false;
bool sleepEnabled = false;

// ---------- BLE Scan Callback ----------
class MyCallbacks : public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice advertisedDevice) override {
    if(advertisedDevice.haveServiceUUID() && advertisedDevice.isAdvertisingService(targetServiceUUID)) {
      rssi = advertisedDevice.getRSSI();
      Serial.printf("Target device found! RSSI: %d dBm\n", rssi);
    }
  }
};

float calculateDistance(int rssi) {
  int A = -59;
  float n = 2.7;
  return pow(10.0, ((float)(A - rssi)) / (10.0 * n));
}


// ---------- Setup ----------
void setup() {
  Serial.begin(115200);
  delay(100);

  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  digitalWrite(LED_PIN, LOW);
  noTone(BUZZER_PIN);

  // Release classic BT memory (not used)
  esp_bt_controller_mem_release(ESP_BT_MODE_CLASSIC_BT);

  // --- Start Wi-Fi AP first ---
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ssid, password);
  IPAddress ip = WiFi.softAPIP();
  Serial.print("AP Started, IP: "); Serial.println(ip);

  // --- DNS captive portal ---
  dnsServer.start(DNS_PORT, "*", ip);

  // --- Web server routes ---
  server.on("/", handleRoot);
  server.on("/toggleBuzzer", handleToggleBuzzer);
  server.on("/toggleSleep", handleToggleSleep);
  server.on("/rssi", handleRSSI);

  // Captive portal compatibility
  server.on("/hotspot-detect.html", [](){ server.send(200,"text/html","Success"); });
  server.on("/generate_204", [](){ server.send(200,"text/html","Success"); });
  server.on("/ncsi.txt", [](){ server.send(200,"text/html","Success"); });
  server.onNotFound(handleRoot);
  server.begin();

  // --- BLE scan setup ---
  BLEDevice::init("");
  pBLEScan = BLEDevice::getScan();
  pBLEScan->setActiveScan(true);
  pBLEScan->setAdvertisedDeviceCallbacks(new MyCallbacks());
  pBLEScan->setInterval(100);
  pBLEScan->setWindow(99);

  Serial.println("Setup complete. Connect to 'BLETracker' Wi-Fi to open portal.");
}

// ---------- Loop ----------
void loop() {
  dnsServer.processNextRequest();
  server.handleClient();

  // Hardware button for deep sleep
  if(digitalRead(BUTTON_PIN) == LOW) {
    Serial.println("Button pressed - Entering deep sleep...");
    delay(1000);
    noTone(BUZZER_PIN);
    digitalWrite(LED_PIN, LOW);
    esp_deep_sleep_start();
  }

  // Non-blocking BLE scan every 3 seconds
  static unsigned long lastScan = 0;
  if(millis() - lastScan > 3000) {
    lastScan = millis();

    // Start BLE scan (returns pointer)
    BLEScanResults* results = pBLEScan->start(2,false);
    if(results) {
      Serial.printf("Devices found: %d\n", results->getCount());
      // Don't clearResults() here to keep Wi-Fi AP responsive
    }
  }

  if (buzzerState || rssi < -80) {
    digitalWrite(LED_PIN, HIGH);
    tone(BUZZER_PIN, BUZZER_FREQ);
  } else {
    digitalWrite(LED_PIN, LOW);
    noTone(BUZZER_PIN);
  }
}


// ---------- Web Handlers ----------
void handleRoot() {
  String page = "<!DOCTYPE html><html><head><title>BLE Tracker</title>"
                "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                "<style>"
                "body{font-family:sans-serif;text-align:center;background:#f7f7f7;color:#222;} "
                "button{padding:12px;margin:8px;font-size:16px;border:none;border-radius:10px;cursor:pointer;} "
                ".on{background:#4CAF50;color:white;} "
                ".off{background:#f44336;color:white;}"
                "</style>"
                "<script>"
                "function updateRSSI(){"
                "fetch('/rssi').then(r=>r.text()).then(d=>{document.getElementById('rssi').innerText=d+' dBm';});"
                "}"
                "setInterval(updateRSSI,1000);"
                "</script>"
                "</head><body>"
                "<h2>BLE Tracker</h2>"
                "<p><b>Buzzer:</b> " + String(buzzerState?"ON":"OFF") + "</p>"
                "<button class='" + String(buzzerState?"off":"on") + "' onclick=\"location.href='/toggleBuzzer'\">Toggle Buzzer</button><br>"
                "<p><b>Sleep:</b> " + String(sleepEnabled?"ENABLED":"DISABLED") + "</p>"
                "<button class='" + String(sleepEnabled?"off":"on") + "' onclick=\"location.href='/toggleSleep'\">Toggle Sleep</button><br>"
                "<p><b>Target RSSI:</b> <span id='rssi'>" + String(rssi) + " dBm</span></p>"
                "<p><small>Press hardware button to enter sleep manually.</small></p>"
                "</body></html>";
  server.send(200,"text/html",page);
}

void handleToggleBuzzer() {
  buzzerState = !buzzerState;
  if(buzzerState) { digitalWrite(LED_PIN,HIGH); tone(BUZZER_PIN, BUZZER_FREQ); }
  else { digitalWrite(LED_PIN,LOW); noTone(BUZZER_PIN); }
  server.sendHeader("Location","/",true);
  server.send(303);
}

void handleToggleSleep() {
  sleepEnabled = !sleepEnabled;
  server.sendHeader("Location","/",true);
  server.send(303);
  if(sleepEnabled) {
    delay(1000);
    noTone(BUZZER_PIN);
    digitalWrite(LED_PIN,LOW);
    Serial.println("Entering deep sleep...");
    esp_deep_sleep_start();
  }
}

void handleRSSI() {
  float distance = calculateDistance(rssi);

  String response = "RSSI: " + String(rssi) + " dBm\n";
  response += "Distance: " + String(distance, 2) + " m";

  server.send(200, "text/plain", response);
}