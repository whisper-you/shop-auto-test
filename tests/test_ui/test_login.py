import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


def test_valid_login_goes_to_inventory(page):
    login = LoginPage(page)
    login.login("standard_user", "secret_sauce")
    login.expect_success()


def test_locked_out_user_sees_error(page):
    login = LoginPage(page)
    login.login("locked_out_user", "secret_sauce")
    expect(page.locator(".error-message-container")).to_contain_text("locked out")


# 未登录直接访问受保护页面：应跳回登录页并提示
def test_inventory_requires_login(page):
    page.goto("https://www.saucedemo.com/inventory.html")
    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(page.locator(".error-message-container")).to_contain_text(
        "You can only access '/inventory.html' when you are logged in."
    )


def test_logout_returns_to_login(page):
    login = LoginPage(page)
    login.login("standard_user", "secret_sauce")
    login.expect_success()
    page.locator("#react-burger-menu-btn").click()
    page.locator("[data-test='logout-sidebar-link']").click()
    expect(page).to_have_url("https://www.saucedemo.com/")
    expect(page.get_by_placeholder("Username")).to_be_visible()
