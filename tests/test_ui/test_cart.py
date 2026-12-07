import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.ui     # 给这个文件打一个标签

CART_LIST = "[data-test='cart-list']"
CART_ITEM_NAMES = "[data-test='cart-list'] [data-test='inventory-item-name']"


def open_cart(page):
    """点购物车图标，等购物车内容渲染出来再返回。

    只等 URL 不够：SauceDemo 切到 cart.html 后，旧商品页的 DOM 会停留一瞬，
    这时读 inventory-item-name 会拿到商品列表，而不是购物车里的商品。
    """
    page.locator("[data-test='shopping-cart-link']").click()
    page.locator(CART_LIST).wait_for(state="visible")


def test_add_backpack_to_cart(logged_in_page):
    # 找到Backpack的加购按钮，点一下
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    # 购物车角标数字 1
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")
    # 进入购物车，断言第一个商品是 Sauce Labs Backpack
    open_cart(logged_in_page)
    expect(logged_in_page.locator(CART_ITEM_NAMES).first).to_have_text("Sauce Labs Backpack")

# 第二个测试用例
# 任务：添加两件商品
def test_add_two_items_to_cart(logged_in_page):
    # 加 Sauce Labs Backpack
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    # 再加 Sauce Labs Bike Light
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-bike-light']").click()
    # 断言购物车角标是2
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("2")
    # 进入购物车，断言里面有这两件东西
    open_cart(logged_in_page)
    expect(logged_in_page.locator(CART_ITEM_NAMES)).to_have_text(
        ["Sauce Labs Backpack", "Sauce Labs Bike Light"]
    )

# 从购物车移除一件商品
def test_remove_item_from_cart(logged_in_page):
    # 加购
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-bike-light']").click()
    # 进入购物车，移除 Sauce Labs Backpack
    open_cart(logged_in_page)
    logged_in_page.locator("[data-test='remove-sauce-labs-backpack']").click()
    # 等 Backpack 从购物车里消失，再断言只剩 Bike Light
    expect(logged_in_page.locator(CART_ITEM_NAMES)).to_have_count(1)
    expect(logged_in_page.locator(CART_ITEM_NAMES).first).to_have_text("Sauce Labs Bike Light")
    # 角标也要跟着从 2 变回 1
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")


def test_removing_all_items_empties_cart(logged_in_page):
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-bike-light']").click()
    open_cart(logged_in_page)

    logged_in_page.locator("[data-test='remove-sauce-labs-backpack']").click()
    expect(logged_in_page.locator(CART_ITEM_NAMES)).to_have_count(1)

    logged_in_page.locator("[data-test='remove-sauce-labs-bike-light']").click()
    expect(logged_in_page.locator(CART_ITEM_NAMES)).to_have_count(0)
    # 空车后角标元素整个消失
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_count(0)


def test_continue_shopping_returns_to_inventory(logged_in_page):
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    open_cart(logged_in_page)
    logged_in_page.locator("[data-test='continue-shopping']").click()

    expect(logged_in_page).to_have_url("https://www.saucedemo.com/inventory.html")
    # 回到列表后购物车内容仍在
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")

# 购物车状态在刷新后仍然保留（存在 localStorage 里）
def test_cart_survives_reload(logged_in_page):
    logged_in_page.locator("[data-test='add-to-cart-sauce-labs-backpack']").click()
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")
    logged_in_page.reload()
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")

@pytest.mark.parametrize("slug, product_name", [
    ("sauce-labs-backpack", "Sauce Labs Backpack"),
    ("sauce-labs-bike-light", "Sauce Labs Bike Light")
])
def test_add_single_product_to_cart(logged_in_page, slug, product_name):
    logged_in_page.locator(f"[data-test='add-to-cart-{slug}']").click()
    expect(logged_in_page.locator("[data-test='shopping-cart-badge']")).to_have_text("1")
    open_cart(logged_in_page)
    expect(logged_in_page.locator(CART_ITEM_NAMES).first).to_have_text(product_name)
