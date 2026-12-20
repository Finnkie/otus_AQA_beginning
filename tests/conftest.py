"""Общие фикстуры API-тестов Restful Booker."""

from __future__ import annotations

from collections.abc import Callable

import pytest
from faker import Faker

from settings import (
    API_BASE_URL,
    BOOKER_DEFAULT_PASSWORD,
    BOOKER_DEFAULT_USERNAME,
    DEFAULT_HEADERS,
    REQUEST_TIMEOUT,
)
from utils.api.booking_client import BookingClient
from utils.api.factories import CreatedBooking, make_booking_payload


@pytest.fixture
def fake() -> Faker:
    """Экземпляр Faker на каждый тест — правдоподобные случайные данные."""
    return Faker()


def _make_client() -> BookingClient:
    return BookingClient(
        base_url=API_BASE_URL,
        default_headers=DEFAULT_HEADERS,
        timeout=REQUEST_TIMEOUT,
    )


@pytest.fixture
def api_client() -> BookingClient:
    """Чистый клиент на каждый тест: изоляция заголовков, cookies и авторизации."""
    return _make_client()


@pytest.fixture(scope="session")
def auth_token() -> str:
    """Cookie-токен авторизации — один на всю сессию (креды по умолчанию)."""
    client = _make_client()
    response = client.create_token(BOOKER_DEFAULT_USERNAME, BOOKER_DEFAULT_PASSWORD)
    assert response.status_code == 200, f"Не удалось получить токен: {response.text}"
    return response.json()["token"]


@pytest.fixture
def authorized_client(auth_token: str) -> BookingClient:
    """Отдельный клиент с cookie `token` — для PUT/PATCH/DELETE.

    Важно: это НОВЫЙ экземпляр, не связанный с api_client. Если бы он
    разделял сессию с api_client, тесты «доступа без авторизации»
    получили бы уже авторизованный клиент.
    """
    client = _make_client()
    client.set_cookie("token", auth_token)
    return client


@pytest.fixture
def booking_factory(fake: Faker, auth_token: str) -> Callable[..., CreatedBooking]:
    """Фабрика бронирований с автопочисткой после теста.

    У фабрики собственный авторизованный клиент, не пересекающийся
    с api_client/authorized_client теста, — тест всегда получает чистый
    клиент для проверки доступа и т.п.

    Создаёт booking на данных Faker и запоминает его id; в teardown все
    созданные за тест бронирования удаляются, чтобы не засорять инстанс.

    Использование:
        booking = booking_factory()                  # случайный payload
        booking = booking_factory(totalprice=0)      # переопределение полей
        booking = booking_factory(payload={...})     # полностью свой payload
        booking.booking_id / booking.payload / booking.response
    """
    client = _make_client()
    client.set_cookie("token", auth_token)
    created_ids: list[int] = []

    def _make(payload: dict | None = None, **overrides: object) -> CreatedBooking:
        body = payload or make_booking_payload(fake, **overrides)
        response = client.create_booking(body)
        assert response.status_code == 200, f"Фабрика не смогла создать booking: {response.text}"
        created = response.json()
        created_ids.append(created["bookingid"])
        return CreatedBooking(
            booking_id=created["bookingid"], payload=body, response=created
        )

    yield _make

    # DELETE уже удалённого в тесте вернёт 405 — это нормально, просто игнорируем.
    for booking_id in created_ids:
        client.delete_booking(booking_id)
