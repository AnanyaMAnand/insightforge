from __future__ import annotations

import pandas as pd

from app.analytics.metric_discovery import (
    discover_dimensions,
    discover_metrics,
)


class MetricsAgent:

    def run(
        self,
        dataframe: pd.DataFrame,
        profile: dict,
    ) -> dict:

        metrics = discover_metrics(
            dataframe,
            profile,
        )

        dimensions = discover_dimensions(
            profile,
        )

        return {
            "metrics": metrics,
            "dimensions": dimensions,
        }