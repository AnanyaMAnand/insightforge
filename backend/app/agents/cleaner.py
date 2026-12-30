from __future__ import annotations

import pandas as pd

from app.analytics.cleaning import clean_dataframe


class CleanerAgent:

    def run(
        self,
        dataframe: pd.DataFrame,
    ) -> tuple[pd.DataFrame, dict]:

        return clean_dataframe(dataframe)