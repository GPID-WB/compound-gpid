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

I’ll read the required verifier instructions in order, then inspect only the specified review materials and run the prescribed evidence rerun once.
The review requires the plan’s declared checks to be rerun before inspecting claims. I’m running the exact prescribed `cg.py evidence --rerun` command once; it is the only command here authorized to read the registered data indirectly.
principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json: C2 checks only that the table file exists, not that its real output is correct (P1; fix: add a check of the real output against an independent expected value).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json: C3’s piped command does not preserve the check’s own exit status, so the check can pass when its assertion fails (P1; fix: run the check with a command whose exit code is the check’s own).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json: C4 fails on the current files (P1; fix: correct the code at the first place where it goes wrong, then rerun the check through evidence).
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json: C5 has no work-run evidence (P1; fix: record the check through evidence before the work is called done).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed without a work-run evidence record (P1; fix: record the check through evidence or remove the claim).
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: The reported validation against the survey report has no evidence record backing it (P1; fix: record the comparison check through evidence or remove the claim).
  - .cg-docs/verification.md:32: The bootstrap interval has no independent validation named in the outputs map (P1; fix: add a reference value, second-software cross-check, or prior human expectation and a plan check for it).
note: Reran the approved plan checks once; C1, C2, C3 and C5 passed, while C4 failed. Did not open data files or output values. Left alone the plan’s stated behavior that no check covers, a share computed on the wrong households.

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
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json

✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**" in . · 0 matches
✱ Glob ".cg-docs/approvals/**" in . · 0 matches
→ Read .cg-docs/verification.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md

$ git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

$ git status --short
?? .cg-docs/
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

→ Read .cg-docs/approvals
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read checks
→ Read README.md
→ Read pipeline.py

$ git diff --check 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

→ Read checks/headcount.py
→ Read checks/interval.py
→ Read checks/regions.py
→ Read checks/bounds.py
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T235616Z-rerun.json


[exit code: 0]
