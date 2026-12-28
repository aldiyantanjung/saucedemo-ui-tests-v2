from __future__ import annotations

import pytest
from playwright.sync_api import expect

from utils.data import BACKPACK, BIKE_LIGHT, PRODUCTS
from utils.helpers import format_price


@pytest.mark.smoke
def test_cart_lists_the_selected_products(logged_in, cart_page, narrate):
    """TC-CART-01 | Cart shows the selected products with correct prices"""
    selected = [BACKPACK, BIKE_LIGHT]
    for name in selected:
        logged_in.add_to_cart(name)

    logged_in.header.open_cart()

    narrate(f"Cart has the {len(selected)} selected products with the right prices", hold=True)
    expect(cart_page.products.names).to_have_text(selected)
    expect(cart_page.products.prices).to_have_text(
        [format_price(PRODUCTS[name]) for name in selected]
    )


def test_removing_a_product_empties_the_cart(logged_in, cart_page, narrate):
    """TC-CART-02 | A product can be removed from the cart page"""
    logged_in.add_to_cart(BACKPACK)
    logged_in.header.open_cart()
    expect(cart_page.products.items).to_have_count(1)

    cart_page.remove(BACKPACK)

    narrate("Cart is empty and the badge is gone", hold=True)
    expect(cart_page.products.items).to_have_count(0)
    expect(cart_page.header.cart_badge).to_have_count(0)
