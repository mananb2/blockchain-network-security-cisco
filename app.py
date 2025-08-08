from flask import Flask, request, jsonify
import hashlib, json, os, time, secrets

LEDGER_PATH = os.path.join(os.path.dirname(__file__), "ledger.json")

def load_ledger():
    if not os.path.exists(LEDGER_PATH):
        with open(LEDGER_PATH, "w") as f:
            json.dump({"devices": {}, "tokens": {}, "logs": []}, f, indent=2)
    with open(LEDGER_PATH, "r") as f:
        return json.load(f)

def save_ledger(data):
    with open(LEDGER_PATH, "w") as f:
        json.dump(data, f, indent=2)

def h(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

app = Flask(__name__)

@app.route("/enroll", methods=["POST"])
def enroll():
    data = load_ledger()
    body = request.get_json(force=True)
    mac = body.get("mac", "").upper()
    owner = body.get("owner", "unknown")
    if not mac:
        return jsonify({"ok": False, "error": "mac required"}), 400
    device_hash = h(mac)
    data["devices"][device_hash] = {"mac": mac, "owner": owner, "ts": int(time.time())}
    data["logs"].append({"event": "enroll", "mac": mac, "ts": int(time.time())})
    save_ledger(data)
    return jsonify({"ok": True, "device_hash": device_hash})

@app.route("/issue_token", methods=["GET"])
def issue_token():
    data = load_ledger()
    mac = request.args.get("mac", "").upper()
    if not mac:
        return jsonify({"ok": False, "error": "mac required"}), 400
    device_hash = h(mac)
    if device_hash not in data["devices"]:
        return jsonify({"ok": False, "error": "device not enrolled"}), 404
    token = secrets.token_hex(8)
    data["tokens"][h(mac + token)] = {"mac": mac, "token": token, "exp": int(time.time()) + 300}
    data["logs"].append({"event": "issue_token", "mac": mac, "ts": int(time.time())})
    save_ledger(data)
    return jsonify({"ok": True, "mac": mac, "token": token, "valid_for_seconds": 300})

@app.route("/verify", methods=["POST"])
def verify():
    data = load_ledger()
    body = request.get_json(force=True)
    mac = body.get("mac", "").upper()
    token = body.get("token", "")
    if not mac or not token:
        return jsonify({"ok": False, "error": "mac and token required"}), 400
    key = h(mac + token)
    entry = data["tokens"].get(key)
    if not entry:
        data["logs"].append({"event": "verify_failed", "mac": mac, "ts": int(time.time())})
        save_ledger(data)
        return jsonify({"ok": True, "approved": False, "reason": "invalid token"}), 200
    if int(time.time()) > entry["exp"]:
        data["logs"].append({"event": "verify_failed_expired", "mac": mac, "ts": int(time.time())})
        save_ledger(data)
        return jsonify({"ok": True, "approved": False, "reason": "expired token"}), 200
    data["logs"].append({"event": "verify_success", "mac": mac, "ts": int(time.time())})
    save_ledger(data)
    return jsonify({"ok": True, "approved": True, "mac": mac})

@app.route("/logs", methods=["GET"])
def logs():
    data = load_ledger()
    return jsonify(data["logs"])

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
