import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

pytestmark = pytest.mark.ui

SORT = "[data-test='product-sort-container']"
NAMES = "[data-test='inventory-item-name']"
PRICES = "[data-test='inventory-item-price']"


def test_sort_by_name_z_to_a(logged_in_page):
    logged_in_page.select_option(SORT, "za")
    expect(logged_in_page.locator(NAMES)).to_have_text([
        "Test.allTheThings() T-Shirt (Red)",
        "Sauce Labs Onesie",
        "Sauce Labs Fleece Jacket",
        "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Bike Light",
        "Sauce Labs Backpack",
    ])


def test_sort_by_price_low_to_high(logged_in_page):
    logged_in_page.select_option(SORT, "lohi")
    expect(logged_in_page.locator(PRICES)).to_have_text([
        "$7.99",
        "$9.99",
        "$15.99",
        "$15.99",
        "$29.99",
        "$49.99",
    ])


# 演示站已知缺陷：problem_user 下六件商品用的是同一张 404 占位图。
# 这条用例锁定现状；站点修复后它会失败，提醒我们改成正向断言。
def test_problem_user_products_share_the_same_broken_image(page):
    LoginPage(page).login("problem_user", "secret_sauce")
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    srcs = page.locator("[data-test='inventory-item'] img").evaluate_all(
        "els => els.map(e => e.getAttribute('src'))"
    )
    assert len(srcs) == 6
    assert len(set(srcs)) == 1
    assert "404" in srcs[0]


@pytest.mark.parametrize("username", ["problem_user", "error_user"])
@pytest.mark.xfail(reason="演示站已知缺陷：这两位用户下商品排序不生效", strict=True)
def test_sort_works_for_defect_users(page, username):
    LoginPage(page).login(username, "secret_sauce")
    page.select_option(SORT, "za")
    # 期望 Z-A 排序生效；站点实际不排序，所以这条用例预期失败（xfail）。
    expect(page.locator(NAMES).first).to_have_text("Test.allTheThings() T-Shirt (Red)")
