import pytest
from pathlib import Path
import pandas as pd
from app.agents.single_analyst import SingleDataAnalystAgent
from app.services.excel_service import ExcelService


def test_excel_service_multiformat_parsing(tmp_path):
    service = ExcelService()
    
    # 1. Test CSV parsing
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("Date,Region,Sales\n2025-01-01,North,100\n2025-01-02,South,200\n")
    df_csv = service.read_dataframe(csv_file)
    assert len(df_csv) == 2
    assert "Sales" in df_csv.columns

    # 2. Test JSON parsing
    json_file = tmp_path / "test.json"
    json_file.write_text('[{"Dept": "HR", "Spend": 500}, {"Dept": "IT", "Spend": 1200}]')
    df_json = service.read_dataframe(json_file)
    assert len(df_json) == 2
    assert "Dept" in df_json.columns


def test_single_analyst_agent_execution(tmp_path):
    agent = SingleDataAnalystAgent()
    
    csv_file = tmp_path / "sample_business.csv"
    data = {
        "Order_Date": ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04", "2025-01-05"],
        "Category": ["Electronics", "Furniture", "Electronics", "Furniture", "Electronics"],
        "Revenue": [1000.0, 1500.0, 1200.0, 1400.0, 9500.0],  # Outlier at end
        "Units": [10, 15, 12, 14, 90]
    }
    pd.DataFrame(data).to_csv(csv_file, index=False)

    result = agent.run_full_analysis(csv_file)

    assert "quality" in result
    assert "kpi_summaries text/dict" or "kpi_summaries" in result
    assert "anomalies" in result
    assert "insights" in result
    assert "agent_activity_log" in result
    assert len(result["agent_activity_log"]) > 0


def test_natural_language_query_answering():
    agent = SingleDataAnalystAgent()
    df = pd.DataFrame({
        "Region": ["North", "South", "East", "West"],
        "Sales": [5000, 12000, 7500, 3000]
    })

    res = agent.answer_query(df, "Which region had the highest sales?")
    assert "South" in res["answer"]
    assert res["target_metric"] == "Sales"
    assert res["target_dimension"] == "Region"


def test_query_matches_real_world_column_names_and_aliases():
    agent = SingleDataAnalystAgent()
    df = pd.DataFrame({
        "Store Region": ["North", "South", "North", "West"],
        "Net Sales USD": [500, 1500, 700, 300],
        "Order Value": [50, 80, 70, 30],
    })

    top_region = agent.answer_query(df, "Which region had the highest revenue?")
    assert top_region["target_metric"] == "Net Sales USD"
    assert top_region["target_dimension"] == "Store Region"
    assert "South" in top_region["answer"]
    assert top_region["table"][0] == {"label": "South", "value": 1500.0}

    average = agent.answer_query(df, "What is the average order value?")
    assert average["target_metric"] == "Order Value"
    assert "57.50" in average["answer"]


def test_query_does_not_guess_between_multiple_unmentioned_metrics():
    agent = SingleDataAnalystAgent()
    df = pd.DataFrame({"Revenue": [100, 200], "Cost": [30, 70]})

    result = agent.answer_query(df, "What is the average?")

    assert "Available numeric measures: Revenue, Cost." in result["answer"]
    assert result["available_metrics"] == ["Revenue", "Cost"]
