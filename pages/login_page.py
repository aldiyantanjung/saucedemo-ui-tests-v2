from __future__ import annotations

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.data import User
from utils.steps import step


class LoginPage(BasePage):
    path = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_test_id("username")
        self.password_input = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error = page.get_by_test_id("error")

    @step("Open the SauceDemo login page")
    def open(self) -> None:
        self.page.goto(self.path)

    @step("Log in as '{username}'")
    def login(self, username: str, password: str) -> None:
        self._fill_credentials(username, password)
        self.login_button.click()

    def login_as(self, user: User) -> None:
        self.login(user.username, user.password)

    @step("Enter the credentials of '{username}'")
    def enter_credentials(self, username: str, password: str) -> None:
        """First half of login(), for tests that need to do something before clicking Login."""
        self._fill_credentials(username, password)

    @step("Click Login", caption=False)
    def submit(self) -> None:
        self.login_button.click()

    def _fill_credentials(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
