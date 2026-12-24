from __future__ import annotations

from src.ai.agents.base_agent import BaseAgent

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)

from src.ai.prompt_builder import (
    build_dashboard_planning_prompt,
)


class DashboardPlanningAgent(BaseAgent):

    response_model = DashboardBlueprint

    def build_prompt(
        self,
        dataset_profile: dict,
    ) -> str:

        validation_feedback = dataset_profile.get(
            "_validation_feedback", []
        )

        clean_profile = {
            key: value
            for key, value in dataset_profile.items()
            if key != "_validation_feedback"
        }

        return build_dashboard_planning_prompt(
            dataset_profile=clean_profile,
            validation_feedback=validation_feedback,
        )

    def preview_prompt(
        self,
        dataset_profile: dict,
    ) -> str:

        return self.build_prompt(
            dataset_profile=dataset_profile,
        )
