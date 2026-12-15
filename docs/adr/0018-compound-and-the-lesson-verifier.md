# ADR 0018: Compound and the lesson verifier (#234)

Date: 2026-12-15. Status: proposed in slice S8 of the 2.0 release plan (issue #234, task 2.11), built the regular way. The maintainer's answers D243 to D248 settle the main choices; what they left open, the build decided as D249 and after. Both are in the release work report (`.cg-docs/work-reports/2026-12-01-release-compound-gpid-2-0.md`, sections "2026-12-15: #234 (S8), the compound playbook and the Lesson verifier" and "2026-12-15: #234 (S8) built"). It waits for the review and the maintainer's confirmation. Before 2.0 it changes by amending this record.

## Context

P9 asks that each unit of work makes the next one easier: a verified lesson becomes a check first and prose second, the check is shown to fail on the past mistake, and a rule table pairs each rule with what enforces it. Before this task the `solution` type existed in the schema with its two sections and nothing more: no playbook wrote one, no lens told the `lesson` verifier what to look for, nothing linked a lesson to the evidence of its fix, and nothing searched the 235 version 1 records under `.cg-docs/solutions/` for a duplicate. The work playbook already runs each check before the change and records both runs: 21 of the 210 commands of the release work report have a record that failed and a later one that passed (measured on 2026-12-14 and again on 2026-12-15).

## Decision

- **A check is shown to fail on the past mistake by the work's own records (D244).** A lesson names under `work-report` the work report of the work that fixed the mistake. A lesson enforced by a check cites under `evidence` two records of that work report: one command, the earlier `not verified` with an exit code other than 0, the later `verified` with 0. `cg.py validate` names a lesson without such a pair, and `approve` refuses it. A lesson whose `## Enforced by` begins "By judgement" gives why no check can catch the mistake, and needs no pair. Code cannot tell whether the earlier record failed on the mistake or for another reason (a program missing, no test collected, a file not there yet): the `lesson` verifier judges that from the record and the history of the check.
- **The human keeps a lesson (D246).** `solution` is in `APPROVED`: `approve` records a plain yes, refuses a hedged reply, and sets the lesson `verified`; `validate` refuses a lesson typed `verified` with no yes for its text. `approve` also waits for a verdict of each verifier of the compound stage, as D3 of #233 has it wait for the verifiers of sign-off (D251). A lesson the human does not keep is `dropped`, a new status, closed (D252).
- **The rule table is a listing made by code (D247).** `cg.py lessons` prints each lesson of this version that is not dropped or superseded, beside what enforces it: the files that `## Enforced by` names in backticks, or "by judgement". It names two records as near when their titles and tags share three words of four letters or more, and three in five of the shorter's words; version 1's records are read as they are and searched too (D253). A lesson is stale when a file its `## Enforced by` names changed or is gone since the commit that last wrote the lesson, and the exit code is then 1 (D250). With `--like`, it searches every record for one near a lesson still to write.
- **Compound runs both ways (D245).** The guide has a row for `/cg compound`, which runs status with `--playbook compound`. The work playbook, once the reply to the final report is recorded and done, and quick work, at the end of its Reply, ask one short question when the work fixed a mistake; a plain yes opens the playbook the same way. Neither playbook gained a line.
- **The playbook and the lens.** `playbooks/compound.md` finds the mistakes the work fixed and their pairs (`evidence --report`), keeps the lessons that pass P9's three tests, searches with `lessons --like`, classifies each lesson as mechanical or judgement, writes it with `new solution`, has the verifiers of the compound stage check it, runs `validate` and `lessons`, shows the lessons as the files read and asks one question, and records the reply with `approve`. `lenses/lesson.md` adds to P9's Verifier section a record that failed for another reason than the mistake, and a check that passes on it. The kickoff of a solution says where the records of its work are (D254).

## Considered and set aside

- Running the check on the commit before the fix in a temporary copy, which costs about 80 lines of `cg.py` (D244).
- `verified` set by code and the verifier alone, with no question (D246).
- A rule table kept in a file that people edit, which drifts from the records (D247).
- Stale since the commit a passing record names: that commit is the one before the fix, since a check runs on the change before it is committed (record 0500 of the release work report names `f479ae55`, and `a58339f1` added it), so every lesson whose check the fix wrote would be stale at once (D250).

## Consequences

- `cg.py` grows by 90 lines, to 3,790 of its 4,000. `tests/core` gains `test_compound.py`, five tests, within its limit: no raise.
- The `lesson` lens has not run through a coding agent, and has no planted project (D248): task 2.15 (#238) adds them.

## Open

- What counts as near rests on one threshold, tried on the version 1 records alone: among them it finds 7 pairs, and it finds the right record for a title typed in other words in the two cases tried. The listing names a pair only when one of the two is a lesson of this version.
- A record under `.cg-docs/evidence/` is a file in the project: code reads what it holds and does not prove that `cg.py` wrote it.
- A lesson that is stale stays so until it is written again and committed, which needs the human's yes again when its text changes.
