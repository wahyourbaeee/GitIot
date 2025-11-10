/*
 * NodeMCU ESP8266 - Sensor Suhu & Kelembaban untuk Dashboard Kandang Ayam
 * Mengirim data ke Flask API endpoint
 * 
 * Hardware:
 * - NodeMCU ESP8266
 * - DHT22 atau DHT11 (sensor suhu & kelembaban)
 * 
 * Koneksi DHT22:
 * - VCC -> 3.3V
 * - GND -> GND
 * - DATA -> D4 (GPIO2)
 */

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClient.h>
#include <DHT.h>

// ========== KONFIGURASI WIFI ==========
const char* ssid = "W23";        // Ganti dengan SSID WiFi Anda
const char* password = "23232323ok";      // Ganti dengan password WiFi Anda

// ========== KONFIGURASI SERVER ==========
const char* serverURL = "http://192.168.1.6:5000/api/sensor";  // Ganti dengan IP server Flask Anda
// Jika Flask di komputer yang sama, gunakan IP komputer Anda
// Contoh: "http://192.168.1.100:5000/api/sensor"

// ========== KONFIGURASI SENSOR ==========
#define DHTPIN D4        // Pin data DHT (GPIO2 pada NodeMCU)
#define DHTTYPE DHT22    // Tipe sensor: DHT22 atau DHT11

DHT dht(DHTPIN, DHTTYPE);

// ========== VARIABEL ==========
unsigned long lastTime = 0;
unsigned long timerDelay = 10000;  // Kirim data setiap 10 detik (10000ms)

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n=== NodeMCU ESP8266 - Sensor Kandang Ayam ===");
  
  // Inisialisasi sensor DHT
  dht.begin();
  Serial.println("DHT sensor initialized");
  
  // Koneksi WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    Serial.print("Signal strength (RSSI): ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  } else {
    Serial.println("\nWiFi connection failed!");
    Serial.println("Please check your SSID and password");
  }
  
  Serial.println("Setup complete!");
  Serial.println("====================\n");
}

void loop() {
  // Cek koneksi WiFi
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected. Reconnecting...");
    WiFi.begin(ssid, password);
    delay(5000);
    return;
  }
  
  // Baca data sensor setiap interval
  if ((millis() - lastTime) > timerDelay) {
    // Baca suhu dan kelembaban
    float temperature = dht.readTemperature();
    float humidity = dht.readHumidity();
    
    // Cek apakah pembacaan valid
    if (isnan(temperature) || isnan(humidity)) {
      Serial.println("Failed to read from DHT sensor!");
      lastTime = millis();
      return;
    }
    
    // Tampilkan di Serial Monitor
    Serial.println("\n--- Sensor Reading ---");
    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.println(" °C");
    Serial.print("Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");
    
    // Kirim data ke server
    sendSensorData(temperature, humidity);
    
    lastTime = millis();
  }
  
  delay(1000);  // Delay kecil untuk stabilitas
}

void sendSensorData(float temp, float hum) {
  if (WiFi.status() == WL_CONNECTED) {
    WiFiClient client;
    HTTPClient http;
    
    // Mulai koneksi HTTP
    http.begin(client, serverURL);
    http.addHeader("Content-Type", "application/json");
    
    // Buat JSON payload
    String jsonPayload = "{";
    jsonPayload += "\"temperature\":" + String(temp, 2) + ",";
    jsonPayload += "\"humidity\":" + String(hum, 2);
    jsonPayload += "}";
    
    Serial.println("\n--- Sending Data ---");
    Serial.print("URL: ");
    Serial.println(serverURL);
    Serial.print("Payload: ");
    Serial.println(jsonPayload);
    
    // Kirim POST request
    int httpResponseCode = http.POST(jsonPayload);
    
    if (httpResponseCode > 0) {
      Serial.print("HTTP Response code: ");
      Serial.println(httpResponseCode);
      
      String response = http.getString();
      Serial.print("Server response: ");
      Serial.println(response);
      
      if (httpResponseCode == 200) {
        Serial.println("✓ Data sent successfully!");
      } else {
        Serial.println("✗ Server returned error");
      }
    } else {
      Serial.print("✗ Error sending data: ");
      Serial.println(httpResponseCode);
      Serial.println("Check if Flask server is running and IP address is correct");
    }
    
    http.end();
  } else {
    Serial.println("WiFi not connected!");
  }
  
  Serial.println("-------------------\n");
}

