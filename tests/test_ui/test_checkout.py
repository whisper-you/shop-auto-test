import allure
import pytest
from playwright.sync_api import expect

from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage

pytestmark = [
    pytest.mark.ui,
    allure.epic("SauceDemo 电商"),
    allure.feature("结算"),
    allure.severity(allure.severity_level.CRITICAL),
]

FORM = {
    "firstName": "Jon",
    "lastName": "Doe",
    "postalCode": "12345",
}


@allure.step("打开结算页")
def open_checkout(page, products=("sauce-labs-backpack",)) -> CheckoutPage:
    inventory = InventoryPage(page)
    for slug in products:
        inventory.add_to_cart(slug)
    return inventory.open_cart().checkout()


@allure.step("填写收货信息")
def fill_checkout_form(checkout, skip=None):
    for field, value in FORM.items():
        checkout.fill_field(field, "" if field == skip else value)


@allure.title("缺少 {missing} 时应提示 {expected_error}")
@pytest.mark.parametrize(
    "missing, expected_error",
    [
        ("firstName", "First Name is required"),
        ("lastName", "Last Name is required"),
        ("postalCode", "Postal Code is required"),
    ],
)
def test_checkout_requires_all_fields(logged_in_page, missing, expected_error):
    checkout = open_checkout(logged_in_page)
    fill_checkout_form(checkout, skip=missing)
    checkout.submit()
    checkout.expect_error(expected_error)


def test_checkout_success(logged_in_page):
    checkout = open_checkout(logged_in_page)
    fill_checkout_form(checkout)
    checkout.continue_to_overview()
    checkout.finish()
    checkout.expect_complete_header("Thank you for your order!")


def test_checkout_tax_and_total_match_subtotal(logged_in_page):
    checkout = open_checkout(
        logged_in_page,
        products=("sauce-labs-backpack", "sauce-labs-bike-light"),
    )
    fill_checkout_form(checkout)
    checkout.continue_to_overview()

    subtotal = checkout.subtotal()
    tax = checkout.tax()
    total = checkout.total()

    # Backpack 29.99 + Bike Light 9.99 = 39.98，站点税率 8%
    assert subtotal == 39.98
    assert tax == round(subtotal * 0.08, 2)
    assert total == round(subtotal + tax, 2)


# 演示站已知缺陷：空购物车也能一路走到下单成功。
# 正确行为应是拦截并提示；站点实际不拦截，所以这条用例预期失败（xfail）。
@pytest.mark.xfail(reason="演示站已知缺陷：空购物车也能一路完成下单", strict=True)
def test_empty_cart_cannot_checkout(logged_in_page):
    logged_in_page.goto("https://www.saucedemo.com/cart.html")
    logged_in_page.locator("[data-test='checkout']").click()
    # 期望空车被拦在购物车页；站点实际会进入结算，所以预期失败。
    expect(logged_in_page).to_have_url("https://www.saucedemo.com/cart.html")
