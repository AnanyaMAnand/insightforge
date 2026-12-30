from __future__ import annotations


def calculate_business_impact(
    actual: float,
    expected: float,
) -> dict:

    deviation = actual - expected

    absolute_impact = abs(deviation)

    if deviation < 0:
        direction = "loss"
    elif deviation > 0:
        direction = "gain"
    else:
        direction = "neutral"

    return {
        "absolute_impact": float(
            absolute_impact
        ),
        "signed_impact": float(
            deviation
        ),
        "direction": direction,
        "actual": float(actual),
        "expected": float(expected),
    }