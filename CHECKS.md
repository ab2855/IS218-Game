# Current checks — annotated code and updated effects

Tested code: [e481ecf](https://github.com/ab2855/IS218-Game/commit/e481ecf8d89caa80f9971fc11c623cfd4d314de6).
[CI run 47872010311](https://github.com/ab2855/IS218-Game/actions/runs/47872010311).
The effect build [47871605101](https://github.com/ab2855/IS218-Game/actions/runs/47871605101) passed **27 server tests and 9 browser scenarios in each engine** (Chromium: 4.74 s / 26.25 s; WebKit: 3.54 s / 36.44 s). The subsequent hidden-control fix passed the same 27/9 in Chromium (3.37 s / 25.98 s). Its final WebKit run is still in dependency setup at publication; follow the current CI link for that result.

Observed locally: 27 server tests passed in 7.81 s; JavaScript syntax passed; AST import inspection found no unused imports in the app/rules modules. A local guest browser check confirmed 154 independently animated letters, accurate text entry and stopping. HTML validation resolved 6 pages, 32 IDs and 148 local references before the final receipt links.

New coverage:
- Photo still visible at 1.9 seconds and hidden after 2 seconds; shake continues until 7 seconds total.
- Additional mistakes cannot restart/extend an active effect.
- Optional light pulse defaults off and uses a 3.5-second fade.
- Keyboard switches stop pulse/scares immediately; Stop clears timers without later reactivation.
- Two clean words activate independent letter motion; a mistake, switch or reduced motion stops it.
- Input remains usable, exact race completion still saves, all five photos rotate, and the save-retry control stays hidden in normal play.
- Reduced motion suppresses letter, shake and light animations.

The first [run 47871094751](https://github.com/ab2855/IS218-Game/actions/runs/47871094751) passed 27 server tests and 8/9 browser scenarios in each engine. The timing test's pointer uncheck waited forever for a moving checkbox while its fake clock was paused. The corrected test uses keyboard focus/Space, preserving the immediate-stop assertion rather than deleting it.

The old whole-passage movement timer/function, old image zoom and per-tick passage rebuild were removed. Course pattern-comparison functions remain used by their experiment tests. No account data or required learning evidence was deleted.

Browser checks are synthetic; physical-phone testing and the real classmate task/retry remain pending.

---

## Earlier receipts

# Supplied-photo integration — latest checks

Photo commit: [824cde9](https://github.com/ab2855/IS218-Game/commit/824cde9a3429409bd86c5eaa3778fb28c84736d6).
Portable MIME fix: [8d83a77](https://github.com/ab2855/IS218-Game/commit/8d83a7713f2ef33691865f428b15940c05d92f0b).
[Passing browser CI](https://github.com/ab2855/IS218-Game/actions/runs/47733532774).

Observed CI run 47733532774: **27 server tests and all 8 browser scenarios passed in each of Chromium and WebKit**, including all five photo loads and rotation.

Observed locally: **27 server tests passed in 6.39 s**. All five static photo URLs returned 200 with image/webp and exact supplied bytes. The guest page rendered five image elements. The first local check caught application/octet-stream from Windows MIME mapping; explicit registration and a simulated-bad-mapping regression test fixed it.

Browser test coverage now includes all five supplied images loading and rotating one per eligible mistake, with cooldown advanced by Playwright's test clock. Existing account/private-history, password, touch input, guest, roaming, mistake feedback and reduced-motion scenarios remain. No new human or physical-phone observation is claimed.

HTML file/fragment validation: 4 pages, 27 IDs, 116 references passed before receipt updates. External URLs and real peer retry remain separate checks. Photo hashes and supplied filenames: [ASSETS.md](ASSETS.md).

---

## Earlier receipts (historical)

# Latest gameplay checks — longer shake and moving passage

Tested commit: [c8ba86c](https://github.com/ab2855/IS218-Game/commit/c8ba86c5b29fddc351d9a631506c39adea1ead00).
[CI run 47727428461](https://github.com/ab2855/IS218-Game/actions/runs/47727428461): both Chromium and WebKit passed server tests and the 7 browser scenarios.

Observed locally: 26 server tests passed in 6.97 s; JS syntax passed; research file/fragment validation passed (4 pages, 27 IDs, 115 references).

New browser coverage: no movement before the second word is complete; movement after two clean words; typing focus retained and input untransformed; passage contained in its frame; off switch; mistakes reset movement and still trigger the optional scare; quick image hidden while the longer shake continues; shake ends; typing completes and server result saves; reduced motion suppresses roaming. Earlier account, privacy, password, guest and touch-input scenarios remain included.

Pending: replacement of the five requested photos (attachment import failed; original photos unchanged), physical phone checks and real classmate retry. No human or device check is inferred from CI.

---

## Earlier receipts

# Latest checks — December 6, 2026

Commit tested: [3eaf31a1f937d16c0987413892957d66d8163010](https://github.com/ab2855/IS218-Game/commit/3eaf31a1f937d16c0987413892957d66d8163010).
[Passing cross-browser CI run 47693580605](https://github.com/ab2855/IS218-Game/actions/runs/47693580605).

| Check | Observed outcome |
| --- | --- |
| Local .venv Python: pytest tests -q -p no:cacheprovider | 26 passed in 12.93 s |
| CI Chromium job 146221363974: server tests | 26 passed in 3.68 s |
| CI Chromium: browser walkthrough | 5 passed in 18.75 s |
| CI WebKit job 146221364246: server tests | 26 passed in 5.12 s |
| CI WebKit: browser walkthrough | 5 passed in 23.56 s |
| node --check panictype/static/race.js | Exit 0 |
| .venv Python run.py --help | Exit 0; optional --host shown |
| Launcher copy in a folder without project files, invoked with cmd and input to pass pause | Extract All / keep requirements.txt, run.py, panictype together message observed |
| python scripts/check_site.py | PASS: four HTML pages; all local file/fragment targets resolve |
| Local handoff browser preview at 390 x 844 | Rendered; page width 375 <= viewport 390; no horizontal page overflow |

Five browser scenarios: complete account/race/history/password journey (including second account and all-session revocation); keyboard/narrow layout; wrapped typing/reduced motion/photo load; guest finish/replay/stop with no save API; touch viewport word commit/composition/suffix replacement, sign-out/in and same result, plus account/history/race at 320 and 390 pixels.

CI screenshots, traces and JUnit receipts are uploaded separately for each engine, retention 30 days. Synthetic accounts and temporary databases only. The initial [run 47693289931](https://github.com/ab2855/IS218-Game/actions/runs/47693289931) passed Chromium 5/5 but WebKit 4/5: result-screen overflow. The CSS fix was verified by the passing retry; the failure has not been hidden.

Attempted locally: browser pytest skipped (Playwright absent). Installing requirements-browser.txt then failed building greenlet under Windows 32-bit Python; no local browser pass is claimed. CI uses supported Linux x64 and installs both engines.

Not observed: real classmate full task/retry (Ashlee confirmed not yet), physical Android/iPhone soft keyboard, actual same-Wi-Fi phone access, native installation, fresh ZIP/double-click setup, full external-link/reciprocal career-link verification. Public course source accepts a local web app; private Canvas-specific mobile/native wording remains unverified. Next steps and reviewer task: [issue #2](https://github.com/ab2855/IS218-Game/issues/2).

---

## Historical check receipts

# Check receipts — updated 2026-11-19

Scope: Plan-stage static research documentation. No playable game or account backend.

## Observed
- Repository inspection found only the initial README; no existing application or project record was overwritten.
- Read the instructor's individual-project brief, full-game example and project-record template through their GitHub source after direct course retrieval failed.
- Original Flask, Flask-Login, Werkzeug, Flask-WTF, SQLite, MDN and OWASP documentation was inspected with AI assistance; relevant evidence and dates are on the site. Student verification remains pending.
- In-memory static validation before push: **12 unique HTML IDs; 28 href/src references inspected; all fragment targets and local file targets resolve**. JavaScript string inspection was used because local execution became unavailable.
- Arithmetic fixture reviewed: 250 / 5 / 1 = 50 WPM; 250 / 260 * 100 = 96.15% rounded. No scoring code tested.

## Publication status
Source prepared for main:/docs. **GitHub Pages enablement and live deployment are not verified.** Intended address: https://ab2855.github.io/IS218-Game/.

The GitHub connection exposes repository writes but no Pages administration. Browser/computer tools and local execution became unavailable during the task. To enable publication: Settings → Pages → Deploy from a branch → main → /docs → Save. Confirm GitHub's build and open the URL before claiming a live site.

## Not run / pending
- Python checker execution: script supplied, not executed in this session.
- Desktop/narrow-screen browser layout, keyboard navigation and focus checks.
- External-link availability sweep; retrieved source pages may change.
- Human peer source/choice/assumption review, issue decision, accepted change and reviewer retry.
- Student verification and explanation of AI-assisted research.
- Reciprocal link from the career site and access for a signed-out reviewer.
- All game/security/persistence tests; no backend exists.
- Creative cooldown comparison and Strategy-versus-conditional experiment.
- CI: no workflow run is claimed.

## Reproduce
Run `python scripts/check_site.py` from the repository root. It checks IDs, fragments and local references, not browser behavior or remote URL availability.

Preview: `python -m http.server 8000 --directory docs`, then open http://localhost:8000/. Optional Google Fonts have system fallbacks. This documentation has no JavaScript or package dependency.

## November 19 Plan/SPEC checkpoint

- Authority: the student's pasted IS218-003 clarification says plan/SPEC only; no working application required. The private Canvas announcement could not be retrieved. No independent announcement access is claimed.
- Compared the published repository contents with the supplied prompt. Added docs/spec.html and a prominent link from the research home page; continued PROJECT-RECORD.md.
- Updated SPEC covers chosen game/audience, scope, stack, rules, five stories, account/data architecture, security responsibilities, planned checks, creative/pattern alternatives and AI disclosure.
- Actual command run locally: `python scripts/check_site.py` → **PASS: 2 HTML pages, 13 IDs, 43 references; all local targets resolve.** Updated checker covers all HTML pages and cross-page fragments.
- Application fixture arithmetic reviewed: 250/5/1 = 50 WPM; 260−250 = 10 mistakes; 250/260×100 = 96.15% rounded. This is not an application test result.
- GitHub issue search returned no issues. No human review or reviewer retry is claimed.
- Web retrieval of the intended research URL was unsuccessful; curl failed DNS resolution. These tool failures do not establish whether the website is down or Pages is disabled. No current public-deployment result is claimed.
- GitHub Actions query returned zero workflow runs at the time of inspection.

### Still pending

1. Verify the live research-site and SPEC URLs in a normal browser; if necessary set Pages to main:/docs. Publication administration is not exposed by the connected GitHub tool.
2. Real classmate review, actual issue/decision/change/check/retry and participation as owner/reviewer.
3. Career-site reciprocal link and signed-out access.
4. Student source verification and ability to explain design/AI help.
5. All application checks T1–T4 and experiments P1/E1. These remain planned, not run; the November 19 checkpoint does not require implementing them early.

Primary future check T1: save one completed race twice as user A and expect one row; restart and fresh login retain it; user B and signed-out visitors cannot read it. See docs/spec.html for the full expected steps.

Earlier November 12 receipts above are historical; “not run” entries refer to that session unless superseded here. Browser layout/focus checks remain unrun.

## November 30 · Integrated Build (supersedes planned app checks)

Actual command in virtual environment: python -m pytest -q -p no:cacheprovider.
**25 passed in 5.90s.** Python 3.12.5 / Windows; Flask 3.1.2, Flask-Login 0.6.3, Flask-WTF 1.2.2, pytest 8.4.2, Werkzeug 3.1.9. CSRF enabled; synthetic accounts and temporary SQLite databases.

| Required case | Observed |
| --- | --- |
| Wrong password | HTTP 401/error text/private dashboard inaccessible |
| Second user | 404 for another owner's result/finish/cancel; history excludes that record |
| Expired session | Injected clock +1801 sec; private page redirects, save 401, race remains unsaved |
| Repeated completion | 201 then 200/duplicate=true/same URL; one completed row |
| Concurrent completion | Two simultaneous clients, 201+200, one completed row |

Additional passing cases: empty state, exact race/result/history, fresh app instance and login retain result, display-name/preferences, forged form user ID ignored, wrong current password, successful password change revokes all sessions, old password fails/new works, copied cookie denied after logout, missing/invalid CSRF 400, signed-out API denied, invalid/canceled/late race rejection, forged timing/WPM ignored, password hash/escaped name, independent scoring and all pacer outcomes.

P1 Strategy/conditional timestamp outputs and reset passed; see EXPERIMENT.md. It is not a human engagement study.

Actual JavaScript syntax command: node --check panictype/static/race.js → exit 0.
Actual static check: python scripts/check_site.py → PASS: 3 HTML pages, 14 IDs, 66 references; all local targets resolve. Run entrypoint syntax also passed.
Final pytest rerun after rejecting a non-string passage ID: **25 passed in 5.96s**. The earlier 5.90s run is preserved above.
Official Flask-Login and Flask-WTF CSRF documentation rechecked November 30. Historical source dates are preserved. GitHub reported earlier successful Pages run 44566957821; current publication is checked after push.

Limits/pending: Flask HTTP test client and actual SQLite transactions are not a browser walkthrough. Expiry/duration use injected time, not a wall-clock wait. Browser keyboard/layout/focus/audio/scares, real peer feedback/change/retry, creative E1, student explanation and career reciprocal link remain pending. Public game hosting is not configured; the local server stores real persistent data on disk. No production or cheat-proof security claim. No new CI test workflow run is claimed.

## November 30 · Browser and peer-feedback update

- [Peer concept feedback](https://github.com/ab2855/IS218-Game/issues/1): Ashlee reports a classmate liked the idea and called the concept cool. Record as paraphrased concept feedback; no reviewer name/date/version/task was supplied. Retain concept; task and retry remain open.
- [Run 46443173932](https://github.com/ab2855/IS218-Game/actions/runs/46443173932): attempted, failed during browser setup on unsupported Ubuntu 26.04. Browser/server steps were skipped; no gameplay result from this run.
- [Runner correction](https://github.com/ab2855/IS218-Game/commit/a1c7d1e0f84ce94bbeb0952c9858a80004479282): pinned Ubuntu 24.04.
- [Run 46443407748](https://github.com/ab2855/IS218-Game/actions/runs/46443407748): **observed success: 25 server tests in 3.80s and 2 Chromium browser tests in 9.92s**. Real browser UI and Flask server, synthetic data/temporary database. [Detailed walkthrough](BROWSER-PLAYTHROUGH.md).
- Captured desktop/narrow screenshots, Playwright traces and JUnit XML uploaded as browser-playthrough-evidence. Retention seven days; may require GitHub sign-in. Captures were produced by automation; no human image review is claimed.
- Remaining checks: audio, real phone/device, broader paste/composition behavior, visual/comfort review, extended cooldown timing, human gameplay/reviewer retry and career reciprocal link.
- Prior “browser unrun/no CI” notes are historical; the scoped browser tasks now have the linked CI evidence.

Documentation check after adding the feedback/browser sections: python scripts/check_site.py → PASS: 3 HTML pages, 16 IDs, 70 references; all local targets resolve.

## November 30 · Paragraph typing and quicker mask scares

Ashlee reported that the single-line typing field hid typed text, and requested a scarier/quicker effect. Replaced it with a five-row, vertically resizable textarea with soft wrapping and automatic caret scrolling. Added two locally bundled, non-graphic Unsplash mask photos with credits in ASSETS.md. Photo scares alternate on mistakes, appear immediately, last 220 ms (previously 450 ms), and include a 180 ms screen jolt. The three-second cooldown is retained. Effects remain opt-in; system reduced-motion disables image lunge/shake. No flashing added.

Verified in [CI run 46459047446](https://github.com/ab2855/IS218-Game/actions/runs/46459047446) at revision f59b9ed2db815dc767d02d44cc64aa016172d11e: **25 server tests passed in 4.23s; 3 browser tests passed in 13.36s**. New test covers textarea markup, local image loading, no horizontal typing overflow, caret scroll-to-bottom, and reduced-motion behavior at 390x844. Existing full-race/account/history checks passed. [Screenshots/traces](https://github.com/ab2855/IS218-Game/actions/runs/46459047446/artifacts/15398155398) include wrapped-paragraph-typing.png (seven-day artifact retention). Human audio/comfort and broader device checks remain pending.

## November 30 · Optional guest practice

Added Play as Guest links on sign-in/registration and a public /guest screen. Guest play uses the same paragraph typing, pacer and optional scares, with a temporary browser-only result summary, replay and stop. It sends no account/race save requests and does not create users or race records. Guest results cannot be attached retroactively to an account. Account routes and save APIs remain protected; login is still required for persisted results, private history and account maintenance. No database migration is needed.

Server check test_guest_practice_needs_no_account_and_keeps_private_routes_protected verifies guest access, no saved rows, private-route protection and signed-out save rejection. Browser test test_guest_play_finish_replay_and_stop_without_save_requests exercises the guest button, completed race/summary, replay reset and cancellation, and asserts no /api/ requests.

Observed CI run https://github.com/ab2855/IS218-Game/actions/runs/46460605674 at revision 3cd4fcf0da10c5e2c3f3c59d5e09f4c80006343e: **26 server tests passed in 3.20s and 4 browser tests passed in 13.78s**. Guest race/replay/stop generated no save API requests; original account, security and paragraph/scare tests passed. Screenshots/traces: https://github.com/ab2855/IS218-Game/actions/runs/46460605674/artifacts/15397479955 (seven-day retention). Human playtesting limits from earlier receipts still apply.
