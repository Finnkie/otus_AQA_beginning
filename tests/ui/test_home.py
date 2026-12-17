"""Навигация и футер: главная страница, меню, подписка."""

import re

import allure
import pytest
from playwright.sync_api import expect

from utils.ui.pages.home import HomePage
from utils.ui.pages.products import ProductsPage

pytestmark = allure.feature("UI Магазин: навигация")


@allure.title("Главная страница открывается: логотип и категории на месте")
@pytest.mark.smoke
def test_home_page_opens(page):
    home = HomePage(page).open("/")

    expect(home.logo()).to_be_visible()
    expect(home.categories()).to_be_visible()


@allure.title("Меню Products ведёт в каталог")
def test_navigation_to_products(page):
    home = HomePage(page).open("/")

    home.click_menu("Products")

    expect(page).to_have_url(re.compile(r"/products$"))
    expect(ProductsPage(page).heading("All Products")).to_be_visible()


@allure.title("Подписка на рассылку в футере")
def test_footer_subscription(page, fake):
    home = HomePage(page).open("/")

    home.subscribe(fake.email())

    expect(home.subscribed_message()).to_be_visible()
