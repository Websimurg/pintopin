"""Bolt DIY/New provider implementation."""

from __future__ import annotations

from typing import Any, Dict, Iterable, List

try:
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .base import Message, Provider, ProviderResponse, ToolCall
from .helpers import build_mock_response


class BoltProvider(Provider):
    """Client wrapper for Bolt DIY/New APIs."""

    async def chat(self, messages: Iterable[Message], **kwargs: Any) -> ProviderResponse:
        if not self.config.api_key or httpx is None:
            if self.config.api_key and httpx is None:
                raise RuntimeError("httpx is required for live provider access")
            return build_mock_response(
                provider="bolt",
                messages=messages,
                prompt_hint="BOLT",
                extra="This is a mock Bolt response. Configure BOLT_API_KEY to access the real service.",
            )

        payload: Dict[str, Any] = {
            "messages": [message.model_dump() for message in messages],
            "stream": False,
        }
        payload.update(kwargs)

        headers = {"Authorization": f"Bearer {self.config.api_key}"}

        async with httpx.AsyncClient(base_url=self.config.base_url or "https://api.bolt.new") as client:
            response = await client.post("/v1/chat/completions", json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            data = response.json()

        choice = data.get("choices", [{}])[0]
        message_data = choice.get("message", {})
        tool_calls_data: List[Dict[str, Any]] = choice.get("tool_calls", [])

        return ProviderResponse(
            provider="bolt",
            message=Message.model_validate(message_data),
            tool_calls=[
                ToolCall(
                    name=tool.get("function", {}).get("name", ""),
                    arguments=tool.get("function", {}).get("arguments", {}),
                )
                for tool in tool_calls_data
            ],
            raw=data,
        )

    def capabilities(self) -> Dict[str, Any]:
        return {
            "name": "Bolt",
            "supports_tools": True,
            "description": "Bolt DIY/New style project builder with real-time tool integrations.",
            "docs": "https://bolt.new",
        }
