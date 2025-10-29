from __future__ import annotations

from typing import Dict, Optional

from lwe.engine.plugins.providers import BaseProvider, LLMResult, Message, ModelPresetConfig, provider_registry


class EchoProvider(BaseProvider):
    id = "echo"

    def create(
        self,
        preset: ModelPresetConfig,
        messages: list[Message],
        tools: Optional[list[Dict[str, object]]] = None,
    ) -> LLMResult:
        content = "\n".join(message.content if isinstance(message.content, str) else str(message.content) for message in messages)
        return LLMResult(
            content=content,
            raw={"echo": True, "model": preset.model},
            prompt_tokens=len(content.split()),
            completion_tokens=0,
            cost_usd=0.0,
        )


provider_registry.register(EchoProvider())
