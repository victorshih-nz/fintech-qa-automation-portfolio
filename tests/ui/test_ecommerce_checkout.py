import pytest
from playwright.sync_api import Page, expect

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.mark.ui
@pytest.mark.smoke
def test_valid_standard_user_login(page: Page) -> None:
    """TC-UI-01 (REQ-UI-01): Valid standard_user authenticates and reaches catalog."""
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login("standard_user", "secret_sauce")

    inventory_page = InventoryPage(page)
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(inventory_page.title).to_have_text("Products")


@pytest.mark.ui
@pytest.mark.negative
def test_locked_out_user_cannot_login(page: Page) -> None:
    """TC-UI-02 (REQ-UI-02): Locked-out account is rejected with clear security message."""
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login("locked_out_user", "secret_sauce")

    expect(login_page.error_banner).to_be_visible()
    assert "Sorry, this user has been locked out." in login_page.get_error_message()


@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        ("standard_user", "", "Password is required"),
        ("standard_user", "wrong_password", "Username and password do not match"),
    ],
)
def test_invalid_credentials_rejected(
    page: Page, username: str, password: str, expected_error: str
) -> None:
    """TC-UI-03 (REQ-UI-02): Empty or incorrect credentials are rejected."""
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login(username, password)

    expect(login_page.error_banner).to_be_visible()
    assert expected_error in login_page.get_error_message()


@pytest.mark.ui
def test_sort_products_price_low_to_high(logged_in_page: Page) -> None:
    """TC-UI-04 (REQ-UI-03): Sorting by Price (Low to High) orders prices ascending."""
    inventory_page = InventoryPage(logged_in_page)
    inventory_page.sort_by("lohi")

    prices = inventory_page.get_displayed_prices()
    assert len(prices) > 1, "Expected multiple products in catalog"
    assert prices == sorted(prices), f"Prices not sorted ascending: {prices}"


@pytest.mark.ui
def test_add_and_remove_cart_items(logged_in_page: Page) -> None:
    """TC-UI-05 (REQ-UI-04): Adding and removing items keeps cart badge and cart in sync."""
    inventory_page = InventoryPage(logged_in_page)
    inventory_page.add_item_by_slug("sauce-labs-backpack")
    inventory_page.add_item_by_slug("sauce-labs-bike-light")
    assert inventory_page.get_cart_badge_count() == 2

    inventory_page.remove_item_by_slug("sauce-labs-bike-light")
    assert inventory_page.get_cart_badge_count() == 1

    inventory_page.open_cart()
    cart_page = CartPage(logged_in_page)
    expect(cart_page.cart_items).to_have_count(1)


@pytest.mark.ui
def test_e2e_checkout_financial_calculations(logged_in_page: Page) -> None:
    """TC-UI-06 (REQ-UI-05): Full checkout accurately computes subtotal, 8% tax, and grand total."""
    inventory_page = InventoryPage(logged_in_page)
    inventory_page.add_item_by_slug("sauce-labs-backpack")
    inventory_page.add_item_by_slug("sauce-labs-bolt-t-shirt")
    inventory_page.open_cart()

    cart_page = CartPage(logged_in_page)
    cart_prices = cart_page.get_item_prices()
    expected_subtotal = round(sum(cart_prices), 2)
    expected_tax = round(expected_subtotal * 0.08, 2)
    expected_total = round(expected_subtotal + expected_tax, 2)

    cart_page.proceed_to_checkout()
    checkout_page = CheckoutPage(logged_in_page)
    checkout_page.fill_customer_info("Victor", "Shih", "1051")
    checkout_page.submit_customer_info()

    subtotal, tax, total = checkout_page.get_financial_summary()
    assert subtotal == pytest.approx(expected_subtotal, abs=0.01)
    assert tax == pytest.approx(expected_tax, abs=0.01)
    assert total == pytest.approx(expected_total, abs=0.01)

    checkout_page.complete_order()
    assert checkout_page.get_confirmation_header() == "Thank you for your order!"


@pytest.mark.ui
@pytest.mark.negative
def test_checkout_missing_postal_code_validation(logged_in_page: Page) -> None:
    """TC-UI-07 (REQ-UI-06): Checkout blocks submission when Postal Code is missing."""
    inventory_page = InventoryPage(logged_in_page)
    inventory_page.add_item_by_slug("sauce-labs-backpack")
    inventory_page.open_cart()

    CartPage(logged_in_page).proceed_to_checkout()
    checkout_page = CheckoutPage(logged_in_page)
    checkout_page.fill_customer_info("Victor", "Shih", "")
    checkout_page.submit_customer_info()

    expect(checkout_page.error_banner).to_be_visible()
    assert "Error: Postal Code is required" in checkout_page.get_error_message()
