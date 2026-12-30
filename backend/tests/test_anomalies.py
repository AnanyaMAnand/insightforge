import pandas as pd
from app.analytics.statistical_anomalies import modified_z_score


def test_modified_z_score_identifies_large_outlier():
    series = pd.DataFrame({"period": range(6), "value": [10, 11, 10, 9, 11, 100]})
    detections = modified_z_score(series)
    assert any(item.actual == 100 for item in detections)
