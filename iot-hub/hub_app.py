from flask import Flask, jsonify, render_template_string
import paho.mqtt.client as mqtt
import threading
import datetime

app = Flask(__name__)

sensor_data = {
    "door_lock": "LOCKED",
    "alarm": "ARMED",
    "temperature": "23.5C",
    "motion": "NONE",
    "camera": "ACTIVE"
}

def mqtt_publisher():
    import time
    client = mqtt.Client()
    try:
        client.connect("localhost", 1883, 60)
        while True:
            for topic, value in sensor_data.items():
                client.publish(f"home/sensors/{topic}", value)
            time.sleep(5)
    except Exception as e:
        print(f"MQTT publisher error: {e}")

t = threading.Thread(target=mqtt_publisher, daemon=True)
t.start()

DASHBOARD = '''
<!DOCTYPE html>
<html>
<head>
    <title>SmartHub Dashboard</title>
    <style>
        body { background:#111; color:#0f0; font-family:monospace; padding:20px; }
        .sensor { border:1px solid #0f0; padding:10px; margin:10px; display:inline-block; width:150px; }
        h1 { color:#ff0; }
        .warning { color:#f00; }
    </style>
</head>
<body>
    <h1>SmartHub v1.0 — Live Dashboard</h1>
    <p class="warning">⚠ MQTT Broker running on port 1883 | Authentication: DISABLED</p>
    <p>Topics: home/sensors/#</p>
    {% for key, val in sensors.items() %}
    <div class="sensor">
        <b>{{ key }}</b><br>{{ val }}
    </div>
    {% endfor %}
    <br><br>
    <p>API endpoint: <a href="/api/sensors" style="color:#0f0">/api/sensors</a></p>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(DASHBOARD, sensors=sensor_data)

@app.route('/api/sensors')
def sensors():
    return jsonify({
        "hub_id": "HUB-001",
        "timestamp": str(datetime.datetime.now()),
        "mqtt_broker": "172.20.0.11:1883",
        "auth_required": False,
        "topics": [f"home/sensors/{k}" for k in sensor_data.keys()],
        "data": sensor_data
    })

@app.route('/api/sensors/update', methods=['POST'])
def update_sensor():
    from flask import request
    key = request.json.get('key')
    value = request.json.get('value')
    if key in sensor_data:
        sensor_data[key] = value
        return jsonify({"status": "updated", "key": key, "value": value})
    return jsonify({"error": "unknown key"}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
