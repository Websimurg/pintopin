"""Data structures describing workflow requests and responses."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pintopin.providers.base import ProviderResponse


@dataclass
class WorkflowStep:
    """Represents a single workflow step."""

    provider: str
    prompt: str
    variables: Dict[str, str] = field(default_factory=dict)


@dataclass
class WorkflowRequest:
    """Request payload for executing a workflow."""

    name: str
    steps: List[WorkflowStep]
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    """Result of an individual workflow step."""

    step_index: int
    provider: str
    response: ProviderResponse
    variables: Dict[str, Any]


@dataclass
class WorkflowResult:
    """Result of an executed workflow."""

    name: str
    steps: List[StepResult]
    context: Dict[str, Any]


@dataclass
class ChatRequest:
    """Request for multi-provider chat aggregation."""

    prompt: str
    providers: List[str] = field(default_factory=lambda: ["bolt", "windsurf", "minimax"])
    system: Optional[str] = None


@dataclass
class ChatResponse:
    """Response containing aggregated provider outputs."""

    prompt: str
    responses: List[ProviderResponse]
