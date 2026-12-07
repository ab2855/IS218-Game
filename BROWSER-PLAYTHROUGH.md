# Current effect walkthrough

[Current CI run](https://github.com/ab2855/IS218-Game/actions/runs/47872010311) checks 27 server tests and 9 browser scenarios per engine. The effect build [47871605101](https://github.com/ab2855/IS218-Game/actions/runs/47871605101) passed **27 server tests and 9 browser scenarios in each engine** (Chromium: 4.74 s / 26.25 s; WebKit: 3.54 s / 36.44 s). The subsequent hidden-control fix passed the same 27/9 in Chromium (3.37 s / 25.98 s). Its final WebKit run is still in dependency setup at publication; follow the current CI link for that result.

The new deterministic timing scenario verifies a two-second photo plus five further seconds of shaking, no overlapping/restarted effects, optional gentle pulse, immediate keyboard controls and timer cleanup. Existing scenarios cover saved-result return, account/privacy updates, touch-input simulation, five-photo rotation, independent letters and reduced motion. This is automated evidence, not a real classmate retry.

---

## Earlier walkthroughs

# Latest browser playthrough — December 6, 2026

[Improve and Hand Off](https://ab2855.github.io/IS218-Game/handoff.html#improve-and-hand-off) · [Passing CI 47693580605](https://github.com/ab2855/IS218-Game/actions/runs/47693580605) · [Human review still open](https://github.com/ab2855/IS218-Game/issues/2).

Observed: 5 scenarios passed in Chromium (18.75 s) and WebKit (23.56 s). Each job also passed all 26 server tests. Added touch-viewport word/composition commits, replacement correction, complete server save, sign-out/in and return to the same result; narrow history/account/race layouts at 320/390 pixels. Browser source: [e2e/test_browser.py](e2e/test_browser.py).

Initial CI found result statistics overflow in mobile WebKit; CSS grid shrinking/wrapping fixed it and the same test passed on retry. See [initial failure](https://github.com/ab2855/IS218-Game/actions/runs/47693289931) and [fix](https://github.com/ab2855/IS218-Game/commit/3eaf31a1f937d16c0987413892957d66d8163010).

This is automated evidence. Composition events are simulated; no actual phone keyboard, human classmate or coached/uncoached human retry is claimed. Ashlee confirmed the real review is not yet done. Each CI job uploads synthetic screenshots, a touch trace and JUnit evidence for 30 days. Local browser dependencies could not install under Windows 32-bit Python (greenlet build failure); the browser checks ran in Linux x64 CI.

---

## Earlier playthrough record (historical)

# Automated browser playthrough — November 30, 2026

**Observed result:** 2 browser tests passed in 9.92 seconds; 25 server/rule regression tests passed in 3.80 seconds in the same GitHub Actions run.

- [Successful workflow run](https://github.com/ab2855/IS218-Game/actions/runs/46443407748)
- Tested revision: [a1c7d1e0f84ce94bbeb0952c9858a80004479282](https://github.com/ab2855/IS218-Game/commit/a1c7d1e0f84ce94bbeb0952c9858a80004479282)
- [Browser test source](e2e/test_browser.py) · [Workflow](.github/workflows/browser-playthrough.yml)
- [Screenshots, Playwright traces and XML results](https://github.com/ab2855/IS218-Game/actions/runs/46443407748/artifacts/15391535799)

The artifact is retained for seven days and may require GitHub sign-in. Test source, workflow logs and this written receipt remain available afterward. It includes desktop-saved-result.png, narrow-race-screen.png, final screenshots, trace ZIPs, browser-results.xml and server-results.xml. These are automated captures; no claim of human visual inspection is made.

## Environment and method

GitHub-hosted Ubuntu 24.04, Python 3.12.16, Playwright 1.56.0 and its headless Chromium. Flask served real rendered pages on an ephemeral loopback port using a temporary SQLite database. Inputs used browser typing/click/keyboard APIs and the app's actual JavaScript. No server mocking or direct result injection bypassed the race. Synthetic credentials only; no real account data.

Commands:

```sh
python -m pip install -r requirements-browser.txt
python -m playwright install --with-deps chromium
python -m pytest tests -q -p no:cacheprovider --junitxml=artifacts/server-results.xml
python -m pytest e2e -v -p no:cacheprovider --junitxml=artifacts/browser-results.xml
```

## Observed walkthrough

| Task | Actual assertion / outcome |
| --- | --- |
| Register | Synthetic account created through the rendered form; redirected to sign-in. |
| Wrong password | Error visible; correct sign-in then showed the empty dashboard. |
| Start race | Passage loaded, typing enabled and actual browser keyboard input processed. |
| Mistake and scare | Inserted x against a passage beginning T; mistake counter became 1, error styling applied and shadow became visible. |
| Correct and finish | Backspace removed error; typing the full passage led to the saved-result page with one mistake. |
| Private saved history | History contained exactly one result before and after page reload. |
| Second account | New user saw empty history; visiting the first user's saved URL returned 404. |
| Display-name update | Saved profile displayed the updated name on the dashboard. |
| Wrong current password | Password form displayed the rejection message. |
| Password change | Correct current password accepted; current and separately signed-in browser sessions both ended. |
| Old/new password | Old password rejected; new password accepted; saved history still present. |
| Sign-out | Private dashboard visit redirected to sign-in. |
| Narrow-screen keyboard | At 390×844, Tab reached username and password; keyboard submit signed in, dashboard/race had no horizontal overflow. |
| Focus and stop | Start moved focus to typing; Stop displayed cancellation. |
| JavaScript execution | No pageerror events in the primary desktop and narrow contexts. |

Desktop context was 1280×900. Tests are automation, not a real phone or a classmate playthrough.

## Setup failure and correction

[First attempt](https://github.com/ab2855/IS218-Game/actions/runs/46443173932) stopped before tests: ubuntu-latest selected Ubuntu 26.04, unsupported by this pinned Playwright version. [Correction](https://github.com/ab2855/IS218-Game/commit/a1c7d1e0f84ce94bbeb0952c9858a80004479282) pinned Ubuntu 24.04. The following run installed the browser and passed. The failed setup is not described as a gameplay failure or hidden.

## Limits / next checks

No audible-sound check, real-phone test, human visual/comfort review, extended cooldown timing study, paste/composition matrix or classmate gameplay/retry is claimed. Headless shadow visibility and basic narrow overflow assertions do not establish visual quality or accessibility completeness.

## Classmate feedback

Ashlee reported positive concept feedback: a classmate really liked the idea and thought the concept was really cool. Decision: retain the concept. See [issue #1](https://github.com/ab2855/IS218-Game/issues/1). This feedback is separate from the automated walkthrough. The real classmate task and reviewer retry remain open.
