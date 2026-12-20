from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from faker import Faker

ADDITIONAL_NEEDS = [
    "Breakfast",
    "Lunch",
    "Late checkout",
    "Airport transfer",
    "Wake-up call",
]


def make_booking_payload(fake: Faker, **overrides: Any) -> dict[str, Any]:
    """Собирает payload для POST /booking на случайных данных Faker.

    Любые поля можно переопределить через kwargs — удобно для граничных
    значений: make_booking_payload(fake, totalprice=0).
    """
    checkin = fake.date_between(start_date="+10d", end_date="+60d")
    checkout = checkin + timedelta(days=fake.random_int(min=1, max=30))
    payload: dict[str, Any] = {
        "firstname": fake.first_name(),
        "lastname": fake.last_name(),
        "totalprice": fake.random_int(min=50, max=5000),
        "depositpaid": fake.boolean(),
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
        "additionalneeds": fake.random_element(ADDITIONAL_NEEDS),
    }
    payload.update(overrides)
    return payload


@dataclass
class CreatedBooking:
    """Результат работы фикстуры booking_factory: что создали и с какими данными."""

    booking_id: int
    payload: dict[str, Any]
    response: dict[str, Any]
