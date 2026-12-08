"""结算页：第一步填收货信息，第二步核对金额并下单。"""
from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import expect

if TYPE_CHECKING:
    from playwright.sync_api import Page


def money(text: str) -> float:
    return float(text.rsplit("$", 1)[1])


class CheckoutPage:
    STEP_ONE = "https://www.saucedemo.com/checkout-step-one.html"
    STEP_TWO = "https://www.saucedemo.com/checkout-step-two.html"

    def __init__(self, page: Page):
        self.page = page
        self.continue_button = page.locator("[data-test='continue']")
        self.finish_button = page.locator("[data-test='finish']")
        self.error = page.locator(".error-message-container")

    @classmethod
    def wait_until_ready(cls, page: Page) -> CheckoutPage:
        expect(page).to_have_url(cls.STEP_ONE)
        page.locator("[data-test='firstName']").wait_for(state="visible")
        return cls(page)

    def fill_field(self, name: str, value: str) -> None:
        self.page.locator(f"[data-test='{name}']").fill(value)

    def submit(self) -> None:
        self.continue_button.click()

    def continue_to_overview(self) -> None:
        self.submit()
        expect(self.page).to_have_url(self.STEP_TWO)

    def expect_error(self, text: str) -> None:
        expect(self.error).to_contain_text(text)

    def _amount(self, label: str) -> float:
        return money(self.page.locator(f"[data-test='{label}']").inner_text())

    def subtotal(self) -> float:
        return self._amount("subtotal-label")

    def tax(self) -> float:
        return self._amount("tax-label")

    def total(self) -> float:
        return self._amount("total-label")

    def finish(self) -> None:
        self.finish_button.click()

    def expect_complete_header(self, text: str) -> None:
        expect(self.page.locator("[data-test='complete-header']")).to_have_text(text)
