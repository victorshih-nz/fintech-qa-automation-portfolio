# Playwright & pytest 3 天實戰補強手冊（對應你的 `qa-automation-portfolio`）

這份手冊直接以你本機已經跑通的 **21/21 測試專案**（`d:\projects\JD-CV\qa-automation-portfolio`）為教材，幫你把紐西蘭金融／交易所 QA 面試最常追問的 **6 大核心觀念** 徹底吃透、親手跑過，並整理好 **5 題必考口說答題稿**。

---

## 一、6 大面試核心觀念 × 你的程式碼對照表

### 1. `pytest` 核心四件套（你的專案 4 個都已經實作！）

| 核心機制 | 在你專案的位置 | 你要記住的面試重點 |
|---|---|---|
| **Fixture & Scope** | [tests/conftest.py](tests/conftest.py) 裡的 `logged_in_page` | Fixture 是測試的前置準備與依賴注入。必考 `scope` 差異：<br>- `function`（預設）：每條測試函式都重建一次，最安全、狀態隔離（如 `logged_in_page`）。<br>- `session`：整個測試執行期間只跑一次（適合讀設定檔、建立全域連線或登入取得 `storage_state`）。 |
| **`@pytest.mark.parametrize`** | [tests/ui/test_ecommerce_checkout.py](tests/ui/test_ecommerce_checkout.py) (`test_invalid_credentials_rejected`) & [tests/ui/test_advanced_playwright_lab.py](tests/ui/test_advanced_playwright_lab.py) (`test_order_submit_handles_429_and_500_via_network_mock`) | **資料驅動測試（Data-Driven Testing）**：同一支測試邏輯搭配多組輸入與預期錯誤，避免複製貼上多支重複測試。 |
| **Markers 分層執行** | [pytest.ini](pytest.ini) 定義 `ui` / `api` / `smoke` / `negative` | 發版前快速執行：`pytest -m smoke`；只測負向介面：`pytest -m "api and negative"`。 |
| **Hook (`pytest_runtest_makereport`)** | [tests/conftest.py](tests/conftest.py) | 監聽測試生命週期結果，只要 UI 測試在 `call` 階段失敗，自動抓取 `page.screenshot(full_page=True)` 存到 `reports/screenshots/` 方便 CI 排錯。 |

---

### 2. Playwright 為什麼比 Selenium 穩？（Auto-waiting + Web-First Assertions）

1. **鐵律：絕不寫死 `time.sleep()`**（既拖慢速度，在 CI 機器變慢時依然會失敗）。
2. **Web-First Assertions**：使用 `expect(locator).to_be_visible()`、`expect(page).to_have_url(...)`——它們內建自動輪詢重試直到超時，遠比 `assert locator.is_visible()`（只檢查一瞬間）穩定。
3. **定位器優先級（Resilient Locators）**：
   - 第一優先：`get_by_role()`、`get_by_test_id()`、`get_by_label()`（最貼近無障礙與業務語意，不受 CSS 改版影響）。
   - 專案既有元素：`[data-test="..."]`（如 [pages/login_page.py](pages/login_page.py)）。
   - 最後不得已才用：XPath / 脆弱 CSS class。

---

### 3. Page Object Model（POM）分層原則

- **結構**：頁面定位與操作封裝在 [pages/](pages/)（`LoginPage`、`InventoryPage`、`CartPage`、`CheckoutPage`）；商業流程驗證與斷言（`expect` / `assert`）留在 [tests/ui/](tests/ui/)。
- **面試一句話**：*"If a developer changes a button selector, I update one line in the Page Object instead of touching dozens of test files."*

---

### 4. 網路攔截與異常 Mock（`page.route()`）— 金融／交易所 QA 必考

- **實作位置**：[tests/ui/test_advanced_playwright_lab.py](tests/ui/test_advanced_playwright_lab.py) 的 `test_order_submit_handles_429_and_500_via_network_mock`。
- **原理**：用 `page.route("**/api/v1/orders", handle_order_route)` 在瀏覽器網路層攔截請求並用 `route.fulfill(status=429, ...)` 直接回傳偽造的限頻或 500 錯誤，**不用真的打爆測試環境**，就能驗證前端是否顯示正確提示且把按鈕鎖住防止重複下單（`assert order_attempts == 1`）。

---

### 5. 登入態複用（`storage_state`）與並行加速（`pytest-xdist`）

- **實作位置**：[tests/ui/test_advanced_playwright_lab.py](tests/ui/test_advanced_playwright_lab.py) 的 `test_storage_state_reuses_authenticated_session`。
- **原理**：Context 1 登入一次後呼叫 `context.storage_state(path=...)` 存下 Cookie / LocalStorage，Context 2 直接帶入 `browser.new_context(storage_state=...)` 開啟 `/inventory.html`，**完全跳過 UI 登入表單**。
- **並行執行**：已安裝 `pytest-xdist`，下 `pytest -n auto` 即可開多進程同時跑 21 個測試。

---

### 6. 失敗除錯神器（Trace Viewer）與 API+UI 混合測試

- **Trace Viewer**：加上 `--tracing retain-on-failure`（只保留失敗案例的追蹤檔，節省 CI 空間），失敗時自動在 `test-results/` 產生 `trace.zip`，用 `playwright show-trace <path-to-trace.zip>` 可逐幀重播當時的 DOM 快照、Network 封包與 Console 錯誤。
- **API + UI 混合測試**：見 [tests/ui/test_advanced_playwright_lab.py](tests/ui/test_advanced_playwright_lab.py) 的 `test_api_to_ui_fx_rate_consistency`——先用 `requests` 打真實 NZD→USD 匯率 API 取得即時匯率，再驗證前端頁面渲染出來的報價與後端完全一致。

---

## 二、3 天快速補強動手路線（PowerShell 指令直接複製）

先進入專案並啟動虛擬環境：
```powershell
cd d:\projects\JD-CV\qa-automation-portfolio
.\.venv\Scripts\Activate.ps1
```

### Day 1：跑通專案 & 看懂每一層程式碼（約 60 分鐘）
1. **執行完整測試 & 練習 Marker 分層**：
   ```powershell
   pytest -v
   pytest -m smoke
   pytest -m "api and negative"
   ```
2. **逐行閱讀順序（建議照這個順序看）**：
   - `pytest.ini` → 看懂 `pythonpath`、`addopts`（自動產出 `reports/test_report.html`）與 Markers。
   - `tests/conftest.py` → 看懂 `logged_in_page` Fixture 與失敗截圖 Hook。
   - `pages/login_page.py` & `pages/inventory_page.py` → 看懂 POM 與你親手加的 `wait_for_url("**/cart.html")`。
   - `tests/ui/test_ecommerce_checkout.py` → 看懂 `@pytest.mark.parametrize` 與 8% 稅額精算斷言。
   - `tests/api/test_fx_rates_api.py` → 看懂 `jsonschema` 契約驗證、線性換算與負向 4xx 測試。

---

### Day 2：親手跑 `page.route()`、並行 `xdist` 與 Trace Viewer 實戰（約 60 分鐘）
1. **單獨跑進階實驗室 & 並行加速**：
   ```powershell
   pytest tests/ui/test_advanced_playwright_lab.py -v
   pytest -n auto --tracing retain-on-failure
   ```
2. **親手體驗一次 Trace Viewer（必做！）**：
   - 打開 `tests/ui/test_advanced_playwright_lab.py`，暫時把 `assert order_attempts == 1` 改成 `assert order_attempts == 99`（製造一次假失敗）。
   - 執行：
     ```powershell
     pytest tests/ui/test_advanced_playwright_lab.py -k "429" --tracing retain-on-failure
     ```
   - 找到 `test-results/` 底下剛產生的 `trace.zip`，執行：
     ```powershell
     playwright show-trace test-results\<資料夾名稱>\trace.zip
     ```
   - 觀察裡面的 **Actions Timeline、Before/After DOM 快照、Network 429 攔截封包**。
   - **記得把 `assert order_attempts == 99` 改回 `1`**，再跑一次 `pytest -v` 確認恢復全綠！

---

### Day 3：練熟 5 題面試高頻問答（中英對照口說練習）

#### Q1. 為什麼用 Page Object Model（POM）？
- **English:** *"POM decouples page locators and user actions in `pages/` from test assertions in `tests/`. That keeps test cases readable like business workflows, and when the UI changes, I update one selector in the Page Object instead of fixing dozens of test files."*
- **中文：** POM 把定位與操作跟測試斷言解耦，測試像業務流程般好讀，前端改版只需改 Page Object 一處。

#### Q2. 如何解決 Playwright Flaky Tests（時好時壞的測試）？
- **English:** *"I never use `time.sleep()`. I rely on Playwright's auto-waiting, web-first assertions like `expect().to_be_visible()`, and explicit navigation waits—for example, I fixed a real cart race condition by adding `wait_for_url('**/cart.html')` in my Page Object. I also prefer `data-test` or ARIA role locators, isolate test state, and enable `--tracing retain-on-failure` plus failure screenshots."*
- **中文：** 禁用 `sleep()`，用內建自動等待、`expect()` 斷言與 `wait_for_url`（舉親手修過的購物車競爭案例）、穩定定位器、狀態隔離，並開 Trace 與失敗截圖。

#### Q3. 解釋 `pytest` Fixture 的 `function` 和 `session` Scope 差異？
- **English:** *"A `function`-scoped fixture runs fresh before every test function, guaranteeing strict isolation—like my `logged_in_page` fixture. A `session`-scoped fixture runs only once per test run, which is ideal for expensive one-time setup such as reading config or logging in once to save `storage_state` for reuse across browser contexts."*
- **中文：** `function` 每條測試重建確保隔離；`session` 整輪只跑一次，適合讀設定或登入一次存 `storage_state` 給後續複用。

#### Q4. 如何測試後端回傳 429 限頻或 500 錯誤時，前端不會重複下單？
- **English:** *"Instead of overloading a shared test environment, I use `page.route()` in Playwright to intercept the order endpoint and fulfill a mocked `429` or `500` JSON response. Then I assert that the UI displays the alert banner, disables the submit button to prevent duplicate orders, and records only a single request attempt."*
- **中文：** 用 `page.route()` 攔截下單 API 並偽造 429/500 回應，驗證前端正確彈出警示、鎖住按鈕防重複點擊，且實際只送出 1 次請求。

#### Q5. 你的測試怎麼整合進 CI/CD？失敗時怎麼除錯？
- **English:** *"In `.github/workflows/qa-ci.yml`, GitHub Actions runs on every push, pull request, and weekly schedule. It installs dependencies and Chromium, runs `pytest` across both UI and API suites, and always uploads `reports/test_report.html` plus failure screenshots—and locally or in CI we can attach `--tracing retain-on-failure` so engineers can inspect exact DOM and network state in Trace Viewer."*
- **中文：** 在 GitHub Actions 每次 Push/PR/排程自動跑全套 UI 與 API 測試，無論成功或失敗都上傳獨立 HTML 報告與截圖（亦可搭 Trace Viewer 追查 DOM 與封包）。
