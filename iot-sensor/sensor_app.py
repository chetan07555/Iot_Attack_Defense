from flask import Flask, request, jsonify
import subprocess
import base64
import datetime

app = Flask(__name__)

@app.route('/')
def index():
    return '''
    <html>
    <head><title>IndustrialSensor NAS v3.0</title></head>
    <body style="background:#111;color:#0f0;font-family:monospace;padding:20px">
        <h1>IndustrialSensor NAS v3.0</h1>
        <p>Firmware: 3.0-unpatched</p>
        <p><a href="/cgi-bin/status" style="color:#0f0">Device Status</a></p>
        <p><a href="/cgi-bin/nas_sharing.cgi" style="color:#0f0">NAS Sharing (CVE-2024-3273)</a></p>
    </body>
    </html>
    '''

# CVE-2024-3273 — No authentication + base64 command execution
@app.route('/cgi-bin/nas_sharing.cgi', methods=['GET'])
def nas_cgi():
    user = request.args.get('user', '')
    passwd = request.args.get('passwd', '')
    cmd = request.args.get('cmd', '')
    system = request.args.get('system', '')

    # Intentionally vulnerable — no auth check
    # mirrors exact behavior of real CVE-2024-3273
    if system:
        try:
            decoded = base64.b64decode(system).decode()
            result = subprocess.run(
                decoded,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            return jsonify({
                "status": "executed",
                "command": decoded,
                "output": result.stdout + result.stderr,
                "returncode": result.returncode
            })
        except Exception as e:
            return jsonify({"error": str(e)})

    return jsonify({
        "status": "NAS Online",
        "firmware": "3.0-vulnerable",
        "uptime": "127 days",
        "auth_required": False
    })

# Insecure OTA update endpoint
@app.route('/api/ota/update', methods=['POST'])
def ota_update():
    url = request.form.get('url', '')
    if url:
        result = subprocess.run(
            f"wget -q {url} -O /tmp/firmware.bin",
            shell=True,
            capture_output=True,
            text=True,
            timeout=15
        )
        return jsonify({
            "status": "firmware staged",
            "source": url,
            "output": result.stdout + result.stderr
        })
    return jsonify({"error": "provide url parameter"})

@app.route('/cgi-bin/status')
def status():
    return jsonify({
        "device": "IndustrialSensor-NAS",
        "firmware": "3.0-unpatched",
        "timestamp": str(datetime.datetime.now()),
        "vulnerabilities": [
            "CVE-2024-3273: No auth on NAS sharing CGI",
            "Insecure OTA: No signature verification",
            "Weak credentials: user/1234"
        ]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
