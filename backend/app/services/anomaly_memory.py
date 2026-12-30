from __future__ import annotations

from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.anomaly import Anomaly


class AnomalyMemoryService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def classify(
        self,
        anomaly: Anomaly,
    ) -> dict:

        historical = list(
            self.db.scalars(
                select(Anomaly)
                .where(
                    Anomaly.id != anomaly.id
                )
                .order_by(
                    Anomaly.created_at.desc()
                )
                .limit(500)
            )
        )

        if not historical:
            return {
                "status": "new",
                "similarity": 0.0,
                "matches": [],
            }

        scored = []

        for previous in historical:

            similarity = self._similarity(
                anomaly,
                previous,
            )

            if similarity >= 0.45:
                scored.append(
                    (
                        similarity,
                        previous,
                    )
                )

        scored.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        if not scored:
            return {
                "status": "new",
                "similarity": 0.0,
                "matches": [],
            }

        best_similarity = scored[0][0]

        matches = [
            {
                "anomaly_id": str(
                    previous.id
                ),
                "similarity": round(
                    similarity,
                    3,
                ),
                "period": previous.period,
                "severity": previous.severity,
            }
            for similarity, previous
            in scored[:5]
        ]

        status = self._classify_status(
            anomaly,
            [
                previous
                for _, previous in scored
            ],
        )

        return {
            "status": status,
            "similarity": round(
                best_similarity,
                3,
            ),
            "matches": matches,
        }

    def _similarity(
        self,
        current: Anomaly,
        previous: Anomaly,
    ) -> float:

        score = 0.0
        total = 0.0

        # Metric similarity
        total += 0.30

        if current.metric == previous.metric:
            score += 0.30

        current_fp = (
            current.fingerprint_json
            or {}
        )

        previous_fp = (
            previous.fingerprint_json
            or {}
        )

        current_dims = self._dimension_pairs(
            current_fp
        )

        previous_dims = self._dimension_pairs(
            previous_fp
        )

        total += 0.30

        if current_dims or previous_dims:
            intersection = (
                current_dims
                & previous_dims
            )

            union = (
                current_dims
                | previous_dims
            )

            if union:
                score += (
                    0.30
                    * len(intersection)
                    / len(union)
                )
        else:
            score += 0.30

        # Direction
        total += 0.15

        if (
            current_fp.get("direction")
            == previous_fp.get("direction")
        ):
            score += 0.15

        # Severity similarity
        total += 0.10

        if (
            current.severity
            == previous.severity
        ):
            score += 0.10

        # Magnitude similarity
        total += 0.15

        current_magnitude = abs(
            current.deviation_percent
        )

        previous_magnitude = abs(
            previous.deviation_percent
        )

        denominator = max(
            current_magnitude,
            previous_magnitude,
            1,
        )

        magnitude_similarity = max(
            0.0,
            1
            - abs(
                current_magnitude
                - previous_magnitude
            )
            / denominator,
        )

        score += (
            0.15
            * magnitude_similarity
        )

        return score / total

    @staticmethod
    def _dimension_pairs(
        fingerprint: dict,
    ) -> set[tuple[str, str]]:

        return {
            (
                str(item.get("name")),
                str(item.get("value")),
            )
            for item in fingerprint.get(
                "dimensions",
                [],
            )
        }

    def _classify_status(
        self,
        current: Anomaly,
        historical: list[Anomaly],
    ) -> str:

        if not historical:
            return "new"

        same_metric = [
            item
            for item in historical
            if item.metric == current.metric
        ]

        if not same_metric:
            return "new"

        severe_previous = [
            item
            for item in same_metric
            if item.severity
            in {
                "high",
                "critical",
            }
        ]

        if (
            current.severity
            == "critical"
            and any(
                item.severity
                in {
                    "low",
                    "medium",
                    "high",
                }
                for item in same_metric
            )
        ):
            return "escalating"

        if len(same_metric) >= 2:
            return "recurring"

        return "similar"