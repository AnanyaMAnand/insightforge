from __future__ import annotations

from app.analytics.impact_engine import (
    calculate_business_impact,
)


class ImpactAgent:

    def run(
        self,
        actual: float,
        expected: float,
    ) -> dict:

        return calculate_business_impact(
            actual,
            expected,
        )