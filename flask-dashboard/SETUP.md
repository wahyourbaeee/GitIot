# Setup Flask Dashboard untuk Real-time Sensor Data

## 📦 Install Dependencies

Sebelum menjalankan aplikasi, install semua dependencies yang diperlukan:

```bash
cd flask-dashboard
pip install -r requirements.txt
```

Atau install manual:
```bash
pip install Flask flask-cors influxdb requests
```

## 🚀 Menjalankan Aplikasi

1. **Pastikan InfluxDB berjalan:**
   - InfluxDB harus berjalan di `192.168.1.6:8086`
   - Atau ubah konfigurasi di `app.py` sesuai IP InfluxDB Anda

2. **Jalankan Flask server:**
   ```bash
   cd flask-dashboard
   python app.py
   ```

3. **Buka dashboard di browser:**
   ```
   http://localhost:5000
   ```

## 🔌 Endpoint API

### 1. Menerima Data Sensor dari ESP8266
**POST** `/api/sensor`

**Request Body (JSON):**
```json
{
  "temperature": 28.5,
  "humidity": 65.2
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Data received and saved",
  "temperature": 28.5,
  "humidity": 65.2
}
```

### 2. Mendapatkan Data Sensor
**GET** `/api/data`

Mengembalikan data sensor 24 jam terakhir dari InfluxDB.

### 3. Status & Kontrol
- **GET** `/api/status` - Mendapatkan status kipas, lampu, dan feed stock
- **POST** `/api/control` - Kontrol aktuator (kipas, lampu, feed)

## 🔧 Konfigurasi

### Ubah IP InfluxDB
Edit `app.py`:
```python
influx_host = '192.168.1.6'  # Ganti dengan IP InfluxDB Anda
influx_port = 8086
influx_db = 'iot_kandang'
```

### Ubah IP Server untuk ESP8266
Edit `esp8266_sensor.ino`:
```cpp
const char* serverURL = "http://IP_SERVER_ANDA:5000/api/sensor";
```

**Cara cari IP server:**
- Windows: `ipconfig` → cari "IPv4 Address"
- Linux/Mac: `ifconfig` atau `ip addr`

## 📊 Real-time Update

Dashboard akan refresh otomatis setiap **5 detik** untuk menampilkan data terbaru dari sensor.

## 🐛 Troubleshooting

### Error: "flask_cors could not be resolved"
```bash
pip install flask-cors
```

### Error: "InfluxDB connection failed"
- Pastikan InfluxDB berjalan
- Cek IP dan port InfluxDB di `app.py`
- Pastikan database `iot_kandang` sudah dibuat

### Data tidak muncul di dashboard
- Cek apakah ESP8266 mengirim data (lihat Serial Monitor)
- Cek apakah data masuk ke InfluxDB
- Buka browser console (F12) untuk melihat error
- Pastikan interval refresh dashboard berjalan

### CORS Error
- Pastikan `flask-cors` sudah terinstall
- Cek apakah `CORS(app)` sudah ada di `app.py`

## 📝 Testing Endpoint

### Test dengan curl:
```bash
# Test endpoint sensor
curl -X POST http://localhost:5000/api/sensor \
  -H "Content-Type: application/json" \
  -d '{"temperature": 28.5, "humidity": 65.2}'

# Test get data
curl http://localhost:5000/api/data
```

### Test dengan Postman:
1. POST ke `http://localhost:5000/api/sensor`
2. Body → raw → JSON
3. Masukkan:
   ```json
   {
     "temperature": 28.5,
     "humidity": 65.2
   }
   ```

## 🔄 Alur Data

```
ESP8266 (Sensor) 
    ↓ HTTP POST
Flask API (/api/sensor)
    ↓ Write
InfluxDB (Database)
    ↓ Query
Flask API (/api/data)
    ↓ Fetch
Dashboard (Auto-refresh setiap 5 detik)
```

## ⚙️ Konfigurasi Lanjutan

### Ubah Interval Refresh Dashboard
Edit `templates/index.html`:
```javascript
setInterval(() => {
  loadData();
  loadStatus();
}, 5000);  // Ubah 5000 (5 detik) sesuai kebutuhan
```

### Ubah Interval Pengiriman ESP8266
Edit `esp8266_sensor.ino`:
```cpp
unsigned long timerDelay = 10000;  // Ubah sesuai kebutuhan (dalam ms)
```

