from __future__ import annotations

from settings import UI_BASE_URL


class BasePage:
    """Родитель всех страниц: переходы и общие элементы."""

    def __init__(self, page):
        self.page = page

    def open(self, path: str = "/") -> "BasePage":
        """Открывает страницу сервиса: open('/') -> главная."""
        self.page.goto(f"{UI_BASE_URL}{path}")
        return self

    # --- шапка ---------------------------------------------------------- #
    def menu(self, name: str):
        """Пункт меню в шапке: Home, Products, Cart, Signup / Login, Contact us..."""
        return self.page.locator(".shop-menu a", has_text=name)

    def click_menu(self, name: str) -> None:
        self.menu(name).click()

    def logged_in_as(self, name: str):
        """Пункт меню 'Logged in as <name>' — виден после входа."""
        return self.page.locator(".shop-menu li", has_text=f"Logged in as {name}")

    def heading(self, text: str):
        """Заголовок h2 по подстроке"""
        return self.page.locator("h2", has_text=text).first

    def text(self, text: str):
        """Базовый текст на странице"""
        return self.page.get_by_text(text).first

    # --- низ сайта----------------------------------------------------------- #
    def subscribe(self, email: str) -> None:
        """Подписка на рассылку в футере (id с опечаткой — так на сайте)."""
        self.page.locator("#susbscribe_email").fill(email)
        self.page.locator("#subscribe").click()

    def subscribed_message(self):
        return self.page.locator("#success-subscribe .alert-success")
