import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


@pytest.fixture(scope="session")
def api():
    s = requests.Session()
    s.headers["Accept"] = "application/json"
    yield s
    s.close()


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """把每条用例的结果挂到 item 上，fixture 收尾时才知道有没有失败。"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)


@pytest.fixture
def page(request):
    """每条用例一个新浏览器；失败时把整页截图和 trace 落到 test-results/。"""
    from pathlib import Path
    from playwright.sync_api import sync_playwright

    out_dir = Path("test-results")
    out_dir.mkdir(exist_ok=True)
    safe_name = (
        request.node.nodeid
        .replace("::", "-")
        .replace("/", "-")
        .replace("\\", "-")
        .replace("[", "_")
        .replace("]", "")
        .replace(" ", "_")
    )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        pg = context.new_page()
        yield pg

        rep = getattr(request.node, "rep_call", None)
        if rep is not None and rep.failed:
            try:
                pg.screenshot(path=str(out_dir / f"{safe_name}.png"), full_page=True)
            except Exception:
                pass
            context.tracing.stop(path=str(out_dir / f"{safe_name}.zip"))
        else:
            context.tracing.stop()
        browser.close()


@pytest.fixture
def logged_in_page(page):
    from pages.login_page import LoginPage

    login = LoginPage(page)
    login.login("standard_user", "secret_sauce")
    login.expect_success()
    return page
