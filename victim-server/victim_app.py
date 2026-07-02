from flask import Flask, request, jsonify
import datetime
import threading

app = Flask(__name__)

# Request counter for DDoS visualization
request_log = []
lock = threading.Lock()

@app.route('/')
def index():
    with lock:
        request_log.append({
            "time": str(datetime.datetime.now()),
            "ip": request.remote_addr,
            "method": request.method,
            "path": request.path
        })
    total = len(request_log)
    last_ip = request_log[-1]["ip"] if request_log else "none"
    return f'''
    <html>
    <head>
        <title>Victim Corp Portal</title>
        <meta http-equiv="refresh" content="3">
    </head>
    <body style="background:#111;color:#fff;font-family:monospace;padding:20px">
        <h1>Victim Corp — Internal Portal</h1>
        <p>Status: <span style="color:#0f0">ONLINE</span></p>
        <hr>
        <h3>Server Statistics</h3>
        <p>Total Requests Received: <b style="color:#ff0">{total}</b></p>
        <p>Last Request From: <b style="color:#f00">{last_ip}</b></p>
        <p>Time: {datetime.datetime.now()}</p>
        <hr>
        <p style="color:#888">This server is the DDoS target.
        Watch request count spike during an attack.</p>
    </body>
    </html>
    '''

@app.route('/stats')
def stats():
    with lock:
        recent = request_log[-20:] if len(request_log) > 20 else request_log
    return jsonify({
        "total_requests": len(request_log),
        "recent_requests": recent,
        "status": "under_attack" if len(request_log) > 100 else "normal"
    })

@app.route('/reset', methods=['POST'])
def reset():
    with lock:
        request_log.clear()
    return jsonify({"status": "reset", "message": "request log cleared"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
