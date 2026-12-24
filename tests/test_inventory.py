from __future__ import annotations

import pytest
from playwright.sync_api import expect

from pages.inventory_page import SortOption
from utils.data import BACKPACK, BIKE_LIGHT, PRODUCTS, PROBLEM_USER, STANDARD_USER
from utils.helpers import format_price


@pytest.mark.smoke
def test_inventory_lists_all_products(logged_in, narrate):
    """TC-INV-01 | Inventory shows every product with its name and price"""
    products = logged_in.products

    narrate(f"All {len(PRODUCTS)} products are listed with the right names and prices", hold=True)
    expect(products.items).to_have_count(len(PRODUCTS))
    expect(products.names).to_have_text(list(PRODUCTS))
    expect(products.prices).to_have_text([format_price(price) for price in PRODUCTS.values()])


def test_sort_products_by_name_z_to_a(logged_in, narrate):
    """TC-INV-02 | Products can be sorted by name from Z to A"""
    logged_in.sort_by(SortOption.NAME_Z_A)

    narrate("Names are now sorted Z to A", hold=True)
    expect(logged_in.products.names).to_have_text(sorted(PRODUCTS, reverse=True))


@pytest.mark.showcase
def test_sort_products_by_price_low_to_high(logged_in, narrate):
    """TC-INV-03 | Products can be sorted by price from low to high"""
    logged_in.sort_by(SortOption.PRICE_LOW_HIGH)

    narrate("Prices are now sorted from low to high", hold=True)
    expected = [format_price(price) for price in sorted(PRODUCTS.values())]
    expect(logged_in.products.prices).to_have_text(expected)


@pytest.mark.showcase
def test_cart_badge_tracks_added_and_removed_products(logged_in, narrate):
    """TC-INV-04 | Cart badge follows every add and remove action"""
    badge = logged_in.header.cart_badge

    logged_in.add_to_cart(BACKPACK)
    expect(badge).to_have_text("1")

    logged_in.add_to_cart(BIKE_LIGHT)
    expect(badge).to_have_text("2")

    logged_in.remove_from_cart(BACKPACK)
    expect(badge).to_have_text("1")

    logged_in.remove_from_cart(BIKE_LIGHT)
    narrate("Cart is empty, so the red badge is gone", hold=True)
    expect(badge).to_have_count(0)


@pytest.mark.parametrize(
    ("user", "note"),
    [
        pytest.param(
            STANDARD_USER,
            "Every product has its own image",
            id="standard_user",
        ),
        pytest.param(
            PROBLEM_USER,
            "Bug: this user sees the same image on every product. "
            "The test is marked xfail because the bug is known",
            marks=[
                pytest.mark.showcase,
                pytest.mark.xfail(
                    reason="Known defect: problem_user sees the same image for every product",
                    strict=False,
                ),
            ],
            id="problem_user",
        ),
    ],
)
def test_every_product_has_its_own_image(login_page, inventory_page, narrate, user, note):
    """TC-INV-05 | Each product shows a distinct image (known defect for problem_user)"""
    login_page.open()
    login_page.login_as(user)
    expect(inventory_page.products.items).to_have_count(len(PRODUCTS))

    narrate(note, hold=True)
    sources = [image.get_attribute("src") for image in inventory_page.products.images.all()]
    assert len(set(sources)) == len(sources), f"Duplicate product images: {sources}"
