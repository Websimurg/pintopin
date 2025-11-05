"""Base provider definitions used by the Pintopin orchestration layer."""

from __future__ import annotations

import abc
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Iterable, List, Optional, Type


@dataclass
class Message:
    """Represents a chat message."""

    role: str
    content: str

    def model_dump(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def model_validate(cls: Type["Message"], data: Dict[str, Any]) -> "Message":
        return cls(role=data.get("role", "assistant"), content=data.get("content", ""))


@dataclass
class ToolCall:
    """Represents a tool invocation request from the assistant."""

    name: str
    arguments: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProviderResponse:
    """A normalized provider response containing text and optional tool calls."""

    provider: str
    message: Message
    tool_calls: List[ToolCall] = field(default_factory=list)
    raw: Optional[Dict[str, Any]] = None


@dataclass
class ProviderConfig:
    """Configuration parameters for provider clients."""

    name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    metadata: Dict[str, Any] | None = None


class Provider(abc.ABC):
    """Abstract base class for provider clients."""

    def __init__(self, config: ProviderConfig) -> None:
        self.config = config

    @abc.abstractmethod
    async def chat(self, messages: Iterable[Message], **kwargs: Any) -> ProviderResponse:
        """Execute a chat completion request."""

    @abc.abstractmethod
    def capabilities(self) -> Dict[str, Any]:
        """Return provider capabilities that can be presented to users."""
