"""Каталог товаров: страница /products (список и поиск)."""

from utils.ui.base_page import BasePage


class ProductsPage(BasePage):
    def heading(self, text: str):
        """Заголовок блока товаров: 'All Products' или 'Searched Products'."""
        return self.page.locator(".features_items h2", has_text=text).first

    def cards(self):
        """Карточки товаров в каталоге."""
        return self.page.locator(".product-image-wrapper")

    def card_name(self, index: int = 0):
        return self.page.locator(".productinfo p").nth(index)

    def card_price(self, index: int = 0):
        return self.page.locator(".productinfo h2").nth(index)

    def card_names(self) -> list[str]:
        return self.page.locator(".productinfo p").all_inner_texts()

    def search(self, term: str) -> None:
        """Поиск по каталогу через поле в шапке каталога."""
        self.page.locator("#search_product").fill(term)
        self.page.locator("#submit_search").click()

    def open_card(self, index: int = 0) -> "ProductDetailsPage":
        """Клик 'View Product' у карточки -> страница товара."""
        from utils.ui.pages.product_details import ProductDetailsPage

        self.page.locator(".choose a", has_text="View Product").nth(index).click()
        return ProductDetailsPage(self.page)
