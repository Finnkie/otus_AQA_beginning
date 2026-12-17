"""Тесты PUT /booking/{id} — полное обновление."""

import pytest

from settings import BOOKER_DEFAULT_PASSWORD, BOOKER_DEFAULT_USERNAME
from tests.api.schemas.booking import Booking
from utils.api.factories import make_booking_payload

pytestmark = pytest.mark.positive


@pytest.mark.smoke
def test_put_full_update_with_token_cookie(authorized_client, booking_factory, fake):
    """PUT с cookie-токеном обновляет все поля (и в ответе, и при последующем GET)."""
    booking = booking_factory()
    new_payload = make_booking_payload(fake)

    response = authorized_client.update_booking(booking.booking_id, new_payload)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()) == Booking.model_validate(new_payload)

    get_response = authorized_client.get_booking(booking.booking_id)
    assert Booking.model_validate(get_response.json()) == Booking.model_validate(new_payload)


@pytest.mark.parametrize(
    "auth_method",
    [
        pytest.param("token", id="cookie-токен"),
        pytest.param("basic", id="basic auth"),
    ],
)
def test_put_full_update_auth_methods(api_client, booking_factory, fake, auth_method, auth_token):
    """PUT работает с обоими способами авторизации: cookie-токен и Basic."""
    booking = booking_factory()
    if auth_method == "token":
        api_client.set_cookie("token", auth_token)
    else:
        api_client.set_basic_auth(BOOKER_DEFAULT_USERNAME, BOOKER_DEFAULT_PASSWORD)
    new_payload = make_booking_payload(fake)

    response = api_client.update_booking(booking.booking_id, new_payload)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()) == Booking.model_validate(new_payload)


def test_put_update_is_repeatable(authorized_client, booking_factory, fake):
    """Два одинаковых PUT подряд дают одинаковое состояние (идемпотентность)."""
    booking = booking_factory()
    new_payload = make_booking_payload(fake)

    first = authorized_client.update_booking(booking.booking_id, new_payload)
    second = authorized_client.update_booking(booking.booking_id, new_payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()
    assert Booking.model_validate(authorized_client.get_booking(booking.booking_id).json()) == (
        Booking.model_validate(new_payload)
    )
