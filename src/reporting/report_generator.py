"""
Automated AI Report Generator.

Connects analytical evidence, AI report generation,
validation and automatic correction.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.ai.agents.insight_agent import (
    InsightAgent,
)

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)

from src.reporting.evidence_builder import (
    build_analytical_evidence,
)

from src.reporting.insight_models import (
    AnalyticalReport,
)

from src.reporting.insight_validator import (
    collect_valid_evidence_ids,
    validate_insight_report,
)


class ReportGenerator:

    def __init__(
        self,
        max_attempts: int = 3,
    ):

        if max_attempts < 1:

            raise ValueError(
                "max_attempts must be at least one."
            )

        self.insight_agent = InsightAgent()

        self.max_attempts = max_attempts

    # =====================================
    # AI REPORT GENERATION
    # =====================================

    def generate_from_evidence(
        self,
        evidence: dict[str, Any],
    ) -> AnalyticalReport:

        if not collect_valid_evidence_ids(evidence):

            raise ValueError(
                "No valid analytical evidence is available."
            )

        validation_feedback = []

        for attempt in range(
            1,
            self.max_attempts + 1,
        ):

            try:

                report = self.insight_agent.analyse(

                    evidence=evidence,

                    validation_feedback=(
                        validation_feedback
                    ),

                )

            except ValueError as error:

                validation_feedback = [
                    f"Invalid AI response: {error}"
                ]

                continue

            errors = validate_insight_report(

                report=report,

                evidence=evidence,

            )

            if not errors:

                return report

            validation_feedback = errors

        raise ValueError(

            "Unable to generate a valid analytical "
            f"report after {self.max_attempts} attempts. "

            f"Validation errors: {validation_feedback}"

        )

    # =====================================
    # COMPLETE REPORTING PIPELINE
    # =====================================

    def generate(
        self,
        dataframe: pd.DataFrame,
        blueprint: DashboardBlueprint,
        dataset_profile: dict,
    ) -> AnalyticalReport:

        if dataframe.empty:

            raise ValueError(
                "Cannot generate a report "
                "from an empty dataset."
            )

        evidence = build_analytical_evidence(

            dataframe=dataframe,

            blueprint=blueprint,

            dataset_profile=dataset_profile,

        )

        return self.generate_from_evidence(
            evidence
        )
