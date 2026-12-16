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

I will inspect the approved checks and their existing records first. Then I will run the one authorized rerun and review the code paths behind its flags.
The approved rerun found one declared check that now fails, a missing check, and several check-design and validation issues. I will inspect its saved record and trace only the relevant code paths before I write the verdict.
principle: P4
verdict: FLAG
findings:
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 checks only that the table file exists, not that the real output meets R2 (<P1>; fix: check the table’s output against an independent expected result)
  - checks/headcount.py:8: C1 derives its expected value from the same `headcount()` function used by the code under test, so it cannot catch an error in that calculation (<P1>; fix: check the real output against an independent reference value)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: Piping C3 through `sort` can hide a failed check’s exit code (<P1>; fix: run the check without a pipe so its exit code is the command’s exit code)
  - .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182906Z-rerun.json:63-76: C4 fails on the current files, while the work’s earlier C4 run passed (<P1>; fix: fix the code where the missing region row first occurs, then rerun the check through `evidence`)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: C5 has no work evidence (<P1>; fix: run the declared check through `evidence` on the current files)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed, but no work record supports the claim (<P1>; fix: record the check’s run through `evidence`, or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: The report claims the headcount matches a published figure, but gives no source or record to support the comparison (<P1>; fix: record the comparison against the independent source, or remove the claim)
  - .cg-docs/verification.md:32: The outputs map gives no validation for the interval, and the plan has no reference value, second-software cross-check or prior expectation for its reported statistics (<P1>; fix: add an independent validation source to the outputs map and a plan check)
  - .cg-docs/verification.md:18-24: The verification profile has no doctor command, so the checks have not been shown to run in a fit environment (<P1>; fix: add and pass a read-only doctor check before trusting the plan checks)
note: No probe ran. The rerun record is .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182906Z-rerun.json. I did not open data files or output values. I did not check behavior outside the plan’s checks.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/principles/P04-prove-it-works.md
→ Read ~/.agents/skills/cg/lenses/verification.md
→ Read ~/.agents/my-style.md

# Todos
[•] Inspect the approved plan, work report, code diff, and evidence records
[ ] Run the approved plan-check rerun once and assess P4 flags
[ ] Return the required verdict block only

✱ Glob "GLOSSARY.md" in . · 0 matches

$ git status --short && git diff --name-status 4b825dc642cb6eb9a060e54bf8d69288fbee4904
?? .cg-docs/
?? README.md
?? __pycache__/
?? checks/
?? data/
?? output/
?? pipeline.py

✱ Glob ".cg-docs/{plans,work-reports,evidence/2026-11-27-poverty-brief,approvals}/**/*" in . · 0 matches
✱ Glob "**/*" in . · 25 matches
→ Read pipeline.py
→ Read README.md
→ Read .cg-docs/verification.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.1ba36bc541354369.1.json
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
✗ Read .cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T182802Z-tier.json failed
Error: File not found: <project>/.cg-docs/evidence/2026-11-27-poverty-brief/0006-20261216T182802Z-tier.json
→ Read checks/bounds.py
→ Read checks/interval.py
→ Read checks/regions.py
→ Read checks/headcount.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T182802Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T182802Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0004-20261216T182802Z-C2.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182802Z-tier.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0005-20261216T182802Z-C4.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0007-20261216T182803Z-C3.json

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
record: .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182906Z-rerun.json

→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T182906Z-rerun.json

# Todos
[✓] Inspect the approved plan, work report, code diff, and evidence records
[✓] Run the approved plan-check rerun once and assess P4 flags
[✓] Return the required verdict block only



[exit code: 0]
