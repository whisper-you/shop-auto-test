# 电商自动化测试 · 练习项目
被测系统：UI 用 SauceDemo（Swag Labs，公开练习站）；接口用 JSONPlaceholder（公开假 API）。
本地三步：python -m venv .venv && source .venv/bin/activate（Windows: .venv\Scripts\activate）；pip install -r requirements.txt；pytest -m smoke -v（只跑接口冒烟，不用装浏览器）；pytest -m ui -v（先跑 playwright install chromium，再跑 UI 用例）；pytest -v（全量 43 条）。

成果记录表（只填真实数字，简历就抄这里）：
| 日期 | 用例 | 通过 | 耗时 |
| 2026-12-02 | 接口 13 条（JSONPlaceholder） | 13 passed | 8.34s |
| 2026-12-03 | UI 2 条（SauceDemo 登录） | 2 passed | 8.49s |
| 2026-12-06 | Allure 报告：接口 13 条 + UI 2 条 | 15 passed，100% | 11.997s |
| 2026-12-07 | 全量 22 条（接口 14 + UI 8） | 22 passed，100% | 28.59s |
| 2026-12-07 | 接口冒烟 14 条 | 14 passed | 4.60s |
| 2026-12-07 | 全量 34 条（接口 14 + UI 20） | 31 passed + 3 xfailed | 81.48s |
| 2026-12-07 | 全量 37 条（接口 14 + UI 23） | 34 passed + 3 xfailed | 93.41s |
| 2026-12-07 | 全量 37 条（fixture 分层后） | 34 passed + 3 xfailed | 82.33s |
| 2026-12-08 | 全量 43 条（接口 14 + UI 29） | 40 passed + 3 xfailed | 97.57s |
| 2026-12-08 | 全量 43 条（UI 用例改成 POM） | 40 passed + 3 xfailed | 94.00s |
| 2026-12-08 | 全量 43 条（Allure 步骤、标签、失败附件） | 40 passed + 3 xfailed | 107.61s |

当前用例：43 条。接口 14 条（冒烟 14 条）；UI 29 条——登录/会话 7 条、购物车 8 条、商品与排序 8 条、结算 6 条。

UI 用例通过 `pages/` 下的页面对象操作：`LoginPage`、`InventoryPage`、`CartPage`、`CheckoutPage`。选择器和页面动作都在页面对象里，测试文件只写业务步骤和断言；以后站点改版只需要改对应页面对象。

测试设计（测什么、不测什么、优先级与用例设计方法、已知限制）见 [TEST_DESIGN.md](TEST_DESIGN.md)。

3 条 xfailed 是**故意记录演示站已知缺陷**，不是脚本失败：
- `problem_user` / `error_user` 下商品排序不生效（2 条）；
- 空购物车也能一路走到下单成功（1 条）。
它们用 `xfail(strict=True)` 标记：站点哪天修好了，用例会变成 XPASS 并让 CI 变红，提醒我们改成正向断言。另有 1 条用例锁定 `problem_user` 六件商品共用同一张 404 占位图的现状。

失败留证：UI 用例失败时，`test-results/` 会保存整页截图和 Playwright trace（zip），同样的截图和 trace 也会附在 Allure 报告的失败用例里。排查用 `playwright show-trace test-results/<用例名>.zip`，能看到失败那一刻的 DOM 快照、网络请求和每一步操作。

Allure 报告：`pytest --alluredir=allure-results --clean-alluredir -v` 后 `allure serve allure-results`。一定要带 `--clean-alluredir`，否则新结果会追加到旧结果上，报告里会出现重复和过期用例。当前全量应显示 43 test cases（40 passed + 3 skipped，对应 pytest 的 3 条 xfailed）。

报告里现在包含：
- 业务步骤：页面对象用 `@allure.step` 标注，登录、加购、结算等操作按层级展开；
- 分组标签：按 epic（SauceDemo 电商 / JSONPlaceholder API）和 feature（登录与会话、购物车、结算、商品与排序等）归类，并标注 severity；
- 环境信息：pytest 启动时自动生成 `environment.properties`，记录 OS、Python、pytest、Playwright、requests 版本和两个 base URL；
- 失败现场：UI 用例失败时，整页截图和 Playwright trace 直接附在该用例下。

CI（.github/workflows/test.yml）：push、PR、每天 2:00 触发两个 job——api 跑冒烟 14 条，ui 安装 Chromium 后跑 29 条；两个 job 都会上传 allure-results，ui job 另外上传 test-results（失败截图和 trace）。仓库已推到 GitHub，每次 push 自动运行。

历史记录：Muse 于 2026-11-28 验证 pytest -m smoke -v = 12 passed（当时 7 条 posts 接口 + 5 条 comments 接口），用时约 4 秒。Allure 报告于 2026-12-06 在用户本地跑通：Java 21.0.13.1（Temurin）、Scoop、Allure CLI 2.46.2。
