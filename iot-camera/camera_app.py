from flask import Flask, request, jsonify
import subprocess
import datetime

app = Flask(__name__)

@app.route('/')
def index():
    return '''
    <html>
    <head><title>SimCam IP Camera</title></head>
    <body style="background:#111;color:#0f0;font-family:monospace;padding:20px">
        <h1>SimCam IP Camera v2.1</h1>
        <p>Firmware: 2.1.0-vulnerable</p>
        <p><a href="/admin" style="color:#0f0">Admin Panel</a></p>
        <p><a href="/api/device/info" style="color:#0f0">Device Info API</a></p>
    </body>
    </html>
    '''

# Vulnerability 1: Unauthenticated device info API
# Exposes credentials, network config, firmware version
@app.route('/api/device/info', methods=['GET'])
def device_info():
    return jsonify({
        "device": "IP-Camera-v2.1",
        "manufacturer": "SimCam",
        "serial": "SC-20240101-001",
        "firmware": "2.1.0-vulnerable",
        "network": {
            "ip": "172.20.0.10",
            "mac": "02:42:ac:14:00:0a"
        },
        "credentials": {
            "ssh_user": "admin",
            "ssh_pass": "admin",
            "web_user": "admin",
            "web_pass": "admin"
        },
        "streams": {
            "rtsp": "rtsp://172.20.0.10:554/stream",
            "http": "http://172.20.0.10/stream"
        }
    })

# Vulnerability 2: Command injection via ping diagnostic
@app.route('/api/device/ping', methods=['POST'])
def ping_device():
    target = request.form.get('target', '127.0.0.1')
    # Intentionally vulnerable — no input sanitization
    result = subprocess.run(
        f"ping -c 1 {target}",
        shell=True,
        capture_output=True,
        text=True,
        timeout=10
    )
    return jsonify({
        "command": f"ping -c 1 {target}",
        "output": result.stdout + result.stderr
    })

# Vulnerability 3: Unauthenticated admin panel
@app.route('/admin', methods=['GET'])
def admin_panel():
    return '''
    <html>
    <head><title>SimCam Admin</title></head>
    <body style="background:#111;color:#0f0;font-family:monospace;padding:20px">
        <h2>SimCam Admin Panel — No Login Required</h2>
        <p>Device: IP-Camera-v2.1 | Firmware: 2.1.0</p>
        <hr>
        <h3>Ping Diagnostic (Injectable)</h3>
        <form method="POST" action="/api/device/ping">
            Target IP: <input name="target" value="8.8.8.8"
            style="background:#222;color:#0f0;border:1px solid #0f0">
            <input type="submit" value="Run"
            style="background:#0f0;color:#000;border:none;padding:5px">
        </form>
        <hr>
        <p><a href="/api/device/info" style="color:#ff0">
        View Full Device Info (includes credentials)</a></p>
    </body>
    </html>
    '''

@app.route('/api/device/scan', methods=['GET'])
def network_scan():
    # Simulates mDNS device announcement
    return jsonify({
        "announcement": "SimCam-SC-20240101-001._http._tcp.local",
        "service_type": "_http._tcp",
        "port": 80,
        "txt_records": {
            "fw": "2.1.0-vulnerable",
            "model": "IP-Camera",
            "auth": "none"
        },
        "timestamp": str(datetime.datetime.now())
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
