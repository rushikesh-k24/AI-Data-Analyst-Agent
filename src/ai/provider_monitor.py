"""
Centralized LLM Provider Monitoring.

Combines provider availability, request statistics,
token consumption, performance and reported costs.
"""

from __future__ import annotations

from src.ai.config import (
    LLM_PROVIDER,
    LLM_FALLBACK_ENABLED,
    LLM_FALLBACK_ORDER,
    FREE_TIER_ONLY,
    ALLOW_PAID_MODELS,
)

from src.ai.provider_state import (
    ProviderStateManager,
    provider_state_manager,
)

from src.ai.usage_tracker import (
    UsageTracker,
    usage_tracker,
)


class ProviderMonitor:

    def __init__(
        self,
        state_manager: ProviderStateManager | None = None,
        tracker: UsageTracker | None = None,
    ) -> None:

        self.state_manager = (
            state_manager
            if state_manager is not None
            else provider_state_manager
        )

        self.tracker = (
            tracker
            if tracker is not None
            else usage_tracker
        )

    # ======================================
    # INDIVIDUAL PROVIDER STATISTICS
    # ======================================

    def get_provider_metrics(
        self,
        provider: str,
    ) -> dict:

        state = self.state_manager.get_status(
            provider
        )

        usage = self.tracker.get_provider_usage(
            provider
        )

        successful = state["successful_requests"]

        failed = state["failed_requests"]

        total_requests = successful + failed

        success_rate = (

            round(
                successful / total_requests * 100,
                2,
            )

            if total_requests > 0

            else None

        )

        return {

            **state,

            **usage,

            "total_requests": total_requests,

            "success_rate": success_rate,

        }

    # ======================================
    # ALL PROVIDER METRICS
    # ======================================

    def get_all_provider_metrics(self) -> dict:

        return {

            provider: self.get_provider_metrics(
                provider
            )

            for provider in (

                "groq",

                "gemini",

                "openrouter",

                "ollama",

            )

        }

    # ======================================
    # ROUTING CONFIGURATION
    # ======================================

    def get_routing_configuration(self) -> dict:

        providers = [LLM_PROVIDER]

        if (
            LLM_FALLBACK_ENABLED
            and LLM_PROVIDER != "ollama"
        ):

            for provider in LLM_FALLBACK_ORDER:

                if (
                    provider != "ollama"
                    and provider not in providers
                ):

                    providers.append(provider)

        return {

            "primary_provider": LLM_PROVIDER,

            "fallback_enabled": (

                LLM_FALLBACK_ENABLED

                and LLM_PROVIDER != "ollama"

            ),

            "provider_order": providers,

            "execution_mode": (

                "local"

                if LLM_PROVIDER == "ollama"

                else "cloud"

            ),

        }

    # ======================================
    # FINANCIAL SAFETY STATUS
    # ======================================

    def get_safety_status(self) -> dict:

        return {

            "free_tier_only": FREE_TIER_ONLY,

            "paid_models_allowed": ALLOW_PAID_MODELS,

            "cloud_blocked": (

                self.state_manager.is_cloud_blocked()

            ),

            "cloud_block_reason": (

                self.state_manager.cloud_block_reason()

            ),

        }

    # ======================================
    # OVERALL SYSTEM SUMMARY
    # ======================================

    def get_system_summary(self) -> dict:

        providers = self.get_all_provider_metrics()

        routing = self.get_routing_configuration()

        safety = self.get_safety_status()

        usage = self.tracker.get_summary()

        successful = sum(

            metrics["successful_requests"]

            for metrics in providers.values()

        )

        failed = sum(

            metrics["failed_requests"]

            for metrics in providers.values()

        )

        total_requests = successful + failed

        available_providers = [

            provider

            for provider in routing["provider_order"]

            if providers[provider]["available"]

        ]

        return {

            "routing": routing,

            "safety": safety,

            "requests": {

                "total_requests": total_requests,

                "successful_requests": successful,

                "failed_requests": failed,

                "success_rate": (

                    round(
                        successful / total_requests * 100,
                        2,
                    )

                    if total_requests > 0

                    else None

                ),

            },

            "available_providers": available_providers,

            "usage": usage,

            "providers": providers,

        }


# ==========================================
# SHARED APPLICATION MONITOR
# ==========================================

provider_monitor = ProviderMonitor()
