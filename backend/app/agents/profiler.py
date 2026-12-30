from __future__ import annotations

import pandas as pd

from app.analytics.profiling import profile_dataframe


class ProfilerAgent:

    def run(
        self,
        dataframe: pd.DataFrame,
    ) -> dict:

        return profile_dataframe(dataframe)