"""Constants shared by tests, fixtures and the demo helpers."""

SLOW_TIMEOUT_MS = 15_000  # performance_glitch_user needs about 5 seconds to log in

VIEWPORT = {"width": 1280, "height": 720}

# ------------------------------------------------------------------------------------------
# Demo mode (pytest --demo). Every number below changes the length of the recorded video.
# ------------------------------------------------------------------------------------------
DEMO_TITLE = "saucedemo-ui-tests"
DEMO_AUTHOR = "Aldiyan Tanjung"

DEMO_SLOW_MO_MS = 250  # pause after every Playwright action
DEMO_CAPTION_PAUSE_MS = 700  # how long a normal step caption stays readable before the action
DEMO_FLASH_PAUSE_MS = 450  # how long the red box shows before the element is used
DEMO_CLICK_ARROW = True  # also point an arrow at what gets clicked, False for the box only

# Captions that explain a result (narrate(..., hold=True)) stay longer: base + per word, capped.
DEMO_HOLD_BASE_MS = 1500
DEMO_HOLD_PER_WORD_MS = 150
DEMO_HOLD_MAX_MS = 4000

DEMO_INTRO_MS = 3500  # title card shown while the window opens and before the first test
DEMO_END_CARD_MS = 6000  # result card shown after the last test, before the browser closes

DEMO_SCROLL_TIMEOUT_MS = 4_000  # max time to scroll an element into view before using it
DEMO_FULLSCREEN_TIMEOUT_MS = 3_000  # max wait for the browser toolbar to disappear
DEMO_FULLSCREEN_SETTLE_MS = 500  # extra time for the fullscreen animation to finish
