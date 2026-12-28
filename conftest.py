"""Fixtures shared by all tests, plus the wiring for --demo mode."""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Callable, Generator

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, expect

from pages.cart_page import CartPage
from pages.checkout_page import (
    CheckoutCompletePage,
    CheckoutInformationPage,
    CheckoutOverviewPage,
)
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils import demo
from utils.config import DEMO_SLOW_MO_MS, VIEWPORT
from utils.data import STANDARD_USER

# Run order for the recorded demo: login, browse, cart, then the full purchase.
TEST_FILE_ORDER = ["test_login", "test_inventory", "test_cart", "test_checkout"]

# Outcome counters for the result card at the end of a demo run.
RESULTS: Counter[str] = Counter()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--demo",
        action="store_true",
        default=False,
        help="Headed, slowed down run with on-screen captions, meant for screen recording.",
    )


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    def rank(item: pytest.Item) -> int:
        stem = item.path.stem
        return TEST_FILE_ORDER.index(stem) if stem in TEST_FILE_ORDER else len(TEST_FILE_ORDER)

    items.sort(key=rank)  # sort is stable, so order inside each file is kept


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when == "call" or (report.when == "setup" and report.failed):
        if report.skipped and hasattr(report, "wasxfail"):
            RESULTS["xfailed"] += 1
        else:
            RESULTS[report.outcome] += 1


# ---------------------------------------------------------------- browser setup


@pytest.fixture(scope="session")
def demo_mode(pytestconfig: pytest.Config) -> bool:
    return bool(pytestconfig.getoption("--demo"))


@pytest.fixture(scope="session", autouse=True)
def _configure_session(playwright, demo_mode: bool) -> None:
    # SauceDemo marks elements with data-test instead of Playwright's default data-testid.
    playwright.selectors.set_test_id_attribute("data-test")
    if demo_mode:
        demo.enable()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, demo_mode: bool) -> dict:
    if not demo_mode:
        return browser_type_launch_args
    return {
        **browser_type_launch_args,
        "headless": False,
        "slow_mo": browser_type_launch_args.get("slow_mo") or DEMO_SLOW_MO_MS,
        "args": ["--start-maximized"],
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict, demo_mode: bool) -> dict:
    args = {**browser_context_args, "locale": "en-US"}
    if demo_mode:
        args["no_viewport"] = True  # the page fills the real window, so fullscreen is truly full
    else:
        args["viewport"] = VIEWPORT
    return args


@pytest.fixture(scope="session")
def demo_stage(
    request: pytest.FixtureRequest,
    browser: Browser,
    browser_context_args: dict,
    demo_mode: bool,
) -> Generator[BrowserContext | None, None, None]:
    """Demo mode: ONE fullscreen window for the whole run. Every test opens a tab in it.

    An anchor tab stays open until the end, so the window never closes between tests and the
    desktop never flashes through. It shows an intro card first and the result card last.
    """
    if not demo_mode:
        yield None
        return

    context = browser.new_context(**browser_context_args)
    anchor = context.new_page()
    demo.go_fullscreen(anchor)
    demo.intro_card(anchor, total=len(request.session.items))
    started = time.monotonic()

    yield context

    demo.end_card(anchor, RESULTS, seconds=time.monotonic() - started)
    context.close()


@pytest.fixture
def context(new_context, demo_stage: BrowserContext | None) -> BrowserContext:
    """Normal runs: a fresh isolated context per test. Demo runs: the shared window."""
    if demo_stage is None:
        return new_context()
    return demo_stage


@pytest.fixture(autouse=True)
def _demo_setup(
    page: Page, request: pytest.FixtureRequest, demo_mode: bool
) -> Generator[None, None, None]:
    """Demo mode only: prepare the tab for this test and clean up after it."""
    if not demo_mode:
        yield
        return
    demo.install_overlay(page, demo.title_for(request.node))
    demo.blank_tab(page)
    yield
    demo.reset_tab(page)


@pytest.fixture
def narrate(page: Page) -> Callable[..., None]:
    """Show a caption in demo mode. A silent no-op in normal runs.

    narrate("text")             normal step caption
    narrate("text", hold=True)  result caption: explains what is going on, stays longer
    """

    def _narrate(text: str, *, hold: bool = False) -> None:
        demo.caption(page, text, hold=hold)

    return _narrate


# ---------------------------------------------------------------- page objects


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
    return InventoryPage(page)


@pytest.fixture
def cart_page(page: Page) -> CartPage:
    return CartPage(page)


@pytest.fixture
def checkout_info_page(page: Page) -> CheckoutInformationPage:
    return CheckoutInformationPage(page)


@pytest.fixture
def checkout_overview_page(page: Page) -> CheckoutOverviewPage:
    return CheckoutOverviewPage(page)


@pytest.fixture
def checkout_complete_page(page: Page) -> CheckoutCompletePage:
    return CheckoutCompletePage(page)


@pytest.fixture
def logged_in(login_page: LoginPage, inventory_page: InventoryPage) -> InventoryPage:
    """Log in as the standard user through the UI and return the inventory page."""
    login_page.open()
    login_page.login_as(STANDARD_USER)
    expect(inventory_page.title).to_have_text("Products")
    return inventory_page
