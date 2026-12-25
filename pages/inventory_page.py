from playwright.sync_api import Page, Locator


class InventoryPage:
    """Page Object for the SauceDemo product catalog screen."""

    def __init__(self, page: Page) -> None:
        self.page = page
        self.title: Locator = page.locator('[data-test="title"]')
        self.sort_select: Locator = page.locator('[data-test="product-sort-container"]')
        self.item_prices: Locator = page.locator('[data-test="inventory-item-price"]')
        self.cart_badge: Locator = page.locator('[data-test="shopping-cart-badge"]')
        self.cart_link: Locator = page.locator('[data-test="shopping-cart-link"]')

    def sort_by(self, option_value: str) -> None:
        """Select sort option: 'az', 'za', 'lohi', or 'hilo'."""
        self.sort_select.select_option(option_value)

    def get_displayed_prices(self) -> list[float]:
        raw_prices = self.item_prices.all_inner_texts()
        return [float(p.replace("$", "").strip()) for p in raw_prices]

    def add_item_by_slug(self, item_slug: str) -> None:
        self.page.locator(f'[data-test="add-to-cart-{item_slug}"]').click()

    def remove_item_by_slug(self, item_slug: str) -> None:
        self.page.locator(f'[data-test="remove-{item_slug}"]').click()

    def get_cart_badge_count(self) -> int:
        if self.cart_badge.count() == 0:
            return 0
        return int(self.cart_badge.inner_text().strip())

    def open_cart(self) -> None:
        self.cart_link.click()
        self.page.wait_for_url("**/cart.html")
        self.page.locator('[data-test="checkout"]').wait_for(state="visible")
