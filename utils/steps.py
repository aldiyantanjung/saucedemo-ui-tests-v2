"""The @step decorator: log a readable step and, in demo mode, caption it on screen."""

from __future__ import annotations

import functools
import inspect
import logging
from collections.abc import Callable
from typing import Any

from utils import demo

log = logging.getLogger("steps")


def step(
    template: str, *, caption: bool = True
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorate a page object method with a human readable description.

    The template can reference the method arguments, for example
    @step("Add '{name}' to the cart").

    caption=False keeps the log line but leaves the screen alone. It is for a step the test
    wants to explain with its own caption first, such as a click that makes the page freeze.
    """

    def decorator(method: Callable[..., Any]) -> Callable[..., Any]:
        signature = inspect.signature(method)

        @functools.wraps(method)
        def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
            bound = signature.bind(self, *args, **kwargs)
            bound.apply_defaults()
            values = {key: value for key, value in bound.arguments.items() if key != "self"}
            message = template.format(**values)
            log.info(message)
            if caption:
                demo.caption(self.page, message)
            return method(self, *args, **kwargs)

        return wrapper

    return decorator
