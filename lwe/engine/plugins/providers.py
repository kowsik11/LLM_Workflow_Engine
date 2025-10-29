from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional


@dataclass
class Message:
    role: str
    content: str | Iterable[Dict[str, Any]]


@dataclass
class LLMResult:
    content: str
    raw: Dict[str, Any]
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float


@dataclass
class ModelPresetConfig:
    id: str
    name: str
    provider: str
    model: str
    params: Dict[str, Any]
    tools: list[Dict[str, Any]]
    auth_ref: Optional[str] = None


class BaseProvider:
    id: str

    def create(
        self,
        preset: ModelPresetConfig,
        messages: list[Message],
        tools: Optional[list[Dict[str, Any]]] = None,
    ) -> LLMResult:
        raise NotImplementedError


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: Dict[str, BaseProvider] = {}

    def register(self, provider: BaseProvider) -> None:
        self._providers[provider.id] = provider

    def get(self, provider_id: str) -> BaseProvider:
        if provider_id not in self._providers:
            raise KeyError(f"Provider '{provider_id}' not registered.")
        return self._providers[provider_id]


provider_registry = ProviderRegistry()
