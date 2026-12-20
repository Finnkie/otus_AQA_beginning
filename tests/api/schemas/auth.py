"""Pydantic-схемы ответов POST /auth (раздел auth).

Особенность сервиса: и успех, и неудача авторизации приходят с HTTP 200 —
различаются они телом ответа, поэтому схема для каждого случая своя.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class TokenResponse(BaseModel):
    """Успешная авторизация: {"token": "<hex>"}."""

    model_config = ConfigDict(extra="forbid")

    token: str


class AuthErrorResponse(BaseModel):
    """Неудачная авторизация: {"reason": "Bad credentials"} (тоже HTTP 200)."""

    model_config = ConfigDict(extra="forbid")

    reason: str
