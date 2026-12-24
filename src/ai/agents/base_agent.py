"""
Base AI Agent.

Provides common functionality for all AI agents
through a provider-independent LLM interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Type

from pydantic import BaseModel

from src.ai.llm_client import (
    LLMClient,
    LLMClientProtocol,
)

from src.ai.response_parser import (
    ResponseParser,
)


class BaseAgent(ABC):

    response_model: Type[BaseModel]

    def __init__(
        self,
        client: LLMClientProtocol | None = None,
    ) -> None:

        self.client = (
            client
            if client is not None
            else LLMClient()
        )

    # ======================================
    # AI ANALYSIS
    # ======================================

    def analyse(self, *args, **kwargs):

        # Build the agent-specific prompt.

        prompt = self.build_prompt(
            *args,
            **kwargs,
        )

        # Generate the Pydantic JSON schema.

        schema = (
            self.response_model.model_json_schema()
        )

        # Generate structured AI response.

        response = self.client.generate(
            prompt=prompt,
            schema=schema,
        )

        # Validate the generated response.

        return ResponseParser.parse_model_response(
            response=response,
            model=self.response_model,
        )

    # ======================================
    # AGENT-SPECIFIC PROMPT
    # ======================================

    @abstractmethod
    def build_prompt(
        self,
        *args,
        **kwargs,
    ) -> str:

        """Build the agent-specific prompt."""
