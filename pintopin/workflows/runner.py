"""Workflow runner orchestrating multi-provider pipelines."""

from __future__ import annotations

import asyncio
from string import Template
from typing import Dict, Iterable, List

from pintopin.providers import registry
from pintopin.providers.base import Message, ProviderResponse

from .models import StepResult, WorkflowRequest, WorkflowResult


class WorkflowRunner:
    """Executes multi-step workflows across providers."""

    def __init__(self) -> None:
        self._registry = registry

    async def run(self, request: WorkflowRequest) -> WorkflowResult:
        context: Dict[str, object] = dict(request.context)
        step_results: List[StepResult] = []

        for index, step in enumerate(request.steps):
            rendered_prompt = Template(step.prompt).safe_substitute(context)
            messages: List[Message] = []
            if "system" in context:
                messages.append(Message(role="system", content=str(context["system"])))
            messages.append(Message(role="user", content=rendered_prompt))

            response: ProviderResponse = await self._registry.chat(step.provider, messages)

            extracted: Dict[str, object] = {
                alias: getattr(response.message, attr, None) if attr != "content" else response.message.content
                for alias, attr in step.variables.items()
            }
            context.update(extracted)

            step_results.append(
                StepResult(
                    step_index=index,
                    provider=step.provider,
                    response=response,
                    variables=extracted,
                )
            )

        return WorkflowResult(name=request.name, steps=step_results, context=context)


async def gather_providers(prompt: str, providers: Iterable[str], system: str | None = None) -> List[ProviderResponse]:
    """Query multiple providers concurrently and return their responses."""

    messages = [Message(role="user", content=prompt)]
    if system:
        messages.insert(0, Message(role="system", content=system))

    async def _call(name: str) -> ProviderResponse:
        return await registry.chat(name, messages)

    return await asyncio.gather(*[_call(name) for name in providers])
