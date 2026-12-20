"""Негативные тесты POST /booking: валидация payload и «мусорные» значения.

Фактическое поведение сервиса (проверено на живом инстансе):
  * отсутствующее обязательное поле -> 500 Internal Server Error (не 400/422);
  * некорректные типы -> как правило 500;
  * «почти правильные» значения сервис принимает и сохраняет как есть,
    null или NaN-строку — семантически это баг валидации, но тесты
    фиксируют текущее поведение как регрессионный контракт.
"""

import pytest

from utils.api.factories import make_booking_payload

pytestmark = [pytest.mark.negative]


def _drop_field(payload: dict, path: str) -> None:
    """Удаляет поле payload по пути: 'firstname' или 'bookingdates.checkin'."""
    keys = path.split(".")
    target = payload
    for key in keys[:-1]:          # спускаемся по вложенным словарям
        target = target[key]
    del target[keys[-1]]


@pytest.mark.parametrize(
    "field_path",
    [
        pytest.param("firstname", id="нет firstname"),
        pytest.param("lastname", id="нет lastname"),
        pytest.param("totalprice", id="нет totalprice"),
        pytest.param("depositpaid", id="нет depositpaid"),
        pytest.param("bookingdates", id="нет bookingdates"),
        pytest.param("bookingdates.checkin", id="нет checkin"),
        pytest.param("bookingdates.checkout", id="нет checkout"),
    ],
)
def test_create_booking_missing_required_field_500(api_client, fake, field_path):
    """Отсутствие любого обязательного поля -> 500 Internal Server Error."""
    payload = make_booking_payload(fake)
    _drop_field(payload, field_path)

    response = api_client.create_booking(payload)

    assert response.status_code == 500


def test_create_booking_empty_bookingdates_500(api_client, fake):
    """Пустой bookingdates {} -> 500 Internal Server Error."""
    payload = make_booking_payload(fake)
    payload["bookingdates"] = {}

    response = api_client.create_booking(payload)

    assert response.status_code == 500


@pytest.mark.parametrize(
    "field, wrong_value",
    [
        pytest.param("firstname", 123, id="firstname числом"),
        pytest.param("lastname", 456, id="lastname числом"),
    ],
)
def test_create_booking_wrong_types_500(api_client, fake, field, wrong_value):
    """Число в строковом поле -> 500 Internal Server Error."""
    payload = make_booking_payload(fake)
    payload[field] = wrong_value

    response = api_client.create_booking(payload)

    assert response.status_code == 500


def test_create_booking_malformed_json_400(api_client):
    """Битый JSON -> 400 Bad Request."""
    response = api_client.create_booking_raw('{"firstname": ')

    assert response.status_code == 400


@pytest.mark.parametrize(
    "updates, expected_stored",
    [
        pytest.param(
            {"totalprice": "cheap"},           # что отправляем
            {"totalprice": None},              # что сервис реально сохранит
            id="строка в totalprice сохраняется как null",
        ),
        pytest.param(
            {"depositpaid": "yes"},
            {"depositpaid": True},
            id="строка в depositpaid приводится к true",
        ),
        pytest.param(
            {"checkin": "not-a-date"},
            {"checkin": "0NaN-aN-aN"},
            id="мусор в дате сохраняется как 0NaN-aN-aN",
        ),
        pytest.param(
            {"checkin": "2026-06-01", "checkout": "2026-01-01"},
            {"checkin": "2026-06-01", "checkout": "2026-01-01"},
            id="выезд раньше заезда принимается без валидации",
        ),
    ],
)
def test_create_booking_validation_quirks(
    api_client, booking_factory, fake, updates, expected_stored
):
    """Кворки валидации: некорректные значения принимаются (200) и сохраняются как есть.

    Каждый кейс проверяет фактическое поведение сервиса — если его «починят»,
    тесты упадут и подсветят изменение контракта.
    """
    payload = make_booking_payload(fake)
    for key, value in updates.items():
        if key in ("checkin", "checkout"):            # даты живут во вложенном словаре
            payload["bookingdates"][key] = value
        else:
            payload[key] = value
    created = booking_factory(payload=payload)

    assert created.booking_id  # бронирование создано, несмотря на кривые данные

    stored = api_client.get_booking(created.booking_id).json()
    for key, expected in expected_stored.items():
        if key in ("checkin", "checkout"):
            assert stored["bookingdates"][key] == expected
        else:
            assert stored[key] == expected
