from pathlib import Path
import sys

sys.path.insert(0, str(Path('backend').resolve()))
print('backend path:', sys.path[0])
from app.agents.orchestrator import AnalysisOrchestrator
print('imported orchestrator')
from app.services.llm_service import LLMService
print('imported llm_service')
from app.analytics.root_cause_engine import analyze_root_causes
print('imported root_cause_engine')
