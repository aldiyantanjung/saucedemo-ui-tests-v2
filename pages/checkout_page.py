"""The three checkout screens: information, overview and complete."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from playwright.sync_api import Page

from components.product_list import ProductList
from pages.base_page import AuthenticatedPage
from utils.data import CheckoutInfo
from utils.helpers import parse_price
from utils.steps import step


@dataclass(frozen=True)
class OrderSummary:
    subtotal: Decimal
    tax: Decimal
    total: Decimal


class CheckoutInformationPage(AuthenticatedPage):
    path = "/checkout-step-one.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.first_name_input = page.get_by_test_id("firstName")
        self.last_name_input = page.get_by_test_id("lastName")
        self.postal_code_input = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.error = page.get_by_test_id("error")

    @step("Enter customer details and continue")
    def submit_information(self, info: CheckoutInfo) -> None:
        self.first_name_input.fill(info.first_name)
        self.last_name_input.fill(info.last_name)
        self.postal_code_input.fill(info.postal_code)
        self.continue_button.click()


class CheckoutOverviewPage(AuthenticatedPage):
    path = "/checkout-step-two.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.products = ProductList(page)
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")

    @step("Look at the order summary")
    def show_summary(self) -> None:
        self.total_label.scroll_into_view_if_needed()

    def read_summary(self) -> OrderSummary:
        return OrderSummary(
            subtotal=parse_price(self.subtotal_label.inner_text()),
            tax=parse_price(self.tax_label.inner_text()),
            total=parse_price(self.total_label.inner_text()),
        )

    @step("Finish the order")
    def finish(self) -> None:
        self.finish_button.click()


class CheckoutCompletePage(AuthenticatedPage):
    path = "/checkout-complete.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.confirmation_header = page.get_by_test_id("complete-header")
        self.back_to_products_button = page.get_by_test_id("back-to-products")

    @step("Go back to the products page")
    def back_to_products(self) -> None:
        self.back_to_products_button.click()
