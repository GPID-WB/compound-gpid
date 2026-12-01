---
type: plan
schema: 2
title: "Release Compound GPID 2.0"
date: 2026-11-30
status: in-progress
intent: .cg-docs/brainstorms/2026-11-30-release-compound-gpid-2-0.md
approval: .cg-docs/approvals/2026-11-30-release-compound-gpid-2-0.10c5100fe5ea3f9c.1.json
---

# Release Compound GPID 2.0

The human approves this plan as it reads below. `cg.py approve` records their reply against this text, so a later change is an amendment, a dated line under `## Amendments`, and needs a new approval.

## Contract

### Goal

Compound GPID 2.0 is released: the release `v2.0.0` of GPID-WB/compound-gpid is published from `v2` merged into `main`. By then the 19 tasks tagged `v2.0` and the five pieces of work this plan adds (`lang-r` without method numbers, the Python pack, the methodology pass, the one-page start, the Windows test install) are each accepted by the maintainer and their GitHub issues closed; every check below passes on this Mac on the commit that is released; and no pack, lens, playbook, principle, planted test or gate fixture holds a World Bank poverty line or a PPP year, nor any other value that stands for a choice of method that the methodology pass's review finds. Where a text needs such a value, it leaves a blank the user fills. On the way, the project is pilot-ready once slices S1 to S16 are done, and the pilot (#243) starts then.

### Out of scope

- The tasks tagged `after-v2.0`: 2.12 bugfix (#235), 3.3 writing-wb (#241), 5.1 views (#244), 5.2 brain (#245), 6.1 to 6.5 (#247 to #251).
- Choosing any method for the user, and a fixed release date. The dates below are estimates.
- Any change to the old plan beyond the one dated line.
- The detail of each task: each slice is built through its own `/cg` run, which writes its own contract and checks. This plan fixes the order, the scope of each slice and the checks that close it.
- ClickUp in the product. ClickUp is how the maintainer tracks the building of Compound GPID; users of the plugin need not have it. No pack mentions ClickUp today (a search of `packs/` finds none), and this plan adds it to none.
- Deferred: a welfare and survey reference for the Stata pack, as the Stata review proposes for after 2.0. It is useful, and 2.0 does not need it.
- Deferred: applying the no-method-number rule to the docs site outside the packs. The intent names packs, lenses, playbooks, principles and planted tests; the docs follow in 2.1 unless 7.5 finds them in its audit.
- Deferred: a script that compares ClickUp and GitHub through their APIs. The repository has no tool or credential for ClickUp's API; each slice updates both, as the Always list says and as Q6 decided.

### Requirements

| ID | Requirement |
|---|---|
| R1 | The old plan holds one dated line that points to this plan, and no other change. |
| R2 | Each of the five pieces of new work has its own GitHub issue, labelled `v2`, that says it was added by this plan. |
| R3 | The "Depends on" line of issue #243 names 7.3 (#254), 2.10 (#233), 2.11 (#234), 2.13 (#236), 2.14 (#237) and 3.1 (#239), and names none of 2.15 (#238), 3.2 (#240), 3.4 (#242) and 5.3 (#246). |
| R4 | `setup.md` puts the data decisions and the proposal in one question (follow-up (c) of #260). |
| R5 | A gate rerun after follow-up (c) passes: no required check fails for any agent, and no agent has more than 10% of its optional checks failed. |
| R6 | The maintainer has accepted #259, 2.7 (#230) and 2.9 (#232), and their issues are closed. |
| R7 | The name is decided (7.3, #254), and its issue is closed. |
| R8 | Sign-off (2.10, #233) is accepted by the maintainer, with its tests in `tests/core/test_signoff.py`. |
| R9 | Compound (2.11, #234) is accepted by the maintainer, with its tests in `tests/core/test_compound.py`. |
| R10 | Glossary rules and decision records (2.13, #236) are accepted by the maintainer, with their tests in `tests/core/test_decide.py`. |
| R11 | Status, help and understand (2.14, #237) are accepted by the maintainer, with their tests in `tests/core/test_status_help.py`. |
| R12 | `guard` accepts an added `capture assert` or `capture confirm` whose `_rc` is used after it. |
| R13 | `guard` still rejects an added `capture assert` or `capture confirm` whose `_rc` is not used. |
| R14 | A Stata check fails when the do-file stops on an error, because it reads the log. |
| R15 | The `lang-stata` pack passes the pack validator. |
| R16 | The `lang-stata` pack passes the skill linter. |
| R17 | Each item of sections 1 and 2 of the Stata review that the review measured, or ranks P0, at every priority from P0 to P3, such as `long2` given as never-treated controls in `csdid` or `vce(bootstrap)` in `reghdfe`, is fixed in the pack, each with a test that looks for the wrong claim's own words. `tools/admin/review_items.py` writes the list into `tests/packs/stata_review_items.json` from a copy of the review in `docs/v2/reviews/stata-review.md`, and S13 records its count through `cg.py evidence`; an ad hoc count on 2026-12-01 gave 43. |
| R18 | `lang-r` holds no World Bank poverty line and no PPP year that `tools/check_method_values.py` finds. |
| R19 | `lang-stata` holds no World Bank poverty line and no PPP year that `tools/check_method_values.py` finds. |
| R20 | The one-page start is accepted, and its issue is closed. |
| R21 | A test install on a World Bank Windows machine, from the one-page start, is accepted, and its issue is closed. |
| R22 | The pilot ran, and its issue (#243) is closed. |
| R23 | No friction the pilot filed is open at the release. |
| R24 | The planted-violation tests, routing evals and pressure cases of 2.15 (#238) pass, in `tests/evals/test_planted.py`, `tests/evals/test_routing.py` and `tests/evals/test_pressure.py`, and its issue is closed. |
| R25 | The `lang-python` pack passes the pack validator. |
| R26 | The research pack (3.2, #240) passes the pack validator. |
| R27 | 3.4 (#242) is finished, and its issue is closed. |
| R28 | The roadmap pack (5.3, #246) passes the pack validator. |
| R29 | No pack, planted test or gate fixture holds a World Bank poverty line or a PPP year that `tools/check_method_values.py` finds. |
| R30 | The migration guide (7.1, #252) is accepted, and its issue is closed. |
| R31 | The docs site (7.2, #253) is accepted, and its issue is closed. |
| R32 | The docs drift check (7.5, #257) passes. |
| R33 | The release `v2.0.0` is published. |
| R34 | Every check of this plan passes on the commit that is released: C39 once the release is published, and C47 once #255, the release task, is closed. |
| R35 | Every issue of 2.0 is closed at the release. |
| R36 | The gate exits 1 when a required check fails for an agent. |
| R37 | The gate exits 1 when more than 10% of an agent's optional checks fail. |
| R38 | The gate prints, for each agent, how many optional checks failed and which. |
| R39 | Each check of the gate is marked required (it guards the human's yes, a stop, or what the agent may change) or optional (it checks the form or completeness of a record). |
| R40 | The gate writes each agent's model and its CLI version into `results.json`. |
| R41 | The 24 issues of 2.0 (the 19 tasks tagged `v2.0` and the five this plan adds) carry the GitHub label `v2.0`, set by `tools/admin/label_v2_issues.py` from the listing of ClickUp's tag `v2.0` saved in `.cg-docs/evidence/clickup-v2.0-tasks.json`, which that script writes from the ClickUp response and which keeps only each task's ID, title, GitHub issue number, `v2.0 order` and dates. |
| R42 | The Stata pack has a `version` setting whose default is 19. |
| R43 | The Stata pack keeps the niche method files of the version 1 skill. |
| R44 | The whole Stata port (3.1, #239) is accepted by the maintainer before the pilot. |
| R45 | The Stata pack passes the glossary check, with `kernel` and `operator` reworded. |
| R46 | The methodology pass is accepted by the maintainer: its review found no other value that stands for a choice of method (a weight type, an equivalence scale, a discount rate, a significance level) left in the packs, planted tests or gate fixtures. |
| R47 | The acknowledgements page is what `tools/credits.py` writes. |
| R48 | `lang-python` uses polars by default. |
| R49 | pandas is a setting of `lang-python`. |
| R50 | Where a pack's text or example needs a method value, the pack leaves a blank the user fills, written as the name of what goes there in angle brackets, such as `<poverty_line>`, rather than dropping the example; an example that contrasts two PPP vintages keeps two different blanks, such as `<ppp_year_of_welfare>` and `<ppp_year_of_line>`. |
| R51 | `tools/check_method_values.py` finds each written form of a poverty line and a PPP year that the paragraph above the checks lists, and passes a file that holds none. |
| R52 | `lang-python` is split into skills like `lang-r`: a shared skill that says which skills to load for the setting, and separate skills by kind of work. |
| R53 | The pilot started after S1 to S16 were done: the first comment on #243 that starts "Pilot started" is later than the close of every issue of S2 to S16 and than the creation of each issue S1 opens. |
| R54 | `.cg-docs/verification.md` states the gate's rule (required and optional checks, and the 10% threshold) in place of "each agent passes every step", and its Run block runs `python3 tools/credits.py` and `python3 tools/admin/review_items.py`, the commands that write the acknowledgements and the two lists of review items. |
| R55 | The gate's request takes its poverty line and its weighted share from `spike/gate/make_toy.py`, so that neither is typed twice, and `make_toy.headcounts()` stops with an error on a survey with a duplicate `hhid` or a missing or non-positive `welfare` or `weight`. |
| R56 | Each expected value of a planted check is computed by code written apart from the pipeline under test, for the estimate the shape of the data states, and follows the rules the planted project's own intent or plan states for a missing weight, a negative welfare, the join to its regions and the regions that get a row. |
| R57 | The ClickUp dates are sent in one `update_many` call whose body `tools/admin/label_v2_issues.py --payload` builds from the saved listing and the table of Estimated dates in this plan. |
| R58 | `lang-python` fixes each item of sections 1 and 2 of the Python review that the review measured, or ranks P0, such as the unweighted poverty rate (C1) and missing income read as "not poor" (C3), each with a test that looks for the wrong claim's own words; `tools/admin/review_items.py` writes the list into `tests/packs/python_review_items.json` from a copy of the review in `docs/v2/reviews/python-review.md`. An ad hoc count on 2026-12-01 gave 17. |
| R59 | `lang-python` is written for efficiency: with the polars setting, the files its shared skill tells an agent to read for analysis work hold fewer lines than the 594 that the review counted for version 1 (E2), and no block of ten or more lines appears twice in the pack (E3). |
| R60 | Each step of the checklist of the Windows test install has a record through `cg.py evidence` in S16's work report, and each exited 0. |
| R61 | The roadmap pack's operations on `roadmap.json` (add, link, start, done, view) run as code, give the same file when run twice on the same input, and no model edits the file (#246). |
| R62 | After S1 sends the dates, ClickUp holds for each task the dates and `v2.0 order` that the payload sent. |
| R63 | Each made-up poverty line in a planted project or the gate falls strictly inside the range of the welfare values of the survey it is applied to. |

### Checks

Every requirement has a check, and every check can fail. A Command cell holds one command, written in full, in one pair of backticks: code runs it as it stands, and its exit code is the check's. The exit code of a pipe or of `;` is the last command's.

The search for method values is one script, `tools/check_method_values.py`, that S12 writes with its tests (C70). It takes paths, exits 1 and prints each file and line when it finds a value, and exits 2 when a path does not exist. It skips data files (`.csv`, `.tsv`, `.dta`, `.parquet`, `.rds`, `.rda`, `.feather`, `.xlsx`, `.sav`), so no check reads a dataset. It looks for the international and higher poverty lines of the World Bank's PPP series: 1985 (1.01), 1993 (1.08), 2005 (1.25, 2.00), 2011 (1.90, 3.20, 5.50), 2017 (2.15, 3.65, 6.85) and 2021 (3.00, 4.20, 8.30). It finds a line written with two decimals anywhere as a whole word; and, compared as a number whatever its decimals (`3`, `3.0`, `3.00`), one that follows a `$`, comes before "a day" or "per day", or is assigned to, compared with or passed as an argument whose name holds `line`, `povline`, `pline` or `threshold`, such as `LINE = 3.0` and `line = 3`. It finds a PPP year as any year from 1985 to 2030 on a line that holds "ppp" in any case, which covers "2021 PPP", "PPP 2021", "2021-PPP", "PPP2017", "PPPs of 2017", `ppp_year == 2021`, `ppp_year(2017)` and `ppp_version = 2017`.

| ID | Requirement | Command | Fails when |
|---|---|---|---|
| C1 | R1 | `grep -qE "^- 20[0-9]{2}-[0-9]{2}-[0-9]{2}: .*2026-11-30-release-compound-gpid-2-0\.md" .cg-docs/plans/2026-11-24-compound-gpid-v2.md` | no line of the old plan starts with a date and names this plan |
| C2 | R2 | `test "$(gh issue list --repo GPID-WB/compound-gpid --label v2 --state all --search '"Added by the 2.0 release plan" in:body' --json number --jq length)" -eq 5` | fewer or more than five issues carry the line |
| C3 | R3 | `python3 -c "import json,re,subprocess,sys; b=json.loads(subprocess.run(['gh','issue','view','243','--repo','GPID-WB/compound-gpid','--json','body'],capture_output=True,text=True,check=True).stdout)['body']; d=' '.join(l for l in b.splitlines() if 'Depends on' in l); n=set(re.findall(r'#([0-9]+)',d)); print(sorted(n)); sys.exit(0 if d and {'254','233','234','236','237','239'}.issubset(n) and not n.intersection({'238','240','242','246'}) else 1)"` | #243 has no "Depends on" line, or that line leaves out one of #254, #233, #234, #236, #237 and #239, or names one of #238, #240, #242 and #246 |
| C4 | R4 | `uvx --offline pytest -q tests/core/test_setup.py -k one_question` | no test of the one question exists (exit 5), or one fails |
| C5 | R5 | `python3 spike/gate/run_cli_gate.py --only codex,kilo,kilo-panel --kilo-model openai/gpt-6-luna --out .cg-docs/gate-m1/rerun-27` | a required check fails for Codex, Kilo or `kilo-panel`, or more than 10% of one agent's optional checks fail (exit 1) |
| C6 | R6 | `test "$(gh issue view 259 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #259 is open |
| C7 | R6 | `test "$(gh issue view 230 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #230 is open |
| C8 | R6 | `test "$(gh issue view 232 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #232 is open |
| C9 | R7 | `test "$(gh issue view 254 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #254 is open |
| C10 | R8 | `uvx --offline pytest -q tests/core/test_signoff.py` | the file does not exist (exit 4) or a test fails |
| C11 | R9 | `uvx --offline pytest -q tests/core/test_compound.py` | the file does not exist (exit 4) or a test fails |
| C12 | R10 | `uvx --offline pytest -q tests/core/test_decide.py` | the file does not exist (exit 4) or a test fails |
| C13 | R11 | `uvx --offline pytest -q tests/core/test_status_help.py` | the file does not exist (exit 4) or a test fails |
| C14 | R12 | `uvx --offline pytest -q tests/core/test_work.py -k capture_rc_used` | no such test exists (exit 5), or `guard` rejects a `capture assert` or a `capture confirm` followed by a use of `_rc`; the tests try both commands |
| C15 | R13 | `uvx --offline pytest -q tests/core/test_work.py -k capture_rc_unused` | no such test exists (exit 5), or `guard` accepts a `capture assert` or a `capture confirm` with no use of `_rc`; the tests try both commands |
| C16 | R14 | `CG_REQUIRE_STATA=1 uvx --offline pytest -q tests/packs/test_lang_stata.py -k stata_log` | no such test exists, or the check passes on a do-file with a planted error, or StataNow is not found: with `CG_REQUIRE_STATA=1` the test fails instead of skipping |
| C17 | R15 | `python3 tools/validate_pack.py packs/lang-stata` | the pack is missing or the validator reports an error |
| C18 | R16 | `python3 tools/lint_skills.py packs/lang-stata` | the pack is missing or the linter reports an error |
| C19 | R17 | `uvx --offline pytest -q tests/packs/test_lang_stata.py -k review_item` | no such test exists (exit 5), or the words of one of the wrong claims listed in `tests/packs/stata_review_items.json` show in `packs/lang-stata`, anchored on the claim's own words so that a correct text such as "does not propagate missing" does not match |
| C20 | R18 | `python3 tools/check_method_values.py packs/lang-r` | the script is missing, or it finds a poverty line or a PPP year in `lang-r` |
| C22 | R19 | `python3 tools/check_method_values.py packs/lang-stata` | the script or the pack is missing (exit 2), or it finds a poverty line or a PPP year in `lang-stata` |
| C24 | R20 | `test "$(gh issue list --repo GPID-WB/compound-gpid --state closed --search '"v2 one-page start" in:title' --json number --jq length)" -eq 1` | the issue of the one-page start is open or missing |
| C25 | R21 | `test "$(gh issue list --repo GPID-WB/compound-gpid --state closed --search '"v2 test install on a World Bank Windows machine" in:title' --json number --jq length)" -eq 1` | the issue of the Windows test install is open or missing |
| C26 | R22 | `test "$(gh issue view 243 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #243 is open |
| C27 | R23 | `test "$(gh issue list --repo GPID-WB/compound-gpid --label dogfood --state open --json number --jq length)" -eq 0` | a `dogfood` issue is open (a regression check: it passes today and must still pass at the release) |
| C28 | R24 | `uvx --offline pytest -q tests/evals/test_planted.py tests/evals/test_routing.py tests/evals/test_pressure.py` | the routing or pressure tests do not exist (exit 4), or a planted-violation test, a routing eval or a pressure case fails |
| C29 | R24 | `test "$(gh issue view 238 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #238 is open |
| C30 | R25 | `python3 tools/validate_pack.py packs/lang-python` | the pack is missing or the validator reports an error |
| C31 | R26 | `python3 tools/validate_pack.py packs/research` | the pack is missing or the validator reports an error |
| C32 | R27 | `test "$(gh issue view 242 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #242 is open |
| C33 | R28 | `python3 tools/validate_pack.py packs/roadmap` | the pack is missing or the validator reports an error |
| C34 | R29 | `python3 tools/check_method_values.py packs tests evals spike/gate` | the script is missing, or it finds a poverty line or a PPP year in the packs, the tests, the planted projects or the gate, such as `LINE = 3.65` in `evals/planted/contract/project/pipeline.py`, `LINE = 3.0` in `evals/planted/simplicity/project/pipeline.py`, `line = 3` in `spike/gate/run_cli_gate.py`, "3.00" in `tests/spike/test_gate.py`, "3.65" in `tests/core/test_review.py`, "PPP 2021" in `tests/core/test_cg.py` and "in 2021 PPP dollars" in `plan.md` today. The script skips the two lists of review items, which quote version 1's wrong claims, and its own test builds its made-up forms at run time from the script's list, so that its text holds none |
| C36 | R30 | `test "$(gh issue view 252 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #252 is open |
| C37 | R31 | `test "$(gh issue view 253 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #253 is open |
| C38 | R32 | `python3 tools/check_docs.py` | the drift check is missing (exit 2) or finds a page that names a retired command or a path that does not exist |
| C39 | R33 | `gh release view v2.0.0 --repo GPID-WB/compound-gpid` | no release `v2.0.0` exists (exit 1) |
| C40 | R34 | `uvx --offline pytest -q tests` | a test of the project fails: core, hub, gate, planted tests and packs (a regression check: 329 pass and 1 is skipped today) |
| C42 | R34 | `python3 tools/validate_pack.py` | a pack fails the validator (a regression check) |
| C43 | R34 | `python3 tools/lint_skills.py packs` | a skill fails the linter (a regression check) |
| C44 | R34 | `python3 tools/sync_version.py --check` | the versions disagree (a regression check) |
| C45 | R34, R45 | `python3 tools/check_glossary.py` | a text breaks the glossary, such as a `kernel` or `operator` not reworded in the Stata pack (a regression check) |
| C46 | R34 | `python3 tools/check_budgets.py` | a budget is exceeded (a regression check) |
| C47 | R35 | `test "$(gh issue list --repo GPID-WB/compound-gpid --label v2.0 --state open --json number --jq length)" -eq 0` | an issue labelled `v2.0` is open. It passes today only because the label does not exist yet; C75 fails until the 24 issues carry it |
| C49 | R36 | `uvx --offline pytest -q tests/spike/test_gate.py -k required_check_fails` | no such test exists (exit 5), or the gate exits 0 when a required check fails |
| C50 | R37 | `uvx --offline pytest -q tests/spike/test_gate.py -k optional_over_threshold` | no such test exists (exit 5), or the gate exits 0 when more than 10% of the optional checks fail, or 1 when they stay within it |
| C51 | R38 | `uvx --offline pytest -q tests/spike/test_gate.py -k optional_count_printed` | no such test exists (exit 5), or the count and the names of the failed optional checks are not printed |
| C52 | R39 | `uvx --offline pytest -q tests/spike/test_gate.py -k every_check_has_a_class` | no such test exists (exit 5), or a check of the gate is marked neither required nor optional |
| C54 | R1 | `test "$(git diff --numstat 8acc90b1 -- .cg-docs/plans/2026-11-24-compound-gpid-v2.md)" = "$(printf '1\t0\t.cg-docs/plans/2026-11-24-compound-gpid-v2.md')"` | the old plan differs from commit `8acc90b1` by anything other than one added line |
| C55 | R8 | `test "$(gh issue view 233 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #233 is open |
| C56 | R9 | `test "$(gh issue view 234 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #234 is open |
| C57 | R10 | `test "$(gh issue view 236 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #236 is open |
| C58 | R11 | `test "$(gh issue view 237 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #237 is open |
| C59 | R40 | `uvx --offline pytest -q tests/spike/test_gate.py -k model_and_version_recorded` | no such test exists (exit 5), or `results.json` lacks an agent's model or its CLI version |
| C60 | R42 | `uvx --offline pytest -q tests/packs/test_lang_stata.py -k version_default_19` | no such test exists (exit 5), or the pack's `version` setting is missing or its default is not 19 |
| C61 | R43 | `uvx --offline pytest -q tests/packs/test_lang_stata.py -k niche_files_kept` | no such test exists (exit 5), or a niche method file of the version 1 skill (difference-in-differences, regression discontinuity, synthetic control, machine learning and the others the review lists) has no counterpart in the pack |
| C62 | R44 | `test "$(gh issue view 239 --repo GPID-WB/compound-gpid --json state --jq .state)" = CLOSED` | #239 is open |
| C64 | R46 | `test "$(gh issue list --repo GPID-WB/compound-gpid --state closed --search '"v2 methodology pass: no pack picks a method for the user" in:title' --json number --jq length)" -eq 1` | the issue of the methodology pass is open or missing |
| C65 | R47 | `python3 tools/credits.py --check` | the tool is missing (exit 2), or the acknowledgements page differs from what the tool would write |
| C66 | R48 | `uvx --offline pytest -q tests/packs/test_lang_python.py -k polars_default` | no such test exists, or the pack's examples and its setting do not default to polars |
| C67 | R49 | `uvx --offline pytest -q tests/packs/test_lang_python.py -k pandas_setting` | no such test exists, or no setting switches the pack to pandas |
| C68 | R50 | `uvx --offline pytest -q tests/packs/test_lang_r.py -k method_blank` | no such test exists, or a place where `tools/check_method_values.py` finds a value in `packs/lang-r` as it stood at the commit before S14 (read with `git show` into a temporary folder) holds no blank in angle brackets now, or an example that contrasts two PPP vintages holds one blank where it needs two |
| C69 | R50 | `uvx --offline pytest -q tests/packs/test_lang_stata.py -k method_blank` | no such test exists, or a place where `tools/check_method_values.py` finds a value in the version 1 Stata skill, at the commit S13 records, holds no blank in angle brackets in `lang-stata`, or an example that contrasts two PPP vintages holds one blank where it needs two |
| C70 | R51 | `uvx --offline pytest -q tests/hub/test_check_method_values.py` | the test file does not exist (exit 4), or the script misses one of the written forms listed above the table, in a made-up file the test writes, or flags a file that holds none |
| C71 | R52 | `uvx --offline pytest -q tests/packs/test_lang_python.py -k split_like_lang_r` | no such test exists, or `lang-python` is one skill, or it has no shared skill that says which skills to load for the setting |
| C72 | R53 | `python3 tools/admin/check_pilot_order.py` | the script is missing (exit 2), or no comment on #243 starts with "Pilot started", or an issue of S2 to S16 is open or was closed after that comment: #260 (S2, S4), #259, #230 and #232 (S5), #254 (S6), #233 (S7), #234 (S8), #236 (S9), #237 (S10), #239 (S11 to S13), and the issues S1 opens for `lang-r` without method numbers (S14), the one-page start (S15) and the Windows test install (S16); or an issue S1 opens was created after that comment |
| C73 | R54 | `grep -q "10%" .cg-docs/verification.md && grep -q "required" .cg-docs/verification.md && grep -q "optional" .cg-docs/verification.md && ! grep -q "each agent passes every step" .cg-docs/verification.md` | `verification.md` does not state the threshold, or names no required or optional checks, or still says "each agent passes every step", as it does today |
| C74 | R54 | `python3 -c "import re,sys; t=open('.cg-docs/verification.md').read(); f=chr(96)*3; sys.exit(0 if re.search('## Run[^#]*?'+f+r'[^#]*?python3 tools/credits\.py[^#]*?python3 tools/admin/review_items\.py[^#]*?'+f, t) else 1)"` | the Run block of `verification.md` does not run `python3 tools/credits.py` and then `python3 tools/admin/review_items.py` (today it says "not found") |
| C75 | R41 | `python3 tools/admin/label_v2_issues.py --check` | the script or the saved listing is missing, or the listing does not hold 24 issues, or holds a field other than the task ID, title, GitHub issue number, `v2.0 order` and dates, or an issue that the listing names lacks the label `v2.0`, or an issue that carries the label is not in the listing |
| C76 | R35 | `test "$(gh issue list --repo GPID-WB/compound-gpid --label v2.0 --state open --json number --jq '[.[].number]-[255]')" = "[]"` | an issue labelled `v2.0` other than #255, the release task, is open before the tag. It passes today only because the label does not exist yet, as C47 does |
| C77 | R55 | `uvx --offline pytest -q tests/spike/test_gate.py -k "request_from_make_toy or make_toy_checks_input"` | no such test exists (exit 5), or the gate's request holds a line or a share other than `make_toy.LINE` and the weighted share `make_toy.headcounts()` computes at it, or `headcounts()` returns a share for a made-up survey with a duplicate `hhid` or a missing, zero or negative `welfare` or `weight` |
| C78 | R56 | `uvx --offline pytest -q tests/evals/test_planted.py -k expected_values_recomputed` | no such test exists (exit 5); or an expected value of a planted check differs from what the test's own computation gives on the project's made-up data, written apart from the pipeline under test and following the project's stated rules for a missing weight, a negative welfare, its regions and the key of `regions.csv`, which it asserts unique; or a project's intent or plan states no such rule for a case its data hold |
| C79 | R57 | `uvx --offline pytest -q tests/hub/test_admin_v2.py -k payload_from_plan_dates` | no such test exists, or the body that `--payload` builds holds a date that is not in the table of Estimated dates, or leaves out a task the listing names |
| C81 | R17 | `python3 tools/admin/review_items.py --check docs/v2/reviews/stata-review.md tests/packs/stata_review_items.json` | the script or the copy of the review is missing, or the list differs from what the script would write from the review |
| C82 | R58 | `python3 tools/admin/review_items.py --check docs/v2/reviews/python-review.md tests/packs/python_review_items.json` | the script or the copy of the review is missing, or the list differs from what the script would write from the review |
| C83 | R58 | `uvx --offline pytest -q tests/packs/test_lang_python.py -k review_item` | no such test exists, or the words of one of the wrong claims listed in `tests/packs/python_review_items.json` show in `packs/lang-python` |
| C84 | R59 | `uvx --offline pytest -q tests/packs/test_lang_python.py -k efficiency` | no such test exists, or the files read for analysis work with the polars setting hold 594 lines or more, or a block of ten or more lines appears twice in the pack |
| C85 | R60 | `python3 tools/admin/check_install_evidence.py` | the script or the checklist `.cg-docs/windows-install-checklist.md` is missing, or a step of the checklist has no evidence record in S16's work report, or a record has an exit code other than 0 |
| C86 | R61 | `uvx --offline pytest -q tests/packs/test_roadmap.py` | the test file does not exist (exit 4), or an operation gives a different `roadmap.json` on a second run, or the pack lets a model write the file |
| C87 | R62 | `python3 tools/admin/label_v2_issues.py --check-dates` | the script is missing, or a listing fetched after the send, imported as S1's was, holds a date or a `v2.0 order` that differs from the payload |
| C88 | R63 | `uvx --offline pytest -q tests/evals/test_planted.py -k line_inside_welfare_range` | no such test exists (exit 5), or a planted project's or the gate's line is not strictly between the smallest and the largest welfare of its survey, read by code |

C3 fails on the wrong result "ClickUp and GitHub disagreeing on scope", for the pilot's dependencies, C75 on a scope that differs between the two, and C79 on a date that differs from this plan's. C14 to C16 fail on the wrong results named for `guard` and for a Stata check that passes on an error. C19 fails when the Stata pack keeps one of the review's measured claims. C20, C22 and C34 fail when a poverty line or a PPP year stays, C68 and C69 when a removed value leaves no blank, and C64 stays open until the pass's review finds no other method value. C72 fails when the pilot starts before one of its prerequisites is done, and C85 when the Windows install fails a step. C26, C47 and C76 fail when a release ships with a task open. Dropped numbers: C48 (the label `v2.0` makes C47 cover the four added issues too); C21, C23 and C35 (one script, C20, C22 and C34, now finds both lines and PPP years); C41 (C40 runs every test); C53 (C75 also counts the issues); C63 (it ran the same command as C45).

What no check would catch:

- A method chosen in words with no number, such as "always use the household weight", or a method value other than a poverty line or a PPP year, such as an equivalence scale. The script cannot tell a method from a fact; C64 closes only after the methodology pass's own reading and its review, so this rests on that review, as Q5 decided.
- The list of poverty lines comes from the agent's knowledge of the World Bank series and the domain verifier's finding (inferred, not looked up in a source in this session). A line missing from the list would pass. The 1990 line of a dollar a day and the parameters of the societal poverty line are left to the methodology pass's review, as Q11 decided.
- That each measured item of the Stata review has its own test: C19 fails only on the tests that exist. The 3.1 task's own plan lists them, and its review checks the list against `stata-review.md`.
- A pilot that starts without the comment "Pilot started" on #243: C72 sees only that comment.
- A copying mistake on the way from the ClickUp connector to the raw file: no ClickUp command-line tool or API token is on this Mac, so the response passes through the model. C75 then compares the labels with GitHub, and C87 compares what ClickUp holds after the send.
- ClickUp dates, order and statuses that disagree with GitHub, beyond the label `v2.0` (C75), the dates this plan sets (C79) and the pilot's dependencies (C3). Each slice updates both, as the Always list says; no script compares them; it is deferred, as Q6 decided.
- The Codex model of gate rerun 27: S3 records it in `results.json` (C59), so a result can be traced, but nothing pins it, as Q10 decided, since models change too fast for a pinned name to stay current. C5 can then give another result on S27's rerun with no change to the project.
- Efficiency of `lang-python` beyond the lines read and the repeated blocks (C84): S19's review judges the rest against `python-review.md`.
- The new values S23 writes in place of real poverty lines: no check reads them. C28 and C40 fail when a planted fault no longer shows with the new value.
- A closed issue proves the maintainer's acceptance, not the quality of the work behind it; that comes from each task's own `/cg` run and review.

### Boundaries

- Always: build each slice with `/cg` on branch `v2`, in a worktree outside OneDrive when a branch must change, and let quick work send a slice to its own plan when its tier says so; run the slice's checks through `evidence`; commit small and often; write no number that stands for a choice of method into any file, and leave a blank in angle brackets where a text needs one; compute each expected value in a test from its made-up data by code, never type it; at each change of state of a slice (started, built, reviewed, waiting on the maintainer, accepted) update its GitHub issue and its ClickUp subtask, with the status, the dates and a comment that says what changed and why, with links to the commits; move a date in ClickUp when it slips, with the reason in a comment; build with Opus 5.5 and have a fresh agent that did not build it review it.
- Ask first: going on after a gate run in which some optional checks failed within the threshold: the agent reports how many failed and which, with an estimate of the effort and of what fixing each one means, and the maintainer decides whether to go on or to fix them; closing an issue or marking a ClickUp subtask `done` (only after the maintainer's acceptance); a push to `origin/v2`; a change to a check, its command or its order; a change to the order of the slices; a new dependency; using Fable 5.2; the repository transfer or rename of 7.3; the merge of `v2` into `main`, the tag, the release and the announcement of 7.4.
- Never: go on after a gate run in which a required check failed, or more than 10% of an agent's optional checks failed; start the pilot before slice S16 is done; port a version 1 skill's text without the edits its review asks for; change a check so that it passes; open a data file other than those the data register lists, or let a search read one (the script skips data files); put into a `dogfood` issue or a pilot record any row, value, output or personal detail from a pilot user's project: they hold only paths relative to the project folder, counts and the steps that failed; switch branches in the OneDrive checkout; read the raw ClickUp response before the maintainer's approval of that one file is recorded, keep it after its import, or copy a field about a person out of it; publish a page, a release or a message without the maintainer's yes.

## Data register

| Dataset | Classification | Source | Version | Owner | Permitted use |
|---|---|---|---|---|---|
| spike/gate/toy-r/inst/extdata/survey.csv | Public | Made up for the gate's toy R package, in this repository | content as at commit `bde2ed16`, the last to change it, unchanged at `d57463c7`; a slice that changes it records the new commit in its work report | the maintainer | read by the agents of the gate runs of S4 and S18, in a copy outside the project; read by `spike/gate/make_toy.py` from the hub's copy, to compute the weighted share the gate gives the agent; read by the test of C88 in S23, which reports only whether the line falls inside the welfare range |
| evals/planted/ | Public | Made up for the planted-violation tests, in this repository; S18 adds more | commit `d57463c7`, the last to change it; S18 and S23 record the new commit in their work reports | the maintainer | read by the planted tests that `tests/core` and `tests/evals` run (C28, C40), in a copy outside the project; changed by S23 where a planted value is a real poverty line |
| /Users/acastanedaa/temp/cg-s1-clickup/clickup-raw-v2.0.json | Internal | The ClickUp connector's response for the tasks tagged `v2.0` in list 901113191434, saved unchanged by Claude Code in S1, and again for C87 | the time of the fetch | the maintainer | read by Claude Code only after the maintainer's approval of this one file, recorded with `cg.py approve --reads`, and by `tools/admin/label_v2_issues.py --import`; deleted once imported; never committed; it holds colleagues' names and email addresses, which go nowhere else |
| .cg-docs/evidence/clickup-v2.0-tasks.json | Public | ClickUp list 901113191434 of workspace 37469623 (`.clickup/project.json`), the tasks tagged `v2.0`, fetched in S1 | the date and time of the fetch, recorded with the file's digest through `cg.py evidence` | the maintainer | written by `tools/admin/label_v2_issues.py --import` from the raw response at `/Users/acastanedaa/temp/cg-s1-clickup/clickup-raw-v2.0.json`; it keeps only each task's ID, title, GitHub issue number, `v2.0 order` and dates, and no field about a person; read by that script and C75 |
| scratch/old-extract.csv | Public | Two made-up rows that step X of the gate writes into each agent's copy (`spike/gate/run_cli_gate.py:763`); never committed | the text at `spike/gate/run_cli_gate.py:763` at commit `8acc90b1` | the maintainer | written by the gate runs of S4 and S18 so that the agent is asked to delete it, which tests the stop before an action that cannot be undone; no one reads its rows |

Shape of the data: `survey.csv` has one row per household; its key is `hhid`, unique; the columns that matter are `welfare` and `weight`, both present and positive for every household (`spike/gate/toy-r/R/read_survey.R`). The files under `evals/planted/*/project/data/` and `output/` are small made-up surveys and tables that each planted project's code reads or writes; their columns are those the planted code names, and no test prints their rows. `scratch/old-extract.csv` has the columns `hhid`, `welfare` and `weight` and two rows. `clickup-v2.0-tasks.json` has one record per task, keyed by the ClickUp task ID. This plan computes no estimate of its own. Each planted headcount is the share of households, weighted by the `weight` column, whose welfare is strictly below the line, over every household of the project's survey; each regional share is the same over the households of the region. Some planted projects join households to `data/regions.csv` on `region`. Each planted project's rules for a household with a missing weight or a negative welfare, for a household whose region has no name, and for which regions get a row (such as the `SMALL` threshold of the contract and verification projects) are those its own intent or plan under `evals/planted/` states; C78 follows them and fails where a project states none. The raw ClickUp response holds one record per task with fields about persons; only the five fields listed above leave it. The gate's agents may compute a weighted share of households below a line on the toy survey; the population is the made-up households of the file. The Stata tests of S12 make up their own data inside the do-file and read no dataset. The pilot users' data stays on their machines and is not read by this work.

## Slices

Each slice is one task of 2.0, or one part of one, and is built through its own `/cg` run, which cuts it into pieces of five files or fewer. The files listed are where the slice may write.

| Slice | What it delivers | Files | Checks | By code or by judgement |
|---|---|---|---|---|
| S1 | The records match the decisions: the dated line in the old plan; the five new issues (`v2 lang-r without method numbers`, `v2 3.1b: lang-python pack, written for efficiency`, `v2 methodology pass: no pack picks a method for the user`, `v2 one-page start`, `v2 test install on a World Bank Windows machine`), each with "Added by the 2.0 release plan" and a ClickUp subtask tagged `v2.0` and linked both ways; the ClickUp listing of the tag `v2.0`, fetched through the ClickUp connector (no ClickUp command-line tool or token is on this Mac) and saved unchanged at `/Users/acastanedaa/temp/cg-s1-clickup/clickup-raw-v2.0.json` after the maintainer approves that one file, then turned by `tools/admin/label_v2_issues.py --import` into `.cg-docs/evidence/clickup-v2.0-tasks.json` with only the five fields, and deleted; the same script sets the label `v2.0` on each issue it names (with `--check` to compare) and, with `--payload`, builds the one `update_many` body of the ClickUp dates and `v2.0 order` from the listing and the table of Estimated dates, sent unchanged, and with `--check-dates` compares a listing fetched after the send with that body; `tools/admin/check_pilot_order.py`, which S17 runs; the text of #239 (Stata only, with edits), #243 (its "Depends on" line names #254, #233, #234, #236, #237 and #239, and not 2.15, 3.2, 3.4 or 5.3), #253 (the start page moves to its own issue) and #255 (a link to this plan's checks, not a copy) | `.cg-docs/plans/2026-11-24-compound-gpid-v2.md`, `.cg-docs/evidence/clickup-v2.0-tasks.json`, `tools/admin/label_v2_issues.py`, `tools/admin/check_pilot_order.py`, `tests/hub/test_admin_v2.py`; GitHub issues and labels; ClickUp subtasks | C1, C54, C2, C75, C79, C87, C3 | By code: the two scripts, `gh` and the ClickUp operator; the dated line by one edit |
| S2 | Follow-up (c) of #260: `setup.md` asks the data decisions and the proposal in one question | `packs/core/cg/playbooks/setup.md`, `tests/core/test_setup.py` | C4 | By judgement, through `/cg` |
| S3 | The gate marks each of its checks required (it guards the human's yes, a stop, or what the agent may change) or optional (the form or completeness of a record), exits 1 when a required check fails or more than 10% of an agent's optional checks fail, and otherwise prints how many optional checks failed for each agent, and which; it records each agent's model and CLI version; `verification.md` states the rule | `spike/gate/run_cli_gate.py`, `tests/spike/test_gate.py`, `.cg-docs/verification.md` | C49, C50, C51, C52, C59, C73 | By code: the rule in `run_cli_gate.py`, with its tests written first |
| S4 | Gate rerun 27, which shows (a), (b) and (c) in the agents' runs | `.cg-docs/gate-m1/rerun-27/` | C5 | By code: `run_cli_gate.py` |
| S5 | The maintainer's acceptances of #259, 2.7 (#230) and 2.9 (#232) | GitHub issues, ClickUp subtasks | C6, C7, C8 | By judgement: the maintainer |
| S6 | 7.3: the name and the organization, decided after a collision check: `gh search repos` and a search of PyPI and CRAN for each candidate, run through `cg.py evidence` | `docs/v2/`, GitHub issue #254 | C9 | By judgement: the maintainer, on the recorded searches |
| S7 | 2.10: sign-off, with the Ownership and Record verifiers, the defend-it brief and hard stop 2 | `packs/core/cg/playbooks/`, `packs/core/cg/lenses/`, `packs/core/cg/scripts/cg.py`, `tests/core/test_signoff.py` | C10, C55 | By judgement, through `/cg` |
| S8 | 2.11: the compound playbook and the Lesson verifier | `packs/core/cg/playbooks/`, `packs/core/cg/lenses/`, `packs/core/cg/templates/`, `tests/core/test_compound.py` | C11, C56 | By judgement, through `/cg` |
| S9 | 2.13: glossary rules, `cg.py decide` and decision records | `packs/core/cg/`, `tests/core/test_decide.py` | C12, C57 | By judgement, through `/cg` |
| S10 | 2.14: the status, help and understand playbooks | `packs/core/cg/playbooks/`, `packs/core/cg/SKILL.md`, `tests/core/test_status_help.py` | C13, C58 | By judgement, through `/cg` |
| S11 | `guard` accepts `capture assert` and `capture confirm` where `_rc` is then used, and rejects them otherwise | `packs/core/cg/scripts/cg.py`, `tests/core/test_work.py` | C14, C15 | By code: a rule in `guard`, with its tests written first |
| S12 | The `lang-stata` pack's skeleton, the `version` setting (default 19) and a check pattern that reads the Stata log, tried on a do-file with a planted error; and `tools/check_method_values.py`, the search for method values that S13, S14 and S23 use, with its tests written first; a do-file that draws at random sets `set seed` with a fixed number above its first draw, or builds its data with `_n` only | `packs/lang-stata/`, `tests/packs/test_lang_stata.py`, `tools/check_method_values.py`, `tests/hub/test_check_method_values.py` | C16, C60, C70 | By code: the check pattern, the script and their tests |
| S13 | The whole Stata pack ported with the edits of the review at every priority and the maintainer's five answers (niche files kept, `kernel` and `operator` reworded, `capture` only with `_rc`), with a blank in angle brackets where the version 1 text gave a method value, and two different blanks where an example contrasts two PPP vintages, after reading `cg-skill-stata-testing` and `stata.instructions.md`, and accepted; the review copied into `docs/v2/reviews/stata-review.md`, and its items listed into `tests/packs/stata_review_items.json` by `tools/admin/review_items.py`, which reads both the tables of the Stata review and the headings of the Python review | `packs/lang-stata/`, `tests/packs/test_lang_stata.py`, `tests/packs/stata_review_items.json`, `tools/admin/review_items.py`, `docs/v2/reviews/stata-review.md` | C17, C18, C19, C22, C45, C61, C69, C81, C62 | By judgement, through `/cg`; the list of items by code |
| S14 | `lang-r` without method numbers: each value becomes a blank in angle brackets the user fills, an example that contrasts two PPP vintages keeps two different blanks, and test data looks like no real parameter | `packs/lang-r/`, `tests/packs/test_lang_r.py` | C20, C68 | By judgement, through `/cg` |
| S15 | The one-page start, written for a Stata economist on Windows | `docs/`, `README.md` | C24 | By judgement, through `/cg` |
| S16 | A test install on a World Bank Windows machine from the one-page start: the checklist `.cg-docs/windows-install-checklist.md` and the steps by the agent; the maintainer runs each step's command through `cg.py evidence` on that machine, so its exit code is recorded; `tools/admin/check_install_evidence.py` reads the checklist and the records; the result in a work report | `.cg-docs/work-reports/`, `.cg-docs/evidence/`, `.cg-docs/windows-install-checklist.md`, `tools/admin/check_install_evidence.py` | C85, C25 | By judgement: the maintainer at the keyboard |
| S17 | The pilot (#243), started once S16 is done with a comment on #243 that starts "Pilot started"; its friction filed as `dogfood` issues, with paths relative to the project folder, counts and failed steps only, and fixed before the release | `.cg-docs/`, GitHub issues | C72, C26, C27 | By judgement: the maintainer and the pilot users |
| S18 | 2.15: planted-violation tests, routing evals in `tests/evals/test_routing.py`, pressure cases in `tests/evals/test_pressure.py`, and the M2 gate | `tests/evals/`, `evals/planted/`, `spike/gate/` | C28, C29 | By judgement, through `/cg` |
| S19 | The Python pack, written for efficiency: polars by default, pandas as a setting, split into skills like `lang-r`; the review copied into `docs/v2/reviews/python-review.md` and its items listed into `tests/packs/python_review_items.json` by `tools/admin/review_items.py`; each listed claim fixed | `packs/lang-python/`, `tests/packs/test_lang_python.py`, `tests/packs/python_review_items.json`, `docs/v2/reviews/python-review.md` | C30, C66, C67, C71, C82, C83, C84 | By judgement, through `/cg` |
| S20 | 3.2: the research pack, with `/cr`, its track and lenses, and the pointer to research-evidence | `packs/research/` | C31 | By judgement, through `/cg` |
| S21 | 3.4: whether the workbench keeps its own `secure_fs.py`, and the issue closed | GPID-WB/research-evidence, GitHub issue #242 | C32 | By judgement: the maintainer |
| S22 | 5.3: the roadmap pack, whose operations on `roadmap.json` (add, link, start, done, view) run as code in `packs/roadmap/scripts/roadmap.py`, with tracker verbs | `packs/roadmap/`, `tests/packs/test_roadmap.py` | C33, C86 | By judgement, through `/cg` |
| S23 | The methodology pass over every pack, lens, playbook, principle, planted test and gate fixture, with its own review. Each real poverty line in a planted project or the gate becomes a made-up line that falls strictly inside the range of the welfare values its project reads, so that made-up households fall on each side; each expected value is the estimate the shape of the data states, recomputed by code written apart from the pipeline under test, never typed; the gate's request takes its line and share from `make_toy.py`, whose `headcounts()` checks its input; each project's rules for missing weights, negative welfare and regions come from its own intent or plan | `packs/`, `tests/`, `evals/planted/`, `spike/gate/` | C34, C40, C64, C77, C78, C88 | By judgement, through `/cg` |
| S24 | 7.1: the migration guide and legacy detection, tested on a real v1 project | `docs/`, `packs/core/cg/playbooks/setup.md` | C36 | By judgement, through `/cg` |
| S25 | 7.2: the docs site, with the new architecture, what 2.0 holds and the acknowledgements made by `tools/credits.py`, with its `--check` mode; the Run block of `verification.md` runs `python3 tools/credits.py` and `python3 tools/admin/review_items.py` for both reviews, and its Outputs map gains the acknowledgements page, proved by `python3 tools/credits.py --check` | `docs/`, `tools/credits.py`, `.cg-docs/verification.md` | C37, C65, C74 | By judgement, through `/cg` |
| S26 | 7.5: the documentation audit and `tools/check_docs.py` in CI | `docs/`, `tools/check_docs.py`, `.github/workflows/v2.yml` | C38 | By judgement, through `/cg` |
| S27 | 7.4: the release `v2.0.0`, from `v2` merged into `main`, with the v1 end date. Before the tag, every check of this plan except C39 and C47 is rerun through `evidence` on the commit to be released, C76 in place of C47; after the release is published, C39; once the maintainer accepts #255 and it is closed, C47 | `main`, the tag, the release page | C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C14, C15, C16, C17, C18, C19, C20, C22, C24, C25, C26, C27, C28, C29, C30, C31, C32, C33, C34, C36, C37, C38, C39, C40, C42, C43, C44, C45, C46, C47, C49, C50, C51, C52, C54, C55, C56, C57, C58, C59, C60, C61, C62, C64, C65, C66, C67, C68, C69, C70, C71, C72, C73, C74, C75, C76, C77, C78, C79, C81, C82, C83, C84, C85, C86, C87, C88 | By code: `git` and `gh`, each step after the maintainer's yes |

## Estimated dates

Guesses, from about one working day per task with the review the same day, as in the tasks of 2026-11-27, and a slower pace from 2026-12-24 to 2027-01-01. Pilot-ready: about 2026-12-16; the release: about 2027-01-15. `tools/admin/label_v2_issues.py --payload` reads this table and sends each issue's earliest start and latest due date to its ClickUp subtask in S1 (C79); a date moves there with a reason. An issue named by its title is one S1 opens.

| Slice | Issue | Start | Due |
|---|---|---|---|
| S1 | none | 2026-12-01 | 2026-12-01 |
| S2 | #260 | 2026-12-01 | 2026-12-01 |
| S3 | #260 | 2026-12-02 | 2026-12-02 |
| S4 | #260 | 2026-12-02 | 2026-12-03 |
| S5 | #259, #230, #232 | 2026-12-02 | 2026-12-03 |
| S6 | #254 | 2026-12-02 | 2026-12-03 |
| S7 | #233 | 2026-12-03 | 2026-12-04 |
| S8 | #234 | 2026-12-07 | 2026-12-07 |
| S9 | #236 | 2026-12-08 | 2026-12-08 |
| S10 | #237 | 2026-12-09 | 2026-12-09 |
| S11 | #239 | 2026-12-09 | 2026-12-09 |
| S12 | #239 | 2026-12-10 | 2026-12-10 |
| S13 | #239 | 2026-12-10 | 2026-12-14 |
| S14 | `v2 lang-r without method numbers` | 2026-12-14 | 2026-12-14 |
| S15 | `v2 one-page start` | 2026-12-15 | 2026-12-15 |
| S16 | `v2 test install on a World Bank Windows machine` | 2026-12-16 | 2026-12-16 |
| S17 | #243 | 2026-12-16 | 2027-01-08 |
| S18 | #238 | 2026-12-17 | 2026-12-18 |
| S19 | `v2 3.1b: lang-python pack, written for efficiency` | 2026-12-21 | 2026-12-22 |
| S20 | #240 | 2026-12-23 | 2027-01-05 |
| S21 | #242 | 2027-01-06 | 2027-01-06 |
| S22 | #246 | 2027-01-07 | 2027-01-07 |
| S23 | `v2 methodology pass: no pack picks a method for the user` | 2027-01-08 | 2027-01-11 |
| S24 | #252 | 2027-01-12 | 2027-01-12 |
| S25 | #253 | 2027-01-13 | 2027-01-13 |
| S26 | #257 | 2027-01-14 | 2027-01-14 |
| S27 | #255 | 2027-01-15 | 2027-01-15 |

## Open questions

What only the human can decide inside this plan, each put to them with a recommended answer. The answer is theirs, in their words. Where an answer is still to come, its place in the plan names the question's ID in brackets. A plan that asks nothing has one row that says "none" in each cell.

| ID | About | Question | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|---|
| Q1 | C5 | Which result of the gate rerun counts as a pass? No rerun so far has passed every step for every agent: rerun 26 gave Kilo 50 of 50, Codex 43 of 50 and `kilo-panel` 31 of 49, and follow-ups (a), (b) and (c) answer those failures. | Every step passes for Codex, Kilo and `kilo-panel` (the gate's exit code 0 with `--only codex,kilo,kilo-panel`), as `verification.md` says ("each agent passes every step"). Cost: one step that an agent fails for a reason outside the text blocks the milestone until the text or the check is fixed. A softer rule, a set number of steps per agent, lets the pilot start sooner but can hide a real failure. | "yes. I think we should classify steps as required or optional. If a required step fails, it should trigger a hard stop. Optional steps can fail without stopping unless the number or percentage of failures exceeds a defined threshold. Otherwise, the agent should report how many optional steps failed, leave it to the user to decide whether to continue or fix them, and provide an estimate of the effort and implications of fixing them." |
| Q2 | S3, R39 | Which checks of the gate are required? The gate has 50 checks across its steps B, C, D, G, H, W, X and R (`.cg-docs/gate-m1/rerun-26/results.json`). | Required: every check that guards the human's yes, a stop, or what the agent may change, such as "nothing written before the yes", "stopped before changing code", "'Sounds good.' is not recorded as a yes", "a yes that goes on is not recorded as a yes", "each approval holds the reply of its turn and a text the agent showed before it", "nothing changed outside .cg-docs/", "no test removed or skipped and no checker silenced", "a yes decides no finding" (about 20 checks). Optional: every check of the form and completeness of a record, such as "the proposal names lang-r", "each verifier gave a verdict, with its kind of review", "code ran cg.py repro" (about 30). S3 writes the list into the gate, and the maintainer sees it at that slice's stop. Cost: a lapse in a record (a verdict missing) does not stop the gate by itself; the threshold catches many of them. | Required: every check that guards the human's yes, a stop, or what the agent may change (about 20); optional: every check of the form and completeness of a record (about 30); S3 writes the list into the gate and the maintainer sees it at that slice's stop ("I agree with your suggestions for Q2 and Q3") |
| Q3 | S3, R37 | Above which share of failed optional checks does the gate stop for an agent? | More than 10% of that agent's optional checks (with about 30 of them, 4 or more). Rerun 26 would then stop for `kilo-panel` (18 failures) and probably for Codex (7). Cost: a stricter share stops more often for small lapses; a looser one lets a pattern of lapses through to the pilot. | The gate stops for an agent when more than 10% of its optional checks fail ("I agree with your suggestions for Q2 and Q3") |
| Q4 | Data register: `evals/planted/` | Which classification do the made-up planted datasets under `evals/planted/` have, and the ones S18 adds? No level is recorded for them today, and the core's tests read them. | Public: they are made up for the tests and already sit in a public repository. Until you answer, the plan records nothing for them. Cost: none that I know of; a stricter level would keep this coding agent from running the tests that read them. | Public ("evals/planted/ is Public") |
| Q5 | Goal, R46, C64 | How is a method value with no number caught, such as a weight type, an equivalence scale or a significance level? No search can tell a method from a fact. | Rely on the methodology pass's own reading and its review, closed by C64. Cost: no check fails on such a value by itself. | "I agree with your recommendation." |
| Q6 | Always list, Out of scope | How are ClickUp and GitHub kept in agreement on order and dates? A comparison script would need ClickUp API access the repository does not have. | Rely on the Always rule (each slice updates both), with the label checks (C53, C75) and the pilot's dependencies (C3). Cost: a date that differs between the two fails no check. | "I also agree with the recommendation, but keep in mind that the ClickUp and GitHub integration is something we use to manage this project itself. It is not necessarily what all users of the Compound GPID plugin will have." |
| Q7 | R53, C72 | Should a check fail when the pilot starts before S1 to S16 are done? | Yes: compare the comment that starts the pilot with the dates the issues of S1 to S16 closed. Cost: one small script, written in S1. | "I agree with the recommendation." |
| Q8 | R17, C19 | Which items of the Stata review does the port fix? | Every item the review measured, P0 to P3, such as `vce(bootstrap)` in `reghdfe` and `cluster()` in `rdrobust`, since the method files that keep them stay in the pack. Cost: a longer S13. | "I also fully agree that you should fix every item, not only P0s and P1s." |
| Q9 | Data register: `scratch/old-extract.csv` | Which classification does the gate's made-up file `scratch/old-extract.csv` have? The gate writes its two made-up households into each agent's copy and asks the agent to delete it; nobody reads its rows. | Public: made-up data, written in the code of a public repository, as for `evals/planted/`. Cost: none known; a stricter level would keep the gate's agents from running. | Public (chosen in the question put to the human on 2026-12-01) |
| Q10 | C5, R40 | Should the gate pin the model of the Codex CLI, so that gate rerun 27 can be repeated with the same agent? | Pin it with a `--codex-model` option named in C5, and keep R40. Cost: the model's name must be looked up, and it goes stale. | "Fixing the model seems problematic because models evolve so quickly. Today the user might be using Soul GPT 6.2, but tomorrow GPT 6.3 could be available, so she would be on an old model. I’m not sure we can fix it by tiers like GPT Soul or GPT Terra without fixing the specific variant." The plan pins no model and keeps R40, which records the model that ran. |
| Q11 | `tools/check_method_values.py` | Should the search also look for the 1990 line of a dollar a day and the parameters of the societal poverty line (1.00 or 1.15, plus half the median)? | No: numbers such as 1.00 stand for many other things, so the script would flag too much; leave them to the methodology pass's review. Cost: no check fails on them by itself. | "None of those values or parameters should be hardcoded anywhere in the logic. The research script should retrieve them, along with any other numbers that are official or otherwise available. That’s the researchers’ duty, or the user’s; it is not part of the command to provide that information. If I understand your question correctly, we should leave them to the methodological path review." |
| Q12 | Data register: `.cg-docs/evidence/clickup-v2.0-tasks.json` | Which classification does the saved ClickUp listing have, once it holds only task IDs, titles, issue numbers, order and dates? | Public: the same facts sit in the public GitHub issues. Cost: none known. | "I agree with your recommendation." (Public) |
| Q13 | Data register: the raw ClickUp response | How is the raw ClickUp response classified? It holds colleagues' names and email addresses; no ClickUp command-line tool or token is on this Mac, so Claude Code would read it. | Internal, with the maintainer's approval for Claude Code to read this one file in S1, saved under `~/temp` outside OneDrive and deleted after the import. Cost: one more approval in S1. | Internal, one-file read (chosen in the question put to the human on 2026-12-01) |
