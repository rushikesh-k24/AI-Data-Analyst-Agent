"""
LLM Provider State Manager.

Tracks provider availability, cooldowns,
successful requests and failed requests.

Shared across all AI agents within
the application process.
"""

from __future__ import annotations

import time

from dataclasses import dataclass
from threading import RLock

from src.ai.config import (
    SUPPORTED_PROVIDERS,
    PROVIDER_COOLDOWN,
)

from src.ai.provider_errors import (
    ProviderError,
    ProviderErrorType,
)


# ==========================================
# PROVIDER STATE
# ==========================================

@dataclass
class ProviderState:

    provider: str

    cooldown_until: float = 0.0

    disabled: bool = False

    disabled_reason: str | None = None

    successful_requests: int = 0

    failed_requests: int = 0

    consecutive_failures: int = 0

    last_error: str | None = None

    last_success_at: float | None = None

    last_failure_at: float | None = None


# ==========================================
# PROVIDER STATE MANAGER
# ==========================================

class ProviderStateManager:

    def __init__(self) -> None:

        self._lock = RLock()

        self._states = {

            provider: ProviderState(
                provider=provider
            )

            for provider in SUPPORTED_PROVIDERS

        }

        self._cloud_blocked = False

        self._cloud_block_reason = None

    # ======================================
    # PROVIDER LOOKUP
    # ======================================

    def _get_state(
        self,
        provider: str,
    ) -> ProviderState:

        if provider not in self._states:

            raise ValueError(
                f"Unknown provider: {provider}"
            )

        return self._states[provider]

    # ======================================
    # PROVIDER AVAILABILITY
    # ======================================

    def is_available(
        self,
        provider: str,
    ) -> bool:

        with self._lock:

            state = self._get_state(provider)

            if (
                self._cloud_blocked
                and provider != "ollama"
            ):

                return False

            if state.disabled:

                return False

            return (
                time.monotonic()
                >= state.cooldown_until
            )

    # ======================================
    # REMAINING COOLDOWN
    # ======================================

    def remaining_cooldown(
        self,
        provider: str,
    ) -> float:

        with self._lock:

            state = self._get_state(provider)

            return max(

                0.0,

                state.cooldown_until
                - time.monotonic(),

            )

    # ======================================
    # COOLDOWN CALCULATION
    # ======================================

    def _calculate_cooldown(
        self,
        error: ProviderError,
    ) -> float:

        cooldowns = {

            ProviderErrorType.UPSTREAM_RATE_LIMIT:
                60,

            ProviderErrorType.RATE_LIMIT:
                PROVIDER_COOLDOWN,

            ProviderErrorType.QUOTA_EXHAUSTED:
                86400,

            ProviderErrorType.SERVER_ERROR:
                60,

            ProviderErrorType.CONNECTION_ERROR:
                30,

        }

        cooldown = cooldowns.get(
            error.error_type,
            PROVIDER_COOLDOWN,
        )

        if error.retry_after is not None:

            cooldown = max(

                cooldown,

                error.retry_after,

            )

        return float(cooldown)

    # ======================================
    # RECORD SUCCESS
    # ======================================

    def record_success(
        self,
        provider: str,
    ) -> None:

        with self._lock:

            state = self._get_state(provider)

            state.successful_requests += 1

            state.consecutive_failures = 0

            state.last_success_at = time.time()

            # Do not clear an active cooldown or
            # safety block from another request.

            if (
                time.monotonic()
                >= state.cooldown_until
            ):

                state.cooldown_until = 0.0

                state.last_error = None

    # ======================================
    # RECORD FAILURE
    # ======================================

    def record_failure(
        self,
        provider: str,
        error: ProviderError,
    ) -> None:

        with self._lock:

            state = self._get_state(provider)

            state.failed_requests += 1

            state.consecutive_failures += 1

            state.last_failure_at = time.time()

            state.last_error = (
                error.error_type.value
            )

            # Financial safety takes priority.

            if error.stop_generation:

                self._cloud_blocked = True

                self._cloud_block_reason = (
                    error.message
                )

                print(
                    "[LLM SAFETY] "
                    "Cloud generation blocked."
                )

                return

            # Disable inaccessible providers.

            if error.disable_provider:

                state.disabled = True

                state.disabled_reason = (
                    error.message
                )

                print(
                    f"[LLM STATE] {provider} "
                    "disabled."
                )

                return

            # Temporarily unavailable provider.

            if error.allow_fallback:

                cooldown = (
                    self._calculate_cooldown(error)
                )

                state.cooldown_until = max(

                    state.cooldown_until,

                    time.monotonic() + cooldown,

                )

                print(
                    f"[LLM STATE] {provider} "
                    f"cooldown: {cooldown:.0f} seconds"
                )

    # ======================================
    # CLOUD SAFETY STATUS
    # ======================================

    def is_cloud_blocked(self) -> bool:

        with self._lock:

            return self._cloud_blocked

    def cloud_block_reason(self) -> str | None:

        with self._lock:

            return self._cloud_block_reason

    # ======================================
    # PROVIDER STATUS
    # ======================================

    def get_status(
        self,
        provider: str,
    ) -> dict:

        with self._lock:

            state = self._get_state(provider)

            remaining = self.remaining_cooldown(
                provider
            )

            if (
                self._cloud_blocked
                and provider != "ollama"
            ):

                status = "blocked"

            elif state.disabled:

                status = "disabled"

            elif remaining > 0:

                status = "cooldown"

            else:

                status = "available"

            return {

                "provider": provider,

                "status": status,

                "available": (
                    self.is_available(provider)
                ),

                "cooldown_remaining": round(
                    remaining, 2
                ),

                "disabled": state.disabled,

                "disabled_reason": (
                    state.disabled_reason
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
    # ALL PROVIDER STATUSES
    # ======================================

    def get_all_statuses(self) -> dict:

        with self._lock:

            return {

                provider: self.get_status(
                    provider
                )

                for provider in sorted(
                    self._states
                )

            }


# ==========================================
# SHARED APPLICATION STATE
# ==========================================

provider_state_manager = ProviderStateManager()
