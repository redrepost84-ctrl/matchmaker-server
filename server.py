from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import json
import time

app = Flask(__name__)
CORS(app)

# Matchmaker data storage
servers = {}
counter = 0
mutex = threading.Lock()

@app.route('/test', methods=['GET'])
def test():
    return jsonify({"ok": True})

@app.route('/servers', methods=['GET'])
def get_servers():
    with mutex:
        out = {}
        for sid in servers:
            s = servers[sid].copy()
            s.pop('hb', None)
            out[sid] = s
    return jsonify(out)

@app.route('/servers/<sid>', methods=['GET'])
def get_server(sid):
    with mutex:
        s = servers.get(sid)
    if s:
        d = s.copy()
        d.pop('hb', None)
        return jsonify(d)
    return jsonify({"error": "not found"}), 404

@app.route('/servers', methods=['POST'])
def create_server():
    global counter
    with mutex:
        counter += 1
        sid = str(counter)
        data = request.json
        servers[sid] = {
            "host": request.remote_addr,
            "port": data.get("port", 25565),
            "name": data.get("name", "Game"),
            "scene": data.get("scene", ""),
            "pl": 1,
            "max": data.get("max_players", 10),
            "hb": time.time()
        }
    return jsonify({"id": sid})

@app.route('/servers/<sid>', methods=['PUT'])
def update_server(sid):
    with mutex:
        if sid in servers:
            data = request.json
            if "players" in data:
                servers[sid]["pl"] = data["players"]
            servers[sid]["hb"] = time.time()
            return jsonify({"ok": True})
    return jsonify({"error": "expired"}), 404

@app.route('/servers/<sid>', methods=['DELETE'])
def delete_server(sid):
    with mutex:
        servers.pop(sid, None)
    return jsonify({"ok": True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)