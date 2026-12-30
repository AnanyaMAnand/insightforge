def build_fingerprint(anomaly: dict, contributors: list[dict]) -> dict:
    return {"metric": anomaly.get("metric"), "period": anomaly.get("period"), "direction": anomaly.get("direction"), "severity": anomaly.get("severity"), "dimensions": [{"name": item.get("dimension"), "value": str(item.get("dimension_value"))} for item in contributors[:10]]}
