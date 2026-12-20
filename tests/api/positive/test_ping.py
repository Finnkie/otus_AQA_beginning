"""Smoke-тест health-check эндпоинта GET /ping."""

import pytest

pytestmark = [pytest.mark.smoke, pytest.mark.positive]


def test_ping_is_healthy(api_client):
    """Сервис жив: GET /ping отвечает 201 Created с телом "Created"."""
    response = api_client.ping()

    assert response.status_code == 201
    assert response.text == "Created"
