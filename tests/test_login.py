from __future__ import annotations

import pytest
from playwright.sync_api import expect

from utils.config import SLOW_TIMEOUT_MS
from utils.data import (
    LOCKED_OUT_USER,
    PASSWORD,
    PERFORMANCE_GLITCH_USER,
    STANDARD_USER,
)


@pytest.mark.smoke
@pytest.mark.showcase
def test_standard_user_can_log_in(login_page, inventory_page, page, narrate):
    """TC-LOGIN-01 | Standard user reaches the products page"""
    login_page.open()
    login_page.login_as(STANDARD_USER)

    narrate("Login works and the products page opens", hold=True)
    expect(page).to_have_url(inventory_page.url_pattern)
    expect(inventory_page.title).to_have_text("Products")


@pytest.mark.smoke
@pytest.mark.showcase
def test_slow_user_still_logs_in(login_page, inventory_page, page, narrate):
    """TC-LOGIN-02 | Slow user still logs in, after a wait"""
    user = PERFORMANCE_GLITCH_USER
    login_page.open()
    login_page.enter_credentials(user.username, user.password)

    # Clicking Login freezes the page, so the explanation goes up before the click and stays
    # on screen for the whole freeze. A caption sent after the click would arrive too late.
    narrate(
        "This user is slow on purpose. "
        "The page freezes for about 5 seconds and the test just waits"
    )
    login_page.submit()

    # This user is deliberately slow, so allow a longer wait than the default.
    expect(page).to_have_url(inventory_page.url_pattern, timeout=SLOW_TIMEOUT_MS)
    narrate("Logged in after the wait, so nothing is broken", hold=True)
    expect(inventory_page.title).to_have_text("Products", timeout=SLOW_TIMEOUT_MS)


@pytest.mark.negative
@pytest.mark.showcase
def test_locked_out_user_is_rejected(login_page, page, narrate):
    """TC-LOGIN-03 | A locked out user cannot log in"""
    login_page.open()
    login_page.login_as(LOCKED_OUT_USER)

    narrate("Locked out user is blocked: error shown, still on the login page", hold=True)
    expect(login_page.error).to_contain_text("locked out")
    expect(page).to_have_url(login_page.url_pattern)


@pytest.mark.negative
@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        pytest.param("", PASSWORD, "Username is required", id="empty_username"),
        pytest.param(STANDARD_USER.username, "", "Password is required", id="empty_password"),
        pytest.param(
            STANDARD_USER.username,
            "wrong_password",
            "Username and password do not match",
            id="wrong_password",
        ),
    ],
)
def test_invalid_credentials_show_an_error(
    login_page, page, narrate, username, password, message
):
    """TC-LOGIN-04 | Invalid credentials are rejected with a clear message"""
    login_page.open()
    login_page.login(username, password)

    narrate(f"Rejected with: {message}", hold=True)
    expect(login_page.error).to_contain_text(message)
    expect(page).to_have_url(login_page.url_pattern)


def test_user_can_log_out(logged_in, login_page, page, narrate):
    """TC-LOGIN-05 | A logged in user can log out"""
    logged_in.header.logout()

    narrate("Logged out, back on the login page", hold=True)
    expect(page).to_have_url(login_page.url_pattern)
    expect(login_page.login_button).to_be_visible()
