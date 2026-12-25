import json
import pytest
import requests
from playwright.sync_api import Browser, Page, Route, expect

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.parametrize(
    "status_code,error_code,expected_banner",
    [
        (429, "RATE_LIMIT_EXCEEDED", "Too many requests (429). Please wait before retrying."),
        (500, "INTERNAL_SERVER_ERROR", "Order service unavailable (500). No order was placed."),
    ],
)
def test_order_submit_handles_429_and_500_via_network_mock(
    page: Page, status_code: int, error_code: str, expected_banner: str
) -> None:
    """Lab 1 (page.route): Mock 429 rate-limit & 500 errors and verify UI prevents duplicate submits."""
    order_attempts = 0

    def handle_order_route(route: Route) -> None:
        nonlocal order_attempts
        order_attempts += 1
        route.fulfill(
            status=status_code,
            headers={
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            body=json.dumps({"error": error_code, "message": expected_banner}),
        )

    page.route("**/api/v1/orders", handle_order_route)
    page.set_content(
        """
        <html>
          <body>
            <button id="submit-order" type="button">Place FX Order</button>
            <div id="order-alert" role="alert" style="display:none;"></div>
            <script>
              const btn = document.getElementById("submit-order");
              const alertBox = document.getElementById("order-alert");
              btn.addEventListener("click", async () => {
                btn.disabled = true;
                try {
                  const res = await fetch("https://mock-exchange.local/api/v1/orders", { method: "POST" });
                  const data = await res.json();
                  if (!res.ok) {
                    alertBox.textContent = data.message;
                    alertBox.style.display = "block";
                  }
                } finally {
                  // Keep disabled on 429/500 to simulate idempotency cooldown guard
                }
              });
            </script>
          </body>
        </html>
        """
    )

    submit_btn = page.get_by_role("button", name="Place FX Order")
    submit_btn.click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_have_text(expected_banner)
    expect(submit_btn).to_be_disabled()
    assert order_attempts == 1


@pytest.mark.ui
def test_storage_state_reuses_authenticated_session(
    browser: Browser, tmp_path_factory: pytest.TempPathFactory
) -> None:
    """Lab 2 (storage_state): Log in once, save cookies/storage, and skip UI login in new context."""
    auth_file = tmp_path_factory.mktemp("auth") / "saucedemo_auth.json"

    # Context 1: Perform UI login once and persist storage_state
    setup_context = browser.new_context()
    setup_page = setup_context.new_page()
    login_page = LoginPage(setup_page)
    login_page.goto()
    login_page.login("standard_user", "secret_sauce")
    setup_page.wait_for_url("**/inventory.html")
    setup_context.storage_state(path=str(auth_file))
    setup_context.close()

    # Context 2: Reuse saved storage_state to open inventory directly without login
    reused_context = browser.new_context(storage_state=str(auth_file))
    reused_page = reused_context.new_page()
    reused_page.goto("https://www.saucedemo.com/inventory.html", wait_until="domcontentloaded")

    inventory_page = InventoryPage(reused_page)
    expect(reused_page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(inventory_page.title).to_have_text("Products")
    reused_context.close()


@pytest.mark.ui
@pytest.mark.api
def test_api_to_ui_fx_rate_consistency(page: Page) -> None:
    """Lab 3 (API + UI Hybrid): Fetch live NZD->USD rate via API and verify UI renders exact rate."""
    resp = requests.get(
        "https://api.frankfurter.dev/v1/latest",
        params={"base": "NZD", "symbols": "USD"},
        timeout=10,
    )
    assert resp.status_code == 200
    live_usd_rate = resp.json()["rates"]["USD"]

    page.route(
        "**/api/v1/quote/nzd-usd",
        lambda route: route.fulfill(
            status=200,
            headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            body=json.dumps({"pair": "NZD/USD", "rate": live_usd_rate}),
        ),
    )
    page.set_content(
        """
        <html>
          <body>
            <span data-testid="fx-quote">Loading...</span>
            <script>
              fetch("https://mock-exchange.local/api/v1/quote/nzd-usd")
                .then(r => r.json())
                .then(d => {
                  document.querySelector('[data-testid="fx-quote"]').textContent = `${d.pair}: ${d.rate}`;
                });
            </script>
          </body>
        </html>
        """
    )

    quote_badge = page.get_by_test_id("fx-quote")
    expect(quote_badge).to_have_text(f"NZD/USD: {live_usd_rate}")
