# 测试设计文档 · shop-auto-test

README 记录「跑什么、怎么跑、结果多少」，本文记录「为什么是这些用例、为什么不测别的、优先级怎么排、什么算通过」。面试里被问「为什么只有 43 条」时，答案在这里。

## 1. 被测系统与测试目标

- UI：SauceDemo（https://www.saucedemo.com），演示电商站，覆盖登录、商品列表、购物车、结算。
- 接口：JSONPlaceholder（https://jsonplaceholder.typicode.com），公开假 API，无鉴权、以只读为主。

测试目标，按重要性排序：

1. 保证核心购物链路（登录 → 浏览/排序 → 加购 → 结算 → 下单成功）在回归中不被破坏；
2. 验证关键业务规则：结算金额 = 小计 + 8% 税，购物车状态跨页面与刷新保持；
3. 验证关键负向：登录失败、未登录访问受保护页、结算必填校验；
4. 用可执行用例记录演示站已知缺陷，作为缺陷现状的「活文档」。

明确不测（及原因）：

- 真实支付与订单履约——演示站不提供；
- 接口鉴权与写状态——JSONPlaceholder 无鉴权、写操作是假的；
- 性能、安全、多浏览器矩阵、移动端——超出本项目「练基本功」的目标（见第 11 节）。

## 2. 风险与优先级

| 功能 | 风险 | 优先级 | 依据 |
|---|---|---|---|
| 登录与会话 | 入口不可用则全站不可用；会话状态错乱 | CRITICAL | 所有流程的前置条件 |
| 结算 | 金额算错、必填校验失效直接影响交易 | CRITICAL | 钱和合规，错不起 |
| 购物车 | 增删数量错、跨页/刷新后状态丢失 | NORMAL | 问题定位成本高，但业务损失小于结算 |
| 商品与排序 | 排序不生效、展示错乱 | NORMAL | 体验问题，不阻断交易 |

优先级用 Allure severity 表达，过滤和汇报都按这个口径。

## 3. 测试策略

- **分层**：UI 29 条是主战场（E2E 走真实浏览器），API 14 条只做冒烟与契约基线。理由：SauceDemo 的业务价值在浏览器交互；JSONPlaceholder 无鉴权、无状态，接口侧挖不深，只适合承担「十秒级快速反馈」。
- **反馈速度**：API 全部带 `smoke` 标记，每次 push 必跑；UI 全量在 CI 的 ui job 和本地刻意验证时跑。
- **正负配比**：正向覆盖主流程；负向聚焦「进不去、算不对、拦不住」三类。
- **不追求数量**：练习站的 UI 动作模式有限，继续加用例只会重复，收益低于把已有用例讲透。

## 4. 用例设计方法（对应到具体用例）

- **等价类**：登录输入分四类——合法、错误密码、空用户名、空密码（`test_login_rejects_invalid_input` 参数化 3 组，另加锁定账号 `test_locked_out_user_sees_error`）。
- **边界值**：空购物车结算（`test_empty_cart_cannot_checkout`）；结算三个必填字段逐个缺失（`test_checkout_requires_all_fields` 3 组）；清空最后一件商品后角标消失（`test_removing_all_items_empties_cart`）。
- **状态转换**：登录 → 登出（`test_logout_returns_to_login`）；未登录访问受保护页（`test_inventory_requires_login`）；刷新后购物车仍在（localStorage，`test_cart_survives_reload`）。
- **数据驱动 / 参数化**：排序四个方向固定顺序断言；缺陷用户参数化；结算缺字段参数化；单件加购参数化。
- **计算校验**：断言「小计、税、总价」三者关系，而不是抄死一个总价（`test_checkout_tax_and_total_match_subtotal`：39.98 + 3.20 = 43.18）。
- **同价稳定性**：两件 $15.99 的商品在升序、降序下都按名称排序（`test_price_ties_keep_name_order`），避免只测「价格有序」而漏掉平局规则。
- **表征测试（characterization）**：`problem_user` 六件商品共用同一张 404 占位图（`test_problem_user_products_share_the_same_broken_image`）——记录现状，不是断言期望。

## 5. 覆盖矩阵

| Feature | 用例数 | 关键用例 |
|---|---|---|
| 登录与会话 | 7 | 合法登录、锁定账号、三类无效输入、未登录访问、登出 |
| 商品与排序 | 8（含 2 xfail） | 四向排序、价格平局、缺陷用户排序、共用坏图表征 |
| 购物车 | 8 | 单件/多件加购、移除、清空、继续购物、刷新保持 |
| 结算 | 6（含 1 xfail） | 三字段必填、下单成功、金额关系、空车结算 |
| 接口 Posts | 7 | 字段契约、404、按 userId 过滤、100 条列表 |
| 接口 Comments | 5 | 文章评论归属、字段契约、每篇 5 条（参数化） |
| 接口 Users / 创建 | 2 | 用户 404、创建返回 201 与新 id |

合计 43 条（UI 29 + 接口 14）。

## 6. 测试数据与环境设计

- **账号**：演示站固定账号 `standard_user`、`locked_out_user`、`problem_user`、`error_user`。
- **数据**：商品价格与名称是站点固定数据，断言精确值；两件 $15.99 的商品专门用于平局验证。
- **浏览器**：session 级启动一次 Chromium，每条用例独立 context + page，cookie/localStorage 不串扰；失败截图和 trace 附 Allure。
- **环境**：base URL 固定。演示站没有第二套环境，强行做多环境参数化只是形式主义，因此不做。

## 7. 稳定性设计（项目里真实踩过的坑）

- **等待策略**：一律用 Playwright web-first 断言（`expect` 自动重试），不用 `sleep`。
- **购物车页竞态**：点击购物车后列表 DOM 会短暂保留旧节点，先等 `[data-test='cart-list']` 可见，再在列表内取商品名，否则会读到上一个页面的残留。
- **惰性定位器**：POM 里存 `locator` 而不是元素句柄，导航、刷新后依然有效。
- **失败取证位置**：截图和 trace 必须在 `pytest_runtest_makereport` 的 call 阶段抓，此时页面还开着、Allure 用例上下文也还在；放到 fixture teardown 会挂到 fixture 节点上，用例结果里看不到附件。这是开发中实际踩到并修复的问题。
- **会话复用**：浏览器会话级复用省启动开销；登录态按 context 隔离，避免用例互相污染。

## 8. 缺陷记录策略

- 已确认的站点缺陷用 `xfail(strict=True)`，`reason` 必须同时写「实际行为」和「正确行为」。站点修复后用例 XPASS，strict 模式让 CI 变红，强制改成正向断言。当前 3 条：
  1. `problem_user` 下排序不生效；
  2. `error_user` 下排序不生效；
  3. 空购物车也能一路下单成功。
- **表征测试不等于缺陷断言**：共用 404 图那条不标 xfail，因为它锁定的是现状；站点修复时它会失败，提醒更新断言。
- 不允许没有 reason 的 skip/xfail；每条已知缺陷都要能在报告里被非测试人员看懂。

## 9. 通过准则与指标

- 全量 43 条：40 passed + 3 xfailed，0 failed、0 error；
- CI 两个 job（api smoke 14 条、ui 29 条）均为绿；
- 本地全量耗时约 107 秒，记录在 README 成果表里，作为回归成本基线。

## 10. 已知限制与演进方向

- 演示站业务简单：无并发、无库存、无真实支付；
- 未覆盖多浏览器、移动端、性能、可访问性；
- 接口侧受限于 JSONPlaceholder，鉴权与写状态放到了同级的 booker-auto-test / dummyjson-auto-test 里练；
- 可演进：用例数据外置 YAML、多环境参数化、`pytest-xdist` 并行（需要按 worker 隔离 browser fixture）、失败自动重跑与 flaky 标注。
