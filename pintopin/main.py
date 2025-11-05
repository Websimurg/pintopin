"""FastAPI application exposing unified AI orchestration endpoints."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict

try:
    from fastapi import FastAPI, HTTPException
except ImportError:  # pragma: no cover
    from pintopin.utils.fastapi_stub import FastAPI, HTTPException

from pintopin.providers import registry
from pintopin.orchestration import ProjectBlueprintRequest, ProjectOrchestrator
from pintopin.workflows import ChatRequest, ChatResponse, WorkflowRequest, WorkflowResult, WorkflowRunner
from pintopin.workflows.runner import gather_providers

app = FastAPI(title="Pintopin AI Orchestrator", version="0.1.0")

runner = WorkflowRunner()
project_orchestrator = ProjectOrchestrator()


def _parse_chat_request(payload: Dict[str, Any]) -> ChatRequest:
    return ChatRequest(**payload)


def _parse_workflow_request(payload: Dict[str, Any]) -> WorkflowRequest:
    return WorkflowRequest(**payload)


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/providers")
async def list_providers() -> Dict[str, Dict[str, object]]:
    return registry.describe()


@app.post("/chat")
async def multi_provider_chat(request: Dict[str, Any]) -> Dict[str, Any]:
    chat_request = _parse_chat_request(request)
    if not chat_request.providers:
        raise HTTPException(status_code=400, detail="No providers specified")

    responses = await gather_providers(chat_request.prompt, chat_request.providers, chat_request.system)
    return asdict(ChatResponse(prompt=chat_request.prompt, responses=responses))


@app.post("/workflow/run")
async def run_workflow(request: Dict[str, Any]) -> Dict[str, Any]:
    workflow_request = _parse_workflow_request(request)
    if not workflow_request.steps:
        raise HTTPException(status_code=400, detail="Workflow must contain at least one step")

    result = await runner.run(workflow_request)
    return asdict(result)


def _parse_blueprint_request(payload: Dict[str, Any]) -> ProjectBlueprintRequest:
    try:
        return ProjectBlueprintRequest(**payload)
    except TypeError as exc:  # pragma: no cover - defensive guard
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/orchestrate/project")
async def orchestrate_project(request: Dict[str, Any]) -> Dict[str, Any]:
    blueprint_request = _parse_blueprint_request(request)
    result = await project_orchestrator.blueprint(blueprint_request)
    return asdict(result)
