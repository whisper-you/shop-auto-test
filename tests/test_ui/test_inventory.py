import allure
import pytest
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = [
    pytest.mark.ui,
    allure.epic("SauceDemo 电商"),
    allure.feature("商品与排序"),
    allure.severity(allure.severity_level.NORMAL),
]


def test_sort_by_name_a_to_z(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.sort_by("az")
    inventory.expect_names([
        "Sauce Labs Backpack",
        "Sauce Labs Bike Light",
        "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Fleece Jacket",
        "Sauce Labs Onesie",
        "Test.allTheThings() T-Shirt (Red)",
    ])


def test_sort_by_name_z_to_a(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.sort_by("za")
    inventory.expect_names([
        "Test.allTheThings() T-Shirt (Red)",
        "Sauce Labs Onesie",
        "Sauce Labs Fleece Jacket",
        "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Bike Light",
        "Sauce Labs Backpack",
    ])


def test_sort_by_price_low_to_high(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.sort_by("lohi")
    inventory.expect_prices([
        "$7.99",
        "$9.99",
        "$15.99",
        "$15.99",
        "$29.99",
        "$49.99",
    ])


def test_sort_by_price_high_to_low(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.sort_by("hilo")
    inventory.expect_prices([
        "$49.99",
        "$29.99",
        "$15.99",
        "$15.99",
        "$9.99",
        "$7.99",
    ])


def test_price_ties_keep_name_order(logged_in_page):
    # 两件 $15.99 的商品：无论升序还是降序，都按名称保持 Bolt 在前
    inventory = InventoryPage(logged_in_page)
    for direction in ("lohi", "hilo"):
        inventory.sort_by(direction)
        inventory.expect_name_at(2, "Sauce Labs Bolt T-Shirt")
        inventory.expect_name_at(3, "Test.allTheThings() T-Shirt (Red)")


# 演示站已知缺陷：problem_user 下六件商品用的是同一张 404 占位图。
# 这条用例锁定现状；站点修复后它会失败，提醒我们改成正向断言。
def test_problem_user_products_share_the_same_broken_image(page):
    LoginPage(page).login("problem_user", "secret_sauce")
    expect(page).to_have_url(InventoryPage.URL)
    srcs = InventoryPage(page).image_sources()
    assert len(srcs) == 6
    assert len(set(srcs)) == 1
    assert "404" in srcs[0]


@allure.title("{username} 下排序应生效")
@pytest.mark.parametrize("username", ["problem_user", "error_user"])
@pytest.mark.xfail(reason="演示站已知缺陷：这两位用户下商品排序不生效", strict=True)
def test_sort_works_for_defect_users(page, username):
    LoginPage(page).login(username, "secret_sauce")
    inventory = InventoryPage(page)
    inventory.sort_by("za")
    # 期望 Z-A 排序生效；站点实际不排序，所以这条用例预期失败（xfail）。
    inventory.expect_first_name("Test.allTheThings() T-Shirt (Red)")
