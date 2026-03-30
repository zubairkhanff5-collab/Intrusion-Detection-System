# 🛡️ IDS Sentinel — Intrusion Detection System

> **Portfolio Project** | Cybersecurity | SOC Analysis | Python  
> ⚠️ **ETHICAL USE ONLY** — Run in a controlled lab environment (e.g., Kali Linux VM)

---

## 📸 Dashboard Preview

A real-time GUI dashboard showing:
- Live traffic stats & packet rate sparkline
- Alert log with severity coloring (CRITICAL / HIGH / MEDIUM / LOW)
- Protocol breakdown
- Attack type distribution (doughnut chart)
- Top source IPs
- Live packet feed
- Attack simulation panel

---

## 🏗️ Architecture

```
IDS_Project/
├── main.py                  # Entry point
├── requirements.txt
├── core/
│   ├── ids_engine.py        # Detection engine (signature + anomaly)
│   └── capture.py           # Packet capture / simulator
├── dashboard/
│   ├── app.py               # Flask web app
│   └── templates/
│       └── dashboard.html   # Full GUI dashboard
├── ml/
│   └── anomaly_detector.py  # ML anomaly detection (Isolation Forest)
└── logs/
    ├── ids.log              # System log
    └── alerts.jsonl         # Alert records (JSON lines)
```

---

## 🔍 IDS Types Implemented

### 1. Signature-Based Detection
Matches known attack patterns against packet metadata:

| Rule | Trigger | Severity |
|------|---------|----------|
| Port Scan | 15+ unique ports in 5 seconds | HIGH |
| SSH Brute Force | 10+ connections to port 22 in 10s | CRITICAL |
| HTTP Brute Force | 20+ connections to port 80 in 10s | HIGH |
| DoS Flood | 500+ packets/sec from one IP | CRITICAL |
| SYN Flood | 200+ SYN packets/sec | CRITICAL |
| Suspicious Port | Traffic on ports 4444, 1337, 31337… | MEDIUM |
| XMAS Scan | TCP FIN+PSH+URG flags set | HIGH |
| NULL Scan | TCP packet with no flags | HIGH |

### 2. Anomaly-Based Detection
Establishes a rolling baseline of packets/second and alerts when traffic exceeds 3× the baseline.

### 3. ML Anomaly Detection (Bonus)
Statistical z-score model (swap for `sklearn.IsolationForest` with KDD Cup 99 / CICIDS dataset in production).

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Kali Linux VM (recommended for production capture)

### Installation

```bash
git clone https://github.com/your-username/ids-sentinel.git
cd ids-sentinel

# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

Open **http://localhost:5000** in your browser.

---

## 🎮 Attack Simulation

Use the sidebar **"Inject Attack"** buttons to simulate:

| Button | Simulates |
|--------|-----------|
| Port Scan | Rapid nmap-style scan |
| Brute Force SSH | Multiple auth attempts on port 22 |
| DoS Flood | High-volume packet flood |
| SYN Flood | TCP SYN flood attack |
| Backdoor Port | Traffic on port 4444/1337/31337 |
| XMAS Scan | TCP XMAS scan |

---

## 🔴 Production Capture (Real Traffic)

> Requires **root** / admin privileges and **Scapy** installed.

Replace the simulator in `core/capture.py` with:

```python
from scapy.all import sniff, IP, TCP, UDP
from core.ids_engine import Packet
import time

def packet_callback(pkt):
    if IP in pkt:
        proto = "TCP" if TCP in pkt else "UDP" if UDP in pkt else "ICMP"
        flags = []
        if TCP in pkt:
            f = pkt[TCP].flags
            if f & 0x02: flags.append("SYN")
            if f & 0x10: flags.append("ACK")
            if f & 0x01: flags.append("FIN")
            if f & 0x08: flags.append("PSH")
            if f & 0x20: flags.append("URG")

        packet = Packet(
            timestamp=time.time(),
            src_ip=pkt[IP].src,
            dst_ip=pkt[IP].dst,
            src_port=pkt[TCP].sport if TCP in pkt else 0,
            dst_port=pkt[TCP].dport if TCP in pkt else 0,
            protocol=proto,
            payload_size=len(pkt),
            flags=flags,
        )
        engine.process_packet(packet)

# sudo python main.py
sniff(iface="eth0", prn=packet_callback, store=False)
```

---

## 📊 Optional: ELK Stack Integration

```python
# Send alerts to Elasticsearch
from elasticsearch import Elasticsearch
es = Elasticsearch("http://localhost:9200")

def alert_callback(alert):
    es.index(index="ids-alerts", body=alert.to_dict())

engine = IDSEngine(alert_callback=alert_callback)
```

---

## 🛡️ Ethical Use Statement

This tool is designed **exclusively for**:
- Controlled lab environments (VMs, private networks)
- Educational and portfolio purposes
- Authorized penetration testing

**Never deploy on production or public networks without explicit authorization.**

---

## 📚 References

- [Scapy Documentation](https://scapy.readthedocs.io/)
- [KDD Cup 99 Dataset](http://kdd.ics.uci.edu/databases/kddcup99/)
- [CICIDS Dataset](https://www.unb.ca/cic/datasets/ids-2017.html)
- [NIST IDS Guidelines](https://www.nist.gov/)

---

*Built with Python, Flask, Chart.js — Cybersecurity Portfolio Project*
