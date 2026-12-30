from __future__ import annotations

from app.services.llm_service import LLMService


class SummaryAgent:

    def __init__(self):
        self.llm = LLMService()

    def run(
        self,
        evidence: dict,
    ) -> dict:

        return self.llm.generate_summary(
            evidence
        )