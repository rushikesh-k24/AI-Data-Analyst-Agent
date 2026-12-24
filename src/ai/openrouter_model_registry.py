"""
OpenRouter Free Model Registry.

Discovers and prioritizes approved zero-cost
models that support structured AI generation.

This module does not perform LLM generation.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

import requests


# ==========================================
# APPROVED MODEL PRIORITY
# ==========================================

APPROVED_MODEL_PRIORITY = (

    "z-ai/glm-5.3:free",

    "nvidia/nemotron-3.5-super-vl:free",

    "~z-ai/glm-latest:free",

    "liquid/lfm-3-1.7b:free",

    "meta/muse-ember-1.1:free",

)


# ==========================================
# MODEL REGISTRY
# ==========================================

class OpenRouterModelRegistry:

    MODELS_URL = (
        "https://openrouter.ai/api/v1/models"
    )

    # ======================================
    # FETCH MODEL CATALOGUE
    # ======================================

    def fetch_models(self) -> list[dict]:

        response = requests.get(

            self.MODELS_URL,

            timeout=30,

        )

        response.raise_for_status()

        models = response.json().get("data")

        if not isinstance(models, list):

            raise ValueError(
                "Invalid OpenRouter model catalogue."
            )

        return models

    # ======================================
    # ZERO-COST VERIFICATION
    # ======================================

    @staticmethod
    def is_zero_cost(model: dict) -> bool:

        model_id = model.get("id", "")

        if not model_id.endswith(":free"):

            return False

        pricing = model.get("pricing")

        if not isinstance(pricing, dict):

            return False

        if not {
            "prompt",
            "completion",
        }.issubset(pricing):

            return False

        try:

            return all(

                Decimal(str(value)) == 0

                for value in pricing.values()

            )

        except (
            InvalidOperation,
            ValueError,
            TypeError,
        ):

            return False

    # ======================================
    # STRUCTURED OUTPUT VERIFICATION
    # ======================================

    @staticmethod
    def supports_structured_output(
        model: dict,
    ) -> bool:

        supported = set(

            model.get(
                "supported_parameters"
            ) or []

        )

        required = {

            "structured_outputs",

            "response_format",

            "temperature",

            "max_tokens",

        }

        return required.issubset(supported)

    # ======================================
    # TEXT COMPATIBILITY
    # ======================================

    @staticmethod
    def supports_text(model: dict) -> bool:

        architecture = (
            model.get("architecture") or {}
        )

        input_modalities = (
            architecture.get(
                "input_modalities"
            ) or []
        )

        output_modalities = (
            architecture.get(
                "output_modalities"
            ) or []
        )

        return (

            "text" in input_modalities

            and

            "text" in output_modalities

        )

    # ======================================
    # DISCOVER ELIGIBLE MODELS
    # ======================================

    def discover_models(
        self,
        structured: bool = True,
        preferred_model: str | None = None,
    ) -> list[dict]:

        models = self.fetch_models()

        available_models = {

            model["id"]: model

            for model in models

            if isinstance(model, dict)

            and isinstance(model.get("id"), str)

        }

        priority = list(
            APPROVED_MODEL_PRIORITY
        )

        if preferred_model in priority:

            priority.remove(preferred_model)

            priority.insert(0, preferred_model)

        eligible_models = []

        for model_id in priority:

            model = available_models.get(
                model_id
            )

            if model is None:

                continue

            if not self.is_zero_cost(model):

                continue

            if not self.supports_text(model):

                continue

            if (

                structured

                and not self.supports_structured_output(
                    model
                )

            ):

                continue

            eligible_models.append(model)

        return eligible_models

    # ======================================
    # GET ELIGIBLE MODEL IDS
    # ======================================

    def get_model_ids(
        self,
        structured: bool = True,
        preferred_model: str | None = None,
    ) -> list[str]:

        models = self.discover_models(

            structured=structured,

            preferred_model=preferred_model,

        )

        return [

            model["id"]

            for model in models

        ]
