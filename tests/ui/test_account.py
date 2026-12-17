"""Аккаунт и формы: регистрация/удаление, вход с ошибкой, Contact us."""

import uuid

import allure
import pytest
from faker import Faker
from playwright.sync_api import expect

from utils.ui.pages.auth import AuthPage
from utils.ui.pages.contact import ContactPage
from utils.ui.pages.home import HomePage

pytestmark = allure.feature("UI Магазин: аккаунт и формы")


def _unique_email(fake: Faker) -> str:
    """Fake-домен + 'абракадабра' для уникальности"""
    return f"auto.{uuid.uuid4().hex[:10]}@{fake.free_email_domain()}"


def _fake_user(fake: Faker) -> dict:
    """Рандомный пользователь"""
    return {
        "password": fake.password(length=10),
        "day": str(fake.random_int(min=1, max=28)),
        "month": str(fake.random_int(min=1, max=12)),
        "year": str(fake.random_int(min=1975, max=2005)),
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "address": fake.street_address(),
        "state": fake.state(),
        "city": fake.city(),
        "zipcode": fake.postcode(),
        "mobile": fake.phone_number(),
    }


@allure.title("Полный цикл аккаунта: регистрация -> вход -> удаление")
@pytest.mark.smoke
def test_signup_and_delete_account(page, fake):
    user = _fake_user(fake)
    home = HomePage(page).open("/")

    home.click_menu("Signup / Login")
    account = AuthPage(page).signup(user["first_name"], _unique_email(fake))
    expect(account.heading("ENTER ACCOUNT INFORMATION")).to_be_visible()

    # Запорлнение данных
    account.create_account(user)
    expect(page.locator('[data-qa="account-created"]')).to_be_visible()
    expect(
        account.text("Your new account has been successfully created!")
    ).to_be_visible()
    page.locator('[data-qa="continue-button"]').click()
    expect(home.logged_in_as(user["first_name"])).to_be_visible()

    home.click_menu("Delete Account")
    expect(page.locator('[data-qa="account-deleted"]')).to_be_visible()
    page.locator('[data-qa="continue-button"]').click()


@allure.title("Вход с неверным паролем: сообщение об ошибке")
def test_login_with_wrong_password(page, fake):
    auth = AuthPage(page).open("/login")

    auth.login(fake.email(), "wrong-password")

    expect(auth.error()).to_contain_text("incorrect")


def _accept_dialog(dialog) -> None:
    """Соглашаемся с JS-confirm сайта ('Press OK to proceed!')."""
    dialog.accept()


@allure.title("Форма Contact us отправляется")
def test_contact_us_form(page, fake):
    contact = ContactPage(page).open("/contact_us")
    # сайт перед отправкой показывает confirm() — соглашаемся
    page.once("dialog", _accept_dialog)

    contact.send(fake.name(), fake.email())

    expect(contact.success_message()).to_be_visible()
