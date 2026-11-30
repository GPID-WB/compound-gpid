---
type: work-report
schema: 2
title: "plan.md writes the amendment before asking for the yes"
date: 2026-11-30
status: completed
size: quick
plan: 
---

# plan.md writes the amendment before asking for the yes

## Asked

The maintainer typed: "plan.md says to write the dated amendment line, and to change the table of checks it amends, before asking for the yes (handoff item 65, follow-up a)".

Restated: in gate rerun 26 (turns W6 and W8 of Codex) the agent wrote the dated line under `## Amendments` after the human's yes, and in W6 it put the new commands under Amendments and left the table of checks as it was. The smallest change is to reword the amendment sentence of step 1 of `packs/core/cg/playbooks/plan.md`, so that the amendment changes the parts of the plan it amends (a changed check in the table of checks) and writes its dated line, both before the yes is asked at step 7; one test in `tests/core/test_plan.py` that fails on today's text; and one line in `docs/v2/HANDOFF.md`. Left alone: follow-ups (b) and (c) of item 65, `cg.py`, the gate script and the installed copy in the home clone.

## Risk

- `number`: no. The change is text that tells an agent what to do; it computes no number and moves none.
- `personal`: no. No personal data, credentials or access rights.
- `irreversible`: no. Nothing is pushed, released or deleted in this work; a commit, if asked, stays local until a push the maintainer asks for.
- `interface`: no. The format of a plan, the `## Amendments` line that `cg.py` reads, and every command stay as they are; only the order the agent works in is stated.
- `choice`: no. The maintainer named the change in item 65; only the wording is open.
- `no-check`: no. A test on the playbook's text fails on today's wording and passes after it; the whole test run stays green.

## Changed

| File | What changed and why |
|---|---|
| `packs/core/cg/playbooks/plan.md` | Step 1, the line on an amendment: the change goes into the part of the plan that holds it (a check into the table of checks, a slice into the table of slices), never only under `## Amendments`; the changed parts and the dated line are written before the yes is asked at step 7, never after it. Why: gate rerun 26, Codex turns W6 and W8. The file stays at 118 lines. |
| `tests/core/test_plan.py` | `test_an_amendment_is_written_into_the_plan_before_the_yes`: the amendment line of step 1 names the table of checks, "never only under", "before you ask for the yes at step 7" and "never after it". |
| `docs/v2/HANDOFF.md` | Item 69: follow-up (a) of item 65 done, what is not done, and what comes next. |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| `uvx pytest tests/core/test_plan.py -q -k amendment_is_written` | Failed on the old text (record 0004), passes on the new one (record 0005, offline). It catches the words going missing from the amendment line; it does not show that an agent follows them, which only a gate rerun shows. |
| `uvx --offline pytest -q` | The whole test run: 328 passed and one skipped (Windows only). Catches an earlier test that held the old wording; misses agent behavior. |
| `python3 tools/check_glossary.py` | Shared language of the changed text; 0 errors, and no reviewer note on the changed line. Run again after the handoff changed. |
| `python3 tools/check_budgets.py`, `python3 tools/lint_skills.py packs`, `python3 tools/validate_pack.py`, `python3 tools/sync_version.py --check` | Size budgets of the texts, skill format, pack contract and version; all pass. |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

- Digest of each output file the change produced or moved: no output moved
- Validation, for a number: no number changed

## Self-review

| Principle | Verdict | Finding, with file and line |
|---|---|---|
| P3 Deterministic by default | PASS | none: the change is wording; every check ran through `cg.py evidence`, and the handoff line was written by a script with a single anchor. |
| P4 Prove it works | PASS | The claim is only that the text says it: the test failed before the change and passes after it. That an agent now writes the amendment before the yes is not claimed; the next gate rerun checks it (step W, the check of item 64). |
| P6 Smallest change | PASS | none: one line of `plan.md` reworded in place, one test, one handoff item; all three given to `tier`, and `guard` is clean. |

review-mode: self-review

## Not checked

- No coding agent ran the new text: that is the next gate rerun.
- The installed core (`~/.agents/skills/cg`, from the home clone) still holds the old `plan.md` until a pull and `install.py --update` there.
- Record 0002 failed before pytest started (the offline cache lacked pytest 9.1.1). Record 0003 reran it with `--verdict inconclusive`; by then the online run had filled the cache, and it did reach the test and fail as 0004 did. It stays labelled inconclusive.
- Step 7 of `plan.md` was not changed: it already says to show what changed against the text approved before.

## Noticed but not touching

- `.cg-docs/verification.md` names `uvx --offline pytest`, which fails when the offline cache lacks the newest pytest of the internal index; plain `uvx pytest` worked on 2026-11-30.
- Follow-ups (b) and (c) of item 65 are left for their own tasks.
