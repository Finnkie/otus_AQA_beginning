"""Каталог: список товаров, поиск, карточка товара, корзина."""

import re

import allure
import pytest
from playwright.sync_api import expect

from utils.ui.pages.products import ProductsPage

pytestmark = allure.feature("UI Магазин: каталог и корзина")


@allure.title("Каталог не пуст: у товаров есть название и цена")
def test_products_list_rendered(page):
    products = ProductsPage(page).open("/products")

    expect(products.heading("All Products")).to_be_visible()
    assert products.cards().count() >= 10
    expect(products.card_name(0)).not_to_be_empty()
    expect(products.card_price(0)).to_contain_text("Rs.")


@allure.title("Поиск по каталогу находит релевантные товары")
def test_search_product(page):
    products = ProductsPage(page).open("/products")

    products.search("shirt")

    expect(products.heading("Searched Products")).to_be_visible()
    assert products.cards().count() >= 1
    names = products.card_names()
    assert any("shirt" in name.lower() for name in names), names


@allure.title("Карточка товара: имя совпадает с каталогом")
def test_open_product_details(page):
    products = ProductsPage(page).open("/products")
    name = products.card_name(0).inner_text()

    details = products.open_card(0)

    expect(page).to_have_url(re.compile(r"/product_details/\d+"))
    expect(details.info()).to_be_visible()
    assert details.name().inner_text().casefold() == name.casefold()
    expect(details.category()).to_contain_text("Category:")


@allure.title("Товар добавляется в корзину из карточки")
@pytest.mark.smoke
def test_add_to_cart_from_details(page):
    products = ProductsPage(page).open("/products")
    name = products.card_name(0).inner_text()

    details = products.open_card(0)
    expect(details.info()).to_be_visible()
    details.add_to_cart()

    modal = page.locator("#cartModal")
    expect(modal).to_be_visible()
    expect(modal.locator(".modal-title")).to_have_text("Added!")

    cart = details.view_cart_from_modal()
    expect(cart.items().first).to_be_visible()
    assert name.casefold() in cart.item_name(0).inner_text().casefold()
