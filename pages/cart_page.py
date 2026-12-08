"""购物车页。"""
from __future__ import annotations

from typing import TYPE_CHECKING

import allure
from playwright.sync_api import expect

from pages.checkout_page import CheckoutPage

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from pages.inventory_page import InventoryPage


class CartPage:
    LIST = "[data-test='cart-list']"
    ITEM_NAMES = "[data-test='cart-list'] [data-test='inventory-item-name']"

    def __init__(self, page: Page):
        self.page = page
        self.item_names = page.locator(self.ITEM_NAMES)
        self.badge = page.locator("[data-test='shopping-cart-badge']")

    @classmethod
    @allure.step("等待购物车页渲染完成")
    def wait_until_ready(cls, page: Page) -> CartPage:
        """等购物车列表真正渲染出来。

        只等 URL 不够：切到 cart.html 后旧商品页的 DOM 会停留一瞬，
        这时读 inventory-item-name 会拿到商品列表，而不是购物车里的内容。
        """
        cart = cls(page)
        page.locator(cls.LIST).wait_for(state="visible")
        return cart

    @allure.step("从购物车移除 {slug}")
    def remove(self, slug: str) -> None:
        self.page.locator(f"[data-test='remove-{slug}']").click()

    @allure.step("购物车商品应为：{names}")
    def expect_items(self, names: list[str]) -> None:
        expect(self.item_names).to_have_text(names)

    @allure.step("购物车商品数量应为 {count}")
    def expect_item_count(self, count: int) -> None:
        expect(self.item_names).to_have_count(count)

    @allure.step("购物车角标应为 {text}")
    def expect_badge(self, text: str) -> None:
        expect(self.badge).to_have_text(text)

    @allure.step("购物车角标应消失")
    def expect_no_badge(self) -> None:
        expect(self.badge).to_have_count(0)

    @allure.step("继续购物，返回商品列表")
    def continue_shopping(self) -> InventoryPage:
        from pages.inventory_page import InventoryPage

        self.page.locator("[data-test='continue-shopping']").click()
        return InventoryPage(self.page)

    @allure.step("进入结算")
    def checkout(self) -> CheckoutPage:
        self.page.locator("[data-test='checkout']").click()
        return CheckoutPage.wait_until_ready(self.page)
