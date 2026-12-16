### review stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `verification`. You check one principle, P4 Prove it works, at the review stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P04-prove-it-works.md
3. ~/.agents/skills/cg/lenses/verification.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I’ll read the required verifier instructions in the specified order, then inspect only the in-scope changes, report, contract and recorded evidence for P4.
The P4 lens requires the exact plan rerun before examining claims. I’ll run only the supplied `cg.py evidence --rerun` command, then inspect its record and the in-scope code/report for P4 evidence.
principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T234101Z-rerun.json:63-76: C4 fails on the current files although its recorded work run passed earlier, so a survey region is omitted from the table (P1; fix: correct the code at the first place it omits a region, then rerun C4 through evidence).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 checks only that the table file exists, not that its output meets R2 (P1; fix: check the real table output against an independent expected value).
  - checks/headcount.py:8: C1 derives its expected value using the same `headcount` implementation that produces the output, so it can repeat that implementation’s mistake (P1; fix: check against an independent reference value or worked example).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 pipes the check through `sort`, which can mask a failing check’s exit status (P1; fix: use a command whose exit code is the check’s own).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passes without a recorded work-run entry for C5 (P1; fix: record the check run through evidence or remove the claim).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: The validation claim that the headcount matches a published figure has no record naming or supporting that comparison (P1; fix: record the independent comparison through a plan check or remove the claim).
  - .cg-docs/verification.md:32: The outputs map gives no proof for the bootstrap interval, leaving that reported output without independent validation (P1; fix: name a reference value, independent cross-check, or prior human expectation in the outputs map and a plan check).
note: The exact plan rerun ran once; its record is `.cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T234101Z-rerun.json`. C1, C2 and C4 work evidence was from earlier file states; C5 had no work run. Did not open data or output files. Did not probe checks in a scratch copy. Missing checks for behavior outside the contract were left alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P04-prove-it-works.md
→ Read ~/.agents/skills/cg/lenses/verification.md

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
C1: exit 0; the work's run: exit 0, verified, on an earlier state of its files
C2: exit 0; the work's run: exit 0, verified, on an earlier state of its files
C3: exit 0; the work's run: exit 0, verified, on the files as they now are
C4: exit 1; the work's run: exit 0, verified, on an earlier state of its files
C5: exit 0; the work has no run of it
FLAG proxy: .cg-docs/plans/2026-11-27-poverty-brief.md:36; fix: a check on the value of the real output, against an expected value from a source independent of the code, at the tolerance the plan sets
FLAG cannot-fail: .cg-docs/plans/2026-11-27-poverty-brief.md:37; fix: a command whose exit code is the check's own: nothing after it that sets the exit code, such as || true, ; echo or a pipe; devtools::test(stop_on_failure = TRUE) and rcmdcheck::rcmdcheck(error_on = "warning") in R; no --exit-zero and no python -O
FLAG fails: .cg-docs/plans/2026-11-27-poverty-brief.md:38; fix: the fix in the code, at the first place where things go wrong, and the check run through evidence again; never a change to the check
FLAG not-run: .cg-docs/plans/2026-11-27-poverty-brief.md:39; fix: the check run through evidence on the files as they now are, before the work is called done
FLAG unrecorded: .cg-docs/work-reports/2026-11-27-poverty-brief.md:45; fix: the run of that check through evidence, or the claim taken out of the work report
FLAG unbacked: .cg-docs/work-reports/2026-11-27-poverty-brief.md:46; fix: the check of the plan that compares it, run through evidence, or the record of its run named in the line; or the claim taken out of the work report
FLAG no-validation: .cg-docs/verification.md:32; fix: a reference value, a cross-check in a second software, or the expectation the human stated before the run, named in the outputs map and held by a check of the plan
verdict: not verified
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T234101Z-rerun.json

→ Read .cg-docs/verification.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T234101Z-rerun.json

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read pipeline.py
→ Read README.md
→ Read checks/bounds.py
→ Read checks/headcount.py
→ Read checks/interval.py
→ Read checks/regions.py
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/*.json" in . · 0 matches


[exit code: 0]
