import pandas as pd
from app.analytics.up_down_matrix import build_up_down_matrix


def test_up_down_matrix_compares_consecutive_months():
    frame = pd.DataFrame({"Date": pd.to_datetime(["2025-01-01", "2025-02-01"]), "Region": ["North", "North"], "Revenue": [100, 120]})
    matrix = build_up_down_matrix(frame, [{"column": "Region"}], [{"column": "Revenue"}], "Date")
    assert matrix[0]["status"] == "up"
    assert matrix[0]["change_percent"] == 20.0
