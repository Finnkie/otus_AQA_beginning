"""Вход и регистрация: login + signup"""

from utils.ui.base_page import BasePage


class AuthPage(BasePage):
    """Страница форм логина и сайн-апа"""

    def signup(self, name: str, email: str) -> "AccountInfoPage":
        """Шаг 1 регистрации: заполнение короткой Сайн-ап форм"""
        self.page.locator('[data-qa="signup-name"]').fill(name)
        self.page.locator('[data-qa="signup-email"]').fill(email)
        self.page.locator('[data-qa="signup-button"]').click()
        return AccountInfoPage(self.page)

    def login(self, email: str, password: str) -> None:
        self.page.locator('[data-qa="login-email"]').fill(email)
        self.page.locator('[data-qa="login-password"]').fill(password)
        self.page.locator('[data-qa="login-button"]').click()

    def error(self):
        """Сообщение об ошибке входа под формой."""
        return self.page.locator(".login-form p")


class AccountInfoPage(BasePage):
    """Шаг 2 регистрации: страница с полной формой данных пользователя"""

    def create_account(self, user: dict) -> None:
        p = self.page
        p.locator('[data-qa="password"]').fill(user["password"])
        p.select_option('[data-qa="days"]', user["day"])
        p.select_option('[data-qa="months"]', user["month"])
        p.select_option('[data-qa="years"]', user["year"])
        p.locator('[data-qa="first_name"]').fill(user["first_name"])
        p.locator('[data-qa="last_name"]').fill(user["last_name"])
        p.locator('[data-qa="address"]').fill(user["address"])
        p.locator('[data-qa="state"]').fill(user["state"])
        p.locator('[data-qa="city"]').fill(user["city"])
        p.locator('[data-qa="zipcode"]').fill(user["zipcode"])
        p.locator('[data-qa="mobile_number"]').fill(user["mobile"])
        p.locator("#newsletter").check()
        p.locator('[data-qa="create-account"]').click()
