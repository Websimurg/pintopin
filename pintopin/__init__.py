"""Pintopin package providing a unified AI orchestration layer."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from fastapi import FastAPI

__all__ = ["app"]


def __getattr__(name: str):  # pragma: no cover - simple delegation
    if name == "app":
        from .main import app as fastapi_app

        return fastapi_app
    raise AttributeError(name)
