import pytest
from playwright.sync_api import Page

PORTFOLIO_URL = "https://victorshih-lab.trade/"


@pytest.mark.ui
@pytest.mark.smoke
def test_portfolio_homepage_loads_cleanly(page: Page) -> None:
    """TC-PORT-01 (REQ-PORT-01): Live portfolio loads with HTTP 200 and zero uncaught JS errors."""
    page_errors: list[str] = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))

    response = page.goto(PORTFOLIO_URL, wait_until="domcontentloaded", timeout=15000)
    assert response is not None, "Expected an HTTP response from portfolio URL"
    assert response.status == 200, f"Expected HTTP 200, got {response.status}"
    assert page.title().strip() != "", "Page title should not be empty"
    assert page.locator("body").inner_text().strip() != "", "Page body should not be empty"
    assert page_errors == [], f"Uncaught page errors detected: {page_errors}"


@pytest.mark.ui
@pytest.mark.smoke
def test_portfolio_links_integrity(page: Page) -> None:
    """TC-PORT-02 (REQ-PORT-02): Visible links on portfolio have valid non-empty href values."""
    page.goto(PORTFOLIO_URL, wait_until="domcontentloaded", timeout=15000)
    hrefs = page.eval_on_selector_all(
        "a[href]",
        "els => els.map(e => (e.getAttribute('href') || '').trim())",
    )

    assert len(hrefs) > 0, "Expected at least one link on portfolio homepage"
    invalid_hrefs = [h for h in hrefs if h == "" or h.lower().startswith("javascript:")]
    assert invalid_hrefs == [], f"Invalid href attributes found: {invalid_hrefs}"
