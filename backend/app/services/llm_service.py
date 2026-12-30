from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Structured interface to the configured LLM provider."""

    def __init__(self):
        self.client = None

        if (
            settings.llm_provider == "openai"
            and settings.llm_api_key
        ):
            try:
                from openai import OpenAI

                self.client = OpenAI(
                    api_key=settings.llm_api_key
                )
            except ImportError:
                logger.warning(
                    "OpenAI package unavailable."
                )

    def _load_prompt(
        self,
        filename: str,
    ) -> str:
        path = (
            Path(__file__).resolve().parent.parent
            / "prompts"
            / filename
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Prompt file not found: {filename}"
            )

        return path.read_text(
            encoding="utf-8"
        )

    def _request_json(
        self,
        system_prompt: str,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        if self.client is None:
            return self._fallback_response(
                evidence
            )

        payload = json.dumps(
            evidence,
            ensure_ascii=False,
            default=str,
        )

        response = self.client.chat.completions.create(
            model=settings.llm_model,
            temperature=0.1,
            response_format={
                "type": "json_object"
            },
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": payload,
                },
            ],
        )

        content = (
            response.choices[0]
            .message
            .content
        )

        if not content:
            raise ValueError(
                "LLM returned an empty response."
            )

        parsed = json.loads(content)

        if not isinstance(parsed, dict):
            raise ValueError(
                "LLM response was not a JSON object."
            )

        return parsed

    def generate_summary(
        self,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        prompt = self._load_prompt(
            "business_summary.txt"
        )

        try:
            return self._request_json(
                prompt,
                evidence,
            )
        except Exception:
            logger.exception(
                "Business summary generation failed."
            )

            return self._fallback_response(
                evidence
            )

    def explain_root_cause(
        self,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        prompt = self._load_prompt(
            "root_cause.txt"
        )

        try:
            return self._request_json(
                prompt,
                evidence,
            )
        except Exception:
            logger.exception(
                "Root cause explanation failed."
            )

            return {
                "explanation": (
                    "The analytical evidence indicates "
                    "the listed contributors are the "
                    "strongest measured contributors "
                    "to the observed deviation."
                )
            }

    def generate_recommendations(
        self,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        prompt = self._load_prompt(
            "recommendations.txt"
        )

        try:
            return self._request_json(
                prompt,
                evidence,
            )
        except Exception:
            logger.exception(
                "Recommendation generation failed."
            )

            return self._fallback_recommendations(
                evidence
            )

    def _fallback_response(
        self,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        metric = evidence.get(
            "metric",
            "metric",
        )

        deviation = float(
            evidence.get(
                "change_percent",
                evidence.get(
                    "deviation_percent",
                    0,
                ),
            )
            or 0
        )

        direction = (
            "decreased"
            if deviation < 0
            else "increased"
        )

        return {
            "summary": (
                f"{metric} {direction} by "
                f"{abs(deviation):.1f}% "
                "relative to the analytical baseline."
            ),
            "explanation": (
                "The summary is based on the "
                "deterministic statistical evidence "
                "calculated by InsightForge."
            ),
            "recommendations": [],
        }

    def _fallback_recommendations(
        self,
        evidence: dict[str, Any],
    ) -> dict[str, Any]:

        contributors = evidence.get(
            "contributors",
            [],
        )

        recommendations = []

        for contributor in contributors[:3]:

            recommendations.append(
                {
                    "text": (
                        "Investigate the "
                        f"{contributor.get('dimension')} "
                        f"value "
                        f"'{contributor.get('dimension_value')}' "
                        "against its historical baseline."
                    ),
                    "priority": (
                        "high"
                        if contributor.get(
                            "rank",
                            99,
                        )
                        == 1
                        else "medium"
                    ),
                }
            )

        return {
            "recommendations": recommendations
        }