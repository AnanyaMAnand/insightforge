from __future__ import annotations

from collections import defaultdict

import pandas as pd

from app.analytics.ml_anomalies import (
    isolation_forest_detection,
)
from app.analytics.statistical_anomalies import (
    Detection,
    detect_statistical_anomalies,
)


class AnomalyAgent:
    """
    Coordinates statistical and ML anomaly detectors.

    Mathematical calculations are performed in analytics/.
    """

    def run(
        self,
        dataframe: pd.DataFrame,
        performance: dict,
        metrics: list[dict],
    ) -> list[dict]:

        anomalies = []

        performance_metrics = performance.get(
            "metrics",
            {},
        )

        for metric in metrics:

            metric_name = metric["column"]

            metric_data = performance_metrics.get(
                metric_name
            )

            if not metric_data:
                continue

            timeseries = pd.DataFrame(
                metric_data.get(
                    "timeseries",
                    [],
                )
            )

            if len(timeseries) < 5:
                continue

            statistical = (
                detect_statistical_anomalies(
                    timeseries
                )
            )

            ml = isolation_forest_detection(
                timeseries
            )

            detections = (
                statistical + ml
            )

            grouped = self._group_detections(
                detections
            )

            for item in grouped:
                item["metric"] = metric_name
                anomalies.append(item)

        return anomalies

    def _group_detections(
        self,
        detections: list[Detection],
    ) -> list[dict]:

        grouped = defaultdict(list)

        for detection in detections:
            grouped[
                detection.period
            ].append(detection)

        results = []

        for period, items in grouped.items():

            if not items:
                continue

            # Use the strongest detector as the
            # representative numerical evidence.
            strongest = max(
                items,
                key=lambda item: item.score,
            )

            methods = sorted(
                {
                    item.method
                    for item in items
                }
            )

            agreement = len(methods)

            # Confidence rewards detector agreement,
            # but never reaches 100% automatically.
            confidence = min(
                0.55
                + agreement * 0.12,
                0.96,
            )

            severity = self._severity(
                deviation_percent=(
                    strongest.deviation_percent
                ),
                score=strongest.score,
                agreement=agreement,
            )

            results.append(
                {
                    "period": period,
                    "actual": strongest.actual,
                    "expected": strongest.expected,
                    "deviation": (
                        strongest.deviation
                    ),
                    "deviation_percent": (
                        strongest.deviation_percent
                    ),
                    "direction": (
                        strongest.direction
                    ),
                    "score": float(
                        strongest.score
                    ),
                    "confidence": float(
                        confidence
                    ),
                    "severity": severity,
                    "methods": methods,
                }
            )

        results.sort(
            key=lambda item: (
                self._severity_rank(
                    item["severity"]
                ),
                abs(
                    item["deviation_percent"]
                ),
            ),
            reverse=True,
        )

        return results

    @staticmethod
    def _severity(
        deviation_percent: float,
        score: float,
        agreement: int,
    ) -> str:

        magnitude = abs(
            deviation_percent
        )

        raw_score = min(
            (
                magnitude * 0.55
                + min(score, 8) * 4
                + agreement * 7
            ),
            100,
        )

        if raw_score >= 75:
            return "critical"

        if raw_score >= 50:
            return "high"

        if raw_score >= 25:
            return "medium"

        return "low"

    @staticmethod
    def _severity_rank(
        severity: str,
    ) -> int:

        return {
            "low": 1,
            "medium": 2,
            "high": 3,
            "critical": 4,
        }.get(
            severity,
            0,
        )