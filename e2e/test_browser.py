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


def dismiss_guide(page):
    guide = page.locator("#how-to-play")
    page.wait_for_load_state("load")
    guide.wait_for(state="attached")
    if guide.is_visible():
        page.get_by_role("button", name="Got it", exact=True).click()
    playwright.expect(guide).not_to_be_visible()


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
    dismiss_guide(page)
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
    dismiss_guide(page)
    page.get_by_role("button", name="Start race", exact=True).click()
    playwright.expect(page.get_by_label("Type the passage here", exact=True)).to_be_focused()
    page.get_by_role("button", name="Stop", exact=True).click()
    playwright.expect(page.locator("#race-status")).to_contain_text("Race stopped")
    page.screenshot(path=str(ARTIFACTS / "narrow-race-screen.png"), full_page=True)
    assert errors == [], errors


def test_wrapped_typing_and_reduced_motion(site, session):
    browser, context, page, errors = session
    create_account(page, site, "paragraph_user")
    sign_in(page, site, "paragraph_user")
    page.set_viewport_size({"width": 390, "height": 844})
    page.emulate_media(reduced_motion="reduce")
    page.get_by_role("link", name="Start a race", exact=True).click()
    dismiss_guide(page)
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
    dismiss_guide(page)
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    typing.press_sequentially(page.locator("#passage").inner_text(), delay=5)
    playwright.expect(page.get_by_text("GUEST RESULT A� NOT SAVED", exact=True)).to_be_visible()
    playwright.expect(page).to_have_url(site + "/guest")
    playwright.expect(page.locator("#guest-stats")).to_contain_text("WPM")
    dismiss_guide(page)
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
        dismiss_guide(touch)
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
    dismiss_guide(page)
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
    dismiss_guide(page)
    page.get_by_role("button", name="Start race", exact=True).click()
    typing = page.get_by_label("Type the passage here", exact=True)
    playwright.expect(typing).to_be_enabled()
    typing.press_sequentially("The hallway")
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("letters-moving"))
    assert page.locator("#passage").evaluate("el => getComputedStyle(el).transform") == "none"
    typing.press_sequentially("x")
    assert page.locator(".light-wash").evaluate("el => getComputedStyle(el).animationName") == "none"
    assert page.locator("main").evaluate("el => getComputedStyle(el).animationName") == "none"
    page.get_by_role("button", name="Stop", exact=True).click()
    assert errors == [], errors


def test_photos_shuffle_without_repeats_and_cover_each_set(site, session):
    _, _, page, errors = session
    page.clock.install()
    page.goto(site + "/guest")
    dismiss_guide(page)
    page.locator("#start").click()
    typing = page.locator("#typing")
    seen = []
    for unused in range(10):
        typing.press_sequentially("x")
        visible = page.locator(".scare-face:not([hidden])")
        playwright.expect(page.locator("#shadow")).to_be_visible()
        playwright.expect(visible).to_have_count(1)
        src = visible.get_attribute("src")
        if seen:
            assert src != seen[-1]
        seen.append(src)
        assert visible.evaluate("img => img.complete && img.naturalWidth > 0")
        typing.press("Backspace")
        page.clock.fast_forward(7100)
    assert len(set(seen[:5])) == 5
    assert len(set(seen[5:])) == 5
    page.locator("#stop").click()
    assert not errors


def test_short_photo_then_five_second_shake_and_pulse(site, session):
    from datetime import datetime, timezone
    _, _, page, errors = session
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    dismiss_guide(page)
    playwright.expect(page.get_by_role("checkbox")).to_have_count(1)
    playwright.expect(page.get_by_label("Sound", exact=True)).to_be_visible()
    playwright.expect(page.locator("#danger-panel")).to_have_count(0)
    dismiss_guide(page)
    page.locator("#start").click()
    typing = page.locator("#typing")
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("light-pulse"))
    page.clock.fast_forward(1199)
    playwright.expect(page.locator("#shadow")).to_be_visible()
    page.clock.fast_forward(1)
    playwright.expect(page.locator("#shadow")).to_be_hidden()
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    playwright.expect(page.locator("body")).to_have_class(re.compile("light-pulse"))
    assert page.locator(".light-wash").evaluate("el => getComputedStyle(el).animationDuration") == "2s"
    typing.press("Backspace")
    typing.press_sequentially("x")
    page.clock.fast_forward(4999)
    playwright.expect(page.locator("body")).to_have_class(re.compile("jump-shake"))
    page.clock.fast_forward(1)
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("jump-shake|light-pulse"))
    typing.press("Backspace")
    typing.press_sequentially("x")
    playwright.expect(page.locator("#shadow")).to_be_visible()
    page.locator("#stop").focus()
    page.locator("#stop").press("Enter")
    playwright.expect(page.locator("#shadow")).to_be_hidden()
    playwright.expect(page.locator("body")).not_to_have_class(re.compile("jump-shake|light-pulse"))
    assert not errors


def test_race_music_follows_sound_and_race_lifecycle(site, session):
    if os.environ.get("BROWSER_ENGINE") == "webkit":
        pytest.skip("Linux WebKit audio playback remains unresolved; Chromium verifies audio.")
    _, _, page, errors = session
    page.goto(site + "/guest")
    dismiss_guide(page)
    music = page.locator("#race-music")
    assert music.evaluate("(audio) => audio.loop && audio.paused")
    page.locator("#sound").check()
    assert music.evaluate("(audio) => audio.paused")
    dismiss_guide(page)
    page.locator("#start").click()
    page.wait_for_function("() => !document.querySelector('#race-music').paused")
    page.wait_for_function("() => document.querySelector('#race-music').currentTime > 0")
    page.locator("#sound").uncheck()
    assert music.evaluate("(audio) => audio.paused")
    page.locator("#sound").check()
    page.wait_for_function("() => !document.querySelector('#race-music').paused")
    page.locator("#stop").click()
    assert music.evaluate("(audio) => audio.paused && audio.currentTime === 0")
    dismiss_guide(page)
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
    dismiss_guide(page)
    scream = page.locator("#jump-sound")
    assert scream.evaluate("(a) => a.paused && !a.loop")
    page.locator("#sound").check()
    dismiss_guide(page)
    page.locator("#start").click()
    typing = page.locator("#typing")
    typing.press_sequentially("The hallway")
    assert scream.evaluate("(a) => a.paused")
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



def test_target_hit_miss_flip_and_stop(site, session):
    from datetime import datetime, timezone
    _, _, page, errors = session
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    dismiss_guide(page)
    page.locator("#start").click()
    typing = page.locator("#typing")
    target = page.locator("#race-target")
    typing.press_sequentially("The hallway")
    playwright.expect(target).to_be_hidden()
    typing.press_sequentially(" sparkled")
    playwright.expect(target).to_be_visible()
    target.click()
    playwright.expect(target).to_be_hidden()
    playwright.expect(typing).to_be_focused()
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("upside-down"))
    typing.press_sequentially(" as rainbow unicorns")
    playwright.expect(target).to_be_visible()
    page.clock.fast_forward(2999)
    playwright.expect(target).to_be_visible()
    page.clock.fast_forward(1)
    playwright.expect(target).to_be_hidden()
    playwright.expect(page.locator("#passage")).to_have_class(re.compile("upside-down"))
    assert typing.evaluate("el => getComputedStyle(el).transform") == "none"
    typing.press_sequentially(" delivered")
    playwright.expect(typing).to_be_focused()
    page.clock.fast_forward(2999)
    playwright.expect(page.locator("#passage")).to_have_class(re.compile("upside-down"))
    page.clock.fast_forward(1)
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("upside-down"))
    page.locator("#stop").click()
    page.clock.fast_forward(10000)
    playwright.expect(target).to_be_hidden()
    dismiss_guide(page)
    page.locator("#start").click()
    playwright.expect(target).to_be_hidden()
    playwright.expect(page.locator("#behind-warning")).to_have_count(0)
    assert not errors


def test_target_pauses_through_scare_and_photo_zooms(site, session):
    from datetime import datetime, timezone
    _, _, page, errors = session
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    dismiss_guide(page)
    page.locator("#start").click()
    typing = page.locator("#typing")
    target = page.locator("#race-target")
    typing.press_sequentially("The hallway sparkled")
    page.clock.fast_forward(1000)
    typing.press_sequentially("x")
    playwright.expect(target).to_be_hidden()
    assert "scare-depth" in page.locator(".scare-face:not([hidden])").evaluate("el => getComputedStyle(el).animationName")
    page.clock.fast_forward(6199)
    playwright.expect(target).to_be_hidden()
    page.clock.fast_forward(1)
    playwright.expect(target).to_be_visible()
    page.clock.fast_forward(1999)
    playwright.expect(target).to_be_visible()
    page.clock.fast_forward(1)
    playwright.expect(page.locator("#passage")).to_have_class(re.compile("upside-down"))
    page.locator("#stop").focus()
    page.locator("#stop").press("Enter")
    playwright.expect(page.locator("#passage")).not_to_have_class(re.compile("upside-down"))
    assert not errors


def test_bubble_is_large_hops_and_pops_without_losing_typing_focus(site, session):
    from datetime import datetime, timezone
    _, _, page, errors = session
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    dismiss_guide(page)
    page.locator("#start").click()
    page.locator("#typing").press_sequentially("The hallway sparkled")
    bubble = page.locator("#race-target")
    before = bubble.bounding_box()
    assert before["width"] >= 80 and before["height"] >= 80
    page.mouse.move(0, 0)
    page.clock.fast_forward(750)
    after = bubble.bounding_box()
    assert (before["x"], before["y"]) != (after["x"], after["y"])
    typing_box = page.locator("#typing").bounding_box()
    assert after["y"] + after["height"] < typing_box["y"]
    bubble.click()
    playwright.expect(bubble).to_be_hidden()
    playwright.expect(page.locator("#bubble-pop")).to_be_visible()
    playwright.expect(page.locator("#typing")).to_be_focused()
    page.clock.fast_forward(240)
    playwright.expect(page.locator("#bubble-pop")).to_be_hidden()
    page.locator("#stop").click()
    page.clock.fast_forward(5000)
    playwright.expect(bubble).to_be_hidden()
    assert not errors


def test_preplay_guide_blocks_race_until_dismissed_and_reopens(site, session):
    _, _, page, errors = session
    page.goto(site + "/guest")
    guide = page.locator("#how-to-play")
    playwright.expect(guide).to_be_visible()
    playwright.expect(page.locator("#typing")).to_be_disabled()
    playwright.expect(guide).to_contain_text("30 WPM")
    page.get_by_role("button", name="Got it", exact=True).click()
    playwright.expect(guide).to_be_hidden()
    playwright.expect(page.locator("#start")).to_be_focused()
    page.get_by_role("button", name="How to play", exact=True).click()
    playwright.expect(guide).to_be_visible()
    page.keyboard.press("Escape")
    playwright.expect(guide).to_be_hidden()
    page.locator("#start").click()
    playwright.expect(page.locator("#typing")).to_be_enabled()
    playwright.expect(page.locator("#how-to-open")).to_be_disabled()
    assert not errors


def test_portfolio_link_returns_to_ashlees_portfolio(site, session):
    _, _, page, errors = session
    page.goto(site + "/guest")
    dismiss_guide(page)
    playwright.expect(page.get_by_role("link", name="Portfolio", exact=True)).to_have_attribute("href", "https://ab2855.github.io/IS218-Portfolio/")
    assert page.locator(".scare-face").count() == 5
    assert not errors


def test_photo_reaction_is_exclusively_paired_with_fifth_image(site, session):
    from datetime import datetime, timezone
    _, _, page, errors = session
    # Record play calls deterministically; real audio decoding is checked separately.
    page.add_init_script("""window.mediaPlays = [];
        HTMLMediaElement.prototype.play = function() {
            window.mediaPlays.push(this.id); return Promise.resolve();
        };""")
    page.clock.install(time=datetime(2030, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2030, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto(site + "/guest")
    dismiss_guide(page)
    page.locator("#sound").check()
    page.locator("#start").click()
    typing = page.locator("#typing")
    for number in range(1, 6):
        before = page.evaluate("window.mediaPlays.length")
        typing.press_sequentially("x")
        face = page.locator(".scare-face:not([hidden])")
        expected = "reaction-sound" if face.get_attribute("src").endswith("campus-5.webp") else "jump-sound"
        assert page.evaluate("window.mediaPlays.slice(" + str(before) + ")") == [expected]
        page.locator("#sound").focus()
        page.locator("#sound").press("Space")
        assert page.locator("#reaction-sound").evaluate("a => a.paused && a.currentTime === 0")
        assert page.locator("#jump-sound").evaluate("a => a.paused && a.currentTime === 0")
        page.locator("#sound").press("Space")
        typing.press("Backspace")
        page.clock.fast_forward(6200)
    page.locator("#sound").uncheck()
    for number in range(1, 6):
        before = page.evaluate("window.mediaPlays.length")
        typing.press_sequentially("x")
        assert page.evaluate("window.mediaPlays.length") == before
        typing.press("Backspace")
        page.clock.fast_forward(6200)
    assert not errors


