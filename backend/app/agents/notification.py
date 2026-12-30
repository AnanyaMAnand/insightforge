from __future__ import annotations

from app.services.email_service import (
    EmailService,
)


class NotificationAgent:

    def __init__(self):
        self.email = EmailService()

    def run(
        self,
        anomaly,
        evidence: dict,
    ) -> dict:

        return self.email.send_anomaly_alert(
            anomaly=anomaly,
            evidence=evidence,
        )