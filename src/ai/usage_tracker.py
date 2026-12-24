"""
Centralized LLM Usage Tracker.

Tracks application-observed token consumption,
response times and API-reported costs across
multiple LLM providers.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from threading import RLock
from math import isfinite

from src.ai.config import SUPPORTED_PROVIDERS


# ==========================================
# PROVIDER USAGE STATISTICS
# ==========================================

@dataclass
class ProviderUsage:

    provider: str

    recorded_responses: int = 0

    input_tokens: int = 0

    output_tokens: int = 0

    thinking_tokens: int = 0

    total_tokens: int = 0

    responses_with_token_usage: int = 0

    responses_without_token_usage: int = 0

    total_response_time: float = 0.0

    last_response_time: float | None = None

    reported_cost: Decimal = Decimal("0")

    responses_with_cost: int = 0

    responses_without_cost: int = 0

    last_model: str | None = None


# ==========================================
# CENTRALIZED USAGE TRACKER
# ==========================================

class UsageTracker:

    def __init__(self) -> None:

        self._lock = RLock()

        self._usage = {

            provider: ProviderUsage(
                provider=provider
            )

            for provider in SUPPORTED_PROVIDERS

        }

    # ======================================
    # PROVIDER LOOKUP
    # ======================================

    def _get_usage(
        self,
        provider: str,
    ) -> ProviderUsage:

        if provider not in self._usage:

            raise ValueError(
                f"Unknown provider: {provider}"
            )

        return self._usage[provider]

    # ======================================
    # TOKEN NORMALIZATION
    # ======================================

    @staticmethod
    def _normalize_tokens(
        value: int | None,
    ) -> int | None:

        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and value >= 0
        ):

            return value

        return None

    # ======================================
    # COST NORMALIZATION
    # ======================================

    @staticmethod
    def _normalize_cost(
        value,
    ) -> Decimal | None:

        if value is None:

            return None

        try:

            cost = Decimal(str(value))

            if cost.is_finite() and cost >= 0:

                return cost

        except (
            InvalidOperation,
            ValueError,
            TypeError,
        ):

            pass

        return None

    # ======================================
    # RECORD PROVIDER RESPONSE
    # ======================================

    def record_usage(
        self,
        provider: str,
        model: str,
        response_time: float,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        total_tokens: int | None = None,
        thinking_tokens: int | None = None,
        reported_cost=None,
    ) -> None:

        if (
            not isfinite(response_time)
            or response_time < 0
        ):

            raise ValueError(
                "Invalid response time."
            )

        input_tokens = self._normalize_tokens(
            input_tokens
        )

        output_tokens = self._normalize_tokens(
            output_tokens
        )

        total_tokens = self._normalize_tokens(
            total_tokens
        )

        thinking_tokens = self._normalize_tokens(
            thinking_tokens
        )

        cost = self._normalize_cost(
            reported_cost
        )

        with self._lock:

            usage = self._get_usage(provider)

            usage.recorded_responses += 1

            usage.last_model = model

            # ==============================
            # RESPONSE TIME
            # ==============================

            usage.total_response_time += (
                response_time
            )

            usage.last_response_time = (
                response_time
            )

            # ==============================
            # TOKEN CONSUMPTION
            # ==============================

            if total_tokens is not None:

                usage.responses_with_token_usage += 1

                usage.total_tokens += total_tokens

            else:

                usage.responses_without_token_usage += 1

            usage.input_tokens += (
                input_tokens or 0
            )

            usage.output_tokens += (
                output_tokens or 0
            )

            usage.thinking_tokens += (
                thinking_tokens or 0
            )

            # ==============================
            # API-REPORTED COST
            # ==============================

            if cost is not None:

                usage.reported_cost += cost

                usage.responses_with_cost += 1

            else:

                usage.responses_without_cost += 1

    # ======================================
    # PROVIDER USAGE STATISTICS
    # ======================================

    def get_provider_usage(
        self,
        provider: str,
    ) -> dict:

        with self._lock:

            usage = self._get_usage(provider)

            average_response_time = (

                usage.total_response_time
                / usage.recorded_responses

                if usage.recorded_responses > 0

                else None

            )

            return {

                "provider": provider,

                "last_model": usage.last_model,

                "recorded_responses": (
                    usage.recorded_responses
                ),

                "input_tokens": usage.input_tokens,

                "output_tokens": usage.output_tokens,

                "thinking_tokens": (
                    usage.thinking_tokens
                ),

                "total_tokens": usage.total_tokens,

                "responses_with_token_usage": (
                    usage.responses_with_token_usage
                ),

                "responses_without_token_usage": (
                    usage.responses_without_token_usage
                ),

                "average_response_time": (

                    round(average_response_time, 3)

                    if average_response_time is not None

                    else None

                ),

                "last_response_time": (

                    round(usage.last_response_time, 3)

                    if usage.last_response_time is not None

                    else None

                ),

                "reported_cost_usd": (

                    str(usage.reported_cost)

                    if usage.responses_with_cost > 0

                    else None

                ),

                "responses_with_cost": (
                    usage.responses_with_cost
                ),

                "responses_without_cost": (
                    usage.responses_without_cost
                ),

            }

    # ======================================
    # ALL PROVIDER STATISTICS
    # ======================================

    def get_all_usage(self) -> dict:

        with self._lock:

            return {

                provider: self.get_provider_usage(
                    provider
                )

                for provider in sorted(
                    self._usage
                )

            }

    # ======================================
    # OVERALL USAGE SUMMARY
    # ======================================

    def get_summary(self) -> dict:

        with self._lock:

            providers = list(
                self._usage.values()
            )

            total_responses = sum(

                usage.recorded_responses

                for usage in providers

            )

            total_response_time = sum(

                usage.total_response_time

                for usage in providers

            )

            known_cost_responses = sum(

                usage.responses_with_cost

                for usage in providers

            )

            unknown_cost_responses = sum(

                usage.responses_without_cost

                for usage in providers

            )

            reported_cost = sum(

                (
                    usage.reported_cost

                    for usage in providers
                ),

                Decimal("0"),

            )

            return {

                "total_recorded_responses": (
                    total_responses
                ),

                "total_input_tokens": sum(

                    usage.input_tokens

                    for usage in providers

                ),

                "total_output_tokens": sum(

                    usage.output_tokens

                    for usage in providers

                ),

                "total_thinking_tokens": sum(

                    usage.thinking_tokens

                    for usage in providers

                ),

                "total_tokens": sum(

                    usage.total_tokens

                    for usage in providers

                ),

                "responses_without_token_usage": sum(

                    usage.responses_without_token_usage

                    for usage in providers

                ),

                "average_response_time": (

                    round(
                        total_response_time
                        / total_responses,
                        3,
                    )

                    if total_responses > 0

                    else None

                ),

                "reported_cost_usd": (

                    str(reported_cost)

                    if known_cost_responses > 0

                    else None

                ),

                "responses_with_cost": (
                    known_cost_responses
                ),

                "responses_without_cost": (
                    unknown_cost_responses
                ),

                "cost_reporting_complete": (

                    total_responses > 0

                    and unknown_cost_responses == 0

                ),

            }


# ==========================================
# SHARED APPLICATION USAGE TRACKER
# ==========================================

usage_tracker = UsageTracker()
