from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest
from playwright.sync_api import expect

from utils.data import BACKPACK, BIKE_LIGHT, BOLT_TSHIRT, PRODUCTS, TAX_RATE, CheckoutInfo
from utils.helpers import format_price

CENT = Decimal("0.01")


@pytest.mark.negative
@pytest.mark.parametrize(
    ("info", "message"),
    [
        pytest.param(
            CheckoutInfo(first_name=""), "First Name is required", id="missing_first_name"
        ),
        pytest.param(
            CheckoutInfo(last_name=""), "Last Name is required", id="missing_last_name"
        ),
        pytest.param(
            CheckoutInfo(postal_code=""), "Postal Code is required", id="missing_postal_code"
        ),
    ],
)
def test_checkout_requires_complete_customer_details(
    logged_in, cart_page, checkout_info_page, page, narrate, info, message
):
    """TC-CHK-01 | Checkout blocks incomplete customer details"""
    logged_in.add_to_cart(BACKPACK)
    logged_in.header.open_cart()
    cart_page.proceed_to_checkout()

    checkout_info_page.submit_information(info)

    narrate(f"Blocked: {message}", hold=True)
    expect(checkout_info_page.error).to_contain_text(message)
    expect(page).to_have_url(checkout_info_page.url_pattern)


@pytest.mark.smoke
@pytest.mark.e2e
@pytest.mark.showcase
def test_standard_user_completes_a_purchase(
    logged_in,
    cart_page,
    checkout_info_page,
    checkout_overview_page,
    checkout_complete_page,
    inventory_page,
    narrate,
    page,
):
    """TC-CHK-02 | Standard user buys three products end to end"""
    chosen = [BACKPACK, BIKE_LIGHT, BOLT_TSHIRT]
    for name in chosen:
        logged_in.add_to_cart(name)
    expect(logged_in.header.cart_badge).to_have_text(str(len(chosen)))

    logged_in.header.open_cart()
    expect(cart_page.products.names).to_have_text(chosen)
    cart_page.proceed_to_checkout()

    checkout_info_page.submit_information(CheckoutInfo())
    expect(page).to_have_url(checkout_overview_page.url_pattern)
    expect(checkout_overview_page.products.names).to_have_text(chosen)

    # The totals sit at the bottom of the page: scroll there so the viewer can see them.
    checkout_overview_page.show_summary()
    summary = checkout_overview_page.read_summary()
    narrate(
        f"Check: {format_price(summary.subtotal)} items + {format_price(summary.tax)} tax "
        f"= {format_price(summary.total)} total",
        hold=True,
    )
    expected_subtotal = sum(PRODUCTS[name] for name in chosen)
    expected_tax = (expected_subtotal * TAX_RATE).quantize(CENT, rounding=ROUND_HALF_UP)

    assert summary.subtotal == expected_subtotal
    assert abs(summary.tax - expected_tax) <= CENT  # allow one cent of rounding difference
    assert summary.total == summary.subtotal + summary.tax

    checkout_overview_page.finish()
    narrate("Order placed, cart is empty", hold=True)
    expect(page).to_have_url(checkout_complete_page.url_pattern)
    expect(checkout_complete_page.confirmation_header).to_have_text("Thank you for your order!")
    expect(checkout_complete_page.header.cart_badge).to_have_count(0)

    checkout_complete_page.back_to_products()
    narrate("Back on the products page, ready for a new order", hold=True)
    expect(page).to_have_url(inventory_page.url_pattern)
