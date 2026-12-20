"""Негативные тесты PUT / PATCH / DELETE: авторизация и несуществующие id.

Особенности сервиса:
  * без авторизации любая мутация -> 403 Forbidden;
  * мутации по НЕсуществующему id -> 405 Method Not Allowed (не 404!).
"""

import pytest

from utils.api.factories import make_booking_payload

pytestmark = [pytest.mark.negative]

NONEXISTENT_ID = 999_999_999


def _call_mutation(client, method: str, booking_id, payload: dict):
    """Выполняет мутацию выбранным HTTP-методом (помощник для параметризации)."""
    if method == "PUT":
        return client.update_booking(booking_id, payload)
    if method == "PATCH":
        return client.partial_update_booking(booking_id, payload)
    return client.delete_booking(booking_id)


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT"), pytest.param("PATCH"), pytest.param("DELETE")],
)
def test_modify_booking_without_auth_403(api_client, booking_factory, fake, method):
    """Без токена/Basic-аутентификации мутации запрещены: 403 Forbidden."""
    booking = booking_factory()
    payload = make_booking_payload(fake)

    response = _call_mutation(api_client, method, booking.booking_id, payload)

    assert response.status_code == 403


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT"), pytest.param("PATCH"), pytest.param("DELETE")],
)
def test_modify_booking_with_invalid_token_403(api_client, booking_factory, fake, method):
    """Мусорное значение cookie token эквивалентно отсутствию авторизации."""
    booking = booking_factory()
    api_client.set_cookie("token", "invalid-token-value")
    payload = make_booking_payload(fake)

    response = _call_mutation(api_client, method, booking.booking_id, payload)

    assert response.status_code == 403


@pytest.mark.parametrize(
    "method",
    [pytest.param("PUT"), pytest.param("PATCH"), pytest.param("DELETE")],
)
def test_modify_nonexistent_booking_405(authorized_client, fake, method):
    """PUT/PATCH/DELETE по несуществующему id -> 405 Method Not Allowed (кворк)."""
    payload = make_booking_payload(fake)

    response = _call_mutation(authorized_client, method, NONEXISTENT_ID, payload)

    assert response.status_code == 405


def test_put_partial_payload_400(authorized_client, booking_factory):
    """PUT требует полный payload: частичное тело -> 400 Bad Request."""
    booking = booking_factory()

    response = authorized_client.update_booking(booking.booking_id, {"firstname": "OnlyName"})

    assert response.status_code == 400


def test_put_malformed_json_400(authorized_client, booking_factory):
    """Битый JSON в PUT -> 400 Bad Request."""
    booking = booking_factory()

    response = authorized_client.put(f"/booking/{booking.booking_id}", data='{"firstname": ')

    assert response.status_code == 400
