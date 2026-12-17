"""Тесты GET /booking/{id}: чтение, граничные значения, XML-ответ, сверка со схемой."""

import xml.etree.ElementTree as ET

import pytest

from tests.api.schemas.booking import Booking

pytestmark = pytest.mark.positive


@pytest.mark.smoke
def test_get_created_booking_matches_payload(api_client, booking_factory):
    """GET /booking/{id} возвращает ровно то, что отправили в POST /booking.

    Сравниваются две pydantic-модели — так сверяются все поля сразу
    (строки, цена, флаг, даты).
    """
    booking = booking_factory()

    response = api_client.get_booking(booking.booking_id)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()) == Booking.model_validate(booking.payload)


@pytest.mark.parametrize(
    "totalprice",
    [
        pytest.param(0, id="нулевая цена"),
        pytest.param(1, id="минимальная цена 1"),
        pytest.param(1_000_000, id="крупная сумма"),
    ],
)
def test_get_booking_totalprice_boundaries(api_client, booking_factory, totalprice):
    """Граничные значения цены проходят цикл create -> get без изменений."""
    booking = booking_factory(totalprice=totalprice)

    response = api_client.get_booking(booking.booking_id)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()).totalprice == totalprice


@pytest.mark.parametrize(
    "firstname",
    [
        pytest.param("A", id="один символ"),
        pytest.param("И" * 100, id="строка из 100 символов"),
        pytest.param("Дмитрий-Фёдорович", id="кириллица с дефисом"),
        pytest.param("Ünal Özdemir", id="латиница с диакритикой"),
    ],
)
def test_get_booking_firstname_boundaries(api_client, booking_factory, firstname):
    """Имена в один символ, длинные и в юникоде корректно проходят round-trip."""
    booking = booking_factory(firstname=firstname)

    response = api_client.get_booking(booking.booking_id)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()).firstname == firstname


@pytest.mark.parametrize(
    "checkin, checkout",
    [
        pytest.param("2026-05-10", "2026-05-10", id="заезд и выезд в один день"),
        pytest.param("2028-02-28", "2028-02-29", id="выезд в високосный день"),
        pytest.param("2026-01-01", "2027-01-01", id="проживание на целый год"),
        pytest.param("2999-12-31", "2999-12-31", id="дальняя дата"),
    ],
)
def test_get_booking_dates_boundaries(api_client, booking_factory, checkin, checkout):
    """Граничные даты (совпадающие, високосные, дальние) проходят round-trip."""
    booking = booking_factory(bookingdates={"checkin": checkin, "checkout": checkout})

    response = api_client.get_booking(booking.booking_id)

    assert response.status_code == 200
    assert Booking.model_validate(response.json()) == Booking.model_validate(booking.payload)


def test_get_booking_as_xml(api_client, booking_factory):
    """Accept: application/xml — сервис отдаёт бронирование в XML.

    Кворк: content-type ответа при этом остаётся text/html, поэтому
    проверяем тело — оно парсится как XML.
    """
    booking = booking_factory()

    response = api_client.get_booking_as_xml(booking.booking_id)

    assert response.status_code == 200
    root = ET.fromstring(response.text)
    assert root.tag == "booking"
    assert root.findtext("firstname") == booking.payload["firstname"]
    assert root.findtext("totalprice") == str(booking.payload["totalprice"])
