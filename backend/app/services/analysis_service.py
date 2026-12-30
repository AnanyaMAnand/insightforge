from datetime import datetime
from pathlib import Path
from sqlalchemy.orm import Session
from app.agents.orchestrator import AnalysisOrchestrator
from app.models.analysis import AnalysisRun
from app.models.anomaly import Anomaly, AnomalyContributor
from app.models.dataset import Dataset

class AnalysisService:
    def __init__(self, db: Session):
        self.db = db
        self.orchestrator = AnalysisOrchestrator()

    def create_analysis(self, dataset):
        analysis = AnalysisRun(
            dataset_id=dataset.id,
            status="pending",
            started_at=datetime.utcnow(),
        )
        dataset.status = "queued"
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis

    def run_analysis(self, dataset: Dataset, analysis: AnalysisRun):
        analysis.status = dataset.status = "analyzing"
        analysis.started_at = datetime.utcnow()
        self.db.commit()
        try:
            result = self.orchestrator.run(Path(dataset.stored_path))
            analysis.metrics_json = {
                "metrics": result.get("metrics", []),
                "dimensions": result.get("dimensions", []),
                "profile": result.get("profile", {}),
                "quality": result.get("quality", {}),
                "up_down_matrix": result.get("up_down_matrix", []),
                "insights": result.get("insights", []),
                "recommendations": result.get("recommendations", []),
                "agent_activity_log": result.get("agent_activity_log", []),
                "kpi_summaries": result.get("kpi_summaries", {}),
            }
            analysis.performance_json = result.get("performance", {})
            analysis.summary = result.get("summary", "")

            for item in result.get("anomalies", []):
                anomaly = Anomaly(
                    dataset_id=dataset.id,
                    analysis_id=analysis.id,
                    metric=item["metric"],
                    period=item.get("period"),
                    actual=item["actual"],
                    expected=item["expected"],
                    deviation_percent=item["deviation_percent"],
                    score=item.get("score", 0),
                    confidence=item["confidence"],
                    severity=item["severity"],
                    fingerprint=item["fingerprint"],
                    impact=item["business_impact"]["absolute_impact"],
                )
                self.db.add(anomaly)
                self.db.flush()
                for c in item.get("contributors", []):
                    self.db.add(
                        AnomalyContributor(
                            anomaly_id=anomaly.id,
                            dimension=c["dimension"],
                            dimension_value=str(c["dimension_value"]),
                            contribution=c["contribution"],
                            current_value=c.get("current_value"),
                            baseline_value=c.get("baseline_value"),
                            change_percent=c.get("change_percent"),
                            rank=c.get("rank", 0),
                        )
                    )

            analysis.row_count = result["profile"]["row_count"]
            analysis.anomaly_count = len(result.get("anomalies", []))
            analysis.status = dataset.status = "completed"
            analysis.completed_at = datetime.utcnow()
            dataset.row_count = result["profile"]["row_count"]
            dataset.column_count = result["profile"]["column_count"]
            dataset.profile_json = result["profile"]
            dataset.quality_json = result["quality"]
            self.db.commit()
            self.db.refresh(analysis)
            return analysis
        except Exception as exc:
            analysis.status = dataset.status = "failed"
            analysis.error_message = f"Analysis could not be completed. Details: {exc}"
            analysis.completed_at = datetime.utcnow()
            self.db.commit()
            raise

