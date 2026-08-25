from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
from collections import deque

app = Flask(__name__)
CORS(app)

# In-memory store
readings = deque(maxlen=200)
alerts   = deque(maxlen=50)

# ── API routes ────────────────────────────────────────────────────────────────

@app.route("/api/ingest", methods=["POST"])
def ingest():
    """Receive sensor data and check for anomalies."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data"}), 400

    # Add timestamp if missing
    if "timestamp" not in data:
        data["timestamp"] = datetime.now().isoformat()

    readings.appendleft(data)

    # Check if this reading is marked as an anomaly/hotspot
    if data.get("anomaly", {}).get("is_hotspot"):
        alerts.appendleft({
            "timestamp": data["timestamp"],
            "node_id":   data["node_id"],
            "location":  data["location"],
            "severity":  data["anomaly"].get("severity", "WARN"),
            "breaches":  data["anomaly"].get("breaches", {}),
        })

    return jsonify({"status": "ok"}), 200

@app.route("/api/readings")
def get_readings():
    limit = int(request.args.get("limit", 20))
    return jsonify(list(readings)[:limit])

@app.route("/api/alerts")
def get_alerts():
    return jsonify(list(alerts))

@app.route("/api/summary")
def get_summary():
    """Returns the latest reading for each unique node."""
    seen = {}
    for r in list(readings):
        nid = r["node_id"]
        if nid not in seen:
            seen[nid] = r
    return jsonify(list(seen.values()))

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    print("=" * 50)
    print("  POLLUTION MONITOR SERVER ONLINE")
    print("  1. Dashboard: http://127.0.0.1:5000")
    print("  2. Waiting for curl data...")
    print("=" * 50)
    app.run(debug=True, port=5000)