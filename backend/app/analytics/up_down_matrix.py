from __future__ import annotations

import pandas as pd


def build_up_down_matrix(
    dataframe: pd.DataFrame,
    dimensions: list[dict],
    metrics: list[dict],
    date_column: str | None,
) -> list[dict]:

    if not date_column:
        return []

    if len(dataframe) < 2:
        return []

    working = dataframe.copy()

    working[date_column] = pd.to_datetime(
        working[date_column],
        errors="coerce",
    )

    working = working.dropna(
        subset=[date_column]
    )

    if working.empty:
        return []

    latest_period = (
        working[date_column].max()
    )

    previous_period = (
        working[
            working[date_column]
            < latest_period
        ][date_column].max()
    )

    if pd.isna(previous_period):
        return []

    # Use the immediately preceding calendar
    # month where enough temporal information exists.
    latest_month = latest_period.to_period(
        "M"
    )

    previous_month = (
        latest_month - 1
    )

    current_data = working[
        working[date_column]
        .dt.to_period("M")
        == latest_month
    ]

    previous_data = working[
        working[date_column]
        .dt.to_period("M")
        == previous_month
    ]

    if current_data.empty or previous_data.empty:
        return []

    results = []

    for dimension in dimensions[:8]:

        dimension_column = dimension[
            "column"
        ]

        if dimension_column not in current_data:
            continue

        groups = (
            current_data[
                dimension_column
            ]
            .dropna()
            .astype(str)
            .unique()
        )

        for dimension_value in groups[:50]:

            current_subset = current_data[
                current_data[
                    dimension_column
                ].astype(str)
                == dimension_value
            ]

            previous_subset = previous_data[
                previous_data[
                    dimension_column
                ].astype(str)
                == dimension_value
            ]

            for metric in metrics[:8]:

                metric_column = metric[
                    "column"
                ]

                if metric_column not in current_subset:
                    continue

                current_value = float(
                    pd.to_numeric(
                        current_subset[
                            metric_column
                        ],
                        errors="coerce",
                    ).sum()
                )

                previous_value = float(
                    pd.to_numeric(
                        previous_subset[
                            metric_column
                        ],
                        errors="coerce",
                    ).sum()
                )

                if previous_value == 0:
                    change = (
                        None
                        if current_value == 0
                        else 100.0
                    )
                else:
                    change = (
                        (
                            current_value
                            - previous_value
                        )
                        / abs(previous_value)
                    ) * 100

                if change is None:
                    status = "flat"
                    arrow = "→"
                elif change > 0.5:
                    status = "up"
                    arrow = "↑"
                elif change < -0.5:
                    status = "down"
                    arrow = "↓"
                else:
                    status = "flat"
                    arrow = "→"

                results.append(
                    {
                        "dimension": (
                            dimension_column
                        ),
                        "value": dimension_value,
                        "metric": metric_column,
                        "current": current_value,
                        "previous": previous_value,
                        "change_percent": (
                            round(change, 2)
                            if change is not None
                            else None
                        ),
                        "status": status,
                        "arrow": arrow,
                    }
                )

    results.sort(
        key=lambda item: abs(
            item["change_percent"] or 0
        ),
        reverse=True,
    )

    return results[:100]