"""
Automatic LLM Fallback Manager.

Routes AI requests across configured providers
while respecting provider availability,
cooldown periods and financial safety policies.
"""

from __future__ import annotations

from typing import Callable, Protocol

from src.ai.config import (
    SUPPORTED_PROVIDERS,
)

from src.ai.provider_errors import (
    classify_provider_error,
)

from src.ai.provider_state import (
    ProviderStateManager,
    provider_state_manager,
)

from threading import RLock
from contextlib import nullcontext

# ==========================================
# SHARED CLOUD GENERATION LOCK
# ==========================================

cloud_generation_lock = RLock()

# ==========================================
# PROVIDER CLIENT INTERFACE
# ==========================================

class ProviderClient(Protocol):

    def generate(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        ...


# ==========================================
# FALLBACK EXCEPTIONS
# ==========================================

class AllProvidersUnavailableError(RuntimeError):

    """No configured provider is available."""


class CloudGenerationBlockedError(RuntimeError):

    """Cloud generation blocked for financial safety."""


# ==========================================
# AUTOMATIC FALLBACK MANAGER
# ==========================================

class FallbackManager:

    def __init__(
        self,
        providers: tuple[str, ...],
        client_factory: Callable[[str], ProviderClient],
        state_manager: ProviderStateManager | None = None,
    ) -> None:

        # Remove duplicate providers while
        # preserving their configured priority.

        self.providers = tuple(
            dict.fromkeys(providers)
        )

        if not self.providers:

            raise ValueError(
                "At least one LLM provider is required."
            )

        for provider in self.providers:

            if provider not in SUPPORTED_PROVIDERS:

                raise ValueError(
                    f"Unsupported provider: {provider}"
                )

        # Keep local and cloud modes separate.

        if (
            "ollama" in self.providers
            and len(self.providers) > 1
        ):

            raise ValueError(
                "Ollama must operate independently "
                "from cloud providers."
            )

        self.client_factory = client_factory

        self.state_manager = (
            state_manager
            if state_manager is not None
            else provider_state_manager
        )

        self._clients: dict[str, ProviderClient] = {}

        self.last_successful_provider: str | None = None

    # ======================================
    # LAZY CLIENT INITIALIZATION
    # ======================================

    def _get_client(
        self,
        provider: str,
    ) -> ProviderClient:

        if provider not in self._clients:

            self._clients[provider] = (
                self.client_factory(provider)
            )

        return self._clients[provider]

    # ======================================
    # FINANCIAL SAFETY CHECK
    # ======================================

    def _check_cloud_safety(self) -> None:

        if (
            self.providers != ("ollama",)
            and self.state_manager.is_cloud_blocked()
        ):

            raise CloudGenerationBlockedError(
                "Cloud AI generation has been blocked "
                "by the free-tier protection system."
            )

    # ======================================
    # AUTOMATIC PROVIDER SWITCHING
    # ======================================

    def generate(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        # Local Ollama does not require
        # the shared cloud generation lock.

        lock = (

            nullcontext()

            if self.providers == ("ollama",)

            else cloud_generation_lock

        )

        with lock:

            self._check_cloud_safety()

            return self._generate_internal(

                prompt=prompt,

                schema=schema,

            )

    def _generate_internal(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        self.last_successful_provider = None

        self._check_cloud_safety()

        unavailable_providers = []

        print("\n========== LLM ROUTING ==========")

        for provider in self.providers:

            self._check_cloud_safety()

            # Skip providers that are disabled
            # or currently in cooldown.

            if not self.state_manager.is_available(
                provider
            ):

                status = self.state_manager.get_status(
                    provider
                )

                unavailable_providers.append(
                    f"{provider}: {status['status']}"
                )

                print(
                    f"[LLM ROUTER] Skipping {provider}: "
                    f"{status['status']}"
                )

                continue

            print(
                f"[LLM ROUTER] Trying provider: "
                f"{provider}"
            )

            try:

                client = self._get_client(
                    provider
                )

                self._check_cloud_safety()

                response = client.generate(
                    prompt=prompt,
                    schema=schema,
                )

                if (
                    not isinstance(response, str)
                    or not response.strip()
                ):

                    raise ValueError(
                        f"{provider} returned "
                        "an empty response."
                    )

            except CloudGenerationBlockedError:

                raise

            except Exception as error:

                classified_error = (
                    classify_provider_error(error)
                )

                self.state_manager.record_failure(
                    provider,
                    classified_error,
                )

                print(
                    f"[LLM ROUTER] {provider} failed: "
                    f"{classified_error.error_type.value}"
                )

                # Financial safety violations
                # must stop cloud generation.

                if classified_error.stop_generation:

                    raise CloudGenerationBlockedError(
                        classified_error.message
                    ) from error

                # Do not hide programming errors
                # or invalid requests.

                if not classified_error.allow_fallback:

                    raise

                unavailable_providers.append(
                    f"{provider}: "
                    f"{classified_error.error_type.value}"
                )

                print(
                    "[LLM ROUTER] Switching to "
                    "the next available provider."
                )

                continue

            # ==================================
            # SUCCESSFUL GENERATION
            # ==================================

            self.state_manager.record_success(
                provider
            )

            self._check_cloud_safety()

            self.last_successful_provider = provider

            print(
                f"[LLM ROUTER] Successful provider: "
                f"{provider}"
            )

            print("=================================\n")

            return response

        # ======================================
        # ALL PROVIDERS UNAVAILABLE
        # ======================================

        details = "; ".join(
            unavailable_providers
        )

        print(
            "[LLM ROUTER] No available providers."
        )

        print("=================================\n")

        raise AllProvidersUnavailableError(
            "All configured LLM providers are currently "
            "unavailable. Please try again later. "
            "No paid fallback will be attempted. "
            f"Provider status: {details}"
        )

    # ======================================
    # PROVIDER TRACKING
    # ======================================

    def get_last_provider(self) -> str | None:

        return self.last_successful_provider

    def get_provider_statuses(self) -> dict:

        return {

            provider: self.state_manager.get_status(
                provider
            )

            for provider in self.providers

        }
