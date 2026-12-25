import re
from playwright.sync_api import Page, Locator


class CheckoutPage:
    """Page Object for SauceDemo Checkout Step One, Overview, and Confirmation."""

    def __init__(self, page: Page) -> None:
        self.page = page
        # Step One
        self.first_name_input: Locator = page.locator('[data-test="firstName"]')
        self.last_name_input: Locator = page.locator('[data-test="lastName"]')
        self.postal_code_input: Locator = page.locator('[data-test="postalCode"]')
        self.continue_button: Locator = page.locator('[data-test="continue"]')
        self.error_banner: Locator = page.locator('[data-test="error"]')
        # Step Two (Overview)
        self.subtotal_label: Locator = page.locator('[data-test="subtotal-label"]')
        self.tax_label: Locator = page.locator('[data-test="tax-label"]')
        self.total_label: Locator = page.locator('[data-test="total-label"]')
        self.finish_button: Locator = page.locator('[data-test="finish"]')
        # Complete
        self.complete_header: Locator = page.locator('[data-test="complete-header"]')

    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.postal_code_input.fill(postal_code)

    def submit_customer_info(self) -> None:
        self.continue_button.click()

    def get_error_message(self) -> str:
        return self.error_banner.inner_text().strip()

    @staticmethod
    def _extract_amount(label_text: str) -> float:
        match = re.search(r"\$([0-9]+(?:\.[0-9]+)?)", label_text)
        if not match:
            raise ValueError(f"Could not parse currency amount from: {label_text!r}")
        return float(match.group(1))

    def get_financial_summary(self) -> tuple[float, float, float]:
        subtotal = self._extract_amount(self.subtotal_label.inner_text())
        tax = self._extract_amount(self.tax_label.inner_text())
        total = self._extract_amount(self.total_label.inner_text())
        return subtotal, tax, total

    def complete_order(self) -> None:
        self.finish_button.click()

    def get_confirmation_header(self) -> str:
        return self.complete_header.inner_text().strip()
