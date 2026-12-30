from __future__ import annotations

from app.services.llm_service import LLMService


class RecommendationAgent:

    def __init__(self):
        self.llm = LLMService()

    def run(
        self,
        contributors: list[dict],
        evidence: dict | None = None,
    ) -> dict:

        payload = {
            'contributors': contributors,
            'evidence': evidence or {},
        }

        return self.llm.generate_recommendations(
            payload
        )
