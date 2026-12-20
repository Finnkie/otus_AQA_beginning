"""Негативные тесты POST /auth.

Кворк сервиса: при ЛЮБОЙ неудачной авторизации возвращается HTTP 200
с {"reason": "Bad credentials"} — код ответа не сигнализирует об ошибке,
ошибка видна только в теле.
"""

import pytest

from utils.api.booking_client import BookingClient

pytestmark = [pytest.mark.negative]


@pytest.mark.parametrize(
    "username, password",
    [
        pytest.param("admin", "wrong-password", id="неверный пароль"),
        pytest.param("hacker", "password123", id="несуществующий пользователь"),
        pytest.param("admin", "Password123", id="неверный регистр пароля"),
    ],
)
def test_auth_wrong_credentials(api_client, username, password):
    """Неверные креды: 200 + {"reason": "Bad credentials"} (а не 401!)."""
    response = api_client.create_token(username, password)

    assert response.status_code == 200
    assert response.json() == {"reason": "Bad credentials"}


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"username": "admin"}, id="нет пароля"),
        pytest.param({"password": "password123"}, id="нет логина"),
        pytest.param({}, id="пустой payload"),
    ],
)
def test_auth_missing_credentials(api_client, payload):
    """Отсутствующие креды ведут себя как неверные: 200 + reason в теле."""
    response = api_client.create_token_raw(payload)

    assert response.status_code == 200
    assert response.json() == {"reason": "Bad credentials"}
