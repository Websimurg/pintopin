"""Provider registry to dynamically load clients based on configuration."""

from __future__ import annotations

import os
from typing import Dict, Iterable, List, Type

from .base import Message, Provider, ProviderConfig, ProviderResponse
from .bolt import BoltProvider
from .minimax import MiniMaxProvider
from .windsurf import WindsurfProvider


class ProviderRegistry:
    """Registry of provider classes keyed by identifier."""

    def __init__(self) -> None:
        self._providers: Dict[str, Type[Provider]] = {
            "bolt": BoltProvider,
            "windsurf": WindsurfProvider,
            "minimax": MiniMaxProvider,
        }

    def available(self) -> List[str]:
        return sorted(self._providers.keys())

    def get_provider(self, name: str) -> Type[Provider]:
        if name not in self._providers:
            raise KeyError(f"Unknown provider: {name}")
        return self._providers[name]

    def build(self, name: str, *, api_key: str | None = None, base_url: str | None = None) -> Provider:
        config = ProviderConfig(name=name, api_key=api_key, base_url=base_url)
        provider_cls = self.get_provider(name)
        return provider_cls(config)

    def build_from_env(self, name: str) -> Provider:
        env_key = f"{name.upper()}_API_KEY"
        base_url_key = f"{name.upper()}_BASE_URL"
        return self.build(
            name,
            api_key=os.environ.get(env_key),
            base_url=os.environ.get(base_url_key),
        )

    async def chat(self, name: str, messages: Iterable[Message], **kwargs: object) -> ProviderResponse:
        provider = self.build_from_env(name)
        return await provider.chat(messages, **kwargs)

    def describe(self) -> Dict[str, Dict[str, object]]:
        descriptions: Dict[str, Dict[str, object]] = {}
        for name in self.available():
            provider = self.build_from_env(name)
            descriptions[name] = provider.capabilities() | {"configured": provider.config.api_key is not None}
        return descriptions


registry = ProviderRegistry()
