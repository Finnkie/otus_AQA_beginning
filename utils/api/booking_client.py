from __future__ import annotations

from typing import Any

import requests

from utils.api.http_client import HttpClient


class BookingClient(HttpClient):
    """Клиент https://restful-booker.herokuapp.com."""

    PING = "/ping"
    AUTH = "/auth"
    BOOKING = "/booking"

    # Health-check
    def ping(self) -> requests.Response:
        """Проверка 'живости' сервиса"""
        return self.get(self.PING)

    # Авторизация
    def create_token(
        self, username: str, password: str, **extra: Any
    ) -> requests.Response:
        """POST /auth — выдаёт токен для cookie `token`"""
        payload: dict[str, Any] = {"username": username, "password": password, **extra}
        return self.post(self.AUTH, json=payload)

    def create_token_raw(self, payload: dict[str, Any]) -> requests.Response:
        """POST /auth с произвольным payload — для негативных сценариев."""
        return self.post(self.AUTH, json=payload)

    # Чтение
    def get_booking_ids(self, **filters: str) -> requests.Response:
        """GET /booking — id всех бронирований; поддерживает фильтры
        firstname, lastname, checkin, checkout."""
        return self.get(self.BOOKING, params=filters)

    def get_booking(self, booking_id: int | str) -> requests.Response:
        """GET /booking/{id} — карточка бронирования (JSON по умолчанию)."""
        return self.get(f"{self.BOOKING}/{booking_id}")

    def get_booking_as_xml(self, booking_id: int | str) -> requests.Response:
        """GET /booking/{id} c Accept: application/xml — тот же ресурс в XML."""
        return self.get(
            f"{self.BOOKING}/{booking_id}", headers={"Accept": "application/xml"}
        )

    # Создание
    def create_booking(self, payload: dict[str, Any]) -> requests.Response:
        """POST /booking — создаёт бронирование, возвращает bookingid + booking."""
        return self.post(self.BOOKING, json=payload)

    def create_booking_raw(self, raw_body: str) -> requests.Response:
        """POST /booking с «сырым» телом — негативные кейсы с битым JSON."""
        return self.post(self.BOOKING, data=raw_body)

    # Изменение и удаление
    def update_booking(
        self, booking_id: int | str, payload: dict[str, Any]
    ) -> requests.Response:
        """PUT /booking/{id} — полное обновление. Требует авторизацию."""
        return self.put(f"{self.BOOKING}/{booking_id}", json=payload)

    def partial_update_booking(
        self, booking_id: int | str, payload: dict[str, Any]
    ) -> requests.Response:
        """PATCH /booking/{id} — частичное обновление. Требует авторизацию."""
        return self.patch(f"{self.BOOKING}/{booking_id}", json=payload)

    def delete_booking(self, booking_id: int | str) -> requests.Response:
        """DELETE /booking/{id} — удаление. Требует авторизацию. Возвращает 201."""
        return self.delete(f"{self.BOOKING}/{booking_id}")
