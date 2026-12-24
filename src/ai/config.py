"""
Centralized AI Configuration.

Supports multiple LLM providers,
automatic fallback and free-tier policies.
"""

from __future__ import annotations

import os

from pathlib import Path

from dotenv import load_dotenv


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(
    dotenv_path=PROJECT_ROOT / ".env"
)


# ==========================================
# CONFIGURATION UTILITIES
# ==========================================

def get_bool(
    name: str,
    default: bool = False,
) -> bool:

    value = os.getenv(
        name,
        str(default),
    )

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }


# ==========================================
# LLM PROVIDER CONFIGURATION
# ==========================================

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "groq",
).strip().lower()


LLM_FALLBACK_ENABLED = get_bool(
    "LLM_FALLBACK_ENABLED",
    True,
)


LLM_FALLBACK_ORDER = tuple(

    provider.strip().lower()

    for provider in os.getenv(

        "LLM_FALLBACK_ORDER",

        "groq,gemini,openrouter",

    ).split(",")

    if provider.strip()

)


SUPPORTED_PROVIDERS = {

    "groq",

    "gemini",

    "openrouter",

    "ollama",

}


# ==========================================
# FREE-TIER POLICY
# ==========================================

FREE_TIER_ONLY = get_bool(
    "FREE_TIER_ONLY",
    True,
)


ALLOW_PAID_MODELS = get_bool(
    "ALLOW_PAID_MODELS",
    False,
)


if not FREE_TIER_ONLY or ALLOW_PAID_MODELS:

    raise RuntimeError(

        "Paid LLM usage is prohibited. "

        "The application must operate "

        "in free-tier-only mode."

    )


# ==========================================
# GROQ CONFIGURATION
# ==========================================

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY",
    "",
)


GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b",
)


# ==========================================
# GEMINI CONFIGURATION
# ==========================================

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY",
    "",
)


GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "",
)


# ==========================================
# OPENROUTER CONFIGURATION
# ==========================================

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY",
    "",
)


OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "",
)


# ==========================================
# OLLAMA CONFIGURATION
# ==========================================

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:7b",
)


OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434",
)


# Backward compatibility
# with the existing Ollama client.

MODEL_NAME = OLLAMA_MODEL


# ==========================================
# GENERATION PARAMETERS
# ==========================================

TEMPERATURE = float(

    os.getenv(
        "LLM_TEMPERATURE",
        "0.0",
    )

)


TOP_P = float(

    os.getenv(
        "LLM_TOP_P",
        "0.9",
    )

)


MAX_TOKENS = int(

    os.getenv(
        "LLM_MAX_TOKENS",
        "8192",
    )

)


# ==========================================
# TIMEOUT AND RECOVERY
# ==========================================

REQUEST_TIMEOUT = int(

    os.getenv(
        "LLM_REQUEST_TIMEOUT",
        "90",
    )

)


PROVIDER_COOLDOWN = int(

    os.getenv(
        "LLM_PROVIDER_COOLDOWN",
        "300",
    )

)


# ==========================================
# VALIDATION
# ==========================================

VALIDATION_CONFIDENCE = 0.90


if LLM_PROVIDER not in SUPPORTED_PROVIDERS:

    raise ValueError(

        f"Unsupported LLM provider: "

        f"{LLM_PROVIDER}"

    )


for provider in LLM_FALLBACK_ORDER:

    if provider not in SUPPORTED_PROVIDERS:

        raise ValueError(

            f"Unsupported fallback provider: "

            f"{provider}"

        )


# ==========================================
# GROQ-SPECIFIC GENERATION SETTINGS
# ==========================================

GROQ_MAX_TOKENS = int(
    os.getenv("GROQ_MAX_TOKENS", "4096")
)

GROQ_REASONING_EFFORT = "low"

GROQ_REQUEST_TIMEOUT = REQUEST_TIMEOUT
