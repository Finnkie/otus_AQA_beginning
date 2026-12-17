from __future__ import annotations
import logging
from typing import Any
import requests

logger = logging.getLogger(__name__)

TEAPOT_STATUS = 418
TEAPOT_RETRIES = 3


class HttpClient:
    """Транспортный слой для HTTP-запросов к тестируемому сервису."""

    def __init__(
        self,
        base_url: str,
        default_headers: dict[str, str] | None = None,
        timeout: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self.session = requests.Session()
        if default_headers:
            self.session.headers.update(default_headers)

    # Базовый вызов
    def request(
        self,
        method: str,
        path: str,
        *,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: str | bytes | None = None,
        cookies: dict[str, str] | None = None,
        timeout: float | None = None,
    ) -> requests.Response:
        """Выполняет HTTP-запрос и возвращает requests.Response."""
        url = self._build_url(path)
        response: requests.Response | None = None
        for attempt in range(TEAPOT_RETRIES):
            logger.debug("-> %s %s", method, url)
            response = self.session.request(
                method,
                url,
                headers=headers,
                params=params,
                json=json,
                data=data,
                cookies=cookies,
                timeout=timeout if timeout is not None else self._timeout,
            )
            logger.debug("<- %s %s %s", response.status_code, response.reason, url)
            if response.status_code != TEAPOT_STATUS:
                return response
        return response  # сервер упорно отвечает «чайником» — отдаём как есть

    def _build_url(self, path: str) -> str:
        """Склеивает базовый URL и путь"""
        if path.startswith(("http://", "https://")):
            return path
        return f"{self._base_url}/{path.lstrip('/')}"

    # хелперы под HTTP-методы
    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    def head(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("HEAD", path, **kwargs)

    def options(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("OPTIONS", path, **kwargs)

    # Авторизация и cookies
    def set_basic_auth(self, username: str, password: str) -> None:
        """Включает Basic-авторизацию для всех последующих запросов сессии."""
        self.session.auth = (username, password)

    def clear_auth(self) -> None:
        """Отключает Basic-авторизацию."""
        self.session.auth = None

    def set_cookie(self, name: str, value: str) -> None:
        """Добавляет cookie в сессию (Restful Booker ждёт токен в cookie `token`)."""
        self.session.cookies.set(name, value)

    def clear_cookies(self) -> None:
        """Полностью очищает cookies сессии."""
        self.session.cookies.clear()
