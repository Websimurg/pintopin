"""Data models used by orchestration flows."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from pintopin.providers.base import ProviderResponse


@dataclass
class ProjectBlueprintRequest:
    """Inputs for generating a unified build strategy across providers."""

    idea: str
    target_users: Optional[str] = None
    differentiators: Optional[str] = None
    tech_stack: Optional[str] = None
    tone: str = "visionary and practical"


@dataclass
class ProjectOrchestrationStep:
    """Intermediate result from a single provider during orchestration."""

    provider: str
    prompt: str
    response: ProviderResponse


@dataclass
class ProjectBlueprintResult:
    """Aggregated output that stitches together all provider contributions."""

    idea: str
    summary: str
    plan: str
    build_strategy: str
    qa_review: str
    context: Dict[str, str] = field(default_factory=dict)
    steps: List[ProjectOrchestrationStep] = field(default_factory=list)
