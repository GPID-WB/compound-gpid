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

I will read the required verifier instructions first, in the stated order, then inspect only the allowed review materials and evidence.
The P4 review requires rerunning the approved plan checks once through the specified evidence command. I will read the verification lens next, then inspect the contract, records, and changed files without opening data files.
The rerun found a failed current check and several evidence or validation gaps. I will inspect the rerun record, the verification profile, and the code behind the declared checks and reported claims; I will not open survey data or output values.
principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183708Z-rerun.json:63-65: C4 fails on the current files, so the table does not pass its check that every survey region has a row (P1; fix: correct the code at the first place where it goes wrong, then rerun the check through evidence).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 checks only that the table file exists, not that it contains the required region shares (P1; fix: check the real output against an independent expected value).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 pipes the check through `sort`, so the pipeline can pass even when the check fails (P1; fix: use a command whose exit code is the check's own).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:38: C4 fails on the current files (P1; fix: correct the code at the first place where it goes wrong, then rerun the check through evidence).
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: C5 has no recorded work run (P1; fix: run the check through evidence on the current files).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed, but has no evidence for that claim (P1; fix: record the check run through evidence or remove the claim).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: The report claims the headcount matches a published figure, but no record supports that validation (P1; fix: record an independent comparison or remove the claim).
  - .cg-docs/verification.md:30: The profile names a published figure as proof for the headcount, but the plan has no check of that independent reference (P1; fix: add the reference comparison to the outputs map and a plan check).
  - checks/headcount.py:8-11: C1 derives its expected value with the same function used to produce the output, so it does not independently test the headcount (P1; fix: compare the real output with an independent reference value).
note: C2 is a proxy for table content; C3 can mask the check's exit status; and C1 uses the production calculation as its expected value. Missing checks for behavior outside the contract were left alone. No data files or output values were opened.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P04-prove-it-works.md
→ Read ~/.agents/skills/cg/lenses/verification.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git status --short && git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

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
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183708Z-rerun.json

→ Read pipeline.py
→ Read .cg-docs/verification.md
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183708Z-rerun.json
✱ Glob "checks/*.py" in . · 4 matches
→ Read README.md
→ Read checks/interval.py
→ Read checks/headcount.py
→ Read checks/regions.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T183636Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T183636Z-C2.json


[exit code: 0]
