"""
Ollama Client

Handles structured communication with the local Ollama server.
"""

from __future__ import annotations

import requests

from .config import (
    MODEL_NAME,
    OLLAMA_HOST,
    TEMPERATURE,
    TOP_P,
    MAX_TOKENS,
    REQUEST_TIMEOUT,
)


class OllamaClient:

    def __init__(self) -> None:
        self.url = f"{OLLAMA_HOST}/api/generate"

    def generate(
        self,
        prompt: str,
        schema: dict | None = None,
    ) -> str:

        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": TEMPERATURE,
                "top_p": TOP_P,
                "num_predict": MAX_TOKENS,
            },
        }

        # Enable structured AI output
        if schema is not None:
            payload["format"] = schema

        try:

            response = requests.post(
                self.url,
                json=payload,
                timeout=REQUEST_TIMEOUT,
            )

            response.raise_for_status()

            result = response.json()

        except requests.RequestException as error:

            raise RuntimeError(
                f"Ollama request failed: {error}"
            ) from error

        # Detect incomplete AI responses
        if result.get("done_reason") == "length":

            raise ValueError(
                "AI response exceeded the generation token limit."
            )

        text = result.get("response", "")

        if not isinstance(text, str) or not text.strip():

            raise ValueError(
                "Ollama returned an empty or invalid response."
            )

        print(
            f"Ollama completion: {result.get('done_reason')}"
        )

        print(
            f"Generated tokens: {result.get('eval_count')}"
        )

        return text
