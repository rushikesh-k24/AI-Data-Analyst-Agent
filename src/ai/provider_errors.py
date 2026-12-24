"""
LLM Provider Error Classification.

Normalizes errors from different LLM providers
for automatic fallback and cooldown management.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from enum import Enum

import requests
import httpx

from groq import APIConnectionError as GroqConnectionError
from openai import APIConnectionError as OpenAIConnectionError

# ==========================================
# PROVIDER SAFETY EXCEPTIONS
# ==========================================

class ProviderConfigurationError(RuntimeError):

    """Provider credentials or configuration are missing."""


class ProviderSafetyError(RuntimeError):

    """Provider configuration violates financial safety."""

class ProviderUnavailableError(RuntimeError):

    """Provider has no temporarily available resources."""

    def __init__(
        self,
        message: str,
        retry_after: float | None = None,
    ) -> None:

        super().__init__(message)

        self.retry_after = retry_after

# ==========================================
# ERROR CATEGORIES
# ==========================================

class ProviderErrorType(str, Enum):

    RATE_LIMIT = "rate_limit"

    QUOTA_EXHAUSTED = "quota_exhausted"

    UPSTREAM_RATE_LIMIT = "upstream_rate_limit"

    AUTHENTICATION = "authentication"

    PAYMENT_REQUIRED = "payment_required"

    PERMISSION_DENIED = "permission_denied"

    SERVER_ERROR = "server_error"

    CONNECTION_ERROR = "connection_error"

    INVALID_REQUEST = "invalid_request"

    COST_PROTECTION = "cost_protection"

    UNKNOWN = "unknown"

    CONFIGURATION = "configuration"

    UNAVAILABLE = "unavailable"


# ==========================================
# NORMALIZED ERROR INFORMATION
# ==========================================

@dataclass(frozen=True)
class ProviderError:

    error_type: ProviderErrorType

    message: str

    status_code: int | None = None

    retry_after: float | None = None

    allow_fallback: bool = False

    disable_provider: bool = False

    stop_generation: bool = False


# ==========================================
# EXTRACT HTTP STATUS
# ==========================================

def extract_status_code(
    error: Exception,
) -> int | None:

    status = getattr(
        error,
        "status_code",
        None,
    )

    if isinstance(status, int):

        return status

    # Gemini SDK uses the code attribute.

    status = getattr(
        error,
        "code",
        None,
    )

    if isinstance(status, int):

        return status

    # Requests-based exceptions.

    response = getattr(
        error,
        "response",
        None,
    )

    if response is not None:

        status = getattr(
            response,
            "status_code",
            None,
        )

        if isinstance(status, int):

            return status

    return None


# ==========================================
# EXTRACT RETRY INFORMATION
# ==========================================

def extract_retry_after(
    error: Exception,
) -> float | None:

    response = getattr(
        error,
        "response",
        None,
    )

    if response is None:

        return None

    headers = getattr(
        response,
        "headers",
        {},
    ) or {}

    retry_after = headers.get(
        "Retry-After"
    )

    if retry_after is None:

        return None

    # Retry-After may contain seconds.

    try:

        seconds = float(retry_after)

        if 0 <= seconds < float("inf"):

            return seconds

    except (ValueError, TypeError):

        pass

    # Retry-After may contain an HTTP date.

    try:

        retry_date = parsedate_to_datetime(
            retry_after
        )

        if retry_date.tzinfo is None:

            retry_date = retry_date.replace(
                tzinfo=timezone.utc
            )

        seconds = (

            retry_date
            - datetime.now(timezone.utc)

        ).total_seconds()

        return max(0.0, seconds)

    except (ValueError, TypeError, OverflowError):

        return None


# ==========================================
# EXTRACT ERROR METADATA
# ==========================================

def extract_error_details(
    error: Exception,
) -> str:

    details = [str(error)]

    for attribute in (
        "body",
        "details",
        "response_json",
    ):

        value = getattr(
            error,
            attribute,
            None,
        )

        if value is not None:

            details.append(str(value))

    return " ".join(details).lower()


# ==========================================
# CLASSIFY PROVIDER ERRORS
# ==========================================

def classify_provider_error(
    error: Exception,
) -> ProviderError:

    from src.ai.openrouter_client import (
        FreeTierProtectionError,
    )

    status = extract_status_code(error)

    retry_after = extract_retry_after(error)

    details = extract_error_details(error)


    # ======================================
    # FINANCIAL SAFETY
    # ======================================

    if isinstance(
        error,
        (
            FreeTierProtectionError,
            ProviderSafetyError,
        ),
    ):

        return ProviderError(

            error_type=(
                ProviderErrorType.COST_PROTECTION
            ),

            message=(
                "Free-tier protection check failed."
            ),

            stop_generation=True,

        )

    # ======================================
    # MISSING PROVIDER CONFIGURATION
    # ======================================

    if isinstance(
        error,
        ProviderConfigurationError,
    ):

        return ProviderError(

            error_type=(
                ProviderErrorType.CONFIGURATION
            ),

            message=(
                "Provider configuration is missing."
            ),

            allow_fallback=True,

            disable_provider=True,

        )

    # ======================================
    # TEMPORARY PROVIDER UNAVAILABILITY
    # ======================================

    if isinstance(
        error,
        ProviderUnavailableError,
    ):

        return ProviderError(

            error_type=(
                ProviderErrorType.UNAVAILABLE
            ),

            message=(
                "No eligible provider resources "
                "are currently available."
            ),

            retry_after=error.retry_after,

            allow_fallback=True,

            disable_provider=False,

            stop_generation=False,

        )

    # ======================================
    # RATE LIMITS AND QUOTAS
    # ======================================

    if status == 429 or (
        status == 413
        and (
            "rate_limit_exceeded" in details
            or "tokens per minute" in details
        )
    ):
        if "upstream_provider_shared_pool" in details:

            error_type = (
                ProviderErrorType.UPSTREAM_RATE_LIMIT
            )

        elif any(

            phrase in details

            for phrase in (

                "daily quota",

                "daily limit",

                "per day",

                "perday",

                "requests per day",

                "tokens per day",

                "quota exhausted",

            )

        ):

            error_type = (
                ProviderErrorType.QUOTA_EXHAUSTED
            )

        else:

            error_type = (
                ProviderErrorType.RATE_LIMIT
            )

        return ProviderError(

            error_type=error_type,

            message=(
                "Provider rate limit or quota reached."
            ),

            status_code=status,

            retry_after=retry_after,

            allow_fallback=True,

        )


    # ======================================
    # AUTHENTICATION
    # ======================================

    if status == 401:

        return ProviderError(

            error_type=(
                ProviderErrorType.AUTHENTICATION
            ),

            message="Provider authentication failed.",

            status_code=status,

            allow_fallback=True,

            disable_provider=True,

        )


    # ======================================
    # PAYMENT REQUIRED
    # ======================================

    if status == 402:

        return ProviderError(

            error_type=(
                ProviderErrorType.PAYMENT_REQUIRED
            ),

            message="Provider requires payment.",

            status_code=status,

            allow_fallback=True,

            disable_provider=True,

        )


    # ======================================
    # PERMISSION DENIED
    # ======================================

    if status == 403:

        return ProviderError(

            error_type=(
                ProviderErrorType.PERMISSION_DENIED
            ),

            message="Provider access denied.",

            status_code=status,

            allow_fallback=True,

            disable_provider=True,

        )


    # ======================================
    # SERVER ERRORS
    # ======================================

    if status is not None and 500 <= status <= 599:

        return ProviderError(

            error_type=(
                ProviderErrorType.SERVER_ERROR
            ),

            message="Provider server unavailable.",

            status_code=status,

            retry_after=retry_after,

            allow_fallback=True,

        )


    # ======================================
    # CONNECTION ERRORS
    # ======================================

    if isinstance(

        error,

        (

            ConnectionError,

            TimeoutError,

            requests.ConnectionError,

            requests.Timeout,

            GroqConnectionError,

            OpenAIConnectionError,

            httpx.TransportError,

        ),

    ) or status == 408:

        return ProviderError(

            error_type=(
                ProviderErrorType.CONNECTION_ERROR
            ),

            message="Provider connection failed.",

            status_code=status,

            retry_after=retry_after,

            allow_fallback=True,

        )


    # ======================================
    # INVALID REQUEST
    # ======================================

    if status in {400, 404, 422}:

        return ProviderError(

            error_type=(
                ProviderErrorType.INVALID_REQUEST
            ),

            message="Provider rejected the request.",

            status_code=status,

        )


    # ======================================
    # UNKNOWN ERRORS
    # ======================================

    return ProviderError(

        error_type=ProviderErrorType.UNKNOWN,

        message="Unexpected provider error.",

        status_code=status,

    )
