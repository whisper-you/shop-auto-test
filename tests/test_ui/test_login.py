import allure
import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage

pytestmark = [
    pytest.mark.ui,
    allure.epic("SauceDemo 电商"),
    allure.feature("登录与会话"),
    allure.severity(allure.severity_level.CRITICAL),
]


def test_valid_login_goes_to_inventory(page):
    login = LoginPage(page)
    login.login("standard_user", "secret_sauce")
    login.expect_success()


def test_locked_out_user_sees_error(page):
    login = LoginPage(page)
    login.login("locked_out_user", "secret_sauce")
    expect(page.locator(".error-message-container")).to_contain_text("locked out")


@allure.title("拒绝无效输入：{username!r} / {password!r}")
@pytest.mark.parametrize(
    "username, password, expected_error",
    [
        ("standard_user", "wrong_password", "Username and password do not match any user"),
        ("", "secret_sauce", "Username is required"),
        ("standard_user", "", "Password is required"),
    ],
)
def test_login_rejects_invalid_input(page, username, password, expected_error):
    LoginPage(page).login(username, password)
    expect(page.locator(".error-message-container")).to_contain_text(expected_error)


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
