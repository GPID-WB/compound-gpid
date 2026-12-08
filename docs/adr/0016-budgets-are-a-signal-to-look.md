# ADR 0016: A budget is a signal to look, not a wall; no equal deletion with a raise

Date: 2026-12-08. Status: decided by the session that ran the 2.0 release work, on the maintainer's delegation of 2026-12-08: "I don't want us to keep stopping for questions that should have been settled by earlier decisions", after they asked what the limit on code is for. The maintainer confirms it in the final reply. It replaces the equal deletion of ADR 0015.

## Context

`SCOPE.md` sets line limits and said: "Raising a limit needs a decision record and an equal deletion elsewhere." Version 1 grew until it was hard to install, debug and trust; the limits are how version 2 stays small.

The rule stopped the work three times. ADR 0007 waived the deletion, since none existed. ADR 0015 met it by lowering the core limit by 160 lines of room the core never used: a transfer that deletes nothing, which a fresh review called a way round the rule. Each time the maintainer was asked a question whose answer did not change what the code does. The maintainer's view: the number of lines does not matter as long as every line matters to the work.

## Decision

- **Every limit stays, and going over still fails the build.** The failure makes someone look at the new lines: each one is needed (an observed failure, as in "The bar for a change"), and nothing that exists could give lines back.
- **A code limit (tooling, tests) may be raised by the agent doing the work**, with a decision record that names the lines added, why each is needed, and what was looked at to give lines back. The raise is listed among the work's decisions, which the human confirms in the one reply to the final report (ADR 0014). It is no stop.
- **A text limit (`SKILL.md`, playbooks, principles, lenses) is raised only by the human.** Every agent reads these texts on every run, so their length costs attention in every session.
- **No equal deletion elsewhere.** ADR 0015's cut of the core limit to 3,840 is undone: the core limit is 4,000 again (ADR 0007).

## Considered and set aside

- No limits at all: the failure is what makes each task count its lines and give some back (ADR 0007).
- Many files under the same limit, each pointing to the next: code limits count all of a pack's lines, so a split changes nothing; a split text is still read in full.
- Keeping the equal deletion: with no real lines to delete, it led to waivers and transfers, which keep the form of the rule and none of its effect.

## Consequences

- `SCOPE.md` and `tools/check_budgets.py` say 4,000 for the core.
- The 2.0 release plan (R116) still says a raise is the maintainer's by name. The plan is left as approved; the release work report lists this as a proposed amendment.
