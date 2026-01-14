import logging
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

workers_db = {}

print("""
========================================
   NEXUS COMMAND & CONTROL (C2) v1.0
   Monitoraggio Attivo - Porta 5000
========================================
""")

@app.route('/')
def dashboard():
    total_hash = 0
    active_count = 0
    now = datetime.now().timestamp()
    
    html = """
    <body style='background-color:black; color:#00ff00; font-family:monospace;'>
    <h1 style='text-align:center'>NEXUS C2 NETWORK STATUS</h1>
    <hr>
    <table border='1' style='border-collapse: collapse; width: 100%; color: white; text-align:center;'>
    <tr style='background-color:#222'><th>WORKER ID</th><th>IP ADDRESS</th><th>SYSTEM</th><th>LAST SEEN</th><th>STATUS</th></tr>
    """
    
    for wid, data in workers_db.items():
        # Considera offline se non risponde da 10 minuti
        is_online = (now - data['timestamp']) < 600
        status = "<span style='color:#0f0'>● ONLINE (MINING)</span>" if is_online else "<span style='color:#f00'>● OFFLINE</span>"
        if is_online: active_count += 1
        
        html += f"<tr><td>{wid}</td><td>{data['ip']}</td><td>{data['os']}</td><td>{data['last_seen']}</td><td>{status}</td></tr>"
        
    html += f"</table><br><h2 style='text-align:center'>ACTIVE NODES: {active_count}</h2></body>"
    return html

@app.route('/heartbeat', methods=['POST'])
def heartbeat():
    try:
        data = request.json
        worker_id = data.get('id')
        if not worker_id: return jsonify({"error": "No ID"}), 400
        
        workers_db[worker_id] = {
            "ip": request.remote_addr,
            "os": data.get('os', 'Unknown'),
            "status": "Active",
            "last_seen": datetime.now().strftime("%H:%M:%S"),
            "timestamp": datetime.now().timestamp()
        }
        print(f"⚡ [PING] Worker {worker_id} connesso.")
        return jsonify({"command": "CONTINUE"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
