"""The product rows that appear on the inventory, cart and checkout overview pages."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page


class ProductList:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.items: Locator = page.get_by_test_id("inventory-item")
        self.names: Locator = page.get_by_test_id("inventory-item-name")
        self.prices: Locator = page.get_by_test_id("inventory-item-price")
        self.images: Locator = self.items.locator("img")

    def card(self, name: str) -> Locator:
        """Return the single row whose product name matches exactly."""
        exact_name = re.compile(rf"^{re.escape(name)}$")
        return self.items.filter(has=self.names.filter(has_text=exact_name))
