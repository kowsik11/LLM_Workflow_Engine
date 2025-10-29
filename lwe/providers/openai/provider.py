from __future__ import annotations

import os
from typing import Dict, Optional

from openai import OpenAI

from lwe.engine.plugins.providers import BaseProvider, LLMResult, Message, ModelPresetConfig, provider_registry


class OpenAIProvider(BaseProvider):
    id = "openai"

    def __init__(self) -> None:
        self._client: Optional[OpenAI] = None

    def _get_client(self) -> OpenAI:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        if self._client is None:
            self._client = OpenAI(api_key=api_key)
        return self._client

    def create(
        self,
        preset: ModelPresetConfig,
        messages: list[Message],
        tools: Optional[list[Dict[str, object]]] = None,
    ) -> LLMResult:
        client = self._get_client()
        params = {**preset.params}
        completion = client.chat.completions.create(
            model=preset.model,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            tools=tools,
            **params,
        )

        choice = completion.choices[0]
        content = choice.message.content or ""
        usage = completion.usage or {}

        prompt_tokens = usage.get("prompt_tokens", 0)
        completion_tokens = usage.get("completion_tokens", 0)
        total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)

        # Rough cost estimation placeholder until pricing table added
        cost_usd = 0.0

        return LLMResult(
            content=content,
            raw=completion.model_dump(),
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=cost_usd,
        )


provider_registry.register(OpenAIProvider())
