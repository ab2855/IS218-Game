# PanicType — Improve and Hand Off

A local account-based typing racer for IS218, by Ashlee Borges. Type an exact passage against a 30 WPM computer pacer; mistakes trigger surprise photos.

**Submission section:** https://ab2855.github.io/IS218-Game/handoff.html#improve-and-hand-off

[Current handoff and peer retry](docs/handoff.html#improve-and-hand-off) · [Completed review issue #2](https://github.com/ab2855/IS218-Game/issues/2). Earlier Integrated Build evidence below remains historical.

- [Integrated Build source](docs/integrated.html)
- [Same evolving project record](PROJECT-RECORD.md)
- [Actual check receipts](CHECKS.md) · [Server tests](tests/test_app.py) · [Browser playthrough](BROWSER-PLAYTHROUGH.md)
- [Classmate feedback and next task](https://github.com/ab2855/IS218-Game/issues/1)
- [Pattern/AI experiment results](EXPERIMENT.md)
- [Game website and setup](https://ab2855.github.io/IS218-Game/)
- [Project log](https://ab2855.github.io/IS218-Game/log.html)
- [Programming research](https://ab2855.github.io/IS218-Game/research.html)
- [Distinct career research](https://ashlee-career-fieldnotes.miniaturewombat.chatgpt.site/)

## Open the app on Windows

1. Install Python 3.12 or newer with **Add Python to PATH** selected if it is not already installed.
2. On GitHub choose **Code → Download ZIP**, then extract it.
3. Open the extracted IS218-Game folder and double-click **start-game.cmd**.
4. Wait for setup, then open **http://127.0.0.1:4190** in your browser.
5. Click **Play as Guest** to race immediately, or create an account to save scores. Keep the console open; Ctrl+C stops the server.

The first setup downloads dependencies from PyPI. Later launches reuse the virtual environment. Your accounts and results stay in the ignored instance folder. Deleting that folder deletes the local data.

Manual setup, from the repository folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

macOS/Linux: use `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python run.py`.

**GitHub Pages hosts the research/evidence pages. It cannot run this Python backend.** The game runs on your computer first, matching the course's local-game option. No public app deployment is claimed.

## Guest practice

Click **Play as Guest** on the sign-in page, or open **http://127.0.0.1:4190/guest** while the server is running. No registration is needed. Results stay in the current page and disappear on replay/reload; they are not saved to an account. Sign in for saved results, private history and account updates.

Historical November 30 [CI check](https://github.com/ab2855/IS218-Game/actions/runs/46460605674): **26 server tests and 4 browser tests passed**, including guest completion/replay/stop without save requests.

## Connected experience

- Register, sign in and sign out using Flask-Login and expiring/revocable server session records.
- Choose one of three original passages, race the pacer and replay.
- Correct mistakes with Backspace; exact completion saves one server-calculated result.
- Private history, completed count, best speed, average accuracy and empty state.
- Update your own display name and saved scare/sound preferences.
- Change password after verifying the current password; all sessions end.
- Refresh/restart retains data. Owner-scoped queries protect records. Repeated and concurrent completions save once.

Scares, sound and the gentle light pulse default off. Moving letters can be switched off separately. Enable Shadow scares for five locally bundled supplied photos, a two-second shaking photo followed by five more seconds of screen shake. Sound is separately optional; there are no rapid flashing effects. System reduced-motion disables shaking, letter motion and the optional slow light pulse. The stop button remains usable. Photo credits: [ASSETS.md](ASSETS.md).

Typing wraps into a paragraph and keeps the caret visible. With **Moving letters** enabled, each letter drifts independently after two correctly completed words. The typing box stays still. A mistake resets the clean-word streak and can trigger the optional scare. Stop, finish, the motion switch and system reduced-motion all stop roaming. All five photos from PanicType Photos.zip are imported and rotate on eligible mistakes. Their original bytes are preserved; unused old mask files were removed. See ASSETS.md.

## Rules and limits

Physical and phone keyboard commits are supported through browser-managed textarea input. Word suggestions and replacement edits are replayed into insert/delete events. Paste/drop and undo are blocked; phone/device verification is still pending. Wrong inserted characters count as mistakes and must be removed before continuing. Deletion does not erase previous attempts. WPM counts all correct inserted attempts / 5 / minutes; accuracy is correct / all inserted attempts. Retyped correct characters count again. Outcomes compare server duration with passage length / 5 / 40 * 60 seconds. Exact equal durations tie. Stop or more than 180 seconds does not save a completed result.

Server timing includes request/network overhead. Browser event evidence can be fabricated, so this is not a cheat-proof leaderboard. Public multiplayer and rankings are deferred. Mobile layout and committed-input checks are automated; physical phone keyboards still need a real test. Session lifetime is 30 minutes from login. A save failure offers a retry for the same race.

## Latest interface check

[November 30 run 46459047446](https://github.com/ab2855/IS218-Game/actions/runs/46459047446): **25 server tests and 3 browser tests passed**, including wrapped typing, caret scrolling, bundled image loading and reduced-motion behavior. Earlier receipts below remain historical.

## Run the checks

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
python scripts/check_site.py
node --check panictype/static/race.js
```

Actual November 30 result: **25 pytest tests passed** with CSRF enabled. See CHECKS.md for observed HTTP/database cases and explicit limits. Tests use temporary databases, synthetic accounts and an injected clock for expiry/duration; no real passwords are included.

Automated Chromium walkthrough: **2 browser tests passed**, and all **25 server tests passed again** in [GitHub Actions](https://github.com/ab2855/IS218-Game/actions/runs/46443407748). See [BROWSER-PLAYTHROUGH.md](BROWSER-PLAYTHROUGH.md) for actual steps, screenshots/traces and limits. Positive classmate concept feedback is recorded in issue #1. Human gameplay/retry, visual comfort, audible sound and real-device checks remain pending.

## Architecture and security

Interface: panictype/templates and static. Pure rules/experiment: panictype/rules.py. Flask routes enforce identity, CSRF, ownership and atomic result completion in panictype/__init__.py. SQLite stores users, login sessions and races. SQL uses parameters. Jinja escapes display names. Runtime keys and database are excluded from Git.

Local classroom build: run.py binds to loopback with debug off. Public hosting would need production WSGI/HTTPS, secure cookies, login throttling, operational controls and review; it is not configured here. Set PANICTYPE_SECRET_KEY for a managed deployment and PANICTYPE_HTTPS=1 only behind HTTPS. Do not commit either value.

## Sources and assistance

Original research sources and dates remain on the research site. [Flask-Login session management](https://flask-login.readthedocs.io/en/latest/) and [Flask-WTF CSRF](https://flask-wtf.readthedocs.io/en/1.2.x/csrf/) were rechecked November 30. ChatGPT assisted with implementation, tests and documentation. Ashlee supplied the concept and still needs to review/explain the code. Positive classmate concept feedback is recorded; human task-based gameplay testing/retry is not yet claimed. RPS-001 remains separate and unchanged.


## December 6 handoff: mobile web app

This is a browser-based web application, not an App Store package or standalone executable. Public course instructions allow local setup; extra Canvas-only requirements remain unverified. Use the signed-in journey for saved results; guest practice does not meet the account/history requirement by itself.

For an optional same-Wi-Fi phone demo, stop the regular server and run:

```powershell
.\.venv\Scripts\python.exe run.py --host 0.0.0.0
```

On Windows run `ipconfig` and find the active Wi-Fi IPv4 address. Open `http://COMPUTER-IP:4190` on the phone. Do not use 127.0.0.1 on the phone: that means the phone itself. Use throwaway demo credentials for local HTTP. Campus isolation or firewall rules may block the connection. Tap the typing area after Start to open the soft keyboard. Regular startup remains computer-only.

Actual December 6 local checks: **26 server tests passed**; JavaScript syntax and CLI help succeeded. Local browser pytest initially skipped (Playwright absent); GitHub CI installs Chromium/WebKit. Observed CI retry [47693580605](https://github.com/ab2855/IS218-Game/actions/runs/47693580605): **26 server tests and 5 browser scenarios passed in each of Chromium and WebKit**. First-run WebKit result overflow was fixed and retried. Latest receipts and pending human/phone checks: [Improve and Hand Off](docs/handoff.html#checks). Real reviewer task and retry are **not yet recorded**.

Local browser installation was attempted but failed building greenlet in the current Windows 32-bit Python environment. The game/server tests still run; browser CI uses Linux x64. Use supported 64-bit Python for local browser checks.

Run browser checks with `python -m pip install -r requirements-browser.txt`, `python -m playwright install chromium webkit`, and `python -m pytest e2e -v -p no:cacheprovider`. Set `BROWSER_ENGINE=webkit` in your shell to select WebKit; otherwise Chromium is used. CI uploads screenshots, traces and JUnit results for 30 days. These are synthetic browser checks, not a human peer or physical-phone test.

## Code reading guide

The source now has labeled sections:

- `panictype/static/race.js`: race state, live accuracy/progress, letter display, effect timing, start/stop, guest versus saved results and typing events.
- `panictype/rules.py`: passage limits, the tested course experiment, server event replay and WPM/accuracy calculations.
- `panictype/__init__.py`: database tables, account access, private history, profile/password updates and race save/ownership checks.

The old whole-passage roaming timer and old image zoom were removed. Letters are built once rather than rebuilt on every statistics update. The small Strategy comparison remains because the course experiment and tests use it.

Current effects: photo + shake for 2 seconds, then 5 more seconds of shake. No overlapping scares. The optional light pulse is a dim 3.5-second fade, not a strobe. Reduced motion and the effect switches stop animations. Stop, finish and replay clear effect timers.


## Approaching shadow

One optional shadow adds visual tension above the typing area. Each race starts at 20/100 proximity: mistakes add 20, and each new clean word removes 8. Repeating an already rewarded word gives no extra relief. Proximity stays between 0 and 100; it never changes scores, saving or the ability to type. Replay resets it, and the Approaching shadow checkbox hides it. Reduced motion removes its transitions. No monster types were added.

Checked December 7: 27 server tests and 10 browser scenarios passed in both Chromium and WebKit in [CI run 47891659939](https://github.com/ab2855/IS218-Game/actions/runs/47891659939). The new scenario checks approach, retreat, repeated-word protection, the cap, toggle, replay and completion. Manual browser input also showed clean words reducing proximity from 20 to 4, then a mistake raising it to 24 while typing remained focused. Human review and physical-phone testing remain pending.


## Hosted guest demo

Play directly at https://ab2855.github.io/IS218-Game/play.html . The How to Play popup appears before play. This is browser guest practice, not the Python account/history server; no online account-save claim is made. The existing account version is retained. Hosted snapshot uses the race assets and behavior reviewed during this demo update.
