#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <MFRC522.h>
#include <Servo.h>

#include <Adafruit_AHTX0.h>
#include "ScioSense_ENS160.h"

// Wi-Fi podatki in naslov Raspberry Pija so v secrets.h (ni v repozitoriju).
// Kopiraj secrets.example.h v secrets.h in vpiši svoje podatke.
#include "secrets.h"

// =======================
// PINI
// =======================

// I2C
#define SDA_PIN 21
#define SCL_PIN 22

// Ultrasonic
#define TRIG_PIN 18
#define ECHO_PIN 19

// Rele
#define RELAY_PIN 23

// RFID
#define SS_PIN 5
#define RST_PIN 27

// Servo
#define SERVO_PIN 13

// =======================
// ULTRASONIC
// =======================

#define HAND_THRESHOLD_CM 25.0
#define HAND_COOLDOWN_MS 800

bool lightOn = false;
bool handDetected = false;
unsigned long lastTriggerTime = 0;

// =======================
// RFID + SERVO
// =======================

MFRC522 rfid(SS_PIN, RST_PIN);
Servo doorServo;

byte allowedUID[4] = {0xDE, 0xAD, 0xBE, 0xEF};

bool doorOpen = false;
unsigned long doorTimer = 0;

// =======================
// SENZORJI
// =======================

Adafruit_AHTX0 aht;
ScioSense_ENS160 ens(ENS160_I2CADDR_1);

// =======================
// ENS160 helper
// =======================

static uint16_t toENS210_T(float tempC) {
  float K = tempC + 273.15f;
  int32_t raw = (int32_t)lroundf(K * 64.0f);
  if (raw < 0) raw = 0;
  if (raw > 65535) raw = 65535;
  return (uint16_t)raw;
}

static uint16_t toENS210_RH(float rh) {
  if (rh < 0) rh = 0;
  if (rh > 100) rh = 100;
  int32_t raw = (int32_t)lroundf(rh * 512.0f);
  if (raw < 0) raw = 0;
  if (raw > 65535) raw = 65535;
  return (uint16_t)raw;
}

// =======================
// WIFI
// =======================

void wifiConnect() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);

  Serial.print("Connecting WiFi");

  uint32_t t0 = millis();

  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 15000) {
    delay(300);
    Serial.print(".");
  }

  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("WiFi OK: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("WiFi FAILED");
  }
}

// =======================
// ULTRASONIC
// =======================

float readDistanceCM() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  uint32_t duration = pulseIn(ECHO_PIN, HIGH, 25000UL);

  if (duration == 0) return NAN;

  return (duration * 0.0343f) / 2.0f;
}

void handleUltrasonicToggle() {
  float dist = readDistanceCM();
  if (isnan(dist)) return;

  unsigned long now = millis();

  if (dist <= HAND_THRESHOLD_CM) {
    if (!handDetected && (now - lastTriggerTime > HAND_COOLDOWN_MS)) {
      lightOn = !lightOn;
      digitalWrite(RELAY_PIN, lightOn ? HIGH : LOW);

      lastTriggerTime = now;
      handDetected = true;

      Serial.println(lightOn ? "LIGHT ON" : "LIGHT OFF");
    }
  } else {
    handDetected = false;
  }
}

// =======================
// RFID
// =======================

void handleRFID() {

  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial())
    return;

  Serial.print("UID: ");

  bool match = true;

  for (byte i = 0; i < rfid.uid.size; i++) {
    Serial.print(rfid.uid.uidByte[i], HEX);
    Serial.print(" ");

    if (rfid.uid.uidByte[i] != allowedUID[i]) {
      match = false;
    }
  }

  Serial.println();

  if (match) {
    Serial.println("ACCESS GRANTED");

    doorServo.write(90);
    doorOpen = true;
    doorTimer = millis();

  } else {
    Serial.println("ACCESS DENIED");
  }

  rfid.PICC_HaltA();
}

// =======================
// HTTP POST
// =======================

void postToPi(float tC, float rh, uint8_t aqi, uint16_t tvoc, uint16_t eco2, float dist) {

  if (WiFi.status() != WL_CONNECTED) return;

  String json = "{";
  json += "\"temperature\":" + String(tC, 1) + ",";
  json += "\"humidity\":" + String(rh, 1) + ",";
  json += "\"aqi\":" + String(aqi) + ",";
  json += "\"tvoc\":" + String(tvoc) + ",";
  json += "\"eco2\":" + String(eco2) + ",";

  if (isnan(dist))
    json += "\"distance_cm\":null,";
  else
    json += "\"distance_cm\":" + String(dist, 1) + ",";

  json += "\"light\":" + String(lightOn ? "true" : "false") + ",";
  json += "\"door\":" + String(doorOpen ? "true" : "false");

  json += "}";

  HTTPClient http;
  http.begin(PI_URL);
  http.addHeader("Content-Type", "application/json");

  int code = http.POST(json);

  http.end();

  Serial.print("POST ");
  Serial.print(code);
  Serial.print(" -> ");
  Serial.println(json);
}

// =======================
// SETUP
// =======================

void setup() {

  Serial.begin(115200);
  delay(1500);

  Wire.begin(SDA_PIN, SCL_PIN);
  Wire.setClock(100000);

  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);

  SPI.begin();
  rfid.PCD_Init();

  doorServo.attach(SERVO_PIN);
  doorServo.write(0);

  Serial.println("=== SENSOR ESP START ===");

  if (!aht.begin()) {
    Serial.println("AHT ERROR");
    while (1);
  }

  if (!ens.begin()) {
    Serial.println("ENS160 ERROR");
    while (1);
  }

  ens.setMode(ENS160_OPMODE_STD);

  wifiConnect();
}

// =======================
// LOOP
// =======================

void loop() {

  if (WiFi.status() != WL_CONNECTED)
    wifiConnect();

  handleUltrasonicToggle();
  handleRFID();

  if (doorOpen && millis() - doorTimer > 3000) {
    doorServo.write(0);
    doorOpen = false;
  }

  sensors_event_t humidity, temperature;
  aht.getEvent(&humidity, &temperature);

  float tC = temperature.temperature;
  float rh = humidity.relative_humidity;

  ens.set_envdata210(toENS210_T(tC), toENS210_RH(rh));

  uint8_t aqi = 0;
  uint16_t tvoc = 0, eco2 = 0;

  if (ens.measure()) {
    aqi  = ens.getAQI();
    tvoc = ens.getTVOC();
    eco2 = ens.geteCO2();
  }

  float dist = readDistanceCM();

  postToPi(tC, rh, aqi, tvoc, eco2, dist);

  delay(2000);
}
