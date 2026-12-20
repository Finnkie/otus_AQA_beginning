"""Карточка товара: страница /product_details/{id}."""

from utils.ui.base_page import BasePage


class ProductDetailsPage(BasePage):
    def info(self):
        return self.page.locator(".product-information")

    def name(self):
        return self.info().locator("h2")

    def category(self):
        """Строка 'Category: ...' под названием."""
        return self.info().locator("p").first

    def add_to_cart(self) -> None:
        self.info().locator("button.cart").click()

    def view_cart_from_modal(self) -> "CartPage":
        """В модалке 'Added!' нажимает View Cart и открывает корзину."""
        from utils.ui.pages.cart import CartPage

        self.page.locator("#cartModal a", has_text="View Cart").click()
        return CartPage(self.page)
