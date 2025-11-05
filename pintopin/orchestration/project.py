"""Concrete orchestration flows that combine multiple providers."""

from __future__ import annotations

from dataclasses import dataclass
from string import Template
from textwrap import dedent
from typing import List

from pintopin.providers import registry
from pintopin.providers.base import Message, ProviderResponse

from .models import (
    ProjectBlueprintRequest,
    ProjectBlueprintResult,
    ProjectOrchestrationStep,
)


@dataclass
class _PromptBundle:
    provider: str
    template: str


class ProjectOrchestrator:
    """Coordinates Bolt, Windsurf, and MiniMax to deliver unified blueprints."""

    def __init__(self) -> None:
        self._registry = registry

    async def blueprint(self, request: ProjectBlueprintRequest) -> ProjectBlueprintResult:
        """Generate a multi-perspective blueprint for a product idea."""

        prompts = self._build_prompts(request)
        steps: List[ProjectOrchestrationStep] = []
        context = {
            "idea": request.idea,
        }
        summary_bits: List[str] = []

        for bundle in prompts:
            prompt = self._render_prompt(bundle.template, context)
            response = await self._call_provider(bundle.provider, prompt, tone=request.tone)
            context[bundle.provider] = response.message.content
            context[f"{bundle.provider}_plan"] = response.message.content
            summary_bits.append(f"{bundle.provider.title()} perspective: {response.message.content}")
            steps.append(
                ProjectOrchestrationStep(
                    provider=bundle.provider,
                    prompt=prompt,
                    response=response,
                )
            )

        return ProjectBlueprintResult(
            idea=request.idea,
            summary="\n\n".join(summary_bits),
            plan=context.get("bolt", ""),
            build_strategy=context.get("windsurf", ""),
            qa_review=context.get("minimax", ""),
            context=context,
            steps=steps,
        )

    def _build_prompts(self, request: ProjectBlueprintRequest) -> List[_PromptBundle]:
        differentiators = request.differentiators or ""
        target = request.target_users or "multi-disciplinary builders"
        tech = request.tech_stack or "the most pragmatic modern stack"

        bolt_template = dedent(
            f"""
            You are Bolt, the rapid product planner. Synthesize a launch blueprint for:
            Idea: {request.idea}
            Target users: {target}
            Differentiators: {differentiators or 'highlight collaboration between multiple AI specialists'}

            Respond with a concise plan covering problem statement, core features, and milestone roadmap.
            """
        ).strip()

        windsurf_template = dedent(
            f"""
            You are Windsurf, the autonomous coding strategist.
            Using Bolt's plan delimited by triple backticks, design a technical build strategy on {tech}.

            ```
            {request.idea} plan -> ${{bolt_plan}}
            ```

            Provide architecture, key components, and integration hooks for tool-calling orchestration.
            """
        ).strip()

        minimax_template = dedent(
            """
            You are MiniMax, the risk analyst ensuring operational excellence.
            Evaluate the proposed strategy (Bolt + Windsurf findings) and return testing focus areas,
            guardrails for prompt orchestration, and a launch checklist.
            """
        ).strip()

        return [
            _PromptBundle(provider="bolt", template=bolt_template),
            _PromptBundle(provider="windsurf", template=windsurf_template),
            _PromptBundle(provider="minimax", template=minimax_template),
        ]

    async def _call_provider(self, provider: str, prompt: str, tone: str) -> ProviderResponse:
        messages: List[Message] = [Message(role="user", content=prompt)]
        system = dedent(
            f"""
            You are collaborating with two other expert systems. Maintain a {tone} tone and produce
            actionable insights that downstream providers can consume.
            """
        ).strip()
        messages.insert(0, Message(role="system", content=system))
        return await self._registry.chat(provider, messages)

    def _render_prompt(self, template: str, context: dict[str, str]) -> str:
        safe_context = {key: str(value) for key, value in context.items()}
        return Template(template).safe_substitute(safe_context)
