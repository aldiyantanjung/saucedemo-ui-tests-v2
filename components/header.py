"""Top bar shared by every page after login: cart icon and side menu."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from utils.steps import step


class Header:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.cart_link: Locator = page.get_by_test_id("shopping-cart-link")
        self.cart_badge: Locator = page.get_by_test_id("shopping-cart-badge")
        self.menu_button: Locator = page.get_by_role("button", name="Open Menu")
        self.logout_link: Locator = page.get_by_test_id("logout-sidebar-link")

    @step("Open the cart")
    def open_cart(self) -> None:
        self.cart_link.click()

    @step("Log out from the side menu")
    def logout(self) -> None:
        self.menu_button.click()
        self.logout_link.click()
