"""Негативные тесты GET /booking/{id}: несуществующие и некорректные id."""

import pytest

from tests.api.schemas.booking import BookingIdList

pytestmark = [pytest.mark.negative]


@pytest.mark.parametrize(
    "booking_id",
    [
        pytest.param(0, id="id=0"),
        pytest.param(-1, id="отрицательный id"),
        pytest.param(999_999_999, id="большой несуществующий id"),
    ],
)
def test_get_nonexistent_booking_404(api_client, booking_id):
    """Несуществующий id -> 404 Not Found."""
    response = api_client.get_booking(booking_id)

    assert response.status_code == 404
    assert "Not Found" in response.text


@pytest.mark.parametrize(
    "booking_id",
    [
        pytest.param("abc", id="строка вместо числа"),
    ],
)
def test_get_booking_invalid_id_404(api_client, booking_id):
    """Некорректный формат id даёт 404, а не 400."""
    response = api_client.get_booking(booking_id)

    assert response.status_code == 404
    assert "Not Found" in response.text


def test_get_booking_fractional_id_quirk(api_client):
    """Кворк: id приводится через parseInt — /booking/{id}.5 возвращает бронирование {id}.

    Сервис делает parseInt(id): дробное число молча превращается в целое,
    а "abc" становится NaN и даёт 404 (см. предыдущий тест).
    Бронирование берём из текущего списка — на публичном инстансе
    конкретные id живут недолго, завязка на "1" была бы ненадёжной.
    """
    some_id = BookingIdList.model_validate(api_client.get_booking_ids().json()).ids[0]

    fractional = api_client.get_booking(f"{some_id}.5")
    integer = api_client.get_booking(some_id)

    assert fractional.status_code == 200
    assert fractional.json() == integer.json()


def test_get_booking_empty_id_quirk(api_client):
    """Кворк: GET /booking/ (пустой id) вместо ошибки отдаёт весь список бронирований.

    Фиксируем фактическое поведение — вероятно, баг роутинга.
    """
    response = api_client.get_booking("")

    assert response.status_code == 200
    assert len(BookingIdList.model_validate(response.json()).ids) > 0
