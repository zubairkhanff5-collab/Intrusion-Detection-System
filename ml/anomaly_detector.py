"""
=============================================================================
ML Anomaly Detection Module (Bonus Feature)
=============================================================================
Uses Isolation Forest for unsupervised anomaly detection.
Can be trained on KDD Cup 99 / CICIDS dataset.
ETHICAL USE ONLY — Educational / Lab Environment
=============================================================================
"""

import numpy as np
import logging
from collections import deque

logger = logging.getLogger("IDS-ML")


class AnomalyDetector:
    """
    Lightweight anomaly detector using statistical methods.
    Replace with sklearn IsolationForest when numpy/sklearn available.

    Production usage with sklearn:
    ───────────────────────────────
    from sklearn.ensemble import IsolationForest
    model = IsolationForest(contamination=0.05, n_estimators=100)
    model.fit(X_train)
    predictions = model.predict(X_test)  # -1 = anomaly, 1 = normal
    """

    def __init__(self, window_size=100, threshold_sigma=3.0):
        self.window_size = window_size
        self.threshold_sigma = threshold_sigma
        self.feature_history = deque(maxlen=window_size)
        self.trained = False

    def extract_features(self, packet_dict: dict) -> np.ndarray:
        """
        Extract numerical features from a packet for ML inference.
        Features: [payload_size, src_port_norm, dst_port_norm, is_syn, is_ack]
        """
        flags = packet_dict.get("flags", [])
        return np.array([
            packet_dict.get("payload_size", 0) / 1500.0,
            packet_dict.get("src_port", 0) / 65535.0,
            packet_dict.get("dst_port", 0) / 65535.0,
            1.0 if "SYN" in flags else 0.0,
            1.0 if "ACK" in flags else 0.0,
        ])

    def update(self, features: np.ndarray):
        """Add features to rolling history for baseline tracking."""
        self.feature_history.append(features)
        if len(self.feature_history) >= 20:
            self.trained = True

    def predict(self, features: np.ndarray) -> tuple:
        """
        Returns (is_anomaly: bool, score: float).
        Score > threshold_sigma standard deviations = anomaly.
        """
        if not self.trained:
            return False, 0.0

        history = np.array(list(self.feature_history))
        mean = history.mean(axis=0)
        std  = history.std(axis=0) + 1e-8

        z_scores = np.abs((features - mean) / std)
        max_z = z_scores.max()

        is_anomaly = max_z > self.threshold_sigma
        return is_anomaly, float(max_z)

    def analyze_packet(self, packet_dict: dict) -> dict:
        """Full pipeline: extract → update → predict."""
        features = self.extract_features(packet_dict)
        is_anomaly, score = self.predict(features)
        self.update(features)
        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(score, 3),
            "trained": self.trained,
        }
