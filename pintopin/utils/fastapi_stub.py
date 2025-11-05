"""Minimal FastAPI-compatible stubs used when the real dependency is unavailable."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List


class HTTPException(Exception):
    """Simplified HTTPException used as a drop-in replacement."""

    def __init__(self, status_code: int, detail: str | Dict[str, Any] | None = None) -> None:
        super().__init__(detail or "HTTP error")
        self.status_code = status_code
        self.detail = detail


@dataclass
class Route:
    method: str
    path: str
    handler: Callable[..., Any]


class FastAPI:
    """Extremely small subset of FastAPI used for documentation/testing."""

    def __init__(self, title: str, version: str) -> None:
        self.title = title
        self.version = version
        self.routes: List[Route] = []

    def _add_route(self, method: str, path: str, handler: Callable[..., Any]) -> Callable[..., Any]:
        self.routes.append(Route(method=method, path=path, handler=handler))
        return handler

    def get(self, path: str, **_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            return self._add_route("GET", path, func)

        return decorator

    def post(self, path: str, **_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            return self._add_route("POST", path, func)

        return decorator
