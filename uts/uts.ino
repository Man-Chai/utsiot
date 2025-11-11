#include "DHT.h"

#define DHT_PIN        27
#define LED_HIJAU_PIN  12
#define LED_KUNING_PIN 32
#define LED_MERAH_PIN  4     // Gunakan pin output
#define RELAY_PIN      25
#define BUZZER_PIN     33
#define DHTTYPE        DHT22

DHT dht(DHT_PIN, DHTTYPE);

void setup() {
  Serial.begin(115200);
  dht.begin();

  pinMode(LED_HIJAU_PIN, OUTPUT);
  pinMode(LED_KUNING_PIN, OUTPUT);
  pinMode(LED_MERAH_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);

  // Semua OFF di awal
  digitalWrite(LED_HIJAU_PIN, LOW);
  digitalWrite(LED_KUNING_PIN, LOW);
  digitalWrite(LED_MERAH_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  delay(2000);
  float suhu = dht.readTemperature();

  if (isnan(suhu)) {
    Serial.println("Sensor gagal dibaca!");
    return;
  }

  Serial.print("Suhu: ");
  Serial.print(suhu);
  Serial.println(" °C");

  // Reset semua aktuator dulu
  digitalWrite(LED_HIJAU_PIN, LOW);
  digitalWrite(LED_KUNING_PIN, LOW);
  digitalWrite(LED_MERAH_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(RELAY_PIN, LOW);

  // Logika suhu
  if (suhu > 35) {
    digitalWrite(LED_MERAH_PIN, HIGH);
    digitalWrite(BUZZER_PIN, HIGH);
    digitalWrite(RELAY_PIN, HIGH);
    Serial.println("Kondisi: PANAS");
  } else if (suhu >= 30) {
    digitalWrite(LED_KUNING_PIN, HIGH);
    Serial.println("Kondisi: HANGAT");
  } else {
    digitalWrite(LED_HIJAU_PIN, HIGH);
    Serial.println("Kondisi: NORMAL");
  }
}
