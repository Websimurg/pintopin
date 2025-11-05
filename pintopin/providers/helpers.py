"""Helper utilities shared across provider implementations."""

from __future__ import annotations

from typing import Iterable

from .base import Message, ProviderResponse


def build_mock_response(*, provider: str, messages: Iterable[Message], prompt_hint: str, extra: str | None = None) -> ProviderResponse:
    """Generate a deterministic mock response when API keys are missing."""

    collected = list(messages)
    last = collected[-1] if collected else Message(role="user", content="")
    content = (
        f"[{prompt_hint} MOCK] I received: '{last.content}'."
        " Configure provider credentials to talk to the live service."
    )
    if extra:
        content += f"\n\n{extra}"

    return ProviderResponse(provider=provider, message=Message(role="assistant", content=content))
