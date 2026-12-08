import allure
import pytest
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage

pytestmark = [
    pytest.mark.ui,                 # 给这个文件打一个标签
    allure.epic("SauceDemo 电商"),
    allure.feature("购物车"),
    allure.severity(allure.severity_level.NORMAL),
]


def test_add_backpack_to_cart(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.expect_badge("1")

    cart = inventory.open_cart()
    cart.expect_items(["Sauce Labs Backpack"])


def test_add_two_items_to_cart(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")
    inventory.expect_badge("2")

    cart = inventory.open_cart()
    cart.expect_items(["Sauce Labs Backpack", "Sauce Labs Bike Light"])


def test_remove_item_from_cart(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")

    cart = inventory.open_cart()
    cart.remove("sauce-labs-backpack")
    cart.expect_items(["Sauce Labs Bike Light"])
    cart.expect_badge("1")


def test_removing_all_items_empties_cart(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")

    cart = inventory.open_cart()
    cart.remove("sauce-labs-backpack")
    cart.expect_item_count(1)

    cart.remove("sauce-labs-bike-light")
    cart.expect_item_count(0)
    # 空车后角标元素整个消失
    cart.expect_no_badge()


def test_continue_shopping_returns_to_inventory(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")

    cart = inventory.open_cart()
    cart.continue_shopping()
    expect(logged_in_page).to_have_url(InventoryPage.URL)

    # 回到列表后购物车内容仍在
    inventory.expect_badge("1")


# 购物车状态在刷新后仍然保留（存在 localStorage 里）
def test_cart_survives_reload(logged_in_page):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.expect_badge("1")

    logged_in_page.reload()
    inventory.expect_badge("1")


@allure.title("加购单件商品：{product_name}")
@pytest.mark.parametrize("slug, product_name", [
    ("sauce-labs-backpack", "Sauce Labs Backpack"),
    ("sauce-labs-bike-light", "Sauce Labs Bike Light")
])
def test_add_single_product_to_cart(logged_in_page, slug, product_name):
    inventory = InventoryPage(logged_in_page)
    inventory.add_to_cart(slug)
    inventory.expect_badge("1")

    cart = inventory.open_cart()
    cart.expect_items([product_name])
