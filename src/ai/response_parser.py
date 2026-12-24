"""
Response Parser

Parses and validates structured AI responses.
"""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from .models import ValidationResult


class ResponseParser:

    @staticmethod
    def parse_validation_response(
        response: str,
    ) -> ValidationResult:

        return ResponseParser.parse_model_response(
            response=response,
            model=ValidationResult,
        )

    @staticmethod
    def parse_model_response(
        response: str,
        model,
    ):

        text = response.strip()

        # Support older responses containing Markdown fences
        match = re.fullmatch(
            r"```(?:json)?\s*(.*?)\s*```",
            text,
            re.DOTALL | re.IGNORECASE,
        )

        if match:
            text = match.group(1)

        # Parse JSON
        try:

            data = json.loads(text)

        except json.JSONDecodeError as error:

            raise ValueError(
                f"Invalid JSON returned by AI: {error}"
            ) from error

        # Validate against Pydantic schema
        try:

            return model.model_validate(data)

        except ValidationError as error:

            raise ValueError(
                f"Invalid {model.__name__} schema: {error}"
            ) from error
