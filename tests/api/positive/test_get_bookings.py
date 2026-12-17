"""Тесты GET /booking — список id бронирований и query-фильтры."""

from datetime import date as date_type, timedelta

import pytest

from tests.api.schemas.booking import BookingIdList

pytestmark = pytest.mark.positive


@pytest.mark.smoke
def test_get_booking_ids_non_empty(api_client):
    """GET /booking возвращает непустой список {"bookingid": ...}, валидный по схеме."""
    response = api_client.get_booking_ids()

    assert response.status_code == 200
    bookings = BookingIdList.model_validate(response.json())
    assert len(bookings.ids) > 0


def test_filter_by_firstname_and_lastname(api_client, booking_factory):
    """Созданное бронирование находится фильтрами по имени и фамилии."""
    booking = booking_factory()

    response = api_client.get_booking_ids(
        firstname=booking.payload["firstname"], lastname=booking.payload["lastname"]
    )

    assert response.status_code == 200
    ids = BookingIdList.model_validate(response.json()).ids
    assert booking.booking_id in ids


@pytest.mark.parametrize(
    "date_field, day_offset, should_find",
    [
        pytest.param("checkin", -1, True, id="checkin: за день до заезда — находит"),
        pytest.param("checkin", 0, False, id="checkin: в день заезда — НЕ находит (строгое >)"),
        pytest.param("checkout", 0, True, id="checkout: в день выезда — находит"),
    ],
)
def test_filter_by_booking_dates(api_client, booking_factory, date_field, day_offset, should_find):
    """Фильтры по датам заезда/выезда ведут себя согласно исходникам сервиса
    (routes/index.js: checkin -> $gt, checkout -> $lt), а не по документации
    («greater than or equal»): равная дата в checkin-фильтр НЕ попадает.
    Проверяем фактическое поведение, чтобы заметить его изменение.
    """
    booking = booking_factory()
    base_date = date_type.fromisoformat(booking.payload["bookingdates"][date_field])
    query_value = (base_date + timedelta(days=day_offset)).isoformat()

    response = api_client.get_booking_ids(**{date_field: query_value})

    assert response.status_code == 200
    ids = BookingIdList.model_validate(response.json()).ids
    if should_find:
        assert booking.booking_id in ids
    else:
        assert booking.booking_id not in ids
