"""
AI Validator

Coordinates the AI validation pipeline.
"""

from __future__ import annotations

from src.dashboard.dashboard_blueprint import DashboardBlueprint

from .models import ValidationResult
from .ollama_client import OllamaClient
from .prompt_builder import PromptBuilder
from .response_parser import ResponseParser

class AIValidator:
    """
    Validates dashboards using the AI layer.
    """

    def __init__(self) -> None:

        self.client = OllamaClient()

    def _validate(
        self,
        prompt: str,
    ) -> ValidationResult:
        """
        Internal validation pipeline.
        """

        print("\n" + "=" * 80)
        print("VALIDATOR PROMPT")
        print("=" * 80)
        print(prompt)
        print("=" * 80)

        response = self.client.generate(prompt)

        print("\n" + "=" * 80)
        print("VALIDATOR RESPONSE")
        print("=" * 80)
        print(response)
        print("=" * 80)

        return ResponseParser.parse_validation_response(
            response
        )


    def validate_semantics(
        self,
        metadata: dict,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_semantic_validation_prompt(
                metadata
            )
        )

        return self._validate(
            prompt
        )


    def validate_domain(
        self,
        domain: str,
        metadata: dict,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_domain_validation_prompt(
                domain,
                metadata,
            )
        )

        return self._validate(
            prompt
        )


    def validate_kpis(
        self,
        blueprint: DashboardBlueprint,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_kpi_validation_prompt(
                blueprint
            )
        )

        return self._validate(
            prompt
        )


    def validate_relationships(
        self,
        relationships: list,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_relationship_validation_prompt(
                relationships
            )
        )

        return self._validate(
            prompt
        )


    def validate_charts(
        self,
        recommendations: list,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_chart_validation_prompt(
                recommendations
            )
        )

        return self._validate(
            prompt
        )


    def validate_blueprint(
        self,
        blueprint: DashboardBlueprint,
    ) -> ValidationResult:

        prompt = (
            PromptBuilder
            .build_blueprint_validation_prompt(
                blueprint
            )
        )

        return self._validate(
            prompt
        )
