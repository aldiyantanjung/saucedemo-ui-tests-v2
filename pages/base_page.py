"""Base classes for page objects."""

from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from components.header import Header


class BasePage:
    path: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def url_pattern(self) -> re.Pattern[str]:
        """Pattern for expect(page).to_have_url(...) that identifies this page."""
        return re.compile(rf".*{re.escape(self.path)}$")


class AuthenticatedPage(BasePage):
    """A page that is only reachable after login, so it has the shared header."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = Header(page)
        self.title: Locator = page.locator(".title")
