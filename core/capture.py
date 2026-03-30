"""
=============================================================================
Packet Capture Module
=============================================================================
Simulates real network traffic capture for demo/portfolio use.
In production: replace with Scapy or raw socket capture (requires root).
ETHICAL USE ONLY - Run in controlled lab environment.
=============================================================================
"""

import time
import random
import threading
import logging
from core.ids_engine import Packet, IDSEngine

logger = logging.getLogger("IDS-Capture")

# ─── Known Attack IP Pools ────────────────────────────────────────────────────

ATTACKER_IPS = [
    "192.168.1.100", "10.0.0.50", "172.16.0.99",
    "192.168.56.101", "10.10.10.5", "203.0.113.42",
]
VICTIM_IPS = [
    "192.168.1.1", "10.0.0.1", "172.16.0.1",
]
LEGIT_IPS = [f"192.168.1.{i}" for i in range(2, 30)]
PROTOCOLS = ["TCP", "UDP", "ICMP", "HTTP", "HTTPS"]

# ─── Traffic Scenario Generators ─────────────────────────────────────────────

def generate_normal_packet() -> Packet:
    """Generate a realistic normal traffic packet."""
    src = random.choice(LEGIT_IPS)
    dst = random.choice(VICTIM_IPS)
    common_ports = [80, 443, 22, 53, 8080, 3000, 5000]
    proto = random.choice(["TCP", "UDP", "HTTPS"])
    return Packet(
        timestamp=time.time(),
        src_ip=src,
        dst_ip=dst,
        src_port=random.randint(1024, 65535),
        dst_port=random.choice(common_ports),
        protocol=proto,
        payload_size=random.randint(64, 1500),
        flags=["SYN", "ACK"] if proto == "TCP" else [],
        raw="NORMAL_TRAFFIC",
    )


def generate_port_scan(attacker: str, victim: str) -> list:
    """Simulate a rapid port scan (nmap-style)."""
    packets = []
    ports = random.sample(range(1, 65535), random.randint(20, 60))
    for port in ports:
        packets.append(Packet(
            timestamp=time.time() + random.uniform(0, 0.1),
            src_ip=attacker,
            dst_ip=victim,
            src_port=random.randint(40000, 60000),
            dst_port=port,
            protocol="TCP",
            payload_size=40,
            flags=["SYN"],
            raw="PORT_SCAN",
        ))
    return packets


def generate_brute_force_ssh(attacker: str, victim: str) -> list:
    """Simulate SSH brute force login attempts."""
    packets = []
    for _ in range(random.randint(12, 25)):
        packets.append(Packet(
            timestamp=time.time() + random.uniform(0, 0.5),
            src_ip=attacker,
            dst_ip=victim,
            src_port=random.randint(40000, 60000),
            dst_port=22,
            protocol="TCP",
            payload_size=random.randint(80, 200),
            flags=["SYN", "ACK"],
            raw="SSH_AUTH_FAILED",
        ))
    return packets


def generate_dos_attack(attacker: str, victim: str) -> list:
    """Simulate a DoS/DDoS flood attack."""
    packets = []
    for _ in range(random.randint(600, 1000)):
        packets.append(Packet(
            timestamp=time.time() + random.uniform(0, 0.1),
            src_ip=attacker,
            dst_ip=victim,
            src_port=random.randint(1024, 65535),
            dst_port=random.choice([80, 443]),
            protocol="TCP",
            payload_size=random.randint(512, 1500),
            flags=["SYN"],
            raw="DOS_FLOOD",
        ))
    return packets


def generate_syn_flood(attacker: str, victim: str) -> list:
    """Simulate a TCP SYN flood."""
    packets = []
    for _ in range(random.randint(250, 400)):
        packets.append(Packet(
            timestamp=time.time(),
            src_ip=attacker,
            dst_ip=victim,
            src_port=random.randint(1024, 65535),
            dst_port=80,
            protocol="TCP",
            payload_size=40,
            flags=["SYN"],
            raw="SYN_FLOOD",
        ))
    return packets


def generate_suspicious_port_traffic(attacker: str, victim: str) -> Packet:
    """Generate traffic on known suspicious/backdoor ports."""
    suspicious = [4444, 1337, 31337, 6667, 9999, 12345]
    return Packet(
        timestamp=time.time(),
        src_ip=attacker,
        dst_ip=victim,
        src_port=random.randint(1024, 65535),
        dst_port=random.choice(suspicious),
        protocol="TCP",
        payload_size=random.randint(100, 500),
        flags=["SYN", "ACK"],
        raw="SUSPICIOUS_PORT",
    )


def generate_xmas_scan(attacker: str, victim: str) -> Packet:
    return Packet(
        timestamp=time.time(),
        src_ip=attacker,
        dst_ip=victim,
        src_port=random.randint(1024, 65535),
        dst_port=random.randint(1, 1024),
        protocol="TCP",
        payload_size=40,
        flags=["FIN", "PSH", "URG"],
        raw="XMAS_SCAN",
    )


# ─── Capture Simulator ────────────────────────────────────────────────────────

class PacketCaptureSimulator:
    """
    Simulates real network packet capture for demo/testing.
    Replace with Scapy capture in production lab environment.

    Production usage (requires root on Linux):
    ─────────────────────────────────────────
    from scapy.all import sniff, IP, TCP, UDP
    def packet_callback(pkt):
        if IP in pkt:
            packet = Packet(...)
            engine.process_packet(packet)
    sniff(iface="eth0", prn=packet_callback, store=False)
    """

    def __init__(self, engine: IDSEngine):
        self.engine = engine
        self.running = False
        self._thread = None
        self.attack_queue = []
        self._lock = threading.Lock()

        # Attack scenario probabilities (per cycle)
        self.attack_probability = 0.08

    def start(self):
        """Start packet capture simulation in background thread."""
        self.running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info("Packet capture simulator started.")

    def stop(self):
        self.running = False
        if self._thread:
            self._thread.join(timeout=2)
        logger.info("Packet capture stopped.")

    def inject_attack(self, attack_type: str):
        """Manually inject an attack scenario (from dashboard UI)."""
        attacker = random.choice(ATTACKER_IPS)
        victim = random.choice(VICTIM_IPS)
        packets = []

        if attack_type == "port_scan":
            packets = generate_port_scan(attacker, victim)
        elif attack_type == "brute_force":
            packets = generate_brute_force_ssh(attacker, victim)
        elif attack_type == "dos":
            packets = generate_dos_attack(attacker, victim)
        elif attack_type == "syn_flood":
            packets = generate_syn_flood(attacker, victim)
        elif attack_type == "suspicious_port":
            packets = [generate_suspicious_port_traffic(attacker, victim)]
        elif attack_type == "xmas_scan":
            packets = [generate_xmas_scan(attacker, victim)]

        with self._lock:
            self.attack_queue.extend(packets)
        logger.info(f"Attack injected: {attack_type} | {attacker} -> {victim}")

    def _run(self):
        """Main simulation loop."""
        while self.running:
            # Process queued attack packets first
            with self._lock:
                queued = self.attack_queue[:]
                self.attack_queue.clear()

            for pkt in queued:
                self.engine.process_packet(pkt)
                time.sleep(0.001)

            # Generate background normal traffic
            num_normal = random.randint(3, 12)
            for _ in range(num_normal):
                pkt = generate_normal_packet()
                self.engine.process_packet(pkt)

            # Occasionally trigger random attack scenarios
            if random.random() < self.attack_probability:
                self._random_attack_scenario()

            time.sleep(random.uniform(0.05, 0.15))

    def _random_attack_scenario(self):
        """Randomly select and inject an attack scenario."""
        attacker = random.choice(ATTACKER_IPS)
        victim = random.choice(VICTIM_IPS)
        scenarios = [
            lambda: generate_port_scan(attacker, victim),
            lambda: generate_brute_force_ssh(attacker, victim),
            lambda: [generate_suspicious_port_traffic(attacker, victim)],
            lambda: [generate_xmas_scan(attacker, victim)],
        ]
        packets = random.choice(scenarios)()
        for pkt in packets:
            self.engine.process_packet(pkt)
            time.sleep(0.001)
