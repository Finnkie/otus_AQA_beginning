"""Тесты PATCH /booking/{id} — частичное обновление."""

import pytest

from tests.api.schemas.booking import Booking

pytestmark = pytest.mark.positive


@pytest.mark.parametrize(
    "field, new_value",
    [
        pytest.param("firstname", "Пётр", id="имя"),
        pytest.param("lastname", "Иванов", id="фамилия"),
        pytest.param("totalprice", 777, id="цена"),
        pytest.param("depositpaid", False, id="флаг депозита"),
        pytest.param("additionalneeds", "Late checkout", id="доп. услуги"),
    ],
)
def test_patch_updates_only_given_field(authorized_client, booking_factory, field, new_value):
    """PATCH меняет только указанное поле, остальные остаются без изменений."""
    booking = booking_factory()
    expected = Booking.model_validate(booking.payload).model_copy(update={field: new_value})

    response = authorized_client.partial_update_booking(booking.booking_id, {field: new_value})

    assert response.status_code == 200
    actual = Booking.model_validate(authorized_client.get_booking(booking.booking_id).json())
    assert actual == expected


@pytest.mark.parametrize(
    "totalprice",
    [
        pytest.param(0, id="нулевая цена"),
        pytest.param(1, id="минимальная цена 1"),
        pytest.param(1_000_000, id="крупная сумма"),
    ],
)
def test_patch_totalprice_boundaries(authorized_client, booking_factory, totalprice):
    """Граничные значения цены записываются через PATCH."""
    booking = booking_factory()

    response = authorized_client.partial_update_booking(
        booking.booking_id, {"totalprice": totalprice}
    )

    assert response.status_code == 200
    stored = Booking.model_validate(authorized_client.get_booking(booking.booking_id).json())
    assert stored.totalprice == totalprice


@pytest.mark.parametrize(
    "checkin, checkout",
    [
        pytest.param("2026-08-20", "2026-08-20", id="однодневное бронирование"),
        pytest.param("2026-12-30", "2027-01-02", id="бронирование через Новый год"),
    ],
)
def test_patch_bookingdates(authorized_client, booking_factory, checkin, checkout):
    """PATCH может обновить только даты бронирования."""
    booking = booking_factory()

    response = authorized_client.partial_update_booking(
        booking.booking_id, {"bookingdates": {"checkin": checkin, "checkout": checkout}}
    )

    assert response.status_code == 200
    stored = Booking.model_validate(authorized_client.get_booking(booking.booking_id).json())
    assert stored.bookingdates.checkin.isoformat() == checkin
    assert stored.bookingdates.checkout.isoformat() == checkout
