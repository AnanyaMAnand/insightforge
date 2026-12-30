import pandas as pd
from app.analytics.cleaning import clean_dataframe


def test_cleaning_removes_duplicates_and_detects_dates():
    frame = pd.DataFrame({" Date ": ["2025-01-01", "2025-01-01"], "Region": [" North ", " North "], "Revenue": [10, 10]})
    cleaned, quality = clean_dataframe(frame)
    assert len(cleaned) == 1
    assert quality["duplicates_removed"] == 1
    assert quality["date_columns"] == ["Date"]
