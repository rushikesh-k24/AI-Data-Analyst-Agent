"""
Business Domain Agent

Uses an LLM to understand the business
context of a dataset.
"""

from __future__ import annotations

from src.ai.models import BusinessContext
from src.ai.prompt_builder import (
    build_business_context_prompt,
)

from src.ai.agents.base_agent import BaseAgent


class BusinessDomainAgent(BaseAgent):
    """
    AI agent responsible for understanding
    the business context of a dataset.
    """
    response_model = BusinessContext

    def build_prompt(
        self,

        dataset_profile: dict,

    ) -> str:
        """Build the prompt for the Business Context agent."""


        return build_business_context_prompt(
            dataset_profile,
        )
