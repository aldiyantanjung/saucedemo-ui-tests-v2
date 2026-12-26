# SauceDemo UI Tests v2

Clean refactor of the SauceDemo Playwright suite. Same 19-test coverage as v1, with components/utils, demo mode, smoke/negative/e2e markers, HTML reports/traces, and CI. 18 passed, 1 documented xfail.

[![UI tests](https://github.com/aldiyantanjung/saucedemo-ui-tests/actions/workflows/ui-tests.yml/badge.svg)](https://github.com/aldiyantanjung/saucedemo-ui-tests/actions/workflows/ui-tests.yml)

UI tests for [SauceDemo](https://www.saucedemo.com/), written with Python, Playwright and pytest.
The pages are modelled with the Page Object Model.

## What is tested

- Login: valid users (including the slow `performance_glitch_user`), the locked out user, empty
  and wrong credentials, logout
- Inventory: product list, sorting by name and price, cart badge, product images
- Cart: selected products and prices, removing a product
- Checkout: required fields, and a full purchase where item total, tax and total are checked

That is 19 test runs. On the real site `problem_user` gets the same image for every product, so
that test is marked `xfail` and the bug stays visible in the report.

## Layout

```
components/   parts used on several pages (header, product list)
pages/        one class per page, no assertions
tests/        test cases
utils/        test data, helpers, step logging, demo mode
conftest.py   fixtures and browser setup
```

## Running it

Needs Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

pytest                         # everything, headless
pytest -m smoke                # critical path only
pytest --headed --slowmo 300   # watch it run
```

The HTML report is in `reports/report.html`. Failed tests keep a screenshot and a trace, open a
trace with `playwright show-trace test-results/<folder>/trace.zip`.

## Notes

- Locators use SauceDemo's `data-test` attributes and roles, no XPath.
- There are no fixed sleeps. Playwright waits for elements on its own.
- Prices are compared as `Decimal`, not float.
- Page objects click and read. Assertions stay in the tests.
- GitHub Actions runs the suite on every push, see `.github/workflows/ui-tests.yml`.

## What changed from v1

- v1: flat page objects, simple layout, and the recorded demo video.
- v2: components/utils, demo mode, smoke/negative/e2e markers, HTML reports/traces, and CI.
- Same 19-test coverage: 18 passed, 1 documented xfail for the SauceDemo `problem_user` image bug.

## Demo mode

`pytest --demo -m showcase` runs 7 of the tests in one fullscreen browser window, slowed down,
with a caption for each step. I use it to record the demo video. `pytest --demo` runs all of them.

It is off by default and in CI. In demo mode all tests share one browser window and the browser
state is cleared between tests. No screenshots or traces are saved, so use a normal run when
debugging. Fullscreen needs Chromium, which is the default browser. The timings are in
`utils/config.py`, the names start with `DEMO_`.
