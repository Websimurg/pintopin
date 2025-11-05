"""Windsurf provider implementation."""

from __future__ import annotations

from typing import Any, Dict, Iterable

try:
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .base import Message, Provider, ProviderResponse
from .helpers import build_mock_response


class WindsurfProvider(Provider):
    """Client wrapper for Windsurf APIs."""

    async def chat(self, messages: Iterable[Message], **kwargs: Any) -> ProviderResponse:
        if not self.config.api_key or httpx is None:
            if self.config.api_key and httpx is None:
                raise RuntimeError("httpx is required for live provider access")
            return build_mock_response(
                provider="windsurf",
                messages=messages,
                prompt_hint="WINDSURF",
                extra="Mock Windsurf response. Configure WINDSURF_API_KEY to access the real service.",
            )

        payload: Dict[str, Any] = {
            "conversation": [message.model_dump() for message in messages],
        }
        payload.update(kwargs)

        headers = {"X-API-Key": self.config.api_key}

        async with httpx.AsyncClient(base_url=self.config.base_url or "https://api.windsurf.ai") as client:
            response = await client.post("/v1/chat", json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            data = response.json()

        message_data = data.get("message", {"role": "assistant", "content": data.get("reply", "")})

        return ProviderResponse(
            provider="windsurf",
            message=Message.model_validate(message_data),
            raw=data,
        )

    def capabilities(self) -> Dict[str, Any]:
        return {
            "name": "Windsurf",
            "supports_tools": False,
            "description": "Windsurf autonomous agent builder focused on dev workflows.",
            "docs": "https://windsurf.ai",
        }
