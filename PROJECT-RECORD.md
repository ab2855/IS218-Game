# Latest passage update — cheerful stories

Ashlee requested kindhearted paragraphs as a humorous contrast with the horror effects. The three playable passages now feature rainbow unicorns delivering cupcakes, a tea party with kind animals, and a picnic train of puppies and penguins. They are 181–182 characters long, close to the original race lengths. Existing passage IDs remain stable; completed account records are not deleted.

The website preview and project log reflect the new tone. Scoring, account access, saved-history rules and effects are unchanged. AI drafted the wording from Ashlee's idea; no human preference test is claimed.

Observed: 27 local server tests passed. Browser CI was triggered for [47888053069](https://github.com/ab2855/IS218-Game/actions/runs/47888053069); it was in_progress when this note was written. A running check is not recorded as a pass. Real classmate retry and physical-phone testing remain separate pending work.

---

# Latest gameplay update — annotated code, independent letters and longer effects

Requested by Ashlee during owner testing. This is owner feedback, not a real classmate review.

- Added labeled source sections for race state, accuracy/progress, typing events, effect timers, results/saves, account security and ownership checks.
- Removed whole-paragraph movement timers/functions and the old image zoom. Letters are created once per passage, rather than rebuilding the passage every statistics tick.
- Two clean words start independent letter drift. A mistake resets the streak. Motion stays inside the passage frame; typing is still possible.
- Photo + shake lasts 2000 ms, followed by 5000 ms more shake. Scares do not overlap or extend one another. Stop, completion, replay and switching scares off clear the effects.
- Added an optional dim light pulse, a smooth 3500 ms fade instead of rapid/high-contrast flashing. It defaults off. Reduced motion disables letter animation, shake and lighting animation.
- Local browser inspection found an unwanted visible Retry saving control during normal play; the hidden-attribute rule now keeps it hidden until a save actually fails.
- The Strategy comparison functions remain because course experiment tests use them. An AST import check found no unused imports in the app or rules module.

Observed locally: JavaScript syntax passed; 27 server tests passed in 7.81 s; a guest browser walkthrough confirmed 154 independently animated letters, two-word activation, retained typing and Stop. The browser walkthrough was performed by AI, not a real peer or physical phone.

The first CI timing run passed the existing 8 scenarios but timed out waiting to pointer-click a deliberately shaking checkbox while the test clock was frozen. The deterministic test now uses keyboard toggles to verify immediate control behavior. Failed run: https://github.com/ab2855/IS218-Game/actions/runs/47871094751 . Latest run results are linked in CHECKS.md. The effect build passed 27 server checks and 9 browser scenarios in both engines. The final hidden-control follow-up passed Chromium; WebKit dependency setup is still pending.

Real classmate task/retry and physical-phone checks remain pending.

---

# Latest update — all five supplied photos imported

The ZIP import succeeded. All five images from **PanicType Photos.zip** are bundled as `scare-1.webp` through `scare-5.webp`, preserving their original bytes. The jumpscare cycles through all five, centers the image with its aspect ratio preserved, and no longer references the two old mask photos. [Image record and hashes](ASSETS.md).

Photo change: [824cde9](https://github.com/ab2855/IS218-Game/commit/824cde9a3429409bd86c5eaa3778fb28c84736d6).
Windows MIME fix: [8d83a77](https://github.com/ab2855/IS218-Game/commit/8d83a7713f2ef33691865f428b15940c05d92f0b). The local check initially found WebP responses labeled application/octet-stream by the Windows MIME mapping. Explicit WebP registration fixes the response type; a regression check simulates the bad system mapping.

Observed locally: 27 server tests passed in 6.39 s. All five image URLs returned 200, image/webp and exactly the supplied bytes. Guest page rendered five image elements. Each supplied picture was visually checked against the requested set. Observed CI run 47733532774: **27 server tests and all 8 browser scenarios passed in each of Chromium and WebKit**, including all five photo loads and rotation.

The 900 ms shake, quick 220 ms image cut, three-second cooldown, clean-word roaming and reduced-motion controls are retained. Physical-phone and real-classmate retry remain pending. Previous failed photo imports below are historical, not the current status.

---

## Latest gameplay change: clean words and longer shake

Code: [c8ba86c](https://github.com/ab2855/IS218-Game/commit/c8ba86c5b29fddc351d9a631506c39adea1ead00).

Requested by Ashlee: use five supplied photos, extend shake and move words after two clean words while typing/mistake feedback continue.

Implemented: the reading passage roams within a bounded frame after two complete words without an intervening mistake. The input box and controls are not part of this movement. A mistake resets the streak; the word containing that mistake does not count toward the next two clean words. Turning Moving words off, stopping, finishing or reduced motion disables roaming. The optional screen shake lasts 900 ms (five 180 ms cycles) while the quick image cut remains 220 ms, with the same 3 s cooldown. Events and server scoring are unchanged.

Pending: the requested photos could not be imported from the attachments. The existing two bundled mask photos remain; no replacement is claimed. Real classmate and physical-phone tests remain pending.

Checks: 26 local server tests passed in 6.97 s; JS syntax passed. Browser CI: https://github.com/ab2855/IS218-Game/actions/runs/47727428461 — Chromium and WebKit both passed the server and 7 browser scenarios. Tests cover the two-word threshold, movement toggle, containment, focus/continued typing, mistake reset, longer shake, saved finish and reduced motion. These are automated checks, not physical-phone or peer observations.

---

# Current checkpoint — Improve and Hand Off (December 6, 2026)

Submission: https://ab2855.github.io/IS218-Game/handoff.html#improve-and-hand-off
Repository and runnable source: https://github.com/ab2855/IS218-Game
Issue and real review task: https://github.com/ab2855/IS218-Game/issues/2

Changed: phone word/composition commits now use one textarea-to-event adapter; touch targets are larger; long statistics wrap on mobile WebKit; optional LAN host argument enables same-Wi-Fi demos; launcher errors explain extracting the full ZIP. Signed-in persistence and guest-only temporary results remain distinct. Code: [input fix](https://github.com/ab2855/IS218-Game/commit/1f14b6c4b8f40651a63d211a361d6966b0aba2b1), [WebKit layout fix](https://github.com/ab2855/IS218-Game/commit/3eaf31a1f937d16c0987413892957d66d8163010).

Checked: 26 local server tests passed in 12.93 s. [Initial CI](https://github.com/ab2855/IS218-Game/actions/runs/47693289931) passed Chromium 5/5; WebKit passed 4/5 but caught result-screen overflow. [Retry CI](https://github.com/ab2855/IS218-Game/actions/runs/47693580605) passed both engines: 26 server tests per job and 5 browser scenarios per engine (Chromium 18.75 s; WebKit 23.56 s). The touch scenario simulates word commits/composition and finds the saved result after sign-out/in; it is not a real-phone test. JavaScript syntax, CLI help, missing-files launcher guard and local site targets passed. A 390-pixel browser preview had no page overflow.

Attempted: local browser pytest skipped because Playwright was absent; browser dependency installation failed building greenlet on Windows 32-bit Python. Browser CI supplies Linux x64. Private Canvas pages require NJIT authentication and their extra wording could not be read.

Review: Ashlee confirmed December 6 that a classmate has NOT yet done the full task/retry. Earlier praise in issue #1 is retained without inventing a reviewer, problem or retry. Issue #2 stays open for that human evidence.

Next: classmate signs in, finishes/saves, signs out/in, finds result, checks private history/account changes without coaching; swap roles. Record one actual problem, decision, fix, verification and same reviewer's repeat attempt. Try an actual phone/keyboard and same-Wi-Fi setup; retry a fresh ZIP/double-click launch. Confirm reciprocal career-site link and any Canvas-only mobile/native requirement.

Architecture/pattern/AI: Flask + SQLite owns accounts and results; pure rule functions validate the event stream. The prior Strategy-vs-conditional experiment keeps the simpler conditional for one shipped cooldown. AI assisted code/docs/tests and source comparison; test receipts verify behavior, not real peer feedback. This is a local browser-based web app; no native package, public app deployment or cheat-proof leaderboard is claimed. Creative/career cross-link is on the handoff page. RPS-001 is unchanged. Use the same section link for the December 7 or 10 demo.

---

## Earlier project record (historical; dates/statuses below belong to their earlier stage)

# PanicType — one evolving project record

Owner: Ashlee Borges · Stage: Integrated Build · Updated: 2026-11-30

- Direct submission: https://ab2855.github.io/IS218-Game/integrated.html#integrated-build
- [Runnable app/setup](README.md) · [Tests](tests/test_app.py) · [Experiment](EXPERIMENT.md)
- Repository: https://github.com/ab2855/IS218-Game
- Research site intended address: https://ab2855.github.io/IS218-Game/ — publication must be enabled and verified separately.
- Companion career research: https://ashlee-career-fieldnotes.miniaturewombat.chatgpt.site/
- [Research site source](docs/index.html) · [November 19 SPEC](https://ab2855.github.io/IS218-Game/spec.html) · [SPEC source](docs/spec.html) · [Check receipts](CHECKS.md)
- [Peer feedback and open work](https://github.com/ab2855/IS218-Game/issues)

## Dream / promise / experiment

Audience: college students interested in short physical-keyboard challenges and optional horror. Demand is an assumption.

Dream: a tense typing experience with varied opponents and passages.

Promise: register, sign in, race one computer pacer, save results, review private history, edit display name, change password with the current password, adjust scare preferences and sign out.

Experiment E1: compare scares on every newly inserted wrong character with the same scare followed by a three-second cooldown. Prediction: cooldown reduces interruptions. Control passage, pacer, effect duration and input rules. Ask informed, willing peers to try both, alternate order across participants and record completion, mistakes, interruptions and preference. Stop the initial spike after one study session; fallback is a quiet visual mistake cue. No result claimed.

## 1 · Plan

Compared PanicType with FocusType, a quiet typing practice tracker. Both have accounts and saved results. Selected the original horror racer for its creative question, with a pacer instead of live multiplayer. Compared arcade framing and calm practice framing; selected arcade with readable text and controllable effects.

Stack: HTML/CSS/JavaScript, Python/Flask, Flask-Login, Werkzeug password helpers, Flask-WTF, SQLite, pytest. Keep registration, authorization, ownership and session revocation explicit; the libraries do not provide the whole account journey automatically. Use persistent disk for the eventual database. GitHub Pages serves documentation only.

Five stories and acceptance checks are in the site's Blueprint:
- S1 account access: correct and incorrect credentials, protected requests, sign-out.
- S2 typing race/replay: progress, mistakes, result and reset.
- S3 saved result: server-owned record, validation and duplicate request handling.
- S4 private dashboard: fresh-session persistence, empty state and two-user isolation.
- S5 maintenance: own display-name/preferences changes, current-password verification, revoke all sessions and fresh sign-in after password change.

Architecture: browser → authenticated Flask routes → account/race services and pure scoring rules → owner-scoped SQLite queries. Proposed records: users, revocable login sessions, owned races. Server records race starts and validates completion. Client events can be forged; no claim of cheat-proof human performance. Public leaderboards are deferred.

Draft scoring contract: WPM = correct inserted characters / 5 / elapsed minutes. Accuracy = correct / attempted inserted characters * 100. Deletion does not remove prior mistakes. Independent arithmetic fixture: 250 correct / 260 attempts / 60 seconds → 50 WPM, 10 mistakes, 96.15% accuracy. Handle zero attempts and nonpositive duration explicitly; software not implemented.

Pattern experiment: simple conditional versus function-based Strategy policies for mistake responses. Feed identical timestamped errors to both and compare trigger times, reset behavior, clarity and test effort. Keep the simpler conditional if separation is not useful. Planned, not run.

Deferred: live multiplayer, public rankings, paid services, AI-generated passages, email recovery, admin roles and a full horror asset library. RPS-001 remains separate and unchanged.

## Research and assistance

Original source links, check dates and relevant evidence appear alongside each site finding. Facts, interpretations and assumptions are labeled. Source documents include Flask, Flask-Login, Werkzeug, Flask-WTF, SQLite, MDN and OWASP. The instructor's brief/example were inspected in their GitHub repository after direct course retrieval failed.

ChatGPT assisted with source inspection, scope and static implementation. Ashlee supplied the typing horror idea. Stack choices and interpretations are proposals for student review. Student source verification and explanation remain pending.

Agent-learning note: expected AI to turn the assignment into a bounded plan; observed that reading original requirements clarified current-password and session behavior omitted from the first rough outline; next time inspect original requirements before finalizing stories. Local execution became unavailable while authoring; switched to GitHub API writes and in-memory static checks. Browser evidence is not claimed.

## Peer review

Pending: ask a real peer to open a source, explain the pacer/ownership choice and identify an assumption or confusing part. Use the peer-review issue template to record reviewer/date/revision/task/observation, decide implement/investigate/defer/decline with a reason, link accepted changes and verification, and record the reviewer's retry. Close resolved issues only; open work needs a next step. No human review or feedback is fabricated.

This site links the career site. Its reciprocal link and signed-out visitor accessibility still need checking; the career project was not modified.

## November 19 clarification — plan/SPEC only

The IS218-003 clarification supplied by the student supersedes the retained First Working Slice instructions for this checkpoint. A working application is not due November 19. The updated site includes [the SPEC](docs/spec.html) with chosen scope, exact draft race rules, five stories, architecture/data, alternatives, AI help and named future checks. This is a continuation of this record, not another report.

Primary future check **T1 (planned, not run)**: user A completes a valid race, sends completion twice, and gets one owned row. After server restart and fresh sign-in, A still sees the result. User B and signed-out visitors cannot read it. Additional planned checks cover scoring fixtures, current-password/session behavior, CSRF and browser interaction.

Pattern P1 (planned): compare conditional and function-based Strategy with error times 0/1000/3500 ms. Every-error triggers three times; 3000 ms cooldown triggers at 0 and 3500. Compare output, reset, clarity and test effort. No application result is claimed.

Peer issue search on November 19 returned no issues. Real partner review, student participation as owner/reviewer and feedback retry remain pending. AI does not replace a classmate.

Canvas announcement URL: https://njit.instructure.com/courses/70713/discussion_topics/518687?is_announcement=true . Automated retrieval could not access it; the student-provided clarification is the authority used for this update. Due: November 19, 2026, 2:30 p.m. Eastern. Dates are pacing guides; the supplied clarification says no late/revision penalty.

## 2 · First working slice — later implementation, not due November 19

Planned: registration/sign-in → one correct race → one saved result → sign-out. Add independent expected-value tests, invalid input, duplicate completion and authenticated access checks.

## 3 · Integrated build — earlier plan (superseded by November 30 receipt)

Planned: private history/dashboard, persistent results after restart, empty state, display-name/password updates, session revocation, CSRF rejection, two-user ownership and browser journey. Run the creative and pattern comparisons.

## 4 · Improve / handoff

Pending: actual peer issue → decision → change → checks → retry; reproducible game setup, current CI evidence and final agent-learning note. Continue this record rather than creating a second report.

## November 30 · Integrated Build — actual receipt

Implemented Flask/SQLite accounts, registration/sign-in/sign-out, expiring/revocable sessions, three passages and 40 WPM pacer, server-calculated results, idempotent save, private dashboard/empty state, display-name/effect preferences and current-password-gated password change. Password update revokes all sessions. Windows setup: start-game.cmd, then http://127.0.0.1:4190. GitHub Pages serves research only.

Presentation: dark arcade, readable progress and default-off shadow effects, separately opt-in quiet sound and a stop control. Browser event evidence remains forgeable; no cheat-proof ranking claim. Time includes request/network overhead.

Observed Python 3.12.5 / Windows; Flask 3.1.2, Flask-Login 0.6.3, Flask-WTF 1.2.2, pytest 8.4.2. Command: python -m pytest -q -p no:cacheprovider in the virtual environment. **25 passed in 5.90s**, CSRF enabled, temporary databases/synthetic accounts. Required cases: wrong password 401; second user 404; expired session redirects/private save 401; repeated completion 201 then 200/same URL/one row; concurrent completion 201+200/one row. Restart persistence and account/session/CSRF/rule checks passed. See CHECKS.md.

P1 actual outcome: Strategy and conditional give [0,1000,3500] for every-error and [0,3500] for cooldown. Reset passed. Keep the simpler conditional in the UI; preserve comparison harness. See EXPERIMENT.md. JavaScript syntax passed; Python timing tests do not establish browser timing. Creative E1 human engagement comparison is pending.

AI learning: expected an adaptable policy layer; observed identical timing outputs without enough need for dispatch. AI assisted with app/tests/docs; next time seek player feedback before adding effects. Ashlee must inspect/explain code. No human peer feedback is fabricated.

Pending: browser gameplay/layout/focus/input/audio, real classmate issue → decision → change → check → retry, career reciprocal link and student explanation. Local game public deployment is not claimed. RPS-001 remains separate.

## Classmate feedback reported by Ashlee — November 30, 2026

A classmate said they really liked the idea and thought the concept was really cool. This is a paraphrase of Ashlee's report. The classmate's name, original feedback date, exact version shown and task attempted were not provided.

**Decision: retain the typing-horror concept.** The positive response supports continuing the theme. No usability defect or gameplay change is inferred from the comment.

**Documentation change:** record this feedback and decision in the Integrated Build section and same project record; link [issue #1](https://github.com/ab2855/IS218-Game/issues/1).

**Remaining peer task/retry:** ask the classmate to register a throwaway account, finish a race, find the saved result and change the display name; ask for one specific confusing part. Record actual observations, a decision and any accepted change/check, then their retry. This issue stays open until that evidence exists. An automated browser walkthrough does not replace the classmate's task.

## November 30 · Automated browser walkthrough — observed

[Successful workflow run](https://github.com/ab2855/IS218-Game/actions/runs/46443407748) at tested revision a1c7d1e0f84ce94bbeb0952c9858a80004479282: **2 Chromium browser tests passed in 9.92s**, plus **25 server/rule checks passed in 3.80s**. Environment: Ubuntu 24.04, Python 3.12.16, Playwright 1.56.0. Real Flask-rendered pages, race JavaScript and temporary SQLite data; synthetic accounts only.

Observed browser tasks: registration/wrong password/sign-in, typo/shadow/correction, exact race completion, one saved result after refresh, second-account isolation, display-name update, wrong/correct current-password handling, both sessions revoked, old/new-password check, sign-out, Tab sign-in and no horizontal overflow at 390x844, typing focus and Stop. No primary-context page errors. [Written receipt and screenshots/traces](BROWSER-PLAYTHROUGH.md).

First setup attempt on ubuntu-latest/26.04 failed before gameplay; pinning the supported Ubuntu 24.04 runner fixed installation. Do not confuse that with an app failure. Browser tests are automated; they do not replace the classmate gameplay task/retry or prove visual comfort, audible sound or a real phone experience. Those remain pending. Earlier “browser unrun” entries are historical and superseded for the scoped tasks above.

## November 30 · Remove optional editor setup

At Ashlee's request, removed the optional VS Code workspace/configuration and editor-only setup helper (six files), plus obsolete README instructions. The simple Windows launcher remains start-game.cmd. Exact Git blob comparisons found no duplicate tracked files. Retained the app, server/browser tests, research pages, pattern evidence and this same project record because they support the course requirements. Existing local runtime data was preserved.

## November 30 · Paragraph typing and quicker mask scares

Ashlee reported that the single-line typing field hid typed text, and requested a scarier/quicker effect. Replaced it with a five-row, vertically resizable textarea with soft wrapping and automatic caret scrolling. Added two locally bundled, non-graphic Unsplash mask photos with credits in ASSETS.md. Photo scares alternate on mistakes, appear immediately, last 220 ms (previously 450 ms), and include a 180 ms screen jolt. The three-second cooldown is retained. Effects remain opt-in; system reduced-motion disables image lunge/shake. No flashing added.

Verified in [CI run 46459047446](https://github.com/ab2855/IS218-Game/actions/runs/46459047446) at revision f59b9ed2db815dc767d02d44cc64aa016172d11e: **25 server tests passed in 4.23s; 3 browser tests passed in 13.36s**. New test covers textarea markup, local image loading, no horizontal typing overflow, caret scroll-to-bottom, and reduced-motion behavior at 390x844. Existing full-race/account/history checks passed. [Screenshots/traces](https://github.com/ab2855/IS218-Game/actions/runs/46459047446/artifacts/15398155398) include wrapped-paragraph-typing.png (seven-day artifact retention). Human audio/comfort and broader device checks remain pending.

## November 30 · Optional guest practice

Added Play as Guest links on sign-in/registration and a public /guest screen. Guest play uses the same paragraph typing, pacer and optional scares, with a temporary browser-only result summary, replay and stop. It sends no account/race save requests and does not create users or race records. Guest results cannot be attached retroactively to an account. Account routes and save APIs remain protected; login is still required for persisted results, private history and account maintenance. No database migration is needed.

Server check test_guest_practice_needs_no_account_and_keeps_private_routes_protected verifies guest access, no saved rows, private-route protection and signed-out save rejection. Browser test test_guest_play_finish_replay_and_stop_without_save_requests exercises the guest button, completed race/summary, replay reset and cancellation, and asserts no /api/ requests.

Observed CI run https://github.com/ab2855/IS218-Game/actions/runs/46460605674 at revision 3cd4fcf0da10c5e2c3f3c59d5e09f4c80006343e: **26 server tests passed in 3.20s and 4 browser tests passed in 13.78s**. Guest race/replay/stop generated no save API requests; original account, security and paragraph/scare tests passed. Screenshots/traces: https://github.com/ab2855/IS218-Game/actions/runs/46460605674/artifacts/15397479955 (seven-day retention). Human playtesting limits from earlier receipts still apply.


## December 7 — target distraction and quick scare zoom
Changed: replaced the red warning with a 56px click/tap target every three newly completed clean words. Each target allows 3 seconds; missing flips only the passage for 3 seconds. Target time pauses through the 1.2-second photo and 5-second after-shake. Repeated word positions cannot farm targets. Stop, replay and completion clear target/flip state. Photos quickly zoom between 0.78× and 1.3× on a 300ms alternating cycle while shaking; reduced-motion disables zoom. Sound remains the only toggle.
Checked: 27 local server tests passed; JavaScript syntax passed. Manual browser input observed a successful hit retaining typing focus, a miss flipping the passage while the input stayed upright, and pause/resume across a scare. Existing photo, audio and account functionality retained. Added browser regression scenarios for exact target/flip boundaries and scare pauses; those new automated scenarios have not yet been run. Physical phone keyboard retention remains unverified. AI assisted implementation and tests; this is not human peer review.

## December 7 — presentation feedback: direct browser play and guide
Changed: added a public guest-only export at [Play PanicType](https://ab2855.github.io/IS218-Game/play.html), generated from the existing Flask guest screen and the same game assets. Added a short pre-play dialog with keyboard dismissal and a reopen control. Research/work logs remain separate. Account storage still uses the Python server and needs public hosting.
Checked: 27 local server tests passed. Manual browser check observed the guide before play, dismissal, race start and a bubble. Public guest deployment and full public playthrough are checked separately during publication. Added a guide browser scenario; no new automated browser run is claimed yet.
Next: connect server hosting for accounts/private history and verify HTTPS + persistence across a restart. Physical-phone input and the real peer task/retry are still pending.


## Futuristic visual iteration
Changed: replaced the plain race presentation with an original CSS neon grid, cyan/violet HUD, shared chase track, larger typing area, glowing bubbles and dramatic win/loss presentation. The How to Play popup and existing race, scare and target rules remain. The large title hides during active play. Added a direct Race again button and reduced-motion support for decorative orbit movement. Public export shares the source assets; asset content hashes prevent stale visuals.
Checked: 27 server tests passed. Manual browser checks observed guide dismissal, a complete guest race, YOU ESCAPED result, replay restoring enabled typing, and a 390px layout without horizontal overflow. These browser checks used synthetic input, not a physical phone or human peer review. No new audio compatibility claim is made.
Next: Ashlee reviews the visual direction; physical-phone keyboard testing and the real peer task/retry remain pending.
