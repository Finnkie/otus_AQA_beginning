"""Pydantic-схемы ответов сервиса Restful Booker (раздел booking).

Схемы описывают контракт ответов: состав и типы полей. extra="forbid"
делает валидацию строгой — лишнее поле в ответе тоже будет ошибкой схемы.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, RootModel


class BookingDates(BaseModel):
    """Вложенный объект дат бронирования (строки ISO "YYYY-MM-DD" -> date)."""

    model_config = ConfigDict(extra="forbid")

    checkin: date
    checkout: date


class Booking(BaseModel):
    """Карточка бронирования: ответ GET /booking/{id} и вложение POST/PUT/PATCH."""

    model_config = ConfigDict(extra="forbid")

    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    # Ключ отсутствует в ответе, если услуга не была указана при создании.
    additionalneeds: Optional[str] = None


class BookingCreatedResponse(BaseModel):
    """Ответ POST /booking: id созданного бронирования и его карточка."""

    model_config = ConfigDict(extra="forbid")

    bookingid: int
    booking: Booking


class BookingId(BaseModel):
    """Элемент списка GET /booking."""

    model_config = ConfigDict(extra="forbid")

    bookingid: int


class BookingIdList(RootModel[list[BookingId]]):
    """Массив [{"bookingid": ...}, ...] из GET /booking."""

    @property
    def ids(self) -> list[int]:
        return [item.bookingid for item in self.root]
