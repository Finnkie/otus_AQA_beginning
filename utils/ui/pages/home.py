"""Главная страница интернет-магазина."""

from utils.ui.base_page import BasePage


class HomePage(BasePage):
    def logo(self):
        return self.page.locator(".logo")

    def categories(self):
        """Панель категорий в левой колонке."""
        return self.page.locator(".left-sidebar h2", has_text="Category")
