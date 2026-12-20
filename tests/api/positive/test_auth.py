"""Позитивные тесты POST /auth — получение cookie-токена."""

import pytest

from settings import BOOKER_DEFAULT_PASSWORD, BOOKER_DEFAULT_USERNAME
from tests.api.schemas.auth import TokenResponse

pytestmark = pytest.mark.positive


@pytest.mark.smoke
def test_create_token_success(api_client):
    """С корректными кредами сервис возвращает 200 и валидный по схеме токен."""
    response = api_client.create_token(BOOKER_DEFAULT_USERNAME, BOOKER_DEFAULT_PASSWORD)

    assert response.status_code == 200
    token_response = TokenResponse.model_validate(response.json())
    assert len(token_response.token) >= 10


@pytest.mark.parametrize(
    "extra_fields",
    [
        pytest.param({"extra_field": "some_value"}, id="неизвестное поле игнорируется"),
        pytest.param({"remember": True}, id="дополнительный флаг"),
    ],
)
def test_create_token_ignores_extra_fields(api_client, extra_fields):
    """Лишние поля в payload не ломают авторизацию."""
    response = api_client.create_token(
        BOOKER_DEFAULT_USERNAME, BOOKER_DEFAULT_PASSWORD, **extra_fields
    )

    assert response.status_code == 200
    assert TokenResponse.model_validate(response.json()).token
