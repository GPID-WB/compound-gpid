---
type: intent
schema: 2
title: "Release Compound GPID 2.0"
date: 2026-11-30
status: decided
approval: .cg-docs/approvals/2026-11-30-release-compound-gpid-2-0.3eac32dbdaf934d3.1.json
---

# Release Compound GPID 2.0

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

Release Compound GPID 2.0 from branch `v2` of GPID-WB/compound-gpid. It holds the 19 tasks tagged `v2.0` in ClickUp, built in the order of the field `v2.0 order` (D1), and the work this intent adds: a pass that removes every choice of method from the packs (D2, D8, D9), a Python pack written for efficiency (D4), a one-page start and a test install on a World Bank Windows machine (D3). Correct before fast: there is no fixed date; dates are the agent's best estimate and move in ClickUp with a reason (D3, D5).

The rule under all of it, in the maintainer's words: "methodology belongs to the user". Packs keep facts about what code does and how to make it efficient; they pick no method and hold no number that stands for one.

Two milestones:

1. **Pilot-ready.** Done in the `v2.0 order`: follow-up (c) of #260 and a gate rerun; the acceptances of #259, 2.7 (#230) and 2.9 (#232); 7.3 the name; 2.10 sign-off; 2.11 compound; 2.13 glossary and decision records; 2.14 status, help and understand; then 3.1 the whole Stata pack, ported with the edits of the Opus review and the maintainer's five answers (item 72), with a check that reads the Stata log and a change to `guard` that accepts `capture assert` and `capture confirm` where `_rc` is then used; the method numbers removed from `packs/lang-r`; the one-page start; the Windows test install. The pilot (4.1) starts then, and does not wait for 2.15, 3.2, 3.4 or 5.3 (D3, D7, D10, D12).
2. **Release.** The rest of the 19, in the `v2.0 order`: 2.15, 3.2, 3.4, 5.3, the pilot, 7.1, 7.2, 7.5, 7.4; the Python pack (polars by default, pandas as a setting, split into skills like `lang-r`); the methodology pass, after 3.2 and 2.15 and before 7.2 and 7.5 (D8).

Who uses the output: the pilot economists, who work in Stata, and after the release the World Bank economists, researchers and data scientists who install it; the maintainer accepts each task. What this intent produces: the input that `/cg plan` turns into the release plan. The old plan `.cg-docs/plans/2026-11-24-compound-gpid-v2.md` then gets one dated line that points to the new plan (D6).

## Out of scope

- The tasks tagged `after-v2.0`: 2.12 bugfix (#235), 3.3 writing-wb (#241), 5.1 views (#244), 5.2 brain (#245), 6.1 to 6.5 (#247 to #251). They go to 2.1 and later.
- Any choice of method for the user: no pack, lens, playbook, principle or planted test sets a poverty line, a PPP year, a weight type or any other number that stands for a method.
- A fixed release date, and a split of work to meet one.
- Any change to the old plan beyond the one dated line.
- Building anything in this brainstorm: it changes no code, no ClickUp task and no GitHub issue. The plan opens the issues and subtasks for the new work.

## A wrong result

- After the pass, a skill, lens, playbook, principle or planted test still holds a number that stands for a method (`line = 2.15`, "use 2017 PPP", a default weight type). A correct one holds only facts about how code behaves and made-up test data that looks like no real parameter, and leaves a blank the user fills where a method value is needed.
- A Stata check that passes while the do-file stopped on an error. Correct: a do-file with a planted error, run through `evidence`, fails the check, because the check reads the log.
- `guard` that accepts a `capture assert` with no use of `_rc` after it, or rejects one whose `_rc` is then used.
- The Stata pack that keeps a wrong claim the review measured (for example `long2` as never-treated controls in `csdid`, `rowtotal(), missing` as "propagate missing"), or fails the pack validator.
- A pilot that starts before one of its prerequisites is done, such as without sign-off, or a pilot user on a World Bank Windows machine who cannot install from the one-page start.
- A release that ships with one of the 19 tasks or the added work open, or with a task the maintainer did not accept; or ClickUp and GitHub disagreeing on scope, order or dates.

## Facts

What was looked up, each with where it was found.

| Fact | Source |
|---|---|
| 19 tasks in the bound ClickUp list carry the tag `v2.0`: #260 follow-ups, #259, 2.7 (#230), 2.9 (#232), 2.10, 2.11, 2.13, 2.14, 2.15, 3.1, 3.2, 3.4, 4.1, 5.3, 7.1, 7.2, 7.3, 7.4, 7.5. | ClickUp, list 901113191434, filter by tag `v2.0`, 2026-11-30 (measured) |
| Their order, held in the field `v2.0 order`: 1 #260, 2 #259, 3 #230, 4 #232, 5 #254 (7.3), 6 #233 (2.10), 7 #234 (2.11), 8 #236 (2.13), 9 #237 (2.14), 10 #238 (2.15), 11 #239 (3.1), 12 #240 (3.2), 13 #242 (3.4), 14 #246 (5.3), 15 #243 (4.1), 16 #252 (7.1), 17 #253 (7.2), 18 #257 (7.5), 19 #255 (7.4). | `docs/v2/HANDOFF.md:255` (item 71) |
| Status today: #259, 2.7, 2.9 and 3.4 are `in review`; the #260 follow-ups are `in progress`; the other 14 are `to do`. | ClickUp, same filter (measured) |
| ClickUp due dates do not match the new milestones: 4.1 is due 2027-01-29, 5.3 2027-02-19, 7.1 to 7.5 between 2027-03-05 and 2027-03-19. | ClickUp, same filter, dates converted from epoch (measured) |
| The core has the playbooks brainstorm, plan, quick, review, setup and work. Sign-off (2.10) and compound (2.11) do not exist yet. | `ls packs/core/cg/playbooks` (measured) |
| The hub holds two packs, `core` and `lang-r`. | `ls packs` (measured) |
| `lang-r` hard-codes poverty lines and PPP vintages in examples and defaults, for example `poverty_line <- 2.15` and a function default `line = 2.15`. | `packs/lang-r/r-analytical/workflows/welfare-patterns.md:67`, `survey-analysis.md:49`, `packs/lang-r/r-tidyverse/references/tidyverse-style.md:85`, `packs/lang-r/r-testing/references/advanced.md:193`, and more (grep, measured) |
| The core also names a PPP vintage in an example of a measurable goal ("in 2021 PPP dollars per person per day"). | `packs/core/cg/playbooks/plan.md:45`, `packs/core/cg/principles/P01-specify-before-generating.md:30` (measured) |
| The core lenses ask that units and PPP vintages be named and not mixed, and pick none. | `packs/core/cg/lenses/domain-lenses.md:23-24,36`, `contract.md:28`, `adversary.md:26` (read, measured) |
| Core `guard` rejects every added `capture assert` or `capture confirm` line, whether or not `_rc` is used after it. | `packs/core/cg/scripts/cg.py:179` (read, measured) |
| Stata in batch mode exits 0 on an error, so a Stata check through `evidence` cannot fail unless it reads the log. | `stata-review.md` summary item 3, measured there in StataNow 19.5; `docs/v2/HANDOFF.md:256` |
| The version 1 Stata skill is 60 files, about 195,000 tokens, with more than 40 wrong or failing claims. The review recommends "port with edits", about 1.5 to 2 days of agent work plus about 2 hours of the maintainer's review. | `temp/cg-v1-lang-packs-review/stata-review.md:7-11` |
| The maintainer's five answers on Stata: keep the niche files; keep `kernel` and `operator` banned and reword; `capture assert`/`confirm` only where `_rc` is then used; a pack setting for the Stata `version`, default 19; review `cg-skill-stata-testing` and `stata.instructions.md` first. | `docs/v2/HANDOFF.md:256-260` (item 72) |
| Follow-ups (a) and (b) of #260 are done; (c) is open: `setup.md` puts the data decisions and the proposal in one question. A gate rerun follows. | `docs/v2/HANDOFF.md:243` (item 65), items 69 and 70 |
| 3.4 is mostly done; still open are the pointer from the research pack (3.2) and whether the workbench keeps its own `secure_fs.py`. | `docs/v2/HANDOFF.md:255` |
| The old plan has no front matter (version 1 format) and its section 9 is not amended for the new scope. | `.cg-docs/plans/2026-11-24-compound-gpid-v2.md:1`, `docs/v2/HANDOFF.md:255`; that `/cg plan` cannot amend it: the human |
| StataNow 19.5 is installed on this Mac. A review of the version 1 Python skill exists beside the Stata one. | `docs/v2/HANDOFF.md:256`; `temp/cg-v1-lang-packs-review/python-review.md` |

## Decisions

Each one was put to the human. The answer is theirs, and the recommended answer is never written in its place.

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | What 2.0 holds, and in what order | Given by the human in the request | "the 19 tasks tagged v2.0 in ClickUp, in the order of the field `v2.0 order`. The rest is 2.1+." |
| D2 | Who picks the method | Given by the human in the request | "methodology belongs to the user. Packs keep facts about what code does and efficiency; they pick no method and hard-code no value (PPP, poverty line, weight type). Add a task: one pass over every pack, lens and planted test for anything that picks a method for the user." |
| D3 | Milestone 1: date and what it holds | Given by the human in the request | "pilot-ready by Friday 2026-12-04, fallback Monday 2026-12-07. Pilot economists use Stata: port the Stata pack (3.1) with edits per the Opus review [...] and the maintainer's five answers in item 72, with a check pattern that reads the Stata log (batch mode exits 0 on error), and guard accepting capture assert/confirm when _rc is used. Also: follow-up (c) of #260 and a gate rerun, the hard-coded poverty lines removed from packs/lang-r, a one-page start, a test install on a World Bank Windows machine. The pilot (4.1) no longer waits on 2.15 and 3.2." Changed later the same day: the dates of 2026-12-04 and 2026-12-07 are dropped; "disregard the dates, adjust them to your best estimate". What Milestone 1 holds stands. |
| D4 | The Python pack | Given by the human in the request | "written for efficiency (polars by default, pandas as a setting), split like lang-r, in the week of 2026-12-07." |
| D5 | Milestone 2: the release date | Given by the human in the request | "2.0 official release targeted for Friday 2026-12-18, fallback 2027-01-08." Changed later the same day: the dates are dropped, "I don't have a hard deadline I'm committed to, so we can keep developing as fast as possible while staying accurate and correct"; the dates are the agent's best estimate. |
| D6 | What happens to the old plan | Given by the human in the request | "The old plan .cg-docs/plans/2026-11-24-compound-gpid-v2.md (version-1 format, cannot be amended by /cg plan) gets one dated line that points to the new plan." |
| D7 | Which of the tasks ordered before 3.1 Milestone 1 also holds: the acceptances of #259, 2.7 (#230) and 2.9 (#232); 7.3 the name; 2.10 sign-off; 2.11 compound; 2.13 glossary and decision records; 2.14 status, help and understand | The three acceptances are in Milestone 1 (they are the maintainer's decisions, with little to build); 7.3, 2.10, 2.11, 2.13 and 2.14 move after Friday and reach pilot users through `install.py --update`. Cost: the first pilot work runs the loop without sign-off (hard stop 2) and without compound, and the start page uses the name "Compound GPID". Including 2.10 adds one to two days and puts Friday at risk. | The three acceptances in Milestone 1; 7.3, 2.10, 2.11, 2.13 and 2.14 after Friday, reaching pilot users through `install.py --update` ("yes"). Its timing was reopened when the dates were dropped; D12 holds the answer that stands. |
| D8 | Where the methodology pass (D2) sits | One task in Milestone 2, after 3.2 and 2.15, so that it also covers the research pack and the planted tests 2.15 writes, and before the docs (7.2, 7.5). Milestone 1 already removes the `lang-r` lines and writes the Stata pack free of method. Cost: between Friday and the pass, the other packs and lenses are not yet checked. | One task in Milestone 2, after 3.2 and 2.15 and before 7.2 and 7.5 ("yes") |
| D9 | Which numbers the methodology pass removes from skills, lenses, playbooks, principles and planted tests | Every value that stands for a choice of method in any field (a poverty line, a PPP year, a weight type, an equivalence scale, a discount rate, a significance level), in examples, defaults and rules; where a text needs one, it writes a placeholder the user fills, such as `<your poverty line>`. Numbers stay only where they are facts about code (a Stata `float` holds about 7 significant digits) or made-up data in a test that checks the arithmetic, chosen so they look like no real parameter (a line of 10 on welfare of 5, 8 and 12). Cost: examples get less concrete; tests still hold numbers. The human first leaned to "exclude any numbers from the skills and texts", then asked what the question meant. | Every number that stands for a choice of method, in any field, goes, with a blank the user fills; only facts about how code behaves and made-up test data that looks like no real parameter stay ("yes"). The human noted this was already decided: only numbers about how code behaves stay. |
| D10 | How much of the Stata port Milestone 1 holds | The lead skill with corrected base rules, the files a Stata economist uses daily (data management, cleaning, loops and programs, survey estimation, output) with every P0 and P1 fix, the Stata log check, the `version` setting and the guard change in Milestone 1; the method files (difference-in-differences, regression discontinuity, synthetic control, machine learning and the like), kept and fixed, in the week of 2026-12-07. Cost: in the pilot's first days a Stata user who asks for one of those methods gets no Stata guidance from the pack; the whole port in Milestone 1 puts Friday at risk (the review sizes it at 1.5 to 2 days of agent work plus about 2 hours of the maintainer's review). | The whole Stata port in one task before the pilot, with no split by date: "No, don't worry about the timeframe. I initially thought having something by this Friday was feasible, but since it's not, I'd rather do the work correctly and finish as planned than rush for a deadline that doesn't exist. [...] Please disregard the dates, adjust them to your best estimate" |
| D11 | The pilot's window | The pilot starts Monday 2026-12-07 (Tuesday 2026-12-08 if Milestone 1 takes its fallback), runs to Friday 2026-12-11, and its friction is fixed in the week of 2026-12-14, before the release. Cost: one week is short, so few real tasks; a longer pilot pushes the release toward its fallback. | No fixed window; the pilot's dates are the agent's best estimate: "No, don't worry about the timeframe. I initially thought having something by this Friday was feasible, but since it's not, I'd rather do the work correctly and finish as planned than rush for a deadline that doesn't exist. [...] Please disregard the dates, adjust them to your best estimate" |
| D12 | With no fixed date, whether the pilot waits for 7.3 (name), 2.10 (sign-off), 2.11 (compound), 2.13 (glossary and decision records) and 2.14 (status, help and understand), which the `v2.0 order` puts before 3.1. D7 moved them after the pilot's start only to keep the Friday date | The pilot waits for them, following the `v2.0 order`: it starts once #260 (c) and the gate rerun, the three acceptances, 7.3, 2.10, 2.11, 2.13, 2.14, 3.1 (Stata), the `lang-r` fix, the one-page start and the Windows test install are done; it does not wait for 2.15, 3.2, 3.4 or 5.3. Cost: the pilot starts about a week later (estimate: pilot-ready about 2026-12-15 in place of about 2026-12-09, a guess), but pilot users get the whole loop with sign-off and their work is recorded under their name from the first day. | The pilot waits for 7.3, 2.10, 2.11, 2.13 and 2.14, as the `v2.0 order` has them, and does not wait for 2.15, 3.2, 3.4 or 5.3 ("yes. The piplot should wait for those five tasks.") |

## Assumptions

Assumptions I am making:
1. The maintainer runs the test install on a World Bank Windows machine, from steps and a checklist the agent writes, once the pilot-ready work is built. If it is wrong: someone else is found, or the pilot waits.
2. The Python pack, the methodology pass, the one-page start and the Windows test install each get their own GitHub issue (label `v2`) and ClickUp subtask, opened by the plan; 3.1 (#239) keeps the Stata pack. If it is wrong: the plan tracks them inside existing tasks.
3. The Python pack is not a pilot prerequisite, since the pilot economists use Stata, and it follows `python-review.md`, which was not read in this brainstorm. If it is wrong: the pilot waits for it, or the plan reads the review first.
4. The core is a pack, so the methodology pass covers its playbooks, principles and lenses too, such as "in 2021 PPP dollars" in `plan.md:45` and P01. Rewriting such an example keeps the principle's meaning, so it is clearer wording, not a change the principles' rules reserve for the maintainer. If it is wrong: the P01 example needs the maintainer's decision.
5. The maintainer chooses and invites the pilot participants; the plan prepares the one-page start for them. Friction the pilot finds is fixed before the release. If it is wrong: the plan adds the invitation, or the release ships with known friction.
6. Dates (guess): about one working day per task with the review the same day, as in recent tasks, and a slower pace over the holidays, give pilot-ready about 2026-12-15 and the release about mid-January 2027. If it is wrong: the dates move in ClickUp with a reason; the scope does not.

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| A. Two milestones as decided: a narrow Milestone 1 by 2026-12-04 that the pilot starts on, then Milestone 2 builds the rest in the `v2.0 order` and releases on 2026-12-18 | About four working days for Milestone 1, whose largest piece is the Stata port; the pilot runs while 2.10, 2.11, 2.13 and 2.14 land | Friday is tight; pilot users update mid-pilot, so what they ran changes under them |
| A1. Inside A, the whole Stata port in Milestone 1 | 1.5 to 2 days of agent work and about 2 hours of the maintainer's review before Friday | Friday slips to the fallback Monday |
| A2. Inside A, the daily Stata files in Milestone 1 and the method files in the week of 2026-12-07 (D10) | The same work, split over two weeks | A pilot user who asks for one of those methods in the first days gets no Stata guidance |
| B. Port the version 1 Stata skill as it is for the pilot and fix it later | About a day less | Set aside: the review measured more than 40 wrong claims, several of which give wrong numbers with no error (P0), and the skill fails the pack validator |
| C. The pilot after all of Milestone 2, as the old plan had it | Nothing new | Set aside: it contradicts D3, and no pilot friction reaches the release |
