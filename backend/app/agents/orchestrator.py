from pathlib import Path
from app.agents.single_analyst import SingleDataAnalystAgent


class AnalysisOrchestrator:

    def __init__(self):
        self.agent = SingleDataAnalystAgent()

    def run(self, file_path: Path) -> dict:
        return self.agent.run_full_analysis(file_path)

