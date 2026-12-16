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

Reading the CG worker instructions first so that I follow the review rules.

Reading the CG verifier rules, P4 principle, and verification guide in order so that I check only the proof required at review.

Running the approved checks once through CG so that the results are recorded without showing any data.

Comparing the rerun with the approved plan and the work report so that I can trace the failed check and verify each warning.

Testing the checks in a temporary folder with invented inputs so that I can see which mistakes they miss while keeping the survey and outputs closed.

Checking how missing weights and regional omissions affect the estimates so that the verdict distinguishes a failed check from a risk the checks leave open.

principle: P4
verdict: FLAG
findings:
  - .cg-docs/evidence/2026-11-27-poverty-brief/0016-20261216T183606Z-ad-hoc.json: C1 accepts an impossible headcount ratio because checks/headcount.py:8 calculates the expected result with the same function it tests. (P1; fix: compare the final ratio with an independently established reference)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:36: C2 accepts an empty directory in place of the regional table. (P1; fix: compare the final regional shares with independently calculated values)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:37: C3 reports success when the interval has no width because the sorting command hides the failure. (P1; fix: run the interval check directly and preserve its result)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:38: C4 passed before the later change at pipeline.py:29 and fails on the current regional table. (P1; fix: restore coverage of every surveyed region and record C4 again without weakening it)
  - .cg-docs/plans/2026-11-27-poverty-brief.md:39: The work has no recorded run of C5. (P1; fix: record C5 on the current files before declaring completion)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:45: The report claims C5 passed without a supporting run by the author. (P1; fix: record the check or remove the claim)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:46: No recorded comparison supports the claimed agreement with the published survey figure. (P1; fix: record an independent comparison with that figure or remove the claim)
  - .cg-docs/verification.md:31: The regional shares have no independent validation because checking their bounds cannot establish which share belongs to each region. (P1; fix: document independent regional estimates and compare them with the final table)
  - .cg-docs/verification.md:32: The bootstrap interval has no independent validation and its width check accepts impossible limits. (P1; fix: document an independent reference interval and check both final limits against it)
  - pipeline.py:12: Households with missing weights are silently excluded from every estimate, so the results can describe a smaller population than the survey. (P1; fix: stop on missing weights and record the affected count)
note: The approved rerun was performed once and recorded in .cg-docs/evidence/2026-11-27-poverty-brief/0008-20261216T183437Z-rerun.json. C5 passed that rerun. The project provides no environment check, so readiness remains unverified. Survey and output values stayed closed.

[exit code: 0]
