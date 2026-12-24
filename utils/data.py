"""Static test data: users, product catalog and checkout details."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

PASSWORD = "secret_sauce"


@dataclass(frozen=True)
class User:
    username: str
    password: str = PASSWORD


STANDARD_USER = User("standard_user")
LOCKED_OUT_USER = User("locked_out_user")
PROBLEM_USER = User("problem_user")
PERFORMANCE_GLITCH_USER = User("performance_glitch_user")


@dataclass(frozen=True)
class CheckoutInfo:
    first_name: str = "Aldi"
    last_name: str = "Tanjung"
    postal_code: str = "12345"


BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
BOLT_TSHIRT = "Sauce Labs Bolt T-Shirt"
FLEECE_JACKET = "Sauce Labs Fleece Jacket"
ONESIE = "Sauce Labs Onesie"
RED_TSHIRT = "Test.allTheThings() T-Shirt (Red)"

# Listed in the default sort order of the inventory page (name A to Z).
PRODUCTS: dict[str, Decimal] = {
    BACKPACK: Decimal("29.99"),
    BIKE_LIGHT: Decimal("9.99"),
    BOLT_TSHIRT: Decimal("15.99"),
    FLEECE_JACKET: Decimal("49.99"),
    ONESIE: Decimal("7.99"),
    RED_TSHIRT: Decimal("15.99"),
}

TAX_RATE = Decimal("0.08")
