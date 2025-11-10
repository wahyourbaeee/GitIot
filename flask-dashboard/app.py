from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import influxdb
import requests
from influxdb import InfluxDBClient
from datetime import datetime, timedelta
import json
import os

# Get the directory where this script is located
basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__, 
            static_folder=os.path.join(basedir, 'static'),
            static_url_path='/static')

# Enable CORS untuk ESP8266
CORS(app)

# - InfluxDB Configuration
influx_host = '192.168.1.6'
influx_port = 8086
influx_db = 'iot_kandang'

# Inisialisasi InfluxDB client
client = None
try:
    client = InfluxDBClient(host=influx_host, port=influx_port, database=influx_db)
    # Test koneksi
    client.ping()
    # Buat database jika belum ada
    databases = client.get_list_database()
    db_exists = any(db['name'] == influx_db for db in databases)
    if not db_exists:
        client.create_database(influx_db)
        print(f"Database '{influx_db}' created successfully")
    else:
        print(f"Database '{influx_db}' already exists")
    # Switch ke database
    client.switch_database(influx_db)
    print(f"InfluxDB connected successfully to {influx_host}:{influx_port}")
except Exception as e:
    print(f"ERROR: InfluxDB connection failed: {e}")
    print(f"Make sure InfluxDB is running at {influx_host}:{influx_port}")
    client = None

# File untuk menyimpan data status dan jadwal
STATUS_FILE = 'status.json'
SCHEDULE_FILE = 'schedule.json'

# Inisialisasi file status jika belum ada
def init_status_file():
    if not os.path.exists(STATUS_FILE):
        default_status = {
            'fan_status': False,
            'light_status': False,
            'feed_stock': 75  # persentase
        }
        with open(STATUS_FILE, 'w') as f:
            json.dump(default_status, f)

# Inisialisasi file jadwal jika belum ada
def init_schedule_file():
    if not os.path.exists(SCHEDULE_FILE):
        default_schedule = [
            {'time': '06:00', 'enabled': True},
            {'time': '12:00', 'enabled': True},
            {'time': '18:00', 'enabled': True}
        ]
        with open(SCHEDULE_FILE, 'w') as f:
            json.dump(default_schedule, f)

init_status_file()
init_schedule_file()

# route untuk dashboard
@app.route('/')
def index():
    return render_template('index.html')

# Endpoint untuk menerima data sensor dari ESP8266
@app.route('/api/sensor', methods=['POST', 'GET'])
def receive_sensor_data():
    """Endpoint untuk menerima data sensor dari ESP8266"""
    try:
        if request.method == 'POST':
            data = request.get_json()
            
            # Validasi data
            if not data:
                return jsonify({"error": "No data received"}), 400
            
            temperature = data.get('temperature')
            humidity = data.get('humidity')
            
            if temperature is None or humidity is None:
                return jsonify({"error": "Missing temperature or humidity"}), 400
            
            # Simpan ke InfluxDB
            if client:
                try:
                    json_body = [{
                        "measurement": "kandang_data",
                        "tags": {
                            "device": "esp8266"
                        },
                        "fields": {
                            "temperature": float(temperature),
                            "humidity": float(humidity)
                        }
                    }]
                    result = client.write_points(json_body, time_precision='s')
                    if result:
                        print(f"✓ Data saved to InfluxDB: temp={temperature}°C, humidity={humidity}%")
                    else:
                        print(f"✗ Failed to save data to InfluxDB")
                except Exception as e:
                    print(f"✗ Error saving to InfluxDB: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print("⚠ InfluxDB client not available - data not saved")
            
            return jsonify({
                "status": "success",
                "message": "Data received and saved",
                "temperature": temperature,
                "humidity": humidity
            }), 200
        else:
            # GET request untuk testing
            return jsonify({
                "message": "Sensor endpoint ready",
                "usage": "POST JSON with temperature and humidity"
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/data')
def get_data():
    """Endpoint untuk mendapatkan data sensor dari InfluxDB"""
    try:
        if client:
            try:
                # Query data terakhir 24 jam - format yang benar untuk InfluxDB
                query = f'SELECT "temperature", "humidity" FROM "kandang_data" WHERE time >= now() - 24h ORDER BY time ASC'
                result = client.query(query)
                
                # Convert result ke list
                points = []
                for point in result.get_points():
                    # Format waktu dari InfluxDB (RFC3339) ke ISO format
                    time_str = point.get('time', '')
                    # Pastikan format waktu sesuai untuk JavaScript
                    if isinstance(time_str, str):
                        # InfluxDB mengembalikan waktu dalam format RFC3339
                        # JavaScript bisa parse langsung, tapi pastikan formatnya benar
                        pass
                    else:
                        # Jika bukan string, convert ke ISO format
                        if hasattr(time_str, 'isoformat'):
                            time_str = time_str.isoformat()
                        else:
                            time_str = datetime.now().isoformat()
                    
                    # Format data sesuai yang diharapkan dashboard
                    points.append({
                        'time': time_str,
                        'temperature': float(point.get('temperature', 0)),
                        'humidity': float(point.get('humidity', 0))
                    })
                
                # Jika tidak ada data, return data terakhir saja
                if len(points) == 0:
                    query_last = 'SELECT "temperature", "humidity" FROM "kandang_data" ORDER BY time DESC LIMIT 1'
                    result_last = client.query(query_last)
                    for point in result_last.get_points():
                        time_str = point.get('time', '')
                        if not isinstance(time_str, str):
                            if hasattr(time_str, 'isoformat'):
                                time_str = time_str.isoformat()
                            else:
                                time_str = datetime.now().isoformat()
                        points.append({
                            'time': time_str,
                            'temperature': float(point.get('temperature', 0)),
                            'humidity': float(point.get('humidity', 0))
                        })
                
                print(f"✓ Retrieved {len(points)} data points from InfluxDB")
                return jsonify(points)
            except Exception as e:
                print(f"✗ Error querying InfluxDB: {e}")
                import traceback
                traceback.print_exc()
                # Fallback ke dummy data
                raise e
        else:
            print("⚠ InfluxDB client not available - returning dummy data")
            # Return dummy data jika InfluxDB tidak tersedia
            now = datetime.now()
            dummy_data = []
            for i in range(24):
                time = now - timedelta(hours=23-i)
                dummy_data.append({
                    'time': time.isoformat(),
                    'temperature': 28 + (i % 5) - 2,
                    'humidity': 65 + (i % 10) - 5
                })
            return jsonify(dummy_data)
    except Exception as e:
        print(f"✗ Error in get_data: {e}")
        # Return dummy data jika error
        now = datetime.now()
        dummy_data = []
        for i in range(24):
            time = now - timedelta(hours=23-i)
            dummy_data.append({
                'time': time.isoformat(),
                'temperature': 28 + (i % 5) - 2,
                'humidity': 65 + (i % 10) - 5
            })
        return jsonify(dummy_data)

@app.route('/api/status')
def get_status():
    with open(STATUS_FILE, 'r') as f:
        status = json.load(f)
    return jsonify(status)

@app.route('/api/status', methods=['POST'])
def update_status():
    data = request.json
    with open(STATUS_FILE, 'r') as f:
        status = json.load(f)
    
    if 'fan_status' in data:
        status['fan_status'] = data['fan_status']
    if 'light_status' in data:
        status['light_status'] = data['light_status']
    if 'feed_stock' in data:
        status['feed_stock'] = data['feed_stock']
    
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f)
    
    return jsonify(status)

@app.route('/api/schedule')
def get_schedule():
    with open(SCHEDULE_FILE, 'r') as f:
        schedule = json.load(f)
    return jsonify(schedule)

@app.route('/api/schedule', methods=['POST'])
def add_schedule():
    data = request.json
    with open(SCHEDULE_FILE, 'r') as f:
        schedule = json.load(f)
    
    if 'time' in data:
        schedule.append({
            'time': data['time'],
            'enabled': data.get('enabled', True)
        })
    
    with open(SCHEDULE_FILE, 'w') as f:
        json.dump(schedule, f)
    
    return jsonify(schedule)

@app.route('/api/schedule/<int:index>', methods=['DELETE'])
def delete_schedule(index):
    with open(SCHEDULE_FILE, 'r') as f:
        schedule = json.load(f)
    
    if 0 <= index < len(schedule):
        schedule.pop(index)
    
    with open(SCHEDULE_FILE, 'w') as f:
        json.dump(schedule, f)
    
    return jsonify(schedule)

# api untuk kirim data ke nodered
@app.route('/api/control', methods=['POST'])
def control_actuator():
    data = request.json
    action = data.get('action')

    # Update status lokal
    with open(STATUS_FILE, 'r') as f:
        status = json.load(f)
    
    if action == 'nyalakan_kipas':
        status['fan_status'] = True
    elif action == 'matikan_kipas':
        status['fan_status'] = False
    elif action == 'nyalakan_lampu':
        status['light_status'] = True
    elif action == 'matikan_lampu':
        status['light_status'] = False
    elif action == 'feed_now':
        # Kurangi feed stock saat manual feed
        status['feed_stock'] = max(0, status['feed_stock'] - 5)
    
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f)

    # kirim ke nodered endpoint
    try:
        url = 'http://192.168.1.6:1880/api/control'
        res = requests.post(url, json={'action': action}, timeout=2)
        return jsonify({"status": "ok", "response": res.text})
    except:
        return jsonify({"status": "ok", "response": "Local update only"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

