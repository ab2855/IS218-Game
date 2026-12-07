"""Headless Chromium walkthrough through real rendered forms and race JavaScript.
Only synthetic users/passwords and a temporary local database are used.
This is automated evidence, not human peer review.
"""
from pathlib import Path
import re
import os
import threading

import pytest
from werkzeug.serving import make_server

playwright = pytest.importorskip("playwright.sync_api")
from panictype import create_app

PASSWORD = "browser-synthetic-passphrase"
NEW_PASSWORD = "browser-new-synthetic-passphrase"
ARTIFACTS = Path("artifacts")


@pytest.fixture
def site(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "synthetic-browser-test-secret",
        "DATABASE": str(tmp_path / "browser.sqlite"),
    })
    server = make_server("127.0.0.1", 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join(timeout=5)
    server.server_close()


@pytest.fixture
def session(request):
    ARTIFACTS.mkdir(exist_ok=True)
    with playwright.sync_playwright() as driver:
        browser = getattr(driver, os.environ.get("BROWSER_ENGINE", "chromium")).launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        yield browser, context, page, errors
        page.screenshot(path=str(ARTIFACTS / f"{request.node.name}-final.png"), full_page=True)
        context.tracing.stop(path=str(ARTIFACTS / f"{request.node.name}-trace.zip"))
        context.close()
        browser.close()


def create_account(page, site, username):
    page.goto(site + "/register")
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Display name", exact=True).fill(username.title())
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Create account", exact=True).click()
    playwright.expect(page).to_have_url(site + "/login")


def sign_in(page, site, username, password=PASSWORD):
    page.goto(site + "/login")
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill(password)
    page.get_by_role("button", name="Sign in", exact=True).click()


def test_browser_complete_account_race_history_and_password(site, session):
    browser, context, page, errors = session
    create_account(page, site, "browser_alice")
    sign_in(page, site, "browser_alice", "intentionally-wrong")
    playwright.expect(page.get_by_role("status")).to_contain_text("Incorrect username or password")
    sign_in(page, site, "browser_alice")
    playwright.expect(page.get_by_text("Your first finish is waiting.", exact=True)).to_be_visible()
    page.get_by_role("link", name="Start a race", exact=True).click()
    page.get_by_label("Shadow scares", exact=True).check()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    playwright.expect(page.locator("#retry")).to_be_hidden()
    passage = page.locator("#passage").inner_text()
    assert passage.startswith("The hallway")
    # A real keyboard insertion drives beforeinput and the rendered feedback.
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    playwright.expect(page.locator("#mistakes")).to_have_text("1")
    playwright.expect(typing).to_have_class(re.compile("invalid"))
    typing.press("Backspace")
    typing.press_sequentially(passage, delay=20)
    playwright.expect(page).to_have_url(re.compile(r"/results/"), timeout=15000)
    result_url = page.url
    playwright.expect(page.get_by_text("RESULT SAVED TO YOUR ACCOUNT", exact=True)).to_be_visible()
    playwright.expect(page.get_by_text(re.compile("1 mistakes"))).to_be_visible()
    page.screenshot(path=str(ARTIFACTS / "desktop-saved-result.png"), full_page=True)

    page.get_by_role("link", name="View my history", exact=True).click()
    playwright.expect(page.get_by_role("link", name="View result", exact=True)).to_have_count(1)
    page.reload()
    playwright.expect(page.get_by_role("link", name="View result", exact=True)).to_have_count(1)

    # Real second browser session and second account: no shared history.
    page.get_by_role("button", name="Sign out", exact=True).click()
    create_account(page, site, "browser_bob")
    sign_in(page, site, "browser_bob")
    playwright.expect(page.get_by_text("Your first finish is waiting.", exact=True)).to_be_visible()
    assert page.goto(result_url).status == 404
    page.goto(site + "/dashboard")
    page.get_by_role("button", name="Sign out", exact=True).click()

    sign_in(page, site, "browser_alice")
    # Another signed-in session must end after a password change.
    other_context = browser.new_context()
    other_page = other_context.new_page()
    sign_in(other_page, site, "browser_alice")
    playwright.expect(other_page).to_have_url(site + "/dashboard")
    try:
        page.get_by_role("link", name="Account", exact=True).click()
        page.get_by_label("Display name", exact=True).fill("Browser Alice Updated")
        page.get_by_role("button", name="Save profile", exact=True).click()
        playwright.expect(page.get_by_role("status")).to_contain_text("Profile and preferences saved")
        page.get_by_role("link", name="My history", exact=True).click()
        playwright.expect(page.get_by_role("heading", name="Ready, Browser Alice Updated?")).to_be_visible()

        page.get_by_role("link", name="Account", exact=True).click()
        page.get_by_label("Current password", exact=True).fill("wrong-current-password")
        page.get_by_label("New password", exact=True).fill(NEW_PASSWORD)
        page.get_by_role("button", name="Update password", exact=True).click()
        playwright.expect(page.get_by_role("status")).to_contain_text("Current password is incorrect")
        page.get_by_label("Current password", exact=True).fill(PASSWORD)
        page.get_by_label("New password", exact=True).fill(NEW_PASSWORD)
        page.get_by_role("button", name="Update password", exact=True).click()
        playwright.expect(page).to_have_url(site + "/login")
        other_page.goto(site + "/dashboard")
        playwright.expect(other_page).to_have_url(site + "/login")

        sign_in(page, site, "browser_alice", PASSWORD)
        playwright.expect(page.get_by_role("status")).to_contain_text("Incorrect username or password")
        sign_in(page, site, "browser_alice", NEW_PASSWORD)
        playwright.expect(page.get_by_role("link", name="View result", exact=True)).to_have_count(1)
        page.get_by_role("button", name="Sign out", exact=True).click()
        page.goto(site + "/dashboard")
        playwright.expect(page).to_have_url(site + "/login")
        assert errors == [], errors
    finally:
        other_context.close()


def test_narrow_keyboard_navigation_and_layout(site, session):
    browser, context, page, errors = session
    create_account(page, site, "keyboard_user")
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(site + "/login")
    # Reach username by Tab from the initial page; do not mouse-click the field.
    for unused in range(12):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement.id") == "username":
            break
    assert page.evaluate("document.activeElement.id") == "username"
    page.keyboard.type("keyboard_user")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.id") == "password"
    page.keyboard.type(PASSWORD)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    playwright.expect(page).to_have_url(site + "/dashboard")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.get_by_role("link", name="Start a race", exact=True).click()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.get_by_role("button", name="Start race", exact=True).click()
    playwright.expect(page.get_by_label("Type the passage here", exact=True)).to_be_focused()
    page.get_by_role("button", name="Stop", exact=True).click()
    playwright.expect(page.get_by_role("status")).to_contain_text("Race stopped")
    page.screenshot(path=str(ARTIFACTS / "narrow-race-screen.png"), full_page=True)
    assert errors == [], errors


def test_wrapped_typing_and_reduced_motion(site, session):
    browser, context, page, errors = session
    create_account(page, site, "paragraph_user")
    sign_in(page, site, "paragraph_user")
    page.set_viewport_size({"width": 390, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.get_by_role("link", name="Start a race", exact=True).click()
    page.get_by_label("Shadow scares", exact=True).check()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    assert typing.evaluate("(el) => el.tagName") == "TEXTAREA"
    # Bundled pictures must load; no remote image dependency while playing.
    assert page.locator(".scare-face").evaluate_all(
        "(images) => images.length === 5 && images.every(i => i.complete && i.naturalWidth > 0)"
    )
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    assert page.locator("main").evaluate("(el) => getComputedStyle(el).animationName") == "none"
    typing.press("Backspace")
    passage = page.locator("#passage").inner_text()
    typing.press_sequentially(passage[:-1], delay=2)
    assert typing.input_value() == passage[:-1]
    assert typing.evaluate("(el) => el.scrollWidth <= el.clientWidth + 1")
    assert typing.evaluate("(el) => el.scrollTop + el.clientHeight >= el.scrollHeight - 2")
    assert typing.evaluate("(el) => getComputedStyle(el).whiteSpace") == "pre-wrap"
    page.screenshot(path=str(ARTIFACTS / "wrapped-paragraph-typing.png"), full_page=True)
    page.get_by_role("button", name="Stop", exact=True).click()
    assert errors == [], errors


def test_guest_play_finish_replay_and_stop_without_save_requests(site, session):
    browser, context, page, errors = session
    api_requests = []
    page.on("request", lambda request: api_requests.append(request.url) if "/api/" in request.url else None)
    page.goto(site + "/login")
    page.get_by_role("link", name="Play as Guest", exact=True).click()
    playwright.expect(page).to_have_url(site + "/guest")
    playwright.expect(page.get_by_text("Guest practice", exact=True)).to_be_visible()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    typing.press_sequentially(page.locator("#passage").inner_text(), delay=5)
    playwright.expect(page.get_by_text("GUEST RESULT · NOT SAVED", exact=True)).to_be_visible()
    playwright.expect(page).to_have_url(site + "/guest")
    playwright.expect(page.locator("#guest-stats")).to_contain_text("WPM")
    page.get_by_role("button", name="Start race", exact=True).click()
    playwright.expect(page.locator("#guest-result")).to_be_hidden()
    playwright.expect(typing).to_have_value("")
    page.get_by_role("button", name="Stop", exact=True).click()
    playwright.expect(page.locator("#race-status")).to_contain_text("Race stopped")
    assert api_requests == []
    assert errors == []


def test_touch_keyboard_word_commits_and_saved_round_trip(site, session):
    browser, context, page, errors = session
    # Touch viewport and browser text insertion, not a physical phone keyboard.
    touch_context = browser.new_context(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    touch_context.tracing.start(screenshots=True, snapshots=True, sources=True)
    touch = touch_context.new_page()
    touch.on("pageerror", lambda error: errors.append(str(error)))
    try:
        create_account(touch, site, "touch_user")
        sign_in(touch, site, "touch_user")
        touch.get_by_role("link", name="Start a race", exact=True).tap()
        touch.get_by_role("button", name="Start race", exact=True).tap()
        typing = touch.get_by_label("Type the passage here", exact=True)
        playwright.expect(typing).to_be_enabled()
        typing.tap()
        passage = touch.locator("#passage").inner_text()
        # insert_text commits a word at once, unlike press_sequentially.
        touch.keyboard.insert_text("The ")
        playwright.expect(typing).to_have_value("The ")
        # Simulate the composition event sequence used by mobile IMEs.
        typing.dispatch_event("compositionstart", {"data": ""})
        typing.evaluate("""el => {
            el.value = "The hallway";
            el.dispatchEvent(new InputEvent("input", {
                bubbles: true, inputType: "insertCompositionText",
                data: "hallway", isComposing: true}));
        }""")
        typing.dispatch_event("compositionend", {"data": "hallway"})
        playwright.expect(typing).to_have_value("The hallway")
        # A replacement suggestion rewrites a suffix; every edit is still scored.
        typing.fill("The hallwax")
        playwright.expect(touch.locator("#mistakes")).to_have_text("1")
        typing.fill("The hallway")
        touch.keyboard.insert_text(passage[len("The hallway"):])
        playwright.expect(touch).to_have_url(re.compile(r"/results/"))
        result_url = touch.url
        touch.get_by_role("button", name="Sign out", exact=True).tap()
        sign_in(touch, site, "touch_user")
        saved = touch.get_by_role("link", name="View result", exact=True)
        playwright.expect(saved).to_have_count(1)
        saved.tap()
        playwright.expect(touch).to_have_url(result_url)
        assert touch.evaluate("document.documentElement.scrollWidth <= innerWidth")
        touch.screenshot(path=str(ARTIFACTS / "touch-saved-result.png"), full_page=True)
        # Layout checks cover narrow phone widths; no real device is claimed.
        for width in (320, 390):
            touch.set_viewport_size({"width": width, "height": 844})
            for route in ("/dashboard", "/account", "/race"):
                touch.goto(site + route)
                assert touch.evaluate("document.documentElement.scrollWidth <= innerWidth"), route
    finally:
        touch.screenshot(path=str(ARTIFACTS / "touch-final.png"), full_page=True)
        touch_context.tracing.stop(path=str(ARTIFACTS / "touch-trace.zip"))
        touch_context.close()
    assert errors == [], errors


def test_clean_words_roam_mistake_shake_and_finish(site, session):
    browser, context, page, errors = session
    create_account(page, site, "roaming_user")
    sign_in(page, site, "roaming_user")
    page.goto(site + "/race")
    page.get_by_label("Shadow scares", exact=True).check()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    passage = page.locator("#passage").inner_text()
    first_two = " ".join(passage.split()[:2])
    typing.press_sequentially(first_two[:-1])
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("letters-moving"))
    typing.press_sequentially(first_two[-1])
    playwright.expect(page.locator("#passage")).to_have_class(re.compile("letters-moving"))
    playwright.expect(typing).to_be_focused()
    assert typing.evaluate("el => getComputedStyle(el).transform") == "none"
    letters = page.locator(".passage-letter")
    assert letters.count() > 20
    assert letters.nth(0).get_attribute("style") != letters.nth(1).get_attribute("style")
    assert letters.nth(0).evaluate("el => getComputedStyle(el).animationName") == "letter-drift"
    assert page.locator("#passage").evaluate("el => getComputedStyle(el).transform") == "none"
    # Individual letters use a bounded frame and cannot move the typing field.
    assert page.locator("#passage").evaluate("""el => {
        const text = el.getBoundingClientRect(), stage = el.parentElement.getBoundingClientRect();
        return text.left >= stage.left && text.right <= stage.right + 1 &&
               text.top >= stage.top && text.bottom <= stage.bottom + 1;
    }""")
    page.get_by_label("Moving letters", exact=True).uncheck()
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("letters-moving"))
    page.get_by_label("Moving letters", exact=True).check()
    typing.focus()
    typing.press_sequentially("x")  # Expected next character is a space.
    playwright.expect(page.locator("#mistakes")).to_have_text("1")
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("letters-moving"))
    # Typing remains enabled while the two-second image and longer shake run.
    playwright.expect(page.locator("#shadow")).to_be_visible()
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    playwright.expect(typing).to_be_enabled()
    typing.press("Backspace")
    typing.press_sequentially(passage[len(first_two):], delay=3)
    playwright.expect(page).to_have_url(re.compile(r"/results/"))
    playwright.expect(page.get_by_text("RESULT SAVED TO YOUR ACCOUNT", exact=True)).to_be_visible()
    assert errors == [], errors


def test_reduced_motion_prevents_roaming(site, session):
    browser, context, page, errors = session
    page.emulate_media(reduced_motion="reduce")
    page.goto(site + "/guest")
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    typing.press_sequentially("The hallway")
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("letters-moving"))
    assert page.locator("#passage").evaluate("el => getComputedStyle(el).transform") == "none"
    page.get_by_label("Shadow scares", exact=True).check()
    page.get_by_label("Gentle light pulse", exact=True).check()
    typing.press_sequentially("x")
    assert page.locator(".light-wash").evaluate("el => getComputedStyle(el).animationName") == "none"
    assert page.locator("main").evaluate("el => getComputedStyle(el).animationName") == "none"
    page.get_by_role("button", name="Stop", exact=True).click()
    assert errors == [], errors


def test_all_five_supplied_scare_images_rotate(site, session):
    browser, context, page, errors = session
    page.clock.install()
    page.goto(site + "/guest")
    page.get_by_label("Shadow scares", exact=True).check()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    for number in range(1, 6):
        typing.press_sequentially("x")
        playwright.expect(page.locator("#shadow")).to_be_visible()
        visible = page.locator(".scare-face:not([hidden])")
        playwright.expect(visible).to_have_count(1)
        playwright.expect(visible).to_have_attribute("src", re.compile(rf"scare-{number}\.webp$"))
        assert visible.evaluate("img => img.complete && img.naturalWidth > 0")
        typing.press("Backspace")
        page.clock.fast_forward(7100)
    page.get_by_role("button", name="Stop", exact=True).click()
    playwright.expect(page.locator("#shadow")).to_be_hidden()
    assert errors == [], errors


def test_two_second_photo_five_more_shake_pulse_and_immediate_stop(site, session):
    from datetime import datetime, timezone
    browser, context, page, errors = session
    # Freeze the browser clock so effect boundary checks are deterministic.
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    pulse = page.get_by_label("Gentle light pulse", exact=True)
    playwright.expect(pulse).not_to_be_checked()
    page.get_by_label("Shadow scares", exact=True).check()
    pulse.check()
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    playwright.expect(page.locator("body")).to_have_class(re.compile("light-pulse"))
    assert page.locator(".light-wash").evaluate("el => getComputedStyle(el).animationDuration") == "3.5s"
    page.clock.fast_forward(1900)
    playwright.expect(page.locator("#shadow")).to_be_visible()
    # A new mistake during an active effect cannot restart or extend it.
    typing.press("Backspace")
    typing.press_sequentially("x")
    page.clock.fast_forward(200)
    playwright.expect(page.locator("#shadow")).to_be_hidden()
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    page.clock.fast_forward(4700)
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    page.clock.fast_forward(300)
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("jump-shake|light-pulse"))
    typing.press("Backspace")
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    # Keyboard toggles work while the screen moves; pointer stability is intentionally absent.
    pulse.focus()
    pulse.press("Space")
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("light-pulse"))
    page.get_by_label("Shadow scares", exact=True).focus()
    page.get_by_label("Shadow scares", exact=True).press("Space")
    playwright.expect(page.locator("#shadow")).to_be_hidden()
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("jump-shake"))
    page.get_by_role("button", name="Stop", exact=True).click()
    page.clock.fast_forward(8000)
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("jump-shake|light-pulse"))
    assert errors == [], errors


def test_shadow_approaches_retreats_caps_and_resets(site, session):
    browser, context, page, errors = session
    page.goto(site + "/guest")
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    meter = page.locator("#danger-meter")
    playwright.expect(meter).to_have_js_property("value", 20)
    typing.press_sequentially("The hallway")
    playwright.expect(meter).to_have_js_property("value", 4)
    playwright.expect(typing).to_be_focused()
    typing.press_sequentially("x")
    playwright.expect(meter).to_have_js_property("value", 24)
    playwright.expect(page.locator("#mistakes")).to_have_text("1")
    typing.fill("")
    typing.press_sequentially("The hallway")
    # Repeating already rewarded words does not push the shadow farther back.
    playwright.expect(meter).to_have_js_property("value", 24)
    typing.press_sequentially(" sparkled")
    playwright.expect(meter).to_have_js_property("value", 16)
    for unused in range(6):
        typing.press_sequentially("x")
        typing.press("Backspace")
    playwright.expect(meter).to_have_js_property("value", 100)
    playwright.expect(page.locator("#danger-state")).to_contain_text("Very close")
    playwright.expect(typing).to_be_enabled()
    page.get_by_label("Approaching shadow", exact=True).uncheck()
    playwright.expect(page.locator("#danger-panel")).to_be_hidden()
    page.get_by_label("Approaching shadow", exact=True).check()
    playwright.expect(page.locator("#danger-panel")).to_be_visible()
    page.get_by_role("button", name="Stop", exact=True).click()
    page.get_by_role("button", name="Start race", exact=True).click()
    playwright.expect(meter).to_have_js_property("value", 20)
    typing.press_sequentially(page.locator("#passage").inner_text(), delay=2)
    playwright.expect(page.locator("#guest-result")).to_be_visible()
    playwright.expect(meter).to_have_js_property("value", 0)
    assert errors == [], errors


def test_race_music_follows_sound_and_race_lifecycle(site, session):
    _, _, page, errors = session
    page.goto(site + "/guest")
    music = page.locator("#race-music")
    assert music.evaluate("(audio) => audio.loop && audio.paused")
    page.locator("#sound").check()
    assert music.evaluate("(audio) => audio.paused")
    page.locator("#start").click()
    page.wait_for_function("() => !document.querySelector('#race-music').paused")
    page.wait_for_function("() => document.querySelector('#race-music').currentTime > 0")
    assert not page.locator("#scares").is_checked()
    page.locator("#sound").uncheck()
    assert music.evaluate("(audio) => audio.paused")
    page.locator("#sound").check()
    page.wait_for_function("() => !document.querySelector('#race-music').paused")
    page.locator("#stop").click()
    assert music.evaluate("(audio) => audio.paused && audio.currentTime === 0")
    page.locator("#start").click()
    page.wait_for_function("() => !document.querySelector('#race-music').paused")
    passage = page.locator("#passage-choice option:checked").get_attribute("data-passage")
    page.locator("#typing").press_sequentially(passage)
    page.locator("#guest-result").wait_for(state="visible")
    assert music.evaluate("(audio) => audio.paused && audio.currentTime === 0")
    assert not errors


def test_scream_only_during_scare_and_mutes_immediately(site, session):
    _, _, page, errors = session
    if os.environ.get("BROWSER_ENGINE") == "webkit":
        pytest.skip("Real audio playback is unresolved in Linux WebKit; Chromium exercises playback.")
    page.goto(site + "/guest")
    scream = page.locator("#jump-sound")
    assert scream.evaluate("(a) => a.paused && !a.loop")
    page.locator("#sound").check()
    page.locator("#start").click()
    typing = page.locator("#typing")
    typing.press_sequentially("x")
    assert scream.evaluate("(a) => a.paused")
    typing.press("Backspace")
    page.locator("#scares").check()
    typing.press_sequentially("x")
    page.wait_for_function("() => document.querySelector('#jump-sound').currentTime > 0")
    page.locator("#sound").focus()
    page.locator("#sound").press("Space")
    assert scream.evaluate("(a) => a.paused && a.currentTime === 0")
    page.locator("#sound").press("Space")
    assert scream.evaluate("(a) => a.paused")
    page.locator("#stop").focus()
    page.locator("#stop").press("Enter")
    assert scream.evaluate("(a) => a.paused && a.currentTime === 0")
    assert not errors
