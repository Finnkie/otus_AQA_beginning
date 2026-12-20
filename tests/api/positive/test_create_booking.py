"""Позитивные тесты POST /booking — создание бронирования."""

import pytest
from faker import Faker

from tests.api.schemas.booking import Booking, BookingCreatedResponse, BookingIdList
from utils.api.factories import make_booking_payload

pytestmark = pytest.mark.positive


@pytest.mark.smoke
def test_create_booking_full_payload(booking_factory):
    """Создание с полным payload: 200, ответ валиден по схеме, booking = отправленному."""
    payload = {
        "firstname": "Mary",
        "lastname": "Brown",
        "totalprice": 1500,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-06-01", "checkout": "2026-06-10"},
        "additionalneeds": "Breakfast",
    }
    created = booking_factory(payload=payload)

    response = BookingCreatedResponse.model_validate(created.response)
    assert response.bookingid == created.booking_id
    assert response.booking == Booking.model_validate(payload)


@pytest.mark.parametrize(
    "case",
    [1, 2, 3],
    ids=["случайные данные #1", "случайные данные #2", "случайные данные #3"],
)
def test_create_booking_with_faker_payloads(booking_factory, case):
    """Случайные payload от Faker принимаются и корректно возвращаются."""
    created = booking_factory()

    response = BookingCreatedResponse.model_validate(created.response)
    assert response.bookingid == created.booking_id
    assert response.booking == Booking.model_validate(created.payload)


def test_create_booking_with_russian_locale_faker(booking_factory):
    """Faker умеет локали: данные ru_RU (кириллица) сервис принимает как есть.

    Демонстрация API библиотеки Faker: Faker("ru_RU") генерирует
    русские имена — в отличие от Faker() по умолчанию (en_US).
    """
    ru_fake = Faker("ru_RU")
    payload = make_booking_payload(ru_fake)

    created = booking_factory(payload=payload)

    assert created.response["booking"]["firstname"] == payload["firstname"]


def test_create_booking_without_additionalneeds(api_client, booking_factory):
    """additionalneeds опционален: ключ не приходит ни в ответе POST, ни в GET."""
    payload = make_booking_payload(Faker())
    del payload["additionalneeds"]
    created = booking_factory(payload=payload)

    assert "additionalneeds" not in created.response["booking"]

    get_response = api_client.get_booking(created.booking_id)
    assert get_response.status_code == 200
    assert "additionalneeds" not in get_response.json()


def test_created_booking_presents_in_common_list(api_client, booking_factory):
    """Id созданного бронирования появляется в общем списке GET /booking."""
    created = booking_factory()

    response = api_client.get_booking_ids()

    assert response.status_code == 200
    assert created.booking_id in BookingIdList.model_validate(response.json()).ids
