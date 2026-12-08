'''
登录页
'''
# 类型检查
# 给编辑器看的类型提示，告诉它page是个浏览器页面
# 运行时候不起作用，不用管
from __future__ import annotations
from typing import TYPE_CHECKING

import allure

if TYPE_CHECKING:
    from playwright.sync_api import Page

# 建一个类
# 名字是登录页：LoginPage
class LoginPage:
    # 构造函数，LoginPage(page)的时候自动跑。
    def __init__(self, page: Page):
        # 把传进来的浏览器页面保存起来
        self.page = page
        # 定义三个定位，存在对象里面，靠placeholder定位
        self.username = page.get_by_placeholder("Username")
        self.password = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Login")

    # 登录函数，分四步
    @allure.step("打开登录页并登录：{user}")
    def login(self, user: str, pwd: str):
        """
        打开saucedemo
        :param user: 用户名
        :param pwd: 密码
        :click 登录按钮
        """
        self.page.goto("https://www.saucedemo.com/")
        self.username.fill(user)
        self.password.fill(pwd)
        self.login_button.click()

    # 断言函数，expect是playwright的断言，检查登录成功与否
    @allure.step("确认登录成功，进入商品列表")
    def expect_success(self):
        from playwright.sync_api import expect
        expect(self.page).to_have_url("https://www.saucedemo.com/inventory.html")
