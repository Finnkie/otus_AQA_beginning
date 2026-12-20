"""Форма обратной связи: страница /contact_us."""

from utils.ui.base_page import BasePage


class ContactPage(BasePage):
    def send(self, name: str, email: str) -> None:
        """Заполняет форму и отправляет."""
        p = self.page
        p.locator('[data-qa="name"]').fill(name)
        p.locator('[data-qa="email"]').fill(email)
        p.locator('[data-qa="subject"]').fill("Autotest")
        p.locator('[data-qa="message"]').fill(
            "Hello! This message was sent by an automated UI test."
        )
        p.locator('[data-qa="submit-button"]').click()

    def success_message(self):
        return self.page.locator("#contact-page .status.alert-success")
