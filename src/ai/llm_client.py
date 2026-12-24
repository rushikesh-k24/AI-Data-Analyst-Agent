"""
Unified LLM Client.

Provides a common interface for local and
cloud LLM providers with automatic fallback,
cooldown management and free-tier protection.
"""

from __future__ import annotations

from typing import Protocol

from src.ai.config import (
    LLM_PROVIDER,
    LLM_FALLBACK_ENABLED,
    LLM_FALLBACK_ORDER,
    SUPPORTED_PROVIDERS,
)

from src.ai.fallback_manager import (
    FallbackManager,
)

from src.ai.provider_state import (
    ProviderStateManager,
    provider_state_manager,
)

from src.ai.config import (
    GROQ_API_KEY,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
)

from src.ai.provider_errors import (
    ProviderConfigurationError,
)

# ==========================================
# COMMON CLIENT INTERFACE
# ==========================================

class LLMClientProtocol(Protocol):

    def generate(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        ...


# ==========================================
# UNIFIED LLM CLIENT
# ==========================================

class LLMClient:

    def __init__(
        self,
        provider: str | None = None,
        fallback_enabled: bool | None = None,
        state_manager: ProviderStateManager | None = None,
    ) -> None:

        self.provider = (
            provider or LLM_PROVIDER
        ).strip().lower()

        if self.provider not in SUPPORTED_PROVIDERS:

            raise ValueError(
                f"Unsupported LLM provider: "
                f"{self.provider}"
            )

        # Use centralized fallback configuration.

        self.fallback_enabled = (
            LLM_FALLBACK_ENABLED
            if fallback_enabled is None
            else fallback_enabled
        )

        # Local mode must remain independent.

        if self.provider == "ollama":

            self.fallback_enabled = False

        self.state_manager = (
            state_manager
            if state_manager is not None
            else provider_state_manager
        )

        # Build provider priority order.

        self.providers = (
            self._build_provider_order()
        )

        # Initialize automatic fallback manager.

        self.fallback_manager = FallbackManager(

            providers=self.providers,

            client_factory=self._initialize_client,

            state_manager=self.state_manager,

        )

    # ======================================
    # PROVIDER PRIORITY ORDER
    # ======================================

    def _build_provider_order(
        self,
    ) -> tuple[str, ...]:

        if not self.fallback_enabled:

            return (self.provider,)

        providers = [self.provider]

        for provider in LLM_FALLBACK_ORDER:

            # Never automatically switch from
            # cloud generation to local Ollama.

            if provider == "ollama":

                continue

            if provider not in providers:

                providers.append(provider)

        return tuple(providers)

    # ======================================
    # PROVIDER INITIALIZATION
    # ======================================

    def _initialize_client(
        self,
        provider: str,
    ) -> LLMClientProtocol:

        if provider == "groq":

            if not GROQ_API_KEY.strip():

                raise ProviderConfigurationError(
                    "Groq API key is missing."
                )

            from src.ai.groq_client import (
                GroqClient,
            )

            return GroqClient()

        if provider == "gemini":

            if not GEMINI_API_KEY.strip():

                raise ProviderConfigurationError(
                    "Gemini API key is missing."
                )

            if not GEMINI_MODEL.strip():

                raise ProviderConfigurationError(
                    "Gemini model is missing."
                )

            from src.ai.gemini_client import (
                GeminiClient,
            )

            return GeminiClient()

        if provider == "openrouter":

            if not OPENROUTER_API_KEY.strip():

                raise ProviderConfigurationError(
                    "OpenRouter API key is missing."
                )

            if not OPENROUTER_MODEL.strip():

                raise ProviderConfigurationError(
                    "OpenRouter model is missing."
                )

            from src.ai.openrouter_client import (
                OpenRouterClient,
            )

            return OpenRouterClient()

        if provider == "ollama":

            from src.ai.ollama_client import (
                OllamaClient,
            )

            return OllamaClient()

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    # ======================================
    # PROTECTED CLIENT INTERFACE
    # ======================================

    @property
    def client(self) -> LLMClientProtocol:

        """
        Compatibility interface that preserves
        automatic fallback and safety checks.
        """

        return self

    # ======================================
    # COMMON GENERATION INTERFACE
    # ======================================

    def generate(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        return self.fallback_manager.generate(

            prompt=prompt,

            schema=schema,

        )

    # ======================================
    # SUCCESSFUL PROVIDER TRACKING
    # ======================================

    def get_last_provider(
        self,
    ) -> str | None:

        return (
            self.fallback_manager.get_last_provider()
        )

    # ======================================
    # PROVIDER STATUS
    # ======================================

    def get_provider_statuses(
        self,
    ) -> dict:

        return (
            self.fallback_manager.get_provider_statuses()
        )

    # ======================================
    # ROUTING CONFIGURATION
    # ======================================

    def get_routing_configuration(
        self,
    ) -> dict:

        return {

            "primary_provider": self.provider,

            "fallback_enabled": (
                self.fallback_enabled
            ),

            "provider_order": self.providers,

            "last_successful_provider": (
                self.get_last_provider()
            ),

            "cloud_blocked": (
                self.state_manager.is_cloud_blocked()
            ),

        }
