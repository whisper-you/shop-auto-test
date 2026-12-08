import platform
from importlib.metadata import version
from pathlib import Path

import allure
import pytest
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def pytest_sessionstart(session):
    """有 --alluredir 时，顺手写入报告的环境信息。"""
    allure_dir = getattr(session.config.option, "allure_report_dir", None)
    if not allure_dir:
        return

    out_dir = Path(allure_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"OS={platform.platform()}",
        f"Python={platform.python_version()}",
        f"pytest={version('pytest')}",
        f"playwright={version('playwright')}",
        f"requests={version('requests')}",
        "UI_BASE_URL=https://www.saucedemo.com/",
        f"API_BASE_URL={BASE_URL}",
    ]
    (out_dir / "environment.properties").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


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
    """把每条用例的结果挂到 item 上，并在失败当场留证。"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)

    if rep.when == "call" and rep.failed:
        evidence = getattr(item, "_evidence", None)
        if evidence:
            _save_failure_evidence(item, *evidence)


def _save_failure_evidence(item, pg, context, safe_name):
    """失败当场截图并存 trace：此时页面还开着，Allure 的用例上下文也还在。"""
    out_dir = Path("test-results")
    out_dir.mkdir(exist_ok=True)

    try:
        shot = pg.screenshot(path=str(out_dir / f"{safe_name}.png"), full_page=True)
        allure.attach(shot, name="失败截图", attachment_type=allure.attachment_type.PNG)
    except Exception:
        pass

    try:
        trace_path = out_dir / f"{safe_name}.zip"
        context.tracing.stop(path=str(trace_path))
        item._trace_saved = True
        if trace_path.exists():
            allure.attach.file(
                str(trace_path),
                name="Playwright trace",
                attachment_type=allure.attachment_type.ZIP,
            )
    except Exception:
        pass


@pytest.fixture(scope="session")
def browser():
    """整个测试会话只启动一次 Chromium，省掉每条用例的浏览器启动开销。"""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def page(request, browser):
    """每条用例一个独立 context；失败时把整页截图和 trace 落到 test-results/，并附进 Allure。"""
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

    context = browser.new_context()
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    pg = context.new_page()
    request.node._evidence = (pg, context, safe_name)
    yield pg

    if not getattr(request.node, "_trace_saved", False):
        context.tracing.stop()
    context.close()


@pytest.fixture
def logged_in_page(page):
    from pages.login_page import LoginPage

    login = LoginPage(page)
    login.login("standard_user", "secret_sauce")
    login.expect_success()
    return page
