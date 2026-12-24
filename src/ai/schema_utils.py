"""
JSON Schema Utilities.

Converts Pydantic-generated JSON schemas
into strict schemas for cloud LLM providers.
"""

from __future__ import annotations

from copy import deepcopy


def convert_to_strict_schema(
    schema: dict,
) -> dict:

    """
    Normalize a JSON schema without modifying
    the original Pydantic schema.
    """

    strict_schema = deepcopy(schema)

    def normalize(node):

        if isinstance(node, dict):

            # Remove default values from the
            # provider-facing schema.

            node.pop("default", None)

            # Apply strict object requirements.

            if node.get("type") == "object":

                properties = node.get(
                    "properties",
                    {},
                )

                if not isinstance(properties, dict):

                    raise ValueError(
                        "Invalid schema properties."
                    )

                additional = node.get(
                    "additionalProperties"
                )

                if (
                    additional is True
                    or isinstance(additional, dict)
                ):

                    raise ValueError(
                        "Open-ended dictionary schemas "
                        "cannot be safely converted "
                        "to strict structured output."
                    )

                node["additionalProperties"] = False

                node["required"] = list(
                    properties.keys()
                )

            # Normalize nested schema objects.

            for key, value in node.items():

                if key in {
                    "properties",
                    "$defs",
                    "definitions",
                    "patternProperties",
                }:

                    if isinstance(value, dict):

                        for child in value.values():

                            normalize(child)

                elif key in {
                    "items",
                    "anyOf",
                    "oneOf",
                    "allOf",
                    "not",
                    "additionalProperties",
                    "prefixItems",
                }:

                    normalize(value)

        elif isinstance(node, list):

            for item in node:

                normalize(item)

    normalize(strict_schema)

    return strict_schema
