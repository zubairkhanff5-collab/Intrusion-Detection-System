"""
=============================================================================
IDS Sentinel — Main Entry Point
=============================================================================
Run:   python main.py
Open:  http://localhost:5000
=============================================================================
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# ─── Start Dashboard ──────────────────────────────────────────────────────────
from dashboard.app import app, simulator

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║   ██╗██████╗ ███████╗    ███████╗███████╗███╗   ██╗  ║
    ║   ██║██╔══██╗██╔════╝    ██╔════╝██╔════╝████╗  ██║  ║
    ║   ██║██║  ██║███████╗    ███████╗█████╗  ██╔██╗ ██║  ║
    ║   ██║██║  ██║╚════██║    ╚════██║██╔══╝  ██║╚██╗██║  ║
    ║   ██║██████╔╝███████║    ███████║███████╗██║ ╚████║  ║
    ║   ╚═╝╚═════╝ ╚══════╝    ╚══════╝╚══════╝╚═╝  ╚═══╝  ║
    ║                                                        ║
    ║   Intrusion Detection System  |  Portfolio v2.0       ║
    ║   ETHICAL USE ONLY — Lab Environment                  ║
    ╠════════════════════════════════════════════════════════╣
    ║  Dashboard: http://localhost:5000                      ║
    ║  Logs:      ./logs/ids.log                            ║
    ║  Alerts:    ./logs/alerts.jsonl                       ║
    ╚════════════════════════════════════════════════════════╝
    """)
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
