"""
AI Validation Pipeline

Coordinates all AI validation steps
for the dashboard generation process.
"""

from __future__ import annotations

from typing import Any

from src.dashboard.dashboard_blueprint import DashboardBlueprint

from .models import (
    ValidationPipelineResult,
    ValidationResult,
)

from .validator import AIValidator

class ValidationPipeline:
    """
    Executes the complete AI
    validation workflow.
    """

    def __init__(self) -> None:

        self.validator = AIValidator()

    def validate_dashboard(
        self,
        blueprint: DashboardBlueprint,
        metadata: dict[str, Any],
        relationships: list[Any],
    ) -> ValidationPipelineResult:
        """
        Execute every validation stage.
        """

        results: dict[str, ValidationResult] = {}

        results["semantics"] = (
            self.validator.validate_semantics(
                metadata
            )
        )

        results["relationships"] = (
            self.validator
            .validate_relationships(
                relationships
            )
        )

        results["kpis"] = (
            self.validator
            .validate_kpis(
                blueprint
            )
        )

        results["charts"] = (
            self.validator
            .validate_charts(
                blueprint.charts
            )
        )

        results["blueprint"] = (
            self.validator
            .validate_blueprint(
                blueprint
            )
        )

        return ValidationPipelineResult(
            semantics=results["semantics"],
            relationships=results["relationships"],
            kpis=results["kpis"],
            charts=results["charts"],
            blueprint=results["blueprint"],
        )
