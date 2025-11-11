from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import paho.mqtt.client as mqtt
import mysql.connector
import json
from datetime import datetime
import os

# ============================================================
# 🧠 Inisialisasi Flask
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, template_folder=FRONTEND_DIR)
CORS(app)

# ============================================================
# 🗄️ Koneksi ke Database
# ============================================================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="iot_hidroponik"
)
cursor = db.cursor()

# Buat tabel kalau belum ada
cursor.execute("""
CREATE TABLE IF NOT EXISTS data_sensor (
    id INT AUTO_INCREMENT PRIMARY KEY,
    suhu FLOAT,
    humidity FLOAT,
    lux FLOAT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
db.commit()

# ============================================================
# 🔢 Variabel Global
# ============================================================
sensor_data = {
    "suhu": None,
    "humidity": None,
    "lux": None,
    "relay_state": None
}

# ============================================================
# 🛰️ MQTT Callback Functions
# ============================================================
def on_connect(client, userdata, flags, rc):
    print("✅ Terhubung ke MQTT Broker dengan kode:", rc)
    client.subscribe("data_sensor/relay")  # Topic sensor ESP32

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print("📩 Pesan MQTT diterima:", payload)

        # Parse JSON dari payload MQTT
        data = json.loads(payload)
        sensor_data["suhu"] = float(data.get("suhu", 0))
        sensor_data["humidity"] = float(data.get("humidity", 0))
        sensor_data["lux"] = float(data.get("lux", 0))

        print("🔄 Data sensor diperbarui:", sensor_data)

        # Simpan ke database
        sql = """
            INSERT INTO data_sensor (suhu, humidity, lux)
            VALUES (%s, %s, %s)
        """
        val = (
            sensor_data["suhu"],
            sensor_data["humidity"],
            sensor_data["lux"]
        )
        cursor.execute(sql, val)
        db.commit()

        print("💾 Data berhasil disimpan ke database.")
    except Exception as e:
        print("❌ Error parsing/saving message:", e)

# ============================================================
# 🔗 Setup MQTT Client
# ============================================================
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print("🔗 MQTT client berjalan...")
except Exception as e:
    print("❌ Gagal konek ke MQTT broker:", e)

# ============================================================
# 🌐 ROUTES FLASK
# ============================================================

# Halaman utama (serve frontend)
@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")

# API: ambil data sensor terakhir
@app.route("/data", methods=["GET"])
def get_data():
    try:
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM data_sensor ORDER BY timestamp DESC LIMIT 20")
        rows = cur.fetchall()

        if not rows:
            return jsonify({"message": "Belum ada data"}), 404

        suhu_values = [r["suhu"] for r in rows]
        hum_values = [r["humidity"] for r in rows]

        result = {
            "suhumax": max(suhu_values),
            "suhumin": min(suhu_values),
            "suhurata": round(sum(suhu_values) / len(suhu_values), 2),
            "humiditymax": max(hum_values),
            "humiditymin": min(hum_values),
            "humidityrata": round(sum(hum_values) / len(hum_values), 2),
            "records": rows
        }

        return jsonify(result)
    except Exception as e:
        print("❌ Error mengambil data:", e)
        return jsonify({"error": str(e)}), 500

# API: kendalikan relay (ON / OFF)
@app.route("/relay", methods=["POST"])
def control_relay():
    try:
        data = request.get_json()
        state = data.get("state")

        if state not in ["ON", "OFF"]:
            return jsonify({"error": "State harus 'ON' atau 'OFF'"}), 400

        # Publish ke MQTT
        mqtt_client.publish("data_sensor/relay", json.dumps({"relay": state}))
        print(f"⚙️ Perintah relay dikirim ke MQTT: {state}")

        sensor_data["relay_state"] = state
        return jsonify({"status": f"Relay {state}"})
    except Exception as e:
        print("❌ Error mengirim relay:", e)
        return jsonify({"error": str(e)}), 500

# ============================================================
# 🚀 Jalankan Flask Server
# ============================================================
if __name__ == "__main__":
    print("🚀 Menjalankan Flask Server di http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
