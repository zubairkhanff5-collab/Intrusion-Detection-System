"""
=============================================================================
IDS Dashboard - Flask Web Application
=============================================================================
Real-time dashboard with live traffic stats, alerts, and attack simulation.
=============================================================================
"""

import threading
import json
import time
from flask import Flask, render_template, jsonify, request
from core.ids_engine import IDSEngine
from core.capture import PacketCaptureSimulator

app = Flask(__name__)

# ─── Initialize IDS ───────────────────────────────────────────────────────────
engine = IDSEngine()
simulator = PacketCaptureSimulator(engine)
simulator.start()

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/stats")
def api_stats():
    return jsonify(engine.get_stats())


@app.route("/api/alerts")
def api_alerts():
    limit = request.args.get("limit", 50, type=int)
    return jsonify(engine.get_alerts(limit=limit))


@app.route("/api/packets")
def api_packets():
    limit = request.args.get("limit", 30, type=int)
    return jsonify(engine.get_recent_packets(limit=limit))


@app.route("/api/inject", methods=["POST"])
def api_inject():
    data = request.json or {}
    attack_type = data.get("type", "port_scan")
    simulator.inject_attack(attack_type)
    return jsonify({"status": "ok", "injected": attack_type})


@app.route("/api/clear_alerts", methods=["POST"])
def api_clear_alerts():
    with engine._lock:
        engine.alerts.clear()
        engine.stats["total_alerts"] = 0
        engine.stats["alerts_by_type"].clear()
        engine.stats["alerts_by_severity"].clear()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════╗
║          IDS Dashboard Starting...                   ║
║  Open http://localhost:5000 in your browser          ║
╚══════════════════════════════════════════════════════╝
    """)
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
