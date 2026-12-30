import pandas as pd
from app.analytics.root_cause_engine import rank_root_causes


def test_root_cause_ranks_declining_dimension():
    frame = pd.DataFrame({"Date": pd.to_datetime(["2025-01-01", "2025-02-01", "2025-02-01"]), "Revenue": [100, 20, 90], "Region": ["South", "South", "North"]})
    causes = rank_root_causes(frame, "Revenue", "Date", "2025-02-01", [{"column": "Region"}], 110, 200)
    assert causes[0]["dimension_value"] == "South"
