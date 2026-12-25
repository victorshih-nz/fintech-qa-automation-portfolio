from playwright.sync_api import Page, Locator


class CartPage:
    """Page Object for the SauceDemo shopping cart screen."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.cart_items: Locator = page.locator('[data-test="inventory-item"]')
        self.item_prices: Locator = page.locator('[data-test="inventory-item-price"]')
        self.checkout_button: Locator = page.locator('[data-test="checkout"]')

    def get_item_count(self) -> int:
        return self.cart_items.count()

    def get_item_prices(self) -> list[float]:
        return [float(p.replace("$", "").strip()) for p in self.item_prices.all_inner_texts()]

    def proceed_to_checkout(self) -> None:
        self.checkout_button.click()
