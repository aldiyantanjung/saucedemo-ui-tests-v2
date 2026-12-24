"""On-screen narration for recorded demo runs (pytest --demo).

Nothing in this module does anything until enable() is called, so normal
and CI runs are not affected. In demo mode it adds:
  * a title with the test name at the top of every page
  * a caption at the bottom that describes the current step
  * a red box around an element right before it is used, after scrolling it into view,
    plus an arrow pointing at it when it is clicked
  * a plain title card before the first test and a result card after the last one
"""

from __future__ import annotations

import functools
import html
import json
from collections.abc import Callable, Mapping
from typing import Any

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Locator, Page

from utils.config import (
    DEMO_AUTHOR,
    DEMO_CAPTION_PAUSE_MS,
    DEMO_CLICK_ARROW,
    DEMO_END_CARD_MS,
    DEMO_FLASH_PAUSE_MS,
    DEMO_FULLSCREEN_SETTLE_MS,
    DEMO_FULLSCREEN_TIMEOUT_MS,
    DEMO_HOLD_BASE_MS,
    DEMO_HOLD_MAX_MS,
    DEMO_HOLD_PER_WORD_MS,
    DEMO_INTRO_MS,
    DEMO_SCROLL_TIMEOUT_MS,
    DEMO_TITLE,
)

_enabled = False
_patched = False

# Sizes use vw units so the text stays readable when the video is scaled down on a web page.
_OVERLAY_JS = """
(() => {
  const TITLE = __TITLE__;
  const KEY = '__qa_caption__';
  let current = '';

  // A route change inside the app keeps the old scroll position, a real page load does not.
  // Start every new page at the top, like a normal page load.
  const pushState = history.pushState;
  history.pushState = function () {
    const result = pushState.apply(this, arguments);
    window.scrollTo(0, 0);
    // The red box and arrow (see _MARK_JS) belong to the page that was just left.
    const mark = document.getElementById('__qa_mark__');
    if (mark) mark.remove();
    return result;
  };

  const ensure = (id, css) => {
    let el = document.getElementById(id);
    if (!el) {
      el = document.createElement('div');
      el.id = id;
      el.style.cssText = 'position:fixed;z-index:2147483647;pointer-events:none;' +
        'font-family:Arial,Helvetica,sans-serif;' + css;
      (document.body || document.documentElement).appendChild(el);
    }
    return el;
  };

  const render = () => {
    ensure('__qa_title__',
      'top:1.2vh;left:50%;transform:translateX(-50%);background:rgba(0,0,0,.82);color:#fff;' +
      'padding:.4em .9em;border-radius:3px;font-size:clamp(14px,1.1vw,22px);' +
      'font-weight:bold;white-space:nowrap;').textContent = TITLE;

    let text = current;
    if (!text) { try { text = sessionStorage.getItem(KEY) || ''; } catch (e) {} }
    const cap = ensure('__qa_caption__',
      'left:50%;bottom:4vh;transform:translateX(-50%);background:rgba(0,0,0,.82);color:#fff;' +
      'padding:.4em .9em;border-radius:3px;font-size:clamp(20px,1.9vw,36px);line-height:1.3;' +
      'max-width:84%;text-align:center;');
    cap.textContent = text;
    cap.style.display = text ? 'block' : 'none';
  };

  window.__qaCaption = (text) => {
    current = text;
    try { sessionStorage.setItem(KEY, text); } catch (e) {}
    render();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', render);
  } else {
    render();
  }
})();
"""

# Red box around the element and, for clicks, an arrow pointing at it. Both are drawn on top of
# the page instead of changing the element, so nothing can be clipped and the app is untouched.
# The arrow takes the first side that is on screen and clear of the title and the caption.
_MARK_JS = """
(el, withArrow) => {
  const ID = '__qa_mark__';  // _OVERLAY_JS removes it when the app changes route
  const old = document.getElementById(ID);
  if (old) old.remove();

  const r = el.getBoundingClientRect();
  if (!r.width || !r.height) return;
  const vw = window.innerWidth, vh = window.innerHeight;
  const RED = '#ff2b2b';
  const line = Math.max(4, Math.round(vw * 0.0035));
  const edge = line + 4;

  const root = document.createElement('div');
  root.id = ID;
  root.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483646;pointer-events:none';
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;box-sizing:border-box;border:' + line + 'px solid ' + RED +
    ';left:' + (r.left - edge) + 'px;top:' + (r.top - edge) + 'px' +
    ';width:' + (r.width + 2 * edge) + 'px;height:' + (r.height + 2 * edge) + 'px';
  root.appendChild(box);

  if (withArrow) {
    const W = Math.min(110, Math.max(56, vw * 0.04));  // arrow length
    const H = W * 0.62;
    const reach = edge + 6;  // gap between the element and the tip of the arrow
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const L = r.left - reach, R = r.right + reach, T = r.top - reach, B = r.bottom + reach;
    // angle turns the arrow around its tip: 0 sits left of the element and points right,
    // 90 sits above and points down, 180 sits right and points left, 270 sits below and points up.
    const sides = {
      left:  { angle: 0,   tip: [L, cy], area: [L - W, cy - H / 2, L, cy + H / 2] },
      right: { angle: 180, tip: [R, cy], area: [R, cy - H / 2, R + W, cy + H / 2] },
      above: { angle: 90,  tip: [cx, T], area: [cx - H / 2, T - W, cx + H / 2, T] },
      below: { angle: 270, tip: [cx, B], area: [cx - H / 2, B, cx + H / 2, B + W] },
    };
    const order = cy < vh * 0.25 ? ['below', 'left', 'right', 'above']
      : cy > vh * 0.6 ? ['above', 'left', 'right', 'below']
      : ['left', 'right', 'below', 'above'];
    const avoid = ['__qa_title__', '__qa_caption__']
      .map(id => document.getElementById(id))
      .filter(n => n && getComputedStyle(n).display !== 'none')
      .map(n => n.getBoundingClientRect());
    const fits = ([x1, y1, x2, y2]) => x1 >= 8 && y1 >= 8 && x2 <= vw - 8 && y2 <= vh - 8 &&
      avoid.every(b => x2 < b.left || x1 > b.right || y2 < b.top || y1 > b.bottom);
    const side = order.find(name => fits(sides[name].area));

    if (side) {
      const { angle, tip } = sides[side];
      const svgNs = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(svgNs, 'svg');
      svg.setAttribute('viewBox', '0 0 100 62');
      svg.setAttribute('width', '100%');
      svg.setAttribute('height', '100%');
      const shape = document.createElementNS(svgNs, 'polygon');
      shape.setAttribute('points', '2,21 58,21 58,2 98,31 58,60 58,41 2,41');
      shape.setAttribute('fill', RED);
      shape.setAttribute('stroke', '#fff');
      shape.setAttribute('stroke-width', '3');
      shape.setAttribute('stroke-linejoin', 'round');
      svg.appendChild(shape);

      const arrow = document.createElement('div');
      arrow.style.cssText = 'position:fixed;transform-origin:100% 50%;--a:' + angle + 'deg;' +
        'width:' + W + 'px;height:' + H + 'px;left:' + (tip[0] - W) + 'px;top:' + (tip[1] - H / 2) +
        'px;animation:__qa_in 160ms ease-out both';
      arrow.appendChild(svg);

      const css = document.createElement('style');
      css.textContent = '@keyframes __qa_in{' +
        'from{transform:rotate(var(--a)) translateX(-30px);opacity:0}' +
        'to{transform:rotate(var(--a)) translateX(0);opacity:1}}';
      root.append(css, arrow);
    }
  }

  (document.body || document.documentElement).appendChild(root);
  setTimeout(() => root.remove(), 1000);
}
"""

# Scroll smoothly until the element sits in the upper middle of the screen, clear of the caption
# at the bottom. Returns true if the page moved. The page is only touched when it has to be.
_REVEAL_JS = """
async el => {
  const height = window.innerHeight;
  const box = el.getBoundingClientRect();
  if (box.top >= height * 0.12 && box.bottom <= height * 0.72) return false;

  const start = window.scrollY;
  const target = start + box.top + box.height / 2 - height * 0.42;
  window.scrollTo({ top: Math.max(0, target), behavior: 'smooth' });

  let last = start, still = 0;
  for (let i = 0; i < 60 && still < 3; i++) {
    await new Promise(done => setTimeout(done, 50));
    still = window.scrollY === last ? still + 1 : 0;
    last = window.scrollY;
  }
  return Math.abs(window.scrollY - start) > 1;
}
"""

# The cards imitate a plain terminal window on purpose: black background, light grey
# monospace text, and the same green and yellow pytest uses for its own summary.
_CARD_CSS = """
html, body { margin: 0; height: 100%; background: #0c0c0c; color: #cccccc; }
body { display: flex; align-items: center; padding: 0 9vw; box-sizing: border-box;
       font-family: Consolas, "Cascadia Mono", Menlo, Monaco, "DejaVu Sans Mono", monospace;
       font-size: clamp(18px, 2.2vw, 42px); line-height: 1.7; }
.title { color: #ffffff; font-size: 1.3em; margin-bottom: .5em; }
.green { color: #16c60c; }
.yellow { color: #f9f1a5; }
.red { color: #e74856; }
.dim { color: #767676; }
"""


def enable() -> None:
    """Turn demo mode on and make Locator actions scroll to, and mark, their target."""
    global _enabled, _patched
    _enabled = True
    if _patched:
        return
    # Typing into a big input needs only the box. What gets clicked also gets the arrow.
    for name, arrow in (
        ("click", DEMO_CLICK_ARROW),
        ("select_option", DEMO_CLICK_ARROW),
        ("fill", False),
    ):
        setattr(Locator, name, _mark_before(getattr(Locator, name), arrow))
    Locator.scroll_into_view_if_needed = _reveal_before(Locator.scroll_into_view_if_needed)
    _patched = True


def title_for(node: Any) -> str:
    """Build the on-screen title from the test docstring and parametrize id."""
    lines = (node.function.__doc__ or "").strip().splitlines()
    title = lines[0].strip() if lines else node.name
    callspec = getattr(node, "callspec", None)
    if callspec is None:
        return title
    # pytest-playwright puts the browser name first in the id ("chromium-standard_user").
    # Viewers do not need it, so keep only the part that describes the test data.
    case = callspec.id
    browser = callspec.params.get("browser_name")
    if browser:
        case = case.removeprefix(browser).lstrip("-")
    return f"{title}  [{case}]" if case else title


def install_overlay(page: Page, title: str) -> None:
    """Inject the title and caption into every page this test opens."""
    if _enabled:
        page.add_init_script(_OVERLAY_JS.replace("__TITLE__", json.dumps(title)))


def go_fullscreen(page: Page) -> None:
    """Put the window of this page into fullscreen and wait until it has finished resizing.

    Called once per run: all tests open their tab in this same window. Fullscreen is requested
    through the Chrome DevTools Protocol, which only Chromium has.
    """
    if not _enabled:
        return
    try:
        session = page.context.new_cdp_session(page)
        window_id = session.send("Browser.getWindowForTarget")["windowId"]
        session.send(
            "Browser.setWindowBounds",
            {"windowId": window_id, "bounds": {"windowState": "fullscreen"}},
        )
        session.detach()
        # In fullscreen the toolbar is gone, so the page fills the whole window.
        page.wait_for_function(
            "() => window.outerHeight - window.innerHeight < 5",
            timeout=DEMO_FULLSCREEN_TIMEOUT_MS,
        )
        page.wait_for_timeout(DEMO_FULLSCREEN_SETTLE_MS)
    except PlaywrightError:
        pass  # not Chromium, or the OS refused: continue in a normal window


def hold_ms(text: str) -> int:
    """How long a result caption stays on screen: longer text gets more reading time."""
    return min(DEMO_HOLD_MAX_MS, DEMO_HOLD_BASE_MS + len(text.split()) * DEMO_HOLD_PER_WORD_MS)


def caption(page: Page, text: str, hold: bool = False) -> None:
    """Show text in the caption and give the viewer time to read it.

    hold=True is for the last step of a test, or any moment where the page looks idle:
    the caption explains what is going on and stays long enough to read.
    """
    if not _enabled:
        return
    try:
        page.evaluate("text => window.__qaCaption && window.__qaCaption(text)", text)
    except PlaywrightError:
        return  # page is mid-navigation, the next step will show its caption
    page.wait_for_timeout(hold_ms(text) if hold else DEMO_CAPTION_PAUSE_MS)


def blank_tab(page: Page) -> None:
    """Give a fresh tab a dark background so no white flash shows between tests."""
    page.set_content("<body style='margin:0;background:#0c0c0c'></body>")


def reset_tab(page: Page) -> None:
    """Wipe what the test left in the browser, then close its tab.

    All tests share one window and one browser context, so without this the cart and the
    login session of one test would leak into the next one.
    """
    try:
        page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
    except PlaywrightError:
        pass
    try:
        page.context.clear_cookies()
        page.close()
    except PlaywrightError:
        pass


def intro_card(page: Page, total: int) -> None:
    """Title card shown while the window opens and before the first test starts."""
    body = (
        f'<div><div class="title">{html.escape(DEMO_TITLE)}</div>'
        "<div>Python, Playwright, pytest</div>"
        f"<div>Page Object Model, {total} test cases</div>"
        f'<div class="dim">{html.escape(DEMO_AUTHOR)}</div></div>'
    )
    _show_card(page, body)
    page.wait_for_timeout(DEMO_INTRO_MS)


def end_card(page: Page, results: Mapping[str, int], seconds: float) -> None:
    """Result card shown after the last test, so the outcome is visible in the browser too."""
    passed = results.get("passed", 0)
    xfailed = results.get("xfailed", 0)
    failed = results.get("failed", 0)
    minutes, secs = divmod(int(seconds), 60)
    duration = f"{minutes}m {secs}s" if minutes else f"{secs}s"
    body = (
        f'<div><div class="title">{html.escape(DEMO_TITLE)}</div>'
        f'<div class="{"green" if passed else "dim"}">{passed} passed</div>'
        f'<div><span class="{"yellow" if xfailed else "dim"}">{xfailed} xfailed</span>'
        '<span class="dim">  known bug, expected to fail</span></div>'
        f'<div class="{"red" if failed else "dim"}">{failed} failed</div>'
        f'<div class="dim">{duration}</div></div>'
    )
    _show_card(page, body)
    page.wait_for_timeout(DEMO_END_CARD_MS)


def _show_card(page: Page, body: str) -> None:
    page.set_content(
        "<!doctype html><meta charset='utf-8'>"
        f"<title>{html.escape(DEMO_TITLE)}</title><style>{_CARD_CSS}</style><body>{body}</body>"
    )


def _reveal(locator: Locator) -> bool:
    try:
        return bool(locator.first.evaluate(_REVEAL_JS, timeout=DEMO_SCROLL_TIMEOUT_MS))
    except PlaywrightError:
        return False


def _mark(locator: Locator, arrow: bool) -> bool:
    try:
        locator.first.evaluate(_MARK_JS, arrow, timeout=1500)
        return True
    except PlaywrightError:
        return False


def _mark_before(action: Callable[..., Any], arrow: bool) -> Callable[..., Any]:
    @functools.wraps(action)
    def wrapper(self: Locator, *args: Any, **kwargs: Any) -> Any:
        _reveal(self)  # scroll first, so the viewer sees the element before it is used
        if _mark(self, arrow):
            self.page.wait_for_timeout(DEMO_FLASH_PAUSE_MS)  # let the viewer see the box
        return action(self, *args, **kwargs)

    return wrapper


def _reveal_before(action: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(action)
    def wrapper(self: Locator, *args: Any, **kwargs: Any) -> Any:
        _reveal(self)
        return action(self, *args, **kwargs)

    return wrapper
