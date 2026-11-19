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
