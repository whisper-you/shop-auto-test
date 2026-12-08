"""结算页：第一步填收货信息，第二步核对金额并下单。"""
from __future__ import annotations

from typing import TYPE_CHECKING

import allure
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
    @allure.step("等待结算页渲染完成")
    def wait_until_ready(cls, page: Page) -> CheckoutPage:
        expect(page).to_have_url(cls.STEP_ONE)
        page.locator("[data-test='firstName']").wait_for(state="visible")
        return cls(page)

    @allure.step("填写 {name}")
    def fill_field(self, name: str, value: str) -> None:
        self.page.locator(f"[data-test='{name}']").fill(value)

    @allure.step("提交收货信息")
    def submit(self) -> None:
        self.continue_button.click()

    @allure.step("继续到订单确认页")
    def continue_to_overview(self) -> None:
        self.submit()
        expect(self.page).to_have_url(self.STEP_TWO)

    @allure.step("应提示：{text}")
    def expect_error(self, text: str) -> None:
        expect(self.error).to_contain_text(text)

    def _amount(self, label: str) -> float:
        return money(self.page.locator(f"[data-test='{label}']").inner_text())

    @allure.step("读取商品小计")
    def subtotal(self) -> float:
        return self._amount("subtotal-label")

    @allure.step("读取税费")
    def tax(self) -> float:
        return self._amount("tax-label")

    @allure.step("读取订单总额")
    def total(self) -> float:
        return self._amount("total-label")

    @allure.step("提交订单")
    def finish(self) -> None:
        self.finish_button.click()

    @allure.step("确认下单成功")
    def expect_complete_header(self, text: str) -> None:
        expect(self.page.locator("[data-test='complete-header']")).to_have_text(text)
