import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui

FORM = {
    "firstName": "Jon",
    "lastName": "Doe",
    "postalCode": "12345",
}


def open_checkout(page, products=("sauce-labs-backpack",)):
    for slug in products:
        page.locator(f"[data-test='add-to-cart-{slug}']").click()
    page.locator("[data-test='shopping-cart-link']").click()
    page.locator("[data-test='cart-list']").wait_for(state="visible")
    page.locator("[data-test='checkout']").click()
    expect(page).to_have_url("https://www.saucedemo.com/checkout-step-one.html")


def money(text):
    return float(text.rsplit("$", 1)[1])


def fill_checkout_form(page, skip=None):
    for field, value in FORM.items():
        page.locator(f"[data-test='{field}']").fill("" if field == skip else value)


@pytest.mark.parametrize(
    "missing, expected_error",
    [
        ("firstName", "First Name is required"),
        ("lastName", "Last Name is required"),
        ("postalCode", "Postal Code is required"),
    ],
)
def test_checkout_requires_all_fields(logged_in_page, missing, expected_error):
    open_checkout(logged_in_page)
    fill_checkout_form(logged_in_page, skip=missing)
    logged_in_page.locator("[data-test='continue']").click()
    expect(logged_in_page.locator(".error-message-container")).to_contain_text(expected_error)


def test_checkout_success(logged_in_page):
    open_checkout(logged_in_page)
    fill_checkout_form(logged_in_page)
    logged_in_page.locator("[data-test='continue']").click()
    expect(logged_in_page).to_have_url("https://www.saucedemo.com/checkout-step-two.html")
    logged_in_page.locator("[data-test='finish']").click()
    expect(logged_in_page.locator("[data-test='complete-header']")).to_have_text(
        "Thank you for your order!"
    )


def test_checkout_tax_and_total_match_subtotal(logged_in_page):
    open_checkout(
        logged_in_page,
        products=("sauce-labs-backpack", "sauce-labs-bike-light"),
    )
    fill_checkout_form(logged_in_page)
    logged_in_page.locator("[data-test='continue']").click()
    expect(logged_in_page).to_have_url("https://www.saucedemo.com/checkout-step-two.html")

    subtotal = money(logged_in_page.locator("[data-test='subtotal-label']").inner_text())
    tax = money(logged_in_page.locator("[data-test='tax-label']").inner_text())
    total = money(logged_in_page.locator("[data-test='total-label']").inner_text())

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
