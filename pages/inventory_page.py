from __future__ import annotations

from enum import Enum

from playwright.sync_api import Page

from components.product_list import ProductList
from pages.base_page import AuthenticatedPage
from utils.steps import step


class SortOption(Enum):
    NAME_A_Z = ("az", "Name (A to Z)")
    NAME_Z_A = ("za", "Name (Z to A)")
    PRICE_LOW_HIGH = ("lohi", "Price (low to high)")
    PRICE_HIGH_LOW = ("hilo", "Price (high to low)")

    def __init__(self, value: str, label: str) -> None:
        self._value_ = value
        self.label = label


class InventoryPage(AuthenticatedPage):
    path = "/inventory.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.products = ProductList(page)
        self.sort_dropdown = page.get_by_test_id("product-sort-container")

    @step("Sort products by '{option.label}'")
    def sort_by(self, option: SortOption) -> None:
        self.sort_dropdown.select_option(option.value)

    @step("Add '{name}' to the cart")
    def add_to_cart(self, name: str) -> None:
        self.products.card(name).get_by_role("button", name="Add to cart").click()

    @step("Remove '{name}' from the cart")
    def remove_from_cart(self, name: str) -> None:
        self.products.card(name).get_by_role("button", name="Remove").click()
