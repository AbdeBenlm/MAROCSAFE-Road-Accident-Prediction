"""
Alert System - Moroccan Road Accident Prevention System
========================================================
Automated alert generation based on real-time risk assessment.

Trigger conditions:
  - RED ALERT:        risk_score > 0.8
  - ORANGE ALERT:     risk_score 0.5–0.8
  - IMMEDIATE ALERT:  3+ accidents same zone in 24h
  - PREVENTIVE ALERT: bad weather + high risk zone

Features:
  - Cooldown period (no repeat alerts within 6 hours)
  - Minimum confidence threshold (75%)
  - Email notifications via SMTP
  - Database logging
"""

import sys
import smtplib
from pathlib import Path
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import config


class AlertNotifier:
    """
    Manages alert generation, cooldown, and delivery for the
    Moroccan Road Accident Prevention System.
    """

    def __init__(self):
        self.cfg = config.ALERT_CONFIG
        self.alert_history = []  # In-memory log
        self._cooldown_cache = {}  # {zone_id: last_alert_time}

    # ============================================================
    # ALERT EVALUATION
    # ============================================================

    def evaluate_zone(self, zone_id: int, risk_score: float,
                      confidence: float, region: str = "",
                      road: str = "", weather: str = "",
                      recent_accidents: int = 0) -> dict:
        """
        Evaluate a zone and generate an alert if thresholds are met.

        Parameters
        ----------
        zone_id : int
        risk_score : float (0-1)
        confidence : float (0-1)
        region, road, weather : str
        recent_accidents : int - accidents in this zone in past 24h

        Returns
        -------
        dict with alert details, or None if no alert triggered.
        """
        # Check confidence threshold
        if confidence < self.cfg["min_confidence"]:
            return None

        # Check cooldown
        if self._is_in_cooldown(zone_id):
            return None

        alert = None

        # ── IMMEDIATE ALERT: cluster of accidents ──
        if recent_accidents >= self.cfg["cluster_min_accidents"]:
            alert = self._create_alert(
                zone_id=zone_id,
                level="IMMEDIATE",
                color="🔴",
                risk_score=risk_score,
                confidence=confidence,
                region=region,
                road=road,
                message=f"ALERTE IMMÉDIATE - {recent_accidents} accidents "
                        f"dans la même zone en 24h",
                action="Déployer unités de sécurité routière immédiatement",
            )

        # ── RED ALERT: very high risk ──
        elif risk_score > self.cfg["red_threshold"]:
            alert = self._create_alert(
                zone_id=zone_id,
                level="RED",
                color="🔴",
                risk_score=risk_score,
                confidence=confidence,
                region=region,
                road=road,
                message=f"ALERTE ROUGE - Score de risque: {risk_score*100:.0f}%",
                action="Intervention préventive urgente recommandée",
            )

        # ── PREVENTIVE ALERT: bad weather + high risk ──
        elif risk_score > 0.5 and weather in ("Rain", "Fog", "Heavy rain", "Sandstorm"):
            alert = self._create_alert(
                zone_id=zone_id,
                level="PREVENTIVE",
                color="🟡",
                risk_score=risk_score,
                confidence=confidence,
                region=region,
                road=road,
                message=f"ALERTE PRÉVENTIVE - Mauvaises conditions météo ({weather}) "
                        f"+ zone à haut risque",
                action="Renforcer la signalisation et réduire les limites de vitesse",
            )

        # ── ORANGE ALERT: elevated risk ──
        elif risk_score > self.cfg["orange_threshold"]:
            alert = self._create_alert(
                zone_id=zone_id,
                level="ORANGE",
                color="🟠",
                risk_score=risk_score,
                confidence=confidence,
                region=region,
                road=road,
                message=f"ALERTE ORANGE - Score de risque: {risk_score*100:.0f}%",
                action="Surveillance accrue recommandée",
            )

        if alert:
            self._set_cooldown(zone_id)
            self.alert_history.append(alert)

        return alert

    # ============================================================
    # ALERT CREATION
    # ============================================================

    def _create_alert(self, zone_id, level, color, risk_score,
                      confidence, region, road, message, action) -> dict:
        """Build a standardised alert dictionary."""
        alert = {
            "id": len(self.alert_history) + 1,
            "zone_id": zone_id,
            "level": level,
            "color": color,
            "risk_score": round(risk_score, 3),
            "confidence": round(confidence * 100, 1),
            "region": region,
            "road": road,
            "message": message,
            "action": action,
            "timestamp": datetime.now().isoformat(),
            "status": "active",
        }

        # Format the display message
        alert["display"] = (
            f"{color} {level} ALERT - {region} {road}\n"
            f"   Risk Score: {risk_score*100:.0f}%\n"
            f"   Confidence: {confidence*100:.0f}%\n"
            f"   Action: {action}\n"
            f"   Time: {alert['timestamp']}"
        )

        print(f"[Alert] {alert['display']}")
        return alert

    # ============================================================
    # COOLDOWN MANAGEMENT
    # ============================================================

    def _is_in_cooldown(self, zone_id: int) -> bool:
        """Check if a zone is still in cooldown period."""
        if zone_id not in self._cooldown_cache:
            return False
        last = self._cooldown_cache[zone_id]
        hours = self.cfg["cooldown_hours"]
        return datetime.now() - last < timedelta(hours=hours)

    def _set_cooldown(self, zone_id: int):
        """Set cooldown for a zone after alert."""
        self._cooldown_cache[zone_id] = datetime.now()

    # ============================================================
    # EMAIL NOTIFICATIONS
    # ============================================================

    def send_email_alert(self, alert: dict, recipients: list):
        """Send alert via email using SMTP."""
        if not self.cfg["email_enabled"]:
            print("[Alert] Email disabled in config")
            return False

        try:
            msg = MIMEMultipart()
            msg["From"] = self.cfg["email_user"]
            msg["To"] = ", ".join(recipients)
            msg["Subject"] = f"⚠️ {alert['level']} ALERT - Zone {alert['zone_id']}"

            body = f"""
            <html>
            <body style="font-family:Arial; background:#1B2A4A; color:white; padding:20px;">
                <h2 style="color:#E74C3C;">{alert['color']} {alert['level']} ALERT</h2>
                <p><strong>Region:</strong> {alert['region']}</p>
                <p><strong>Road:</strong> {alert['road']}</p>
                <p><strong>Risk Score:</strong> {alert['risk_score']*100:.0f}%</p>
                <p><strong>Confidence:</strong> {alert['confidence']}%</p>
                <p><strong>Message:</strong> {alert['message']}</p>
                <p><strong>Recommended Action:</strong> {alert['action']}</p>
                <hr>
                <small>Moroccan Road Accident Prevention System - {alert['timestamp']}</small>
            </body>
            </html>
            """
            msg.attach(MIMEText(body, "html"))

            with smtplib.SMTP(self.cfg["email_smtp"], self.cfg["email_port"]) as server:
                server.starttls()
                server.login(self.cfg["email_user"], self.cfg["email_password"])
                server.send_message(msg)

            print(f"[Alert] Email sent to {recipients}")
            return True
        except Exception as e:
            print(f"[Alert] Email failed: {e}")
            return False

    # ============================================================
    # BATCH ZONE EVALUATION
    # ============================================================

    def evaluate_all_zones(self, zone_data: pd.DataFrame) -> list:
        """
        Evaluate multiple zones from a DataFrame.
        Expected columns: zone_id, risk_score, confidence, region, road, weather.
        Returns list of triggered alerts.
        """
        alerts = []
        for _, row in zone_data.iterrows():
            alert = self.evaluate_zone(
                zone_id=int(row.get("zone_id", 0)),
                risk_score=float(row.get("risk_score", 0)),
                confidence=float(row.get("confidence", 0.8)),
                region=str(row.get("region", "")),
                road=str(row.get("road", "")),
                weather=str(row.get("weather", "Clear")),
                recent_accidents=int(row.get("recent_accidents", 0)),
            )
            if alert:
                alerts.append(alert)
        return alerts

    def get_active_alerts(self) -> list:
        """Return all currently active alerts."""
        return [a for a in self.alert_history if a["status"] == "active"]

    def get_alert_stats(self) -> dict:
        """Return summary statistics of all alerts."""
        total = len(self.alert_history)
        by_level = {}
        for a in self.alert_history:
            by_level[a["level"]] = by_level.get(a["level"], 0) + 1
        return {"total": total, "by_level": by_level, "active": len(self.get_active_alerts())}

    def export_alerts_json(self) -> list:
        """Export all alerts as JSON-serializable list."""
        return self.alert_history


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    notifier = AlertNotifier()

    # Simulate zone evaluations
    test_zones = pd.DataFrame([
        {"zone_id": 1, "risk_score": 0.92, "confidence": 0.85,
         "region": "Casablanca-Settat", "road": "A1", "weather": "Clear"},
        {"zone_id": 2, "risk_score": 0.65, "confidence": 0.80,
         "region": "Rabat-Salé-Kénitra", "road": "N1", "weather": "Rain"},
        {"zone_id": 3, "risk_score": 0.45, "confidence": 0.90,
         "region": "Marrakech-Safi", "road": "N9", "weather": "Clear"},
        {"zone_id": 4, "risk_score": 0.30, "confidence": 0.60,
         "region": "Fès-Meknès", "road": "N6", "weather": "Fog"},
        {"zone_id": 5, "risk_score": 0.55, "confidence": 0.82,
         "region": "Souss-Massa", "road": "N10", "weather": "Heavy rain",
         "recent_accidents": 4},
    ])

    alerts = notifier.evaluate_all_zones(test_zones)
    print(f"\n[Alert] Stats: {notifier.get_alert_stats()}")
