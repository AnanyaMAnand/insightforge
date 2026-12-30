from __future__ import annotations

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.analytics.cleaning import clean_dataframe
from app.analytics.metric_discovery import discover_dimensions, discover_metrics
from app.analytics.profiling import profile_dataframe
from app.analytics.statistical_anomalies import detect_statistical_anomalies
from app.analytics.root_cause_engine import analyze_root_causes
from app.analytics.impact_engine import calculate_business_impact
from app.analytics.anomaly_fingerprint import build_fingerprint
from app.analytics.up_down_matrix import build_up_down_matrix
from app.analytics.time_series import build_metric_timeseries, find_primary_date_column
from app.services.excel_service import ExcelService
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class SingleDataAnalystAgent:
    """
    Single AI Data Analyst Agent that inspects, cleans, validates,
    analyzes, finds trends/anomalies, generates business insights,
    creates visualizations metadata, and answers natural-language queries.
    """

    def __init__(self):
        self.excel_service = ExcelService()
        self.llm_service = LLMService()

    def run_full_analysis(self, file_path: Path) -> dict[str, Any]:
        agent_activity_log = []

        def log_step(action: str, details: str):
            agent_activity_log.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "action": action,
                "details": details,
            })

        # Step 1: Inspect & Ingest Data
        log_step("Data Ingestion & Inspection", f"Loading raw dataset from {file_path.name}")
        raw_df = self.excel_service.read_dataframe(file_path)
        raw_profile = self.excel_service.profile(raw_df)

        # Step 2: Clean & Validate Data
        log_step("Data Cleaning & Validation", "Executing automated cleaning routines and generating audit log")
        cleaned_df, quality_report = clean_dataframe(raw_df)

        # Step 3: Understand Columns & Discover Metrics/Dimensions
        log_step("Schema Discovery", f"Analyzed {len(cleaned_df.columns)} columns to classify metrics and dimensions")
        profile = profile_dataframe(cleaned_df)
        metrics = discover_metrics(cleaned_df, profile)
        dimensions = discover_dimensions(profile)
        date_col = find_primary_date_column(cleaned_df)

        # Step 4: Perform Statistical & KPI Analysis
        log_step("KPI & Baseline Calculation", f"Calculated statistical baselines for {len(metrics)} primary metrics")
        kpi_summaries = {}
        performance_data = {}

        for m in metrics:
            col = m["column"]
            if col in cleaned_df.columns:
                series = cleaned_df[col].dropna()
                if not series.empty:
                    ts = build_metric_timeseries(cleaned_df, col) if date_col else pd.DataFrame()
                    ts_points = []
                    if not ts.empty and "period" in ts.columns and "value" in ts.columns:
                        ts_points = [
                            {"period": str(row.period), "value": float(row.value)}
                            for row in ts.itertuples()
                        ]

                    current_val = float(series.iloc[-1]) if len(series) > 0 else 0.0
                    prev_val = float(series.iloc[-2]) if len(series) > 1 else None
                    pct_change = (
                        ((current_val - prev_val) / abs(prev_val) * 100.0)
                        if prev_val not in (None, 0.0)
                        else 0.0
                    )

                    kpi_summaries[m["name"]] = {
                        "metric": m["name"],
                        "current": current_val,
                        "previous": prev_val,
                        "change_percent": round(pct_change, 2),
                        "total": float(series.sum()),
                        "mean": float(series.mean()),
                        "min": float(series.min()),
                        "max": float(series.max()),
                        "std": float(series.std()) if len(series) > 1 else 0.0,
                    }

                    performance_data[m["name"]] = {
                        "summary": kpi_summaries[m["name"]],
                        "points": ts_points,
                    }

        # Step 5: Trend & Segment Breakdown Matrix
        log_step("Segment & Trend Analysis", f"Cross-tabulating metrics across {len(dimensions)} categorical dimensions")
        up_down_matrix = build_up_down_matrix(cleaned_df, dimensions, metrics, date_col)

        # Step 6: Find Statistical Anomalies & Data Issues (NO ML models used)
        log_step("Statistical Anomaly Detection", "Scanning metric time-series using Z-score, IQR, and Moving Average deviation")
        raw_anomalies = detect_statistical_anomalies(cleaned_df, metrics)

        processed_anomalies = []
        for anomaly in raw_anomalies:
            contributors = analyze_root_causes(cleaned_df, anomaly, metrics)
            anomaly["contributors"] = contributors
            anomaly["business_impact"] = calculate_business_impact(anomaly["actual"], anomaly["expected"])
            anomaly["fingerprint"] = build_fingerprint(anomaly, contributors)
            anomaly["severity"] = self._calculate_severity(anomaly)
            anomaly["confidence"] = min(
                0.99,
                round(0.60 + min(abs(anomaly.get("deviation_percent", 0)) / 100.0, 0.35), 2),
            )
            processed_anomalies.append(anomaly)

        # Sort anomalies by absolute deviation percent descending
        processed_anomalies.sort(key=lambda x: abs(x.get("deviation_percent", 0)), reverse=True)

        # Step 7: Generate Business Insights & Opportunity Callouts
        log_step("Insight Generation", "Synthesizing key business takeaways, efficiency callouts, and risks")
        business_insights = self._extract_business_insights(
            kpi_summaries, processed_anomalies, up_down_matrix, quality_report
        )

        # Step 8: Synthesize Executive Summary & Actionable Recommendations
        log_step("Executive Synthesis", "Generating simple business language executive summary and recommendations")
        evidence = {
            "metric": processed_anomalies[0]["metric"] if processed_anomalies else "Key Business Metrics",
            "deviation_percent": processed_anomalies[0]["deviation_percent"] if processed_anomalies else 0,
            "anomalies": processed_anomalies[:5],
            "kpis": kpi_summaries,
        }

        summary_result = self.llm_service.generate_summary(evidence)
        recommendations_result = self.llm_service.generate_recommendations({
            "contributors": [c for a in processed_anomalies for c in a.get("contributors", [])]
        })

        log_step("Agent Execution Complete", "Analysis workflow finished successfully. Interactive BI dashboard ready.")

        return {
            "profile": profile,
            "raw_profile": raw_profile,
            "quality": quality_report,
            "metrics": metrics,
            "dimensions": dimensions,
            "kpi_summaries": kpi_summaries,
            "performance": {"metrics": performance_data, "date_column": date_col},
            "anomalies": processed_anomalies,
            "up_down_matrix": up_down_matrix,
            "insights": business_insights,
            "summary": summary_result.get("summary", "Analysis completed successfully."),
            "recommendations": recommendations_result.get("recommendations", []),
            "agent_activity_log": agent_activity_log,
        }

    def answer_query(self, df: pd.DataFrame, query: str) -> dict[str, Any]:
        """Answer common analytical questions using only the uploaded dataframe."""
        query_text = re.sub(r"[^a-z0-9]+", " ", query.lower()).strip()
        query_tokens = set(query_text.split())
        query_words = query_tokens
        numeric_cols = [str(column) for column in df.select_dtypes(include=[np.number]).columns]
        categorical_cols = [
            str(column)
            for column in df.select_dtypes(include=["object", "string", "category"]).columns
        ]

        if df.empty or not len(df.columns):
            return {"answer": "This dataset has no rows to analyze. Upload a dataset with records first."}

        if query_words & {"quality", "missing", "null", "incomplete", "duplicates"}:
            missing = df.isna().sum().sort_values(ascending=False)
            table = [
                {"label": str(column), "value": int(count)}
                for column, count in missing.items()
                if count
            ]
            duplicate_count = int(df.duplicated().sum())
            return {
                "answer": (
                    f"Found {int(df.isna().sum().sum()):,} missing cells across "
                    f"{len(table):,} columns and {duplicate_count:,} duplicate rows."
                ),
                "table": table,
                "chart_type": "table",
                "supporting_data": f"Checked {len(df):,} rows and {len(df.columns):,} columns.",
            }

        aliases = (
            {"revenue", "sales", "turnover", "income", "gross"},
            {"profit", "earnings", "net"},
            {"cost", "costs", "expense", "expenses", "spend"},
            {"quantity", "qty", "units", "volume", "items"},
            {"orders", "order", "transactions", "purchases"},
            {"customer", "customers", "client", "clients"},
            {"aov", "value", "amount"},
        )
        dimension_aliases = (
            {"region", "territory", "area", "location", "market"},
            {"product", "item", "sku"},
            {"category", "type", "segment"},
            {"customer", "client", "account"},
            {"channel", "source"},
            {"country", "state", "province"},
        )

        def find_column(columns: list[str], alias_groups=()) -> str | None:
            ranked: list[tuple[int, str]] = []
            for column in columns:
                normalized = re.sub(r"[^a-z0-9]+", " ", column.lower()).strip()
                column_tokens = set(normalized.split())
                score = len(query_tokens & column_tokens) * 3
                if normalized and normalized in query_text:
                    score += 10
                for group in alias_groups:
                    if query_tokens & group and column_tokens & group:
                        score += 4
                if score:
                    ranked.append((score, column))
            return max(ranked, default=(0, ""))[1] or None

        target_metric = find_column(numeric_cols, aliases)
        target_dimension = find_column(categorical_cols, dimension_aliases)
        if target_dimension is None and len(categorical_cols) == 1:
            target_dimension = categorical_cols[0]

        wants_top = bool(query_words & {"highest", "best", "top", "largest", "most"})
        wants_bottom = bool(query_words & {"lowest", "worst", "bottom", "smallest", "least"})
        wants_grouping = wants_top or wants_bottom or bool(query_words & {"by", "per", "each", "across"})
        wants_average = bool(query_words & {"average", "mean", "avg"})
        wants_median = "median" in query_words
        wants_count = bool(query_words & {"count", "number", "how", "many"})
        wants_sum = bool(query_words & {"total", "sum", "overall"})
        wants_comparison = bool(query_words & {"compare", "comparison", "versus", "vs"})

        if wants_comparison:
            return {
                "answer": (
                    "I can calculate a comparison, but this question needs two named measures. "
                    f"Available numeric measures: {', '.join(numeric_cols) or 'none'}."
                ),
                "available_metrics": numeric_cols,
            }

        if wants_count and not target_metric and not wants_grouping:
            return {
                "answer": f"The dataset contains {len(df):,} records and {len(df.columns):,} columns.",
                "chart_type": "metric_card",
                "supporting_data": f"Rows: {len(df):,} · Columns: {len(df.columns):,}",
            }

        if wants_grouping and target_dimension is None:
            dimensions = ", ".join(categorical_cols) or "no categorical columns"
            return {
                "answer": f"I couldn't identify a category to compare. Available categories: {dimensions}.",
                "available_dimensions": categorical_cols,
            }

        if not target_metric and len(numeric_cols) == 1:
            target_metric = numeric_cols[0]

        if not target_metric and (wants_average or wants_median or wants_sum or wants_grouping):
            available = ", ".join(numeric_cols) or "no numeric columns"
            return {
                "answer": f"I couldn't identify the measure in your question. Available numeric measures: {available}.",
                "available_metrics": numeric_cols,
            }

        if target_metric:
            values = pd.to_numeric(df[target_metric], errors="coerce").dropna()
            if values.empty:
                return {"answer": f"There are no numeric values in {target_metric} to calculate."}

            if wants_grouping and target_dimension:
                aggregation = "mean" if wants_average else "median" if wants_median else "sum"
                descending = not wants_bottom
                grouped = (
                    df.groupby(target_dimension, dropna=False)[target_metric]
                    .agg(aggregation)
                    .dropna()
                    .sort_values(ascending=not descending)
                )
                match = re.search(r"\btop\s+(\d+)\b", query_text)
                limit = min(int(match.group(1)), 20) if match else 5
                grouped = grouped.head(limit)
                if grouped.empty:
                    return {"answer": f"No usable {target_metric} values were found by {target_dimension}."}
                first_label, first_value = grouped.index[0], float(grouped.iloc[0])
                direction = "lowest" if wants_bottom else "highest"
                table = [
                    {"label": "(missing)" if pd.isna(label) else str(label), "value": float(value)}
                    for label, value in grouped.items()
                ]
                return {
                    "answer": (
                        f"{first_label} has the {direction} {aggregation} {target_metric} "
                        f"({first_value:,.2f}) across {target_dimension}."
                    ),
                    "target_metric": target_metric,
                    "target_dimension": target_dimension,
                    "table": table,
                    "chart_type": "bar",
                    "supporting_data": f"Calculated from {len(df):,} rows; missing metric values were excluded.",
                }

            if wants_average or wants_median:
                statistic = float(values.mean() if wants_average else values.median())
                label = "average" if wants_average else "median"
                return {
                    "answer": f"The {label} {target_metric} is {statistic:,.2f} across {len(values):,} non-empty records.",
                    "target_metric": target_metric,
                    "chart_type": "metric_card",
                    "supporting_data": (
                        f"Total: {values.sum():,.2f} · Min: {values.min():,.2f} · "
                        f"Max: {values.max():,.2f}"
                    ),
                }

            if wants_sum or target_metric:
                total = float(values.sum())
                return {
                    "answer": f"The total {target_metric} is {total:,.2f} across {len(values):,} non-empty records.",
                    "target_metric": target_metric,
                    "chart_type": "metric_card",
                    "supporting_data": (
                        f"Average: {values.mean():,.2f} · Min: {values.min():,.2f} · "
                        f"Max: {values.max():,.2f}"
                    ),
                }

        summaries = [
            f"{column}: total {pd.to_numeric(df[column], errors='coerce').sum():,.2f}, "
            f"average {pd.to_numeric(df[column], errors='coerce').mean():,.2f}"
            for column in numeric_cols[:6]
        ]
        summary = (
            f"Your dataset contains {len(df):,} rows and {len(df.columns):,} columns."
            if not summaries
            else f"Your dataset contains {len(df):,} rows and {len(df.columns):,} columns.\n\n"
            + "\n".join(summaries)
        )
        return {
            "answer": summary,
            "chart_type": "table",
            "supporting_data": f"Columns: {', '.join(map(str, df.columns[:10]))}",
        }

    @staticmethod
    def _calculate_severity(anomaly: dict) -> str:
        magnitude = abs(anomaly.get("deviation_percent", 0))
        if magnitude >= 50:
            return "critical"
        elif magnitude >= 30:
            return "high"
        elif magnitude >= 15:
            return "medium"
        return "low"

    @staticmethod
    def _extract_business_insights(
        kpis: dict, anomalies: list, matrix: list, quality: dict
    ) -> list[dict[str, Any]]:
        insights = []

        # Data quality insight
        usable_pct = quality.get("usable_percent", 100)
        duplicates = quality.get("duplicates_removed", 0)
        insights.append({
            "category": "Data Health",
            "type": "positive" if usable_pct > 95 else "warning",
            "title": f"Data Integrity Index: {usable_pct}% Usable",
            "description": f"Successfully cleaned raw dataset. Removed {duplicates} duplicate records and parsed formatting irregularities.",
            "impact_score": "High"
        })

        # Anomaly insights
        if anomalies:
            crit = [a for a in anomalies if a.get("severity") == "critical"]
            if crit:
                top = crit[0]
                insights.append({
                    "category": "Anomaly Alert",
                    "type": "negative",
                    "title": f"Critical Deviation in {top.get('metric')}",
                    "description": f"Observed a {top.get('deviation_percent'):+.1f}% shift from expected baseline ({top.get('expected'):,.2f} vs actual {top.get('actual'):,.2f}).",
                    "impact_score": "Critical"
                })

        # Top performance growth insight
        growing_kpis = [k for k, v in kpis.items() if v.get("change_percent", 0) > 0]
        if growing_kpis:
            best = max(growing_kpis, key=lambda k: kpis[k]["change_percent"])
            insights.append({
                "category": "Growth Momentum",
                "type": "positive",
                "title": f"Positive Trend in {best}",
                "description": f"{best} expanded by +{kpis[best]['change_percent']:.1f}% compared to the prior baseline.",
                "impact_score": "Medium"
            })

        return insights
