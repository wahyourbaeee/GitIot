# Troubleshooting - Data Tidak Tersimpan di InfluxDB

## 🔍 Checklist Debugging

### 1. Cek Koneksi InfluxDB

**Saat menjalankan Flask, pastikan melihat output:**
```
InfluxDB connected successfully to 192.168.1.6:8086
```

**Jika muncul error:**
```
ERROR: InfluxDB connection failed: ...
```
**Solusi:**
- Pastikan InfluxDB berjalan di `192.168.1.6:8086`
- Cek IP InfluxDB di `app.py` sesuai dengan IP server Anda
- Pastikan firewall tidak memblokir port 8086
- Test koneksi: buka browser ke `http://192.168.1.6:8086`

### 2. Cek Data Masuk dari ESP8266

**Saat ESP8266 mengirim data, di console Flask harus muncul:**
```
✓ Data saved to InfluxDB: temp=28.5°C, humidity=65.2%
```

**Jika muncul:**
```
⚠ InfluxDB client not available - data not saved
```
**Artinya:** InfluxDB tidak terhubung, cek koneksi InfluxDB.

**Jika muncul:**
```
✗ Error saving to InfluxDB: ...
```
**Artinya:** Ada error saat menyimpan, cek error message.

### 3. Cek Data di InfluxDB

**Test query langsung ke InfluxDB:**

Gunakan InfluxDB CLI atau web interface:
```sql
USE iot_kandang
SELECT * FROM kandang_data ORDER BY time DESC LIMIT 10
```

**Atau test via HTTP:**
```bash
curl -G 'http://192.168.1.6:8086/query' \
  --data-urlencode "db=iot_kandang" \
  --data-urlencode "q=SELECT * FROM kandang_data ORDER BY time DESC LIMIT 10"
```

### 4. Cek Dashboard Mengambil Data

**Buka browser console (F12) dan lihat:**
- Network tab: cek request ke `/api/data`
- Console tab: cek log "Data received: ..."

**Jika tidak ada data:**
- Cek apakah endpoint `/api/data` mengembalikan data
- Test manual: buka `http://localhost:5000/api/data` di browser

### 5. Test Manual Endpoint

**Test endpoint sensor:**
```bash
curl -X POST http://localhost:5000/api/sensor \
  -H "Content-Type: application/json" \
  -d '{"temperature": 28.5, "humidity": 65.2}'
```

**Response harus:**
```json
{
  "status": "success",
  "message": "Data received and saved",
  "temperature": 28.5,
  "humidity": 65.2
}
```

**Test get data:**
```bash
curl http://localhost:5000/api/data
```

## 🐛 Masalah Umum

### Masalah 1: "InfluxDB connection failed"

**Penyebab:**
- InfluxDB tidak berjalan
- IP atau port salah
- Firewall memblokir

**Solusi:**
1. Pastikan InfluxDB berjalan
2. Cek IP di `app.py` sesuai dengan IP server InfluxDB
3. Test koneksi dengan ping atau curl

### Masalah 2: "Data not saved" tapi tidak ada error

**Penyebab:**
- Database belum dibuat
- Permission issue

**Solusi:**
1. Cek log Flask saat startup - harus ada "Database created" atau "Database already exists"
2. Buat database manual di InfluxDB:
   ```sql
   CREATE DATABASE iot_kandang
   ```

### Masalah 3: Data masuk tapi tidak muncul di dashboard

**Penyebab:**
- Format waktu tidak sesuai
- Query InfluxDB salah
- Dashboard tidak refresh

**Solusi:**
1. Cek browser console (F12) untuk error
2. Cek Network tab - apakah request ke `/api/data` berhasil
3. Hard refresh browser (Ctrl+F5)
4. Cek log Flask - harus ada "Retrieved X data points from InfluxDB"

### Masalah 4: ESP8266 tidak bisa kirim data

**Penyebab:**
- WiFi tidak connect
- IP server salah
- CORS error

**Solusi:**
1. Cek Serial Monitor ESP8266 - harus ada "WiFi connected"
2. Cek IP server di kode ESP8266 sesuai dengan IP komputer Flask
3. Pastikan ESP8266 dan server dalam jaringan WiFi yang sama
4. Cek log Flask - harus ada request POST ke `/api/sensor`

## 📊 Monitoring Real-time

**Untuk melihat data real-time di console Flask:**

Saat ada data masuk, akan muncul:
```
✓ Data saved to InfluxDB: temp=28.5°C, humidity=65.2%
✓ Retrieved 10 data points from InfluxDB
```

**Untuk melihat data di dashboard:**
- Buka browser console (F12)
- Lihat log "Data received: ..."
- Cek apakah data array tidak kosong

## 🔧 Perbaikan Cepat

### Reset Database
```sql
DROP DATABASE iot_kandang
CREATE DATABASE iot_kandang
```

### Restart Flask
```bash
# Stop Flask (Ctrl+C)
# Start lagi
cd flask-dashboard
python app.py
```

### Clear Browser Cache
- Tekan Ctrl+Shift+Delete
- Clear cache dan cookies
- Hard refresh (Ctrl+F5)

## 📝 Log yang Harus Muncul

**Saat Flask start:**
```
InfluxDB connected successfully to 192.168.1.6:8086
Database 'iot_kandang' already exists
 * Running on http://0.0.0.0:5000
```

**Saat ESP8266 kirim data:**
```
✓ Data saved to InfluxDB: temp=28.5°C, humidity=65.2%
```

**Saat dashboard request data:**
```
✓ Retrieved 10 data points from InfluxDB
```

Jika log ini tidak muncul, ada masalah yang perlu diperbaiki.

