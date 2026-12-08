# ADR 0015: Two budget raises for 2.0, `tests/core` by 10 lines and the hub tooling to 2,150, with the equal deletion from the core tooling

Date: 2026-12-08. Status: the two raises decided by the maintainer on 2026-12-08, in the one reply to the final report of the 2.0 release work (`.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, decisions D24 and D25): "rerun 29 counts; D24 yes; D25 yes; D45 keep; D14 a". Where the equal deletion comes from was chosen by the session that built the raises, and waits for the maintainer's confirmation (see "Open").

## Context

`SCOPE.md` asks that a raised limit comes with a decision record and an equal deletion elsewhere. The 2.0 release plan leaves each raise to the maintainer by name, after the slice's own cuts (R116, Q25).

- Slice S34 (#267) adds a check of how a plan chooses to `tests/core/test_plan.py`, after folding it into the plan template's test. With S11 and S19, which join `v2` at the same time, `tests/core` stands at 5,220 lines, where 1.5 times the 3,475 lines of core tooling allows 5,212.
- Slice S16 (#263) adds `tools/admin/check_install_evidence.py`, 134 lines, which puts the hub tooling at about 2,136 of its 2,000. Slice S28 had already deleted the spent `tools/admin/create_v2_issues.py` (R116), and no cut of S16's own covers 126 lines.

## Decision

- **`tests/core` may hold 10 lines more than 1.5 times the core tooling** (D24). `tools/check_budgets.py` holds the raise by name, in `TEST_RAISE`; every other group of tests keeps the ratio alone.
- **The hub tooling limit is 2,150 lines** (D25), in `HUB_BUDGET`.
- **The equal deletion is 160 lines off the core tooling limit, from 4,000 to 3,840** (ADR 0007), in `PACK_BUDGET`. The core tooling is 3,475 lines with S11 and S19, so the cut takes room the core does not use, and no code.

## Considered and set aside

- Dropping tests to fit, the reply's other form for D24 ("D24: drop <tests>"): each test that S34, S11 and S19 add holds a check of the plan (C110, C14, C15, C142).
- Deleting files under `tools/` to fit, the other form for D25 ("D25: delete <files>"): the files left there are called by CI, by the tests or by a check of the plan.
- Waiving the equal deletion, as ADR 0007 did once: that record keeps the rule in force for the next time.
- Deleting 160 lines of text or code elsewhere: neither the plan nor the reply names such a deletion, and choosing one would widen the work.

## Consequences

- `SCOPE.md` names this record beside the three numbers.
- The core tooling has about 365 lines left for the slices still to come; a slice that needs more asks for a raise, as R116 says.

## Open

- The source of the equal deletion, the core tooling limit, is the build session's choice. The maintainer confirms it in the final reply, or names another source. Undo: revert the commit that lowers `PACK_BUDGET`, and this line of the record.
