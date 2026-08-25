

import time, random, requests
from datetime import datetime

API_URL      = "http://127.0.0.1:5000/api/ingest"
INTERVAL_SEC = 3

NODES = [
    {"id": "N-01", "location": "Koramangala"},
    {"id": "N-02", "location": "Silk Board"},
    {"id": "N-03", "location": "Indiranagar"},
    {"id": "N-04", "location": "Hebbal"},
    {"id": "N-05", "location": "Whitefield"},
    {"id": "N-06", "location": "MG Road"},
]

THRESHOLDS = {"pm25": 35.0, "co2": 1000.0, "nox": 100.0, "noise": 70.0}


def generate_reading(node, spike=False):
    if spike:
        return {
            "node_id": node["id"], "location": node["location"],
            "timestamp": datetime.now().isoformat(),
            "pm25": round(random.uniform(60, 150), 2),
            "co2":  round(random.uniform(1300, 2500), 2),
            "nox":  round(random.uniform(140, 280), 2),
            "noise":round(random.uniform(80, 98), 2),
        }
    return {
        "node_id": node["id"], "location": node["location"],
        "timestamp": datetime.now().isoformat(),
        "pm25": round(random.uniform(8, 40), 2),
        "co2":  round(random.uniform(380, 1050), 2),
        "nox":  round(random.uniform(20, 115), 2),
        "noise":round(random.uniform(45, 74), 2),
    }


def check_anomaly(reading):
    """FR2 — threshold-based anomaly detection (Edge-AI stub)."""
    breaches = {
        p: {"value": reading[p], "limit": l, "ratio": round(reading[p]/l, 2)}
        for p, l in THRESHOLDS.items() if reading[p] > l
    }
    hotspot  = len(breaches) > 0
    severity = ("CRITICAL" if any(b["ratio"] > 1.5 for b in breaches.values())
                else "WARNING" if hotspot else "NORMAL")
    return {"is_hotspot": hotspot, "severity": severity, "breaches": breaches}


def publish(reading, anomaly):
    try:
        requests.post(API_URL, json={**reading, "anomaly": anomaly}, timeout=2)
        tag = f"[{anomaly['severity']}]"
        if anomaly["is_hotspot"]:
            tag += "  >> " + ", ".join(f"{k}={v['value']}" for k, v in anomaly["breaches"].items())
        print(f"  {reading['timestamp'][11:19]}  {reading['location']:<12}"
              f"  PM2.5={reading['pm25']:5.1f}  CO2={reading['co2']:6.1f}"
              f"  NOx={reading['nox']:5.1f}  Noise={reading['noise']:4.1f}  {tag}")
    except requests.exceptions.ConnectionError:
        print("  [ERROR] Flask app not reachable — start app.py first.")


def main():
    print("=" * 70)
    print("  FR1 — Sensor Simulator  |  Edge-AI Pollution Monitor")
    print("=" * 70)
    print(f"  Sending to {API_URL}  every {INTERVAL_SEC}s  |  Ctrl+C to stop\n")

    tick = 0
    while True:
        node    = random.choice(NODES)
        reading = generate_reading(node, spike=(tick > 0 and tick % 10 == 0))
        anomaly = check_anomaly(reading)
        publish(reading, anomaly)
        tick += 1
        time.sleep(INTERVAL_SEC)

if __name__ == "__main__":
    main()