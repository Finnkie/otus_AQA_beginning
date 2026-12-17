import os

# API сервиса аренды жилья
API_BASE_URL = os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")

# Интернет-магазин
UI_BASE_URL = os.getenv("UI_BASE_URL", "https://automationexercise.com")


# Restful Booker: дефолтные учётные данные
BOOKER_DEFAULT_USERNAME = os.getenv("BOOKER_USERNAME", "admin")
BOOKER_DEFAULT_PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")

# HTTP: базовые заголовки и таймаут
DEFAULT_HEADERS: dict[str, str] = {
    "Content-Type": "application/json",
    "Accept": "application/json",
}

REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "30"))
