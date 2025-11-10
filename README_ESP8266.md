# Setup NodeMCU ESP8266 untuk Dashboard Kandang Ayam

## 📋 Daftar Hardware
- NodeMCU ESP8266
- Sensor DHT22 atau DHT11
- Kabel jumper

## 🔌 Koneksi Hardware

### DHT22 ke NodeMCU:
```
DHT22 VCC  → NodeMCU 3.3V
DHT22 GND  → NodeMCU GND
DHT22 DATA → NodeMCU D4 (GPIO2)
```

### DHT11 ke NodeMCU:
```
DHT11 VCC  → NodeMCU 3.3V
DHT11 GND  → NodeMCU GND
DHT11 DATA → NodeMCU D4 (GPIO2)
```

**Catatan:** Jika menggunakan DHT11, ubah `#define DHTTYPE DHT11` di kode Arduino.

## 📦 Library yang Diperlukan

Install library berikut di Arduino IDE:
1. **ESP8266WiFi** (sudah termasuk dengan ESP8266 board)
2. **ESP8266HTTPClient** (sudah termasuk dengan ESP8266 board)
3. **DHT sensor library** oleh Adafruit
   - Install via Library Manager: Tools → Manage Libraries → cari "DHT sensor library"

## ⚙️ Konfigurasi

### 1. Install Board ESP8266 di Arduino IDE
- File → Preferences
- Tambahkan URL: `http://arduino.esp8266.com/stable/package_esp8266com_index.json`
- Tools → Board → Boards Manager → cari "ESP8266" → Install

### 2. Pilih Board
- Tools → Board → NodeMCU 1.0 (ESP-12E Module)
- Port: Pilih COM port yang sesuai

### 3. Edit Kode (`esp8266_sensor.ino`)

Ubah konfigurasi berikut:

```cpp
// WiFi Settings
const char* ssid = "NAMA_WIFI_ANDA";        // Ganti dengan SSID WiFi
const char* password = "PASSWORD_WIFI";      // Ganti dengan password WiFi

// Server Settings
const char* serverURL = "http://192.168.1.6:5000/api/sensor";  
// Ganti dengan IP komputer yang menjalankan Flask
// Cek IP dengan: ipconfig (Windows) atau ifconfig (Linux/Mac)
```

### 4. Cari IP Address Server Flask

**Windows:**
```cmd
ipconfig
```
Cari "IPv4 Address" (contoh: 192.168.1.100)

**Linux/Mac:**
```bash
ifconfig
```
atau
```bash
ip addr
```

### 5. Upload Kode ke ESP8266
- Klik Upload di Arduino IDE
- Tunggu sampai selesai
- Buka Serial Monitor (115200 baud) untuk melihat log

## 🧪 Testing

1. **Pastikan Flask server berjalan:**
   ```bash
   cd flask-dashboard
   python app.py
   ```

2. **Buka Serial Monitor di Arduino IDE:**
   - Tools → Serial Monitor
   - Set baud rate ke 115200
   - Anda akan melihat:
     - Status koneksi WiFi
     - IP address ESP8266
     - Data sensor yang dibaca
     - Status pengiriman ke server

3. **Cek Dashboard:**
   - Buka browser: `http://localhost:5000`
   - Data akan muncul secara real-time setiap 5 detik

## 🔍 Troubleshooting

### ESP8266 tidak bisa connect WiFi
- Pastikan SSID dan password benar
- Pastikan ESP8266 dalam jangkauan WiFi
- Cek di Serial Monitor untuk error message

### Data tidak masuk ke dashboard
- Pastikan Flask server berjalan
- Cek IP address server di kode ESP8266
- Pastikan ESP8266 dan server dalam jaringan WiFi yang sama
- Cek firewall tidak memblokir port 5000
- Lihat Serial Monitor untuk error HTTP

### Sensor tidak membaca data
- Cek koneksi kabel sensor
- Pastikan pin DATA terhubung ke D4
- Cek apakah sensor DHT22/DHT11 masih berfungsi
- Pastikan library DHT sudah terinstall

### Error "Failed to read from DHT sensor"
- Tambahkan resistor 10kΩ pull-up antara DATA dan VCC (jika belum ada)
- Atau gunakan DHT22 yang sudah ada resistor internal
- Cek koneksi kabel

## 📊 Format Data

ESP8266 mengirim data dalam format JSON:
```json
{
  "temperature": 28.50,
  "humidity": 65.20
}
```

Data akan disimpan ke InfluxDB dengan measurement `kandang_data` dan ditampilkan di dashboard secara real-time.

## ⏱️ Interval Pengiriman

Default: setiap 10 detik (10000ms)

Ubah di kode:
```cpp
unsigned long timerDelay = 10000;  // Ubah nilai ini (dalam milidetik)
```

## 🔄 Update Real-time

Dashboard akan refresh otomatis setiap 5 detik untuk menampilkan data terbaru dari sensor.

