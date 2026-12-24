from __future__ import annotations

from playwright.sync_api import Page

from components.product_list import ProductList
from pages.base_page import AuthenticatedPage
from utils.steps import step


class CartPage(AuthenticatedPage):
    path = "/cart.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.products = ProductList(page)
        self.checkout_button = page.get_by_test_id("checkout")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")

    @step("Remove '{name}' from the cart page")
    def remove(self, name: str) -> None:
        self.products.card(name).get_by_role("button", name="Remove").click()

    @step("Proceed to checkout")
    def proceed_to_checkout(self) -> None:
        self.checkout_button.click()
