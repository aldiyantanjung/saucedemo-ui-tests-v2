# SauceDemo UI Tests v2

Clean refactor of the SauceDemo Playwright suite. Same 19-test coverage as v1, with components/utils, demo mode, smoke/negative/e2e markers, HTML reports/traces. 18 passed, 1 documented xfail.

![19 tests](https://img.shields.io/badge/tests-19%20passed%20%2F%201%20xfailed-blue)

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

## Demo video

The repository includes `saucedemo-demo-v2.mp4` (8 seconds) and the same demo on the portfolio site: [Watch the v2 demo](https://aldiyantanjung.github.io/?video=v2).

## Notes

- Locators use SauceDemo's `data-test` attributes and roles, no XPath.
- There are no fixed sleeps. Playwright waits for elements on its own.
- Prices are compared as `Decimal`, not float.
- Page objects click and read. Assertions stay in the tests.

## What changed from v1

- v1: flat page objects, simple layout, and the recorded demo video.
- v2: components/utils, demo mode, smoke/negative/e2e markers, HTML reports/traces.
- Same 19-test coverage: 18 passed, 1 documented xfail for the SauceDemo `problem_user` image bug.

## Why v1 and v2

v1 is the portfolio/recorded demo suite: simple flat page objects and the original demo. v2 is the clean engineering suite: components/utils, demo mode, markers, reports/traces. They share 19 tests but serve different needs: v1 preserves the portfolio demo/history; v2 is the clean maintenance suite. I did not merge them because the portfolio demo depends on the simple v1 flow and merging would add risk/complexity. Use v2 for active work; keep v1 for the portfolio/demo.

## Demo mode

`pytest --demo -m showcase` runs 7 of the tests in one fullscreen browser window, slowed down,
with a caption for each step. I use it to record the demo video. `pytest --demo` runs all of them.

It is off by default. In demo mode all tests share one browser window and the browser
state is cleared between tests. No screenshots or traces are saved, so use a normal run when
debugging. Fullscreen needs Chromium, which is the default browser. The timings are in
`utils/config.py`, the names start with `DEMO_`.
