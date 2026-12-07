# PanicType final demo guide

## What to submit

For **Final (Website URL)**, paste the direct URL of the **PanicType project article on your portfolio**. Do not use the portfolio homepage or the research-site handoff link. Open the portfolio, choose PanicType, then copy the article's address.

The article needs: what you built and why, your contribution, working-project setup/download, code, actual tests, and the real peer issue → change → retry. The portfolio article could not be verified or edited in this session because the computer connection became unavailable.

For **Review 4**, the separate submission remains:
https://ab2855.github.io/IS218-Game/handoff.html#improve-and-hand-off

## Prepare before class

- Confirm your presentation slot in Canvas. The prompt lists Dec 7 or Dec 10, 2:30–3:50 p.m. Eastern; it does not confirm your individual slot.
- Download/extract the latest game and run start-game.cmd. Keep the terminal open.
- Open the portfolio article, the app at http://127.0.0.1:4190, the peer issue and the passing CI run in separate tabs.
- Use two throwaway demo accounts with different usernames. Practice with those accounts and temporary passwords. Leave effects off if they distract from the account/history demonstration.
- Keep the same game folder: its instance folder contains the local database. Restarting from a different fresh folder would use different data.
- Rehearse within your assigned time. Leave room for questions. Slides are optional.

## Live demonstration, in this order

1. **Introduce the problem and solution from the portfolio article.** “PanicType turns typing practice into a short race. Mistakes can trigger optional scares. Signed-in players can save and return to their own scores.”
2. **Sign in as account A.** Complete one race and show the saved result. Copy that result URL for the privacy check.
3. **Sign out, then sign back in as A.** Open My history and find that exact result. Open it; refresh it to show it still exists.
4. **Update A's account.** Change the display name. Change the password using the current password. Explain that this intentionally signs out all sessions. Sign in with the new password and find the result again.
5. **Sign in as account B.** Show that A's result is absent from B's history. Paste A's result URL: B should get 404. Return to B's dashboard. If B already has its own result, show only B's record.
6. **Show one check.** Open the passing CI run and the relevant server/browser test source. Explain expected versus observed behavior.
7. **Show the real peer issue.** Point to the actual observation, your change, verification and the same reviewer's retry. This part is still pending; do not present automated tests or owner feedback as a real classmate's report.

If something fails, describe what you observed and the next step. Do not say a check passed if you have not seen it.

## Real peer evidence still required

Earlier classmate feedback only praised the concept. Ashlee previously confirmed that the full uncoached task and retry had not happened. Existing issue #2 is an implementation/review tracker, not proof of a completed real peer review.

Give a classmate the sign-in → race → save → sign-out/in → find-result task without coaching. Ask them to report a specific confusing or broken part in a GitHub issue. Record their identity/initials with permission, date, tested version/browser and expected/observed behavior. Fix one meaningful problem, link the change and check, and ask that reviewer to repeat the task. Record their actual outcome. Swap roles. Keep unresolved work open.

- Concept feedback: https://github.com/ab2855/IS218-Game/issues/1
- Review tracker/task: https://github.com/ab2855/IS218-Game/issues/2

## Explain the action from screen to storage

- **Start race:** race.js sends a CSRF-protected POST to /api/races. Flask requires a signed-in user and inserts a race with that user's ID, passage and server start time.
- **Type:** the browser records insert/delete events and shows progress. Completion sends the evidence to /api/races/<id>/finish.
- **Validate and save:** the server checks ownership, takes a SQLite write lock, replays events with score() and uses server elapsed time. It updates the race to completed and commits. A repeated save returns the existing result instead of making a second one.
- **Return later:** the record remains in SQLite after logout. Signing back in identifies the same user. The dashboard queries that user's completed races. A different account cannot read the result because result queries also check ownership.

Code: [routes and storage](panictype/__init__.py), [pure scoring](panictype/rules.py), [browser interaction](panictype/static/race.js).

## Short answers to practice aloud

**Which decisions were yours?** Ashlee chose the typing-racer/horror concept and requested wrapped paragraph entry, a longer shake, moving words after two clean words and the five supplied pictures. Explain those choices in your own words. AI helped propose technical implementation; do not claim independent authorship of decisions you cannot explain.

**Why this architecture?** Flask handles accounts and server rules; SQLite stores records; templates and JavaScript provide the interface. Pure scoring functions are easier to test separately.

**Which pattern did you try?** The experiment compared interchangeable scare-policy functions with a simpler conditional. Both produced the expected cooldown outputs. The shipped game keeps the conditional because it uses one cooldown rule. See [EXPERIMENT.md](EXPERIMENT.md).

**Where could it fail?** Closing the local server makes the app unreachable. Losing the instance database loses local records. Browser-supplied typing events can be fabricated, so this is not a cheat-proof leaderboard. Actual phone keyboards and the real peer retry remain unverified.

**How did you check AI-assisted work?** Read the generated code, trace a real request to the database, compare source claims with documentation, and inspect actual test output. Tests caught WebKit result overflow and a Windows WebP MIME problem; fixes were checked. Automated results do not establish human usability or complete the peer-review requirement.

## Observed automated evidence

Latest code check: https://github.com/ab2855/IS218-Game/actions/runs/47733532774

- 27 server tests passed in each CI job.
- 8 browser scenarios passed in Chromium and WebKit.
- Includes saved-result return, account changes/session revocation, second-user protection, guest practice, touch-input simulation, wrapping, moving passage/reduced motion and all five scare photos rotating.
- Server tests also cover expiry and repeated/concurrent saves.
- These are existing receipts, not a newly performed human rehearsal.

[Server tests](tests/test_app.py) · [Browser tests](e2e/test_browser.py) · [Check record](CHECKS.md) · [Game setup](README.md) · [Repository](https://github.com/ab2855/IS218-Game)

## Portfolio article text to review and adapt

PanicType is a typing racer for classmates who want a short challenge. Players race a 40 WPM pacer; optional scare images respond to mistakes. I chose the idea and requested changes to make typing readable and the game more tense.

The connected account journey uses Flask, SQLite and JavaScript. Signed-in players finish a race, save a server-calculated result, sign out, and return to the same result in private history. They can update their display name and password. Guest practice is temporary and does not save a score.

The interface now wraps typed text, supports word/composition commits, contains moving passage text after two clean words, and rotates five supplied photos. Browser tests found narrow WebKit result overflow, which was fixed and retried. A local Windows check found an incorrect WebP MIME mapping; an explicit image type and regression test fixed it. The latest CI passed 27 server tests and 8 browser scenarios in each engine.

ChatGPT assisted with implementation, documentation and tests. I need to explain the code and verify its behavior myself. My real classmate task, meaningful problem and reviewer retry still need to be recorded; earlier praise alone does not complete that evidence.

Try the project: https://ab2855.github.io/IS218-Game/handoff.html#setup
Code: https://github.com/ab2855/IS218-Game
Peer evidence: link the classmate's actual issue and retry when completed; keep the current unfinished status visible until then.
