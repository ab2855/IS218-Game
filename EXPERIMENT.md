## Current interface timing note

The historical experiment below compared 3000 ms policies. After Ashlee requested a longer effect, the interface now prevents another scare until the 2000 ms photo plus 5000 ms post-photo shake completes. This seven-second non-overlap guard is an additional UI constraint; the historical Python experiment is not evidence of the new browser timing. Browser effect-boundary checks cover the current implementation. The tested comparison harness remains intentional course evidence, not unused production code.

---

# P1 / E1 — experiment evidence

Date: November 30, 2026. Owner: Ashlee Borges. Implementation and checks assisted by ChatGPT.

## Question and prediction
Can separating mistake responses into function-based Strategy policies improve this small app compared with a conditional? AI-assisted prediction: Strategy might make every-error and cooldown modes easier to compare without mixing timing into the UI.

## What actually ran
The pure Python experiment harness in panictype/rules.py compares:
- Strategy functions every_error and cooldown_error passed into triggers.
- The simpler conditional_triggers function.

Actual test command: `python -m pytest -q -p no:cacheprovider` (inside the virtual environment).
The experiment test is `tests/test_app.py::test_strategy_comparison_and_reset`.

For timestamps [0, 1000, 3500] milliseconds:
- Every-error Strategy and conditional: [0, 1000, 3500].
- 3000 ms cooldown Strategy and conditional: [0, 3500].
- A fresh cooldown run at timestamp 0: [0], confirming no previous-run state leaks.

All assertions passed as part of 25 tests on November 30. The comparison actually exercised the candidates; it is not a planned-only experiment.

## Decision and cost
Keep a simple conditional in the race UI: one cooldown is the only shipped scare policy. The experiment's Strategy functions remain as a small comparison harness, not an elaborate production hierarchy. Both outputs agreed. Strategy is useful for swapping alternatives, but adding dispatch to a UI with one policy brings extra indirection. The comparison establishes these timing outputs, not a universal code-quality conclusion.

The JavaScript UI implements the selected 3000 ms rule; JavaScript syntax was checked. The Python harness is not evidence of an executed browser timing test.

## Creative E1 — still pending
The every-error versus cooldown engagement comparison needs willing human players. No one has been observed playing and no preference or engagement benefit is claimed. The shipped default is effects off, with optional shadow feedback and separately enabled quiet sound. Cooldown is a provisional design choice, with quiet mistake feedback as fallback.

## AI learning
Expected: AI could connect the planned account journey and supply an adaptable mistake policy. Actual: account/data checks passed, and the pattern comparison showed the simpler option was enough for the shipped policy. Next time: validate with a player before investing in additional effects. Ashlee still needs to inspect the code and explain the decisions; machine checks do not replace that learning.
