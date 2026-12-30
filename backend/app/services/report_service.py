from __future__ import annotations

import csv
import io
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.config import settings
from app.models.analysis import AnalysisRun
from app.models.anomaly import Anomaly
from app.models.dataset import Dataset
from app.models.report_artifact import ReportArtifact


class ReportService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        Path(
            settings.report_directory
        ).mkdir(
            parents=True,
            exist_ok=True,
        )

    def _latest_analysis(
        self,
        dataset: Dataset,
    ) -> AnalysisRun:

        analysis = (
            self.db.query(
                AnalysisRun
            )
            .filter(
                AnalysisRun.dataset_id
                == dataset.id,
                AnalysisRun.status
                == "completed",
            )
            .order_by(
                AnalysisRun.completed_at.desc()
            )
            .first()
        )

        if analysis is None:
            raise ValueError(
                "No completed analysis exists."
            )

        return analysis

    @staticmethod
    def _safe_csv_text(value) -> str:
        text = "" if value is None else str(value)
        if text.lstrip(" \t\r\n")[:1] in {"=", "+", "-", "@"}:
            return f"'{text}"
        return text

    def generate(
        self,
        dataset: Dataset,
        report_type: str,
        report_format: str,
        owner_id: str,
    ) -> tuple[str, Path]:

        analysis = self._latest_analysis(
            dataset
        )

        report_id = uuid.uuid4()

        if report_format == "pdf":
            path = self._generate_pdf(
                report_id,
                dataset,
                analysis,
                report_type,
            )

        elif report_format == "xlsx":
            path = self._generate_xlsx(
                report_id,
                dataset,
                analysis,
                report_type,
            )

        elif report_format == "csv":
            path = self._generate_csv(
                report_id,
                dataset,
                analysis,
                report_type,
            )

        else:
            raise ValueError(
                "Unsupported report format."
            )

        try:
            self.db.add(
                ReportArtifact(
                    id=str(report_id),
                    dataset_id=dataset.id,
                    owner_id=owner_id,
                    format=report_format,
                    stored_path=str(path.resolve()),
                )
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            path.unlink(missing_ok=True)
            raise
        return str(report_id), path

    def _generate_pdf(
        self,
        report_id,
        dataset,
        analysis,
        report_type,
    ) -> Path:

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import (
            getSampleStyleSheet,
        )
        from reportlab.platypus import (
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
        from reportlab.lib import colors

        path = (
            Path(settings.report_directory)
            / f"{report_id}.pdf"
        )

        document = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40,
        )

        styles = getSampleStyleSheet()

        story = []

        story.append(
            Paragraph(
                "INSIGHTFORGE",
                styles["Title"],
            )
        )

        story.append(
            Paragraph(
                "Business Analysis Report",
                styles["Heading2"],
            )
        )

        story.append(
            Spacer(1, 16)
        )

        story.append(
            Paragraph(
                f"Dataset: {dataset.filename}",
                styles["Normal"],
            )
        )

        story.append(
            Paragraph(
                f"Report type: {report_type}",
                styles["Normal"],
            )
        )

        story.append(
            Spacer(1, 16)
        )

        story.append(
            Paragraph(
                "Executive Summary",
                styles["Heading2"],
            )
        )

        story.append(
            Paragraph(
                analysis.summary
                or (
                    "No executive summary "
                    "was generated."
                ),
                styles["BodyText"],
            )
        )

        story.append(
            Spacer(1, 16)
        )

        metrics = (
            analysis.metrics_json
            or {}
        )

        metric_rows = [
            [
                "Metric",
                "Current",
                "Change %",
            ]
        ]

        performance = (
            analysis.performance_json
            or {}
        )

        for name, data in (
            performance.get(
                "metrics",
                {},
            ).items()
        ):

            summary = data.get(
                "summary",
                {},
            )

            metric_rows.append(
                [
                    name,
                    f"{summary.get('current', 0):,.2f}",
                    (
                        f"{summary.get('change_percent', 0):.2f}%"
                        if summary.get(
                            "change_percent"
                        )
                        is not None
                        else "N/A"
                    ),
                ]
            )

        table = Table(
            metric_rows,
            repeatRows=1,
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor(
                            "#172B4D"
                        ),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor(
                            "#E4E7EC"
                        ),
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                ]
            )
        )

        story.append(table)

        story.append(
            Spacer(1, 20)
        )

        story.append(
            Paragraph(
                "Major Anomalies",
                styles["Heading2"],
            )
        )

        anomalies = list(
            self.db.query(Anomaly)
            .filter(
                Anomaly.analysis_id
                == analysis.id
            )
            .order_by(
                Anomaly.impact.desc()
            )
            .limit(20)
        )

        anomaly_rows = [
            [
                "Metric",
                "Period",
                "Severity",
                "Change",
                "Impact",
            ]
        ]

        for anomaly in anomalies:

            anomaly_rows.append(
                [
                    anomaly.metric,
                    anomaly.period,
                    anomaly.severity.upper(),
                    (
                        f"{anomaly.deviation_percent:.1f}%"
                    ),
                    (
                        f"{anomaly.impact:,.2f}"
                    ),
                ]
            )

        if len(anomaly_rows) == 1:
            anomaly_rows.append(
                [
                    "No significant anomalies",
                    "",
                    "",
                    "",
                    "",
                ]
            )

        anomaly_table = Table(
            anomaly_rows,
            repeatRows=1,
        )

        anomaly_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor(
                            "#172B4D"
                        ),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor(
                            "#E4E7EC"
                        ),
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(
            anomaly_table
        )

        document.build(story)

        return path

    def _generate_xlsx(
        self,
        report_id,
        dataset,
        analysis,
        report_type,
    ) -> Path:

        import pandas as pd

        path = (
            Path(settings.report_directory)
            / f"{report_id}.xlsx"
        )

        performance = (
            analysis.performance_json
            or {}
        )

        rows = []

        for name, data in (
            performance.get(
                "metrics",
                {},
            ).items()
        ):

            summary = data.get(
                "summary",
                {},
            )

            rows.append(
                {
                    "Metric": name,
                    "Current": summary.get(
                        "current"
                    ),
                    "Minimum": summary.get(
                        "minimum"
                    ),
                    "Maximum": summary.get(
                        "maximum"
                    ),
                    "Mean": summary.get(
                        "mean"
                    ),
                    "Change %": summary.get(
                        "change_percent"
                    ),
                }
            )

        metrics_df = pd.DataFrame(rows)

        anomalies = list(
            self.db.query(Anomaly)
            .filter(
                Anomaly.analysis_id
                == analysis.id
            )
        )

        anomaly_df = pd.DataFrame(
            [
                {
                    "Metric": item.metric,
                    "Period": item.period,
                    "Severity": item.severity,
                    "Actual": item.actual,
                    "Expected": item.expected,
                    "Deviation %": (
                        item.deviation_percent
                    ),
                    "Impact": (
                        item.impact
                    ),
                    "Confidence": (
                        item.confidence
                    ),
                }
                for item in anomalies
            ]
        )

        with pd.ExcelWriter(
            path,
            engine="xlsxwriter",
        ) as writer:

            metrics_df.to_excel(
                writer,
                sheet_name="KPIs",
                index=False,
            )

            anomaly_df.to_excel(
                writer,
                sheet_name="Anomalies",
                index=False,
            )

            summary_df = pd.DataFrame(
                [
                    {
                        "Dataset": dataset.filename,
                        "Report Type": report_type,
                        "Summary": (
                            analysis.summary
                            or ""
                        ),
                    }
                ]
            )

            summary_df.to_excel(
                writer,
                sheet_name="Summary",
                index=False,
            )

        return path

    def _generate_csv(
        self,
        report_id,
        dataset,
        analysis,
        report_type,
    ) -> Path:

        path = (
            Path(settings.report_directory)
            / f"{report_id}.csv"
        )

        anomalies = list(
            self.db.query(Anomaly)
            .filter(
                Anomaly.analysis_id
                == analysis.id
            )
        )

        with path.open(
            "w",
            newline="",
            encoding="utf-8",
        ) as output:

            writer = csv.DictWriter(
                output,
                fieldnames=[
                    "metric",
                    "period",
                    "severity",
                    "actual",
                    "expected",
                    "deviation_percent",
                    "business_impact",
                    "confidence",
                    "memory_status",
                ],
            )

            writer.writeheader()

            for anomaly in anomalies:

                writer.writerow(
                    {
                        "metric": self._safe_csv_text(anomaly.metric),
                        "period": self._safe_csv_text(anomaly.period),
                        "severity": self._safe_csv_text(anomaly.severity),
                        "actual": (
                            anomaly.actual
                        ),
                        "expected": (
                            anomaly.expected
                        ),
                        "deviation_percent": (
                            anomaly.deviation_percent
                        ),
                        "business_impact": (
                            anomaly.impact
                        ),
                        "confidence": (
                            anomaly.confidence
                        ),
                        "memory_status": self._safe_csv_text(anomaly.memory_status),
                    }
                )

        return path
