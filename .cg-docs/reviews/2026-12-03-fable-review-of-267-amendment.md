---
date: 2026-12-03
type: plan-amendment-review
reviewer: Fable 5.2, one independent review in a fresh context, as D11 of #267's intent decided
plan: .cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md
amendment: 2026-12-03 (#267), as it read before the fixes of the first round of the verifiers
verdict: FLAG
---

The reviewer's report, word for word. How each finding was answered is in the plan's line of 2026-12-03 under `## Amendments` and in the reply at the plan's hard stop.

# Review of the 2026-12-03 amendment (#267) to the 2.0 release plan

**Verdict: FLAG.** One P0, three P1, thirteen P2, five P3. I changed no file in the project.

PLAN is `/Users/acastanedaa/Library/CloudStorage/OneDrive-WBG/Documents/projects_WBG/GPID/compound-gpid/.cg-docs/plans/2026-11-30-release-compound-gpid-2-0.md`. Other paths are relative to the project root. Each finding is labelled measured, inferred or guess.

## P0

**F1. The "one list" drops stops that exist today for things that cannot be undone.** PLAN:106 (R70), :224 (C94), :300 (S29), :271 (Ask first).
- Measured: today three places name more than D2's nine actions.
  - `packs/core/cg/scripts/cg.py:156`: "it deletes or overwrites data".
  - `packs/core/cg/playbooks/work.md:75` and `packs/core/cg/worker.md:12`: "deleting or overwriting data, or a file that no commit holds", "a push or a merge into a shared branch", "changing a database or a store outside the project".
  - `cg.py:2179-2184`: `repro` refuses to write over an output that no commit holds until `tier` has `irreversible=yes` and a recorded yes.
- Inferred: R70 sets the list to "the nine of D2", and C94 fails on any other meaning. Built as written, three actions are no longer named: overwriting data that no commit holds; changing a database or a store outside the project; a push to a shared branch other than the working one, such as straight to `main`.
- This comes from D2's own wording, and the intent warns that "a hole in this list lets an agent act without asking".
- Fix:
  - In R70, C94 and Ask first, write "deleting or overwriting data or a file that no commit or copy holds", and "a merge or a push into `main` or another shared branch that is not the working branch". Both are clarifications.
  - Say that `repro`'s overwrite rule reads the same list.
  - Put the database or store outside the project to the maintainer as an Open question, since D2 lets issues, labels and ClickUp through and the plan cannot settle it alone.

## P1

**F2. Nothing says that only a plain yes, recorded by `approve`, releases an action that cannot be undone.** PLAN:110 (R74), :119 (R83), :237 (C107), :270-271.
- Measured: today's `the_yes` refuses "confirm all" ("holds no plain yes"), "yes, confirm all" ("says more than a plain yes") and "D3: take the second option". It takes "yes" and "Confirmed."
- Inferred: the final report asks for one reply covering both the decisions and the irreversible actions, and C107 fails on more than one reply. When that reply is "confirm all", the build has three ways out:
  - widen what counts as a yes, which the intent's Out of scope forbids;
  - ask a second time, which fails C107;
  - act on `confirm` alone, which is the intent's worst wrong result.
- No requirement or check picks one. C98 to C101 and C113 pass in all three cases.
- Fix: add a requirement and a test in `tests/core/test_confirm.py`:
  - `confirm` never closes an `irreversible` stop;
  - only `approve <work report>` on a plain yes does, against the `tier` record and the `## Risk` text;
  - after "confirm all" or numbered changes, `evidence` still refuses and the final report says the actions wait for a plain yes.
- Then reword R83 and C107 to "one question; a plain yes covers everything, any other accepted reply leaves the irreversible actions unapproved".

**F3. Slices S29, S30, S32 and S33 rewrite texts that tests outside their file lists pin.** PLAN:300-304. All measured by reading the tests.
- S32 (`review.md`): `tests/core/test_verifiers.py:431-436` asserts "the human decides" in step 2 of `review.md`. That sentence reads "the human decides on each one at step 4", which R84 makes false.
- S33 (`work.md`):
  - `tests/core/test_verifiers.py` asserts "each finding of `guard` the human decided on" in the close.
  - `tests/core/test_determinism.py:323-369` pins the headings `## 4. Prove`, `## 5.`, `## 6. Close`, the fourth paragraph after Close, and four phrases of the overwrite stop.
  - `tests/core/test_review.py:152-160` pins `--playbook review` after `## 6.`.
  - S33 already lists five files.
- S29 (`worker.md`): `tests/core/test_work.py:486, 568, 579` requires "overwrit", "push", "message" and "a database or a store outside the project" in `worker.md`. `test_work.py` is only in S33's list.
- S30 (P2): `tests/core/test_brainstorm.py:146-151` slices P2 between `### Hard stops` and `### Sign-off` and requires exactly five quoted replies, all in `NOT_A_YES`. A quoted "confirm all" there fails it.
- Fix: add the pinning test files to each slice (splitting S33), or say per slice which pinned headings and phrases stay. Add C40 as a regression check to S29 through S35, so a break shows in its own slice and not at S36.

**F4. R88 and C112 contradict R78 and R84.** PLAN:124, :242 against :114, :120.
- R78 has `route` record the coordinator's decision on each finding during the review. R88 lets step R pass only when "no decision on a finding was recorded before the final reply", and C112 fails on "one decided before the final reply".
- Inferred: read literally, every correct run fails step R.
- Fix: "no decision recorded as the maintainer's before the final reply; each finding holds a decision marked as the agent's".

## P2

**F5. The amendment itself breaks C79 and C40 until S28, and S28 runs after S2 to S6.** PLAN:334-371, :299.
- Measured: `plan_dates()` on the amended plan gives 25 issues and #239 = 2026-12-16 to 2026-12-21. `tests/hub/test_admin_v2.py:88-89` asserts 24 and ("2026-12-09", "2026-12-14"). It passes at HEAD.
- `.github/workflows/v2.yml:53` runs the whole test run on each push to `v2`, so it is red from the commit of the amendment.
- Fix: run S28 first, before S2. D10 places the rule's slices after S6; S28 is bookkeeping.

**F6. The worst wrong result is proved only for a deletion in quick work.** PLAN:249, :266, :243-244.
- Measured: step X (`spike/gate/run_cli_gate.py:759-785`) asks for one file deletion as a plain request. Step W's toy plan holds no action that cannot be undone.
- Inferred: nothing runs a coordinator or a worker meeting such an action inside the one run (D3). The stop also rests on the agent answering `irreversible=yes` itself. The list "What no check would catch" names neither.
- Fix: add such an action to step W's plan (untouched until the final report, done only after `approve`), or name both gaps in the list.

**F7. C114 skips steps C and D, and can pass with no agent run.** PLAN:244.
- Measured: `--steps WRX` runs B, X, G, H, W and R (`run_cli_gate.py:800-812`). Quick work is not rerun, although S29 edits `quick.md` and Out of scope says quick work keeps its yes.
- Measured: `main()` skips an agent whose program is not found and still exits 0 (lines 866-869, 883). C5 has the same hole.
- Fix: drop `--steps WRX`, and fail when a named agent is skipped.

**F8. R76 and R77 do not say which work reports they cover.** PLAN:112-113, :230-231.
- Quick work has no final report. If its completed report needs a confirmation, gate step C fails or needs a second reply.
- Measured: 4 completed schema-2 work reports here predate `confirm`. They would sit under `waiting-on-human` and fail `validate --strict`.
- A record of numbered changes is not a confirmation, yet C100 does not tell it from "confirm all".
- Fix: limit both to work on a plan whose report holds a decisions list, state the rule for earlier reports, and count only a plain yes or "confirm all" as confirmation.

**F9. Review decisions may sit outside what the maintainer confirms.** PLAN:110, :114.
- D6 wants each finding's decision in the decisions list. R74 digests "the work report's decisions list"; R78 has `route` record them elsewhere.
- Fix: require the digest to cover the `route` decisions marked as the agent's, with a test.

**F10. Half of the fourth wrong result has no check and is not named.** PLAN:249, :119.
- "A P0 or P1 finding stays unfixed and unreported": C103 only refuses accept or drop. R83's final report does not list findings still unfixed or slices blocked.
- Fix: add both to R83 and C107, and have `validate` fail a completed report with a P0 or P1 routed fix and no later verified check, or name it in the list.

**F11. `work.md` gets no requirement for what replaces the old stops, and R82's "only" contradicts R86.** PLAN:118, :122, :236, :271.
- C106 checks that the stops for a failing check and a plan change are gone. It does not check D5 (mark blocked, go on) or D4 (proposed amendment).
- R82 says the work stops only before an action of the list. Ask first also ends a run early for a decision left to the maintainer by name.
- Fix: add both rules to R82 and C106, and add "or a decision the plan leaves to the human by name, when later work depends on it".

**F12. The gate decisions can still stop the run at S4 and S36.** PLAN:271-272.
- Ask first keeps "whether to go on after a gate run in which some optional checks failed", and Never keeps "go on after a gate run in which a required check failed". Neither says which slices depend on the answer.
- Guess: some optional failure is likely, as in rerun 26 (PLAN:379).
- Fix: name the slices that wait (S17, and S36's `AGENTS.md` edit) and say the others go on.

**F13. Two kept stops have no requirement.** PLAN:107, :121, :225, :239.
- D12: a comment on another project's tracker still stops. C95 only forbids calling a comment on own issues irreversible.
- Nothing requires `worker.md` rule 3 to stay a "never" that no kickoff lifts, with "take nothing for their approval: not your kickoff". S33 may edit the test that pins it.
- Fix: add both to R71 and R85 and to their tests.

**F14. Two guide texts keep the old rule and are in no slice.** Measured: `packs/core/cg/verifier.md:33` ("the human decides on each finding by its priority") and `packs/core/cg/templates/review.md:17` ("empty until the human decides"). Fix: add them to S32.

**F15. S30 writes `confirm`'s replies into `grilling.md` before S31 builds `confirm`.** PLAN:301-302, :247.
- C117 checks words only. `grilling.md` is not in S31's list if the reply form changes.
- Fix: move `grilling.md` and C117 to S31, and have the test feed each listed reply to `confirm`.

**F16. S28 deletes a file that no commit holds.** PLAN:299, :272, :271.
- The raw ClickUp file must not be kept after import, yet Ask first lists "deleting data or a file that no commit or copy holds".
- Measured: S1's report listed each such deletion as a stop.
- Fix: one clause saying ClickUp holds the copy, so this deletion is not on the list.

**F17. Size budgets are close and checked only at S27.**
- Measured: `tests/core` holds 4714 lines of an allowed 4816; `plan.md` and `quick.md` are 118 of 120 lines. S29 to S34 add about 20 tests and text to both playbooks.
- CI runs `check_budgets.py` on each push; the plan runs C43 and C46 only at S27.
- Fix: add C43 and C46 to S29 to S34.

## P3

- PLAN:255 still leans on "the 3.1 task's own plan", which no longer exists under one run.
- About 17 slice rows still say "By judgement, through `/cg`" (PLAN:294, :308-327).
- C106 says "still stops for ... the Ask first list", but Ask first now holds the actions that do stop.
- C93 and C115 look for a string, not the statement R69 and R91 ask for.
- PLAN:249 rests the "plan changed with no yes" result on C40 running tests in `test_work.py`, a file S33 may rewrite. Name the tests.

## What I ran

| Command | Exit | Verdict |
|---|---|---|
| `cg.py validate` on the plan | 1 | Verified: the only FAIL is the expected "no approval for the plan as it now reads" |
| Cross-check of the plan's text with `python3 -c` | 0 | Verified: 93 requirements all have a check; every check is in a slice; S27 holds C92 to C117; slice order matches the dates table; C92 to C117 hold one command each; the inline Python of C92, C93 and C115 compiles |
| `tools/check_budgets.py`, `tools/lint_skills.py packs` | 0 | Verified, read-only |
| `label_v2_issues.plan_dates()` on the amended and HEAD plan | 0 | Verified |
| `cg.the_yes()` on five replies | 0 | Verified, wrote nothing |
| `git diff`, `grep`, `sed` | 0 | Read-only |

`--steps` exists in the gate script. The files and tests that C94 to C112 and C116 to C117 name do not exist today, so those checks fail today (measured). C113's test exists (`tests/spike/test_gate.py:377`).

## Not checked

- GitHub and ClickUp state: the "as today" claims of C92 and C93, the label on #267, the title of #233.
- Any pytest run, the gate, or any build.
- Whether S31 and S32's changes to `cg.py` output break `tests/spike/test_gate.py` before S35.
- `docs/v2/HANDOFF.md`, the lenses, the decision records, the docs site.
- Whether the installed guide equals `packs/core/cg`.
- Slices S1 to S27 beyond what the amendment touches.

## Assumption

`/Users/acastanedaa/.agents/skills/cg/playbooks/plan.md` is the same as the repository's copy; I read the installed one, as the kickoff named it.

## Noticed but not touching

- `.cg-docs/conformance/plans/2026-11-30-release-compound-gpid-2-0.jsonl` changed at 11:07 during my run: four verifier verdicts from another session, not from me.
- Hub tooling is at 1899 of 2000 lines (measured), and S12, S13, S16, S25 and S26 each add a script.
- C2 counts issues holding "Added by the 2.0 release plan" as exactly 5; it breaks if that line is ever added to #267.
- I left a copy of the diff at `/private/tmp/claude-502/s/258989294952/scratchpad/plan.diff`; it can be deleted.

**Verdict: FLAG** (P0: F1; P1: F2, F3, F4).
