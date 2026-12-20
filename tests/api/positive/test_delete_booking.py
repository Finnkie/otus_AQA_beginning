"""Тест DELETE /booking/{id} — удаление бронирования."""

import pytest

from tests.api.schemas.booking import BookingIdList

pytestmark = [pytest.mark.smoke, pytest.mark.positive]


def test_delete_booking(api_client, authorized_client, booking_factory):
    """Полный цикл удаления: 201 Created -> GET 404 -> id исчез из общего списка."""
    booking = booking_factory()

    response = authorized_client.delete_booking(booking.booking_id)

    assert response.status_code == 201
    assert response.text == "Created"

    assert api_client.get_booking(booking.booking_id).status_code == 404

    ids = BookingIdList.model_validate(api_client.get_booking_ids().json()).ids
    assert booking.booking_id not in ids
    # Повторный DELETE в teardown фабрики вернёт 405 — это не влияет на тест.
