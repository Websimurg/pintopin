"""MiniMax provider implementation."""

from __future__ import annotations

from typing import Any, Dict, Iterable

try:
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .base import Message, Provider, ProviderResponse
from .helpers import build_mock_response


class MiniMaxProvider(Provider):
    """Client wrapper for MiniMax APIs."""

    async def chat(self, messages: Iterable[Message], **kwargs: Any) -> ProviderResponse:
        if not self.config.api_key or httpx is None:
            if self.config.api_key and httpx is None:
                raise RuntimeError("httpx is required for live provider access")
            return build_mock_response(
                provider="minimax",
                messages=messages,
                prompt_hint="MINIMAX",
                extra="Mock MiniMax response. Configure MINIMAX_API_KEY to access the real service.",
            )

        payload: Dict[str, Any] = {
            "messages": [message.model_dump() for message in messages],
        }
        payload.update(kwargs)

        headers = {"Authorization": f"Bearer {self.config.api_key}"}

        async with httpx.AsyncClient(base_url=self.config.base_url or "https://api.minimax.chat") as client:
            response = await client.post("/v1/chat/completions", json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            data = response.json()

        choice = data.get("choices", [{}])[0]
        message_data = choice.get("message", {})

        return ProviderResponse(
            provider="minimax",
            message=Message.model_validate(message_data),
            raw=data,
        )

    def capabilities(self) -> Dict[str, Any]:
        return {
            "name": "MiniMax",
            "supports_tools": True,
            "description": "MiniMax multi-agent coding copilot APIs.",
            "docs": "https://www.minimax.ai",
        }
