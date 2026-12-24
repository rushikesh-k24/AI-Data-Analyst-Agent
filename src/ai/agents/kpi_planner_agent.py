"""
KPI Planner Agent

Uses AI to determine the most valuable
KPIs for a dataset.
"""

from __future__ import annotations

from src.ai.agents.base_agent import BaseAgent
from src.ai.models import KPIPlan
from src.ai.prompt_builder import (
    build_kpi_plan_prompt,
)


class KPIPlannerAgent(BaseAgent):
    """
    AI agent responsible for selecting
    the most valuable KPIs.
    """

    response_model = KPIPlan

    def build_prompt(
        self,
        dataset_profile: dict,
        business_context: dict,
    ) -> str:
        """
        Build the KPI planning prompt.
        """

        return build_kpi_plan_prompt(
            dataset_profile=dataset_profile,
            business_context=business_context,
        )
