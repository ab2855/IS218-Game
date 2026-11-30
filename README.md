# PanicType — Integrated Build

A local account-based typing racer for IS218, by Ashlee Borges. Type an exact passage against a 40 WPM computer pacer; optional shadow scares respond to mistakes.

**Submission section:** https://ab2855.github.io/IS218-Game/integrated.html#integrated-build

- [Integrated Build source](docs/integrated.html)
- [Same evolving project record](PROJECT-RECORD.md)
- [Actual check receipts](CHECKS.md) · [Server tests](tests/test_app.py) · [Browser playthrough](BROWSER-PLAYTHROUGH.md)
- [Classmate feedback and next task](https://github.com/ab2855/IS218-Game/issues/1)
- [Pattern/AI experiment results](EXPERIMENT.md)
- [Research site](https://ab2855.github.io/IS218-Game/)
- [Distinct career research](https://ashlee-career-fieldnotes.miniaturewombat.chatgpt.site/)

## Open in VS Code

This is the same local Flask project, with a VS Code launch configuration added.

1. Open **PanicType.code-workspace** in VS Code (or use File → Open Folder and choose the project folder).
2. Install the recommended **Python** extension by Microsoft if VS Code offers it. Python 3.12+ must already be installed.
3. Press **F5**, choose **PanicType: Run game** if prompted, and wait for first-time dependency setup.
4. Open **http://127.0.0.1:4190** in your browser. The game screen still opens in a browser; VS Code runs the server.
5. Use the stop button in VS Code's debug toolbar to end the server.

Alternative: Terminal → Run Task → **PanicType: Run in terminal** (no debugger extension required).
Tests: Terminal → Run Task → **PanicType: Test server**.
Stop any previous copy before starting another; only one app can use port 4190.

The virtual environment and existing local instance data are reused. No shell activation command is required. F5 configuration was checked against Microsoft's Python debugging documentation; VS Code UI launch itself was not automated.

## Open the app on Windows

1. Install Python 3.12 or newer with **Add Python to PATH** selected if it is not already installed.
2. On GitHub choose **Code → Download ZIP**, then extract it.
3. Open the extracted IS218-Game folder and double-click **start-game.cmd**.
4. Wait for setup, then open **http://127.0.0.1:4190** in your browser.
5. Create a throwaway account, sign in and start a race. Keep the console open; Ctrl+C stops the server.

The first setup downloads dependencies from PyPI. Later launches reuse the virtual environment. Your accounts and results stay in the ignored instance folder. Deleting that folder deletes the local data.

Manual setup, from the repository folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

macOS/Linux: use `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt` and `.venv/bin/python run.py`.

**GitHub Pages hosts the research/evidence pages. It cannot run this Python backend.** The game runs on your computer first, matching the course's local-game option. No public app deployment is claimed.

## Connected experience

- Register, sign in and sign out using Flask-Login and expiring/revocable server session records.
- Choose one of three original passages, race the pacer and replay.
- Correct mistakes with Backspace; exact completion saves one server-calculated result.
- Private history, completed count, best speed, average accuracy and empty state.
- Update your own display name and saved scare/sound preferences.
- Change password after verifying the current password; all sessions end.
- Refresh/restart retains data. Owner-scoped queries protect records. Repeated and concurrent completions save once.

Effects default off. Enable shadow scares and sound only if wanted; there are no flashing effects. The race stop button remains usable during the brief shadow overlay.

## Rules and limits

Physical-keyboard append/backspace editing only; paste, selection editing, Delete and composition are unsupported in this version. Wrong inserted characters count as mistakes and must be removed before continuing. Deletion does not erase previous attempts. WPM counts all correct inserted attempts / 5 / minutes; accuracy is correct / all inserted attempts. Retyped correct characters count again. Outcomes compare server duration with passage length / 5 / 40 * 60 seconds. Exact equal durations tie. Stop or more than 180 seconds does not save a completed result.

Server timing includes request/network overhead. Browser event evidence can be fabricated, so this is not a cheat-proof leaderboard. Public multiplayer, rankings and mobile/input-method support are deferred. Session lifetime is 30 minutes from login. A save failure offers a retry for the same race.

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
