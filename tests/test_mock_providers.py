from __future__ import annotations

import asyncio

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pintopin.orchestration import ProjectBlueprintRequest, ProjectOrchestrator
from pintopin.workflows.models import WorkflowRequest, WorkflowStep
from pintopin.workflows.runner import WorkflowRunner, gather_providers


async def _call_chat() -> None:
    responses = await gather_providers("Hello", ["bolt", "windsurf", "minimax"])
    assert len(responses) == 3
    assert all(response.message.role == "assistant" for response in responses)


def test_gather_providers_runs_without_keys() -> None:
    asyncio.run(_call_chat())


def test_workflow_runner_executes_mock_steps() -> None:
    request = WorkflowRequest(
        name="demo",
        steps=[
            WorkflowStep(provider="bolt", prompt="Generate plan for ${topic}", variables={"plan": "content"}),
            WorkflowStep(provider="windsurf", prompt="Review plan: ${plan}"),
        ],
        context={"topic": "integration"},
    )
    result = asyncio.run(WorkflowRunner().run(request))
    assert result.steps[0].variables["plan"].startswith("[BOLT MOCK]")
    assert result.steps[1].response.provider == "windsurf"


def test_project_orchestrator_blueprint_runs_mock_pipeline() -> None:
    orchestrator = ProjectOrchestrator()
    request = ProjectBlueprintRequest(
        idea="Unified AI workbench",
        target_users="no-code founders",
        differentiators="seamless provider hand-offs",
        tech_stack="FastAPI + Next.js",
    )
    result = asyncio.run(orchestrator.blueprint(request))
    assert result.plan.startswith("[BOLT MOCK]")
    assert result.build_strategy.startswith("[WINDSURF MOCK]")
    assert result.qa_review.startswith("[MINIMAX MOCK]")
    assert len(result.steps) == 3
