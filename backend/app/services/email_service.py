from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.alert import Alert
from app.models.anomaly import Anomaly

logger = logging.getLogger(__name__)


class EmailService:

    COOLDOWN_HOURS = 24

    def _threshold_rank(
        self,
        severity: str,
    ) -> int:

        return {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4,
        }.get(
            severity.lower(),
            0,
        )

    def _should_send(
        self,
        anomaly: Anomaly,
        db: Session,
    ) -> bool:

        configured_threshold = (
            settings.anomaly_email_threshold
        )

        if (
            self._threshold_rank(
                anomaly.severity
            )
            < self._threshold_rank(
                configured_threshold
            )
        ):
            return False

        recipient = settings.alert_email_to

        if not recipient:
            return False

        existing = db.scalar(
            select(Alert)
            .where(
                Alert.anomaly_id
                == anomaly.id,
                Alert.recipient
                == recipient,
            )
            .order_by(
                Alert.sent_at.desc()
            )
        )

        if existing is None:
            return True

        if (
            existing.cooldown_until
            and existing.cooldown_until
            > datetime.utcnow()
        ):
            return False

        return True

    async def _send_smtp(
        self,
        recipient: str,
        subject: str,
        html: str,
    ) -> None:

        if not all(
            [
                settings.smtp_host,
                settings.smtp_username,
                settings.smtp_password,
                settings.alert_email_from,
            ]
        ):
            raise RuntimeError(
                "SMTP is not fully configured."
            )

        from email.message import EmailMessage

        import aiosmtplib

        message = EmailMessage()

        message["From"] = (
            settings.alert_email_from
        )
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(
            "InsightForge business anomaly alert."
        )

        message.add_alternative(
            html,
            subtype="html",
        )

        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_username,
            password=settings.smtp_password,
            start_tls=True,
        )

    def build_alert_html(
        self,
        anomaly: Anomaly,
        evidence: dict,
    ) -> str:

        contributors = evidence.get(
            "contributors",
            [],
        )

        primary = (
            contributors[0]
            if contributors
            else None
        )

        primary_text = (
            (
                f"{primary['dimension']} — "
                f"{primary['dimension_value']}"
            )
            if primary
            else "No dominant contributor identified"
        )

        return f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
</head>
<body style="
    margin:0;
    padding:32px;
    background:#f7f8fa;
    font-family:Arial,Helvetica,sans-serif;
    color:#172033;
">
<table width="100%" cellpadding="0" cellspacing="0">
<tr>
<td align="center">

<table width="640" cellpadding="0" cellspacing="0"
style="
    background:#ffffff;
    border:1px solid #e4e7ec;
">

<tr>
<td style="
    padding:24px 28px;
    border-bottom:1px solid #e4e7ec;
">
    <strong style="font-size:18px;">
        INSIGHTFORGE
    </strong>
    <div style="
        margin-top:6px;
        color:#667085;
        font-size:12px;
        letter-spacing:1px;
    ">
        BUSINESS ALERT
    </div>
</td>
</tr>

<tr>
<td style="padding:28px;">

<h2 style="margin-top:0;">
    {anomaly.severity.upper()} anomaly detected
</h2>

<p>
<strong>{anomaly.metric}</strong>
changed by
<strong>{anomaly.deviation_percent:.1f}%</strong>
during {anomaly.period}.
</p>

<table width="100%" cellpadding="8"
style="border-collapse:collapse;">

<tr>
<td style="color:#667085;">Actual</td>
<td align="right">
<strong>{anomaly.actual:,.2f}</strong>
</td>
</tr>

<tr>
<td style="color:#667085;">Expected</td>
<td align="right">
<strong>{anomaly.expected:,.2f}</strong>
</td>
</tr>

<tr>
<td style="color:#667085;">Estimated impact</td>
<td align="right">
<strong>{anomaly.impact:,.2f}</strong>
</td>
</tr>

<tr>
<td style="color:#667085;">Confidence</td>
<td align="right">
<strong>{anomaly.confidence:.0%}</strong>
</td>
</tr>

<tr>
<td style="color:#667085;">Primary contributor</td>
<td align="right">
<strong>{primary_text}</strong>
</td>
</tr>

</table>

<p style="
    margin-top:28px;
    padding:16px;
    background:#f7f8fa;
    border-left:3px solid #172b4d;
">
Investigate the strongest measured contributors
before making operational decisions.
</p>

</td>
</tr>

<tr>
<td style="
    padding:20px 28px;
    border-top:1px solid #e4e7ec;
    color:#667085;
    font-size:12px;
">
InsightForge — Autonomous Business Intelligence
& Anomaly Analyst
</td>
</tr>

</table>

</td>
</tr>
</table>
</body>
</html>
"""

    async def send_anomaly_alert(
        self,
        anomaly: Anomaly,
        evidence: dict,
        db: Session | None = None,
    ) -> dict:

        if db is None:
            return {
                "status": "not_sent",
                "reason": "Database session unavailable.",
            }

        if not self._should_send(
            anomaly,
            db,
        ):
            return {
                "status": "suppressed",
                "reason": "Alert threshold or cooldown.",
            }

        recipient = settings.alert_email_to

        if not recipient:
            return {
                "status": "not_sent",
                "reason": "No alert recipient configured.",
            }

        html = self.build_alert_html(
            anomaly,
            evidence,
        )

        subject = (
            f"InsightForge: "
            f"{anomaly.severity.upper()} "
            f"{anomaly.metric} anomaly"
        )

        alert = Alert(
            anomaly_id=anomaly.id,
            recipient=recipient,
            severity=anomaly.severity,
            status="pending",
        )

        db.add(alert)
        db.commit()
        db.refresh(alert)

        try:

            await self._send_smtp(
                recipient=recipient,
                subject=subject,
                html=html,
            )

            alert.status = "sent"
            alert.sent_at = (
                datetime.utcnow()
            )
            alert.cooldown_until = (
                datetime.utcnow()
                + timedelta(
                    hours=self.COOLDOWN_HOURS
                )
            )

            db.commit()

            return {
                "status": "sent",
                "alert_id": str(
                    alert.id
                ),
            }

        except Exception as exc:

            logger.exception(
                "Failed to send anomaly alert."
            )

            alert.status = "failed"
            alert.error_message = str(exc)

            db.commit()

            return {
                "status": "failed",
                "alert_id": str(
                    alert.id
                ),
                "error": str(exc),
            }
