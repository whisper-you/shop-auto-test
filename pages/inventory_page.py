"""商品列表页。"""
from __future__ import annotations

from typing import TYPE_CHECKING

import allure
from playwright.sync_api import expect

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from pages.cart_page import CartPage


class InventoryPage:
    URL = "https://www.saucedemo.com/inventory.html"

    def __init__(self, page: Page):
        self.page = page
        self.sort = page.locator("[data-test='product-sort-container']")
        self.names = page.locator("[data-test='inventory-item-name']")
        self.prices = page.locator("[data-test='inventory-item-price']")
        self.badge = page.locator("[data-test='shopping-cart-badge']")
        self.cart_link = page.locator("[data-test='shopping-cart-link']")

    @allure.step("把 {slug} 加入购物车")
    def add_to_cart(self, slug: str) -> None:
        self.page.locator(f"[data-test='add-to-cart-{slug}']").click()

    @allure.step("按 {value} 排序")
    def sort_by(self, value: str) -> None:
        self.sort.select_option(value)

    @allure.step("购物车角标应为 {text}")
    def expect_badge(self, text: str) -> None:
        expect(self.badge).to_have_text(text)

    @allure.step("购物车角标应消失")
    def expect_no_badge(self) -> None:
        expect(self.badge).to_have_count(0)

    @allure.step("校验商品名称顺序")
    def expect_names(self, names: list[str]) -> None:
        expect(self.names).to_have_text(names)

    @allure.step("校验商品价格顺序")
    def expect_prices(self, prices: list[str]) -> None:
        expect(self.prices).to_have_text(prices)

    @allure.step("首件商品应为 {text}")
    def expect_first_name(self, text: str) -> None:
        expect(self.names.first).to_have_text(text)

    @allure.step("第 {index} 件商品应为 {text}")
    def expect_name_at(self, index: int, text: str) -> None:
        expect(self.names.nth(index)).to_have_text(text)

    def image_sources(self) -> list[str]:
        return self.page.locator("[data-test='inventory-item'] img").evaluate_all(
            "els => els.map(e => e.getAttribute('src'))"
        )

    @allure.step("打开购物车")
    def open_cart(self) -> CartPage:
        from pages.cart_page import CartPage

        self.cart_link.click()
        return CartPage.wait_until_ready(self.page)
