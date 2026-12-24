"""
OpenRouter Model State Manager.

Maintains individual model cooldowns,
successful requests and failed requests.

Thread-safe and shared across OpenRouter clients.

This module does not make API requests.
"""

from __future__ import annotations

import time
import math

from dataclasses import dataclass
from threading import RLock

from src.ai.openrouter_model_registry import (
    APPROVED_MODEL_PRIORITY,
)

from src.ai.provider_errors import (
    ProviderError,
    ProviderErrorType,
)


# ==========================================
# MODEL STATE
# ==========================================

@dataclass
class OpenRouterModelState:

    model: str

    cooldown_until: float = 0.0

    successful_requests: int = 0

    failed_requests: int = 0

    consecutive_failures: int = 0

    last_error: str | None = None

    last_success_at: float | None = None

    last_failure_at: float | None = None


# ==========================================
# MODEL STATE MANAGER
# ==========================================

class OpenRouterModelStateManager:

    def __init__(self) -> None:

        self._lock = RLock()

        self._states = {

            model: OpenRouterModelState(
                model=model
            )

            for model in APPROVED_MODEL_PRIORITY

        }

    # ======================================
    # GET MODEL STATE
    # ======================================

    def _get_state(
        self,
        model: str,
    ) -> OpenRouterModelState:

        if model not in self._states:

            raise ValueError(
                "Unapproved OpenRouter model."
            )

        return self._states[model]

    # ======================================
    # MODEL AVAILABILITY
    # ======================================

    def is_available(
        self,
        model: str,
    ) -> bool:

        with self._lock:

            state = self._get_state(model)

            return (
                time.monotonic()
                >= state.cooldown_until
            )

    # ======================================
    # REMAINING COOLDOWN
    # ======================================

    def remaining_cooldown(
        self,
        model: str,
    ) -> float:

        with self._lock:

            state = self._get_state(model)

            return max(

                0.0,

                state.cooldown_until
                - time.monotonic(),

            )

    # ======================================
    # CALCULATE COOLDOWN
    # ======================================

    @staticmethod
    def _calculate_cooldown(
        error: ProviderError,
    ) -> float:

        cooldowns = {

            ProviderErrorType.UPSTREAM_RATE_LIMIT: 60,

            ProviderErrorType.RATE_LIMIT: 300,

            ProviderErrorType.SERVER_ERROR: 60,

            ProviderErrorType.CONNECTION_ERROR: 30,

        }

        cooldown = float(

            cooldowns.get(
                error.error_type,
                0,
            )

        )

        retry_after = error.retry_after

        if (

            retry_after is not None

            and math.isfinite(retry_after)

            and retry_after >= 0

        ):

            cooldown = max(
                cooldown,
                retry_after,
            )

        return cooldown

    # ======================================
    # RECORD SUCCESS
    # ======================================

    def record_success(
        self,
        model: str,
    ) -> None:

        with self._lock:

            state = self._get_state(model)

            state.successful_requests += 1

            state.consecutive_failures = 0

            state.last_success_at = time.time()

            # Do not clear an active cooldown
            # established by another request.

            if (
                time.monotonic()
                >= state.cooldown_until
            ):

                state.cooldown_until = 0.0

                state.last_error = None

    # ======================================
    # RECORD MODEL-SPECIFIC FAILURE
    # ======================================

    def record_failure(
        self,
        model: str,
        error: ProviderError,
    ) -> None:

        supported_errors = {

            ProviderErrorType.UPSTREAM_RATE_LIMIT,

            ProviderErrorType.RATE_LIMIT,

            ProviderErrorType.SERVER_ERROR,

            ProviderErrorType.CONNECTION_ERROR,

        }

        # Account-level and financial safety
        # failures belong to the provider manager.

        if (

            error.error_type not in supported_errors

            or error.stop_generation

            or error.disable_provider

            or not error.allow_fallback

        ):

            raise ValueError(
                "Error is not eligible for "
                "model-level cooldown."
            )

        with self._lock:

            state = self._get_state(model)

            state.failed_requests += 1

            state.consecutive_failures += 1

            state.last_error = (
                error.error_type.value
            )

            state.last_failure_at = time.time()

            cooldown = (
                self._calculate_cooldown(error)
            )

            state.cooldown_until = max(

                state.cooldown_until,

                time.monotonic() + cooldown,

            )

            print(

                f"[OPENROUTER STATE] {model} "

                f"cooldown: "

                f"{self.remaining_cooldown(model):.0f} "

                "seconds"

            )

    # ======================================
    # GET MODEL STATUS
    # ======================================

    def get_status(
        self,
        model: str,
    ) -> dict:

        with self._lock:

            state = self._get_state(model)

            remaining = (
                self.remaining_cooldown(model)
            )

            available = remaining <= 0

            return {

                "model": state.model,

                "status": (
                    "available"
                    if available
                    else "cooldown"
                ),

                "available": available,

                "cooldown_remaining": round(
                    remaining,
                    2,
                ),

                "successful_requests": (
                    state.successful_requests
                ),

                "failed_requests": (
                    state.failed_requests
                ),

                "consecutive_failures": (
                    state.consecutive_failures
                ),

                "last_error": state.last_error,

                "last_success_at": (
                    state.last_success_at
                ),

                "last_failure_at": (
                    state.last_failure_at
                ),

            }

    # ======================================
    # GET ALL MODEL STATUSES
    # ======================================

    def get_all_statuses(self) -> dict:

        with self._lock:

            return {

                model: self.get_status(model)

                for model in self._states

            }

    # ======================================
    # FILTER AVAILABLE MODELS
    # ======================================

    def get_available_models(
        self,
        models: list[str],
    ) -> list[str]:

        with self._lock:

            return [

                model

                for model in models

                if self.is_available(model)

            ]


# ==========================================
# SHARED MODEL STATE MANAGER
# ==========================================

openrouter_model_state_manager = (
    OpenRouterModelStateManager()
)
