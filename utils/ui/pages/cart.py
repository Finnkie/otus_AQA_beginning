"""Корзина: страница /view_cart."""

from utils.ui.base_page import BasePage


class CartPage(BasePage):
    def items(self):
        return self.page.locator(".cart_description")

    def item_name(self, index: int = 0):
        return self.items().nth(index).locator("h4 a")
