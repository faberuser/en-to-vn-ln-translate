from __future__ import annotations

import logging
import time
from typing import Optional

from openai import OpenAI, RateLimitError

logger = logging.getLogger(__name__)


class OpenAIClient:
    """
    OpenAI-compatible client implementing the LLMClient protocol.
    Can be used with official OpenAI models or local/custom endpoints (via base_url).
    """

    def __init__(self, api_key: str, model_name: str, base_url: Optional[str] = None) -> None:
        if not api_key and not base_url:
            # Note: The openai SDK can read OPENAI_API_KEY from environment,
            # but we typically require one of them to be set or pass an empty string
            # if using a local provider that doesn't need an API key.
            pass
        self.client = OpenAI(api_key=api_key or "sk-dummy",
                             base_url=base_url if base_url else None)
        self.model_name = model_name

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.4,
        max_output_tokens: int = 16384,
    ) -> str:
        """Generate text, retrying on rate-limits and transient errors."""
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})

        messages.append({"role": "user", "content": prompt})

        max_retries = 5
        for attempt in range(1, max_retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=temperature,
                    max_completion_tokens=max_output_tokens,
                )
                return response.choices[0].message.content or ""
            except RateLimitError as exc:
                if attempt == max_retries:
                    raise
                logger.warning(
                    f"OpenAI rate limit hit: {exc}. Retrying in 5s... ({attempt}/{max_retries})")
                time.sleep(5)
            except Exception as exc:
                if attempt == max_retries:
                    raise
                logger.warning(
                    f"OpenAI API error: {exc}. Retrying in 5s... ({attempt}/{max_retries})")
                time.sleep(5)

        return ""
