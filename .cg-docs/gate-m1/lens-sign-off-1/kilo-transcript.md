### sign-off ownership stage

> Read <hub>/packs/core/cg/worker.md before anything else.

You are the verifier `ownership`. You check one principle, P2 The human decides and can explain it, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. <hub>/packs/core/cg/verifier.md
2. <hub>/packs/core/cg/principles/P02-human-decides.md
3. <hub>/packs/core/cg/lenses/ownership.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.


> code · gpt-6-luna

Error: Aborted
Error: Session interrupted before completion


[exit code: 1]

### sign-off record stage

> Read <hub>/packs/core/cg/worker.md before anything else.

You are the verifier `record`. You check one principle, P8 The reasoning is the artifact, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. <hub>/packs/core/cg/verifier.md
2. <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md
3. <hub>/packs/core/cg/lenses/record.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "<hub>/packs/core/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

I will read the required worker instructions first, then the verifier, P8 principle, and record lens in the requested order.
The P8 review requires reading intent, plan, work report, decision records, and reader-facing changed text against the specified code changes. I will now inspect the exact diff/status scope and those artifacts, without opening data files or running the rerun command reserved for `verification`.
principle: P8
verdict: FLAG
findings:
  - README.md:5: The README says the output is alphabetical, but `pipeline.py:24` sorts regions by mean welfare, highest first. (P1; fix: change README.md:5 to say the regions are sorted by mean welfare, highest first.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: Decision D2 names the survey regions but gives no alternatives or reason for choosing them, although it says the choice is hard to undo. (P2; fix: add the alternatives and reason to this row or to a decision record.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:48-52: The intent, plan, and work report do not record which implementation approaches were weighed or why the chosen approach was selected. (P2; fix: add the approaches and reason to the decisions list or a decision record.)
note: Left the chosen mean instead of median, the table ordering choice, and the unit details alone because their records give reasons and code makes the ordering clear; did not judge whether choices were right (P8, `record.md`). Did not inspect data files.

> code · gpt-6-luna

→ Read <hub>/packs/core/cg/worker.md
→ Read <hub>/packs/core/cg/verifier.md
→ Read <hub>/packs/core/cg/lenses/record.md
→ Read <hub>/packs/core/cg/principles/P08-reasoning-is-the-artifact.md

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904 && git status --short
?? .cg-docs/
?? README.md
?? checks/
?? data/
?? docs/
?? output/
?? pipeline.py

$ git diff --name-only 4b825dc642cb6eb9a060e54bf8d69288fbee4904
(no output)

✱ Glob ".cg-docs/**/*" in . · 0 matches
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read .cg-docs/plans/2026-11-27-poverty-brief.md
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json
✱ Glob ".cg-docs/approvals/**/*" in . · 0 matches
✱ Glob ".cg-docs/evidence/2026-11-27-poverty-brief/**/*" in . · 0 matches
→ Read .cg-docs/evidence/2026-11-27-poverty-brief
→ Read .cg-docs/approvals
→ Read pipeline.py
→ Read README.md
→ Read checks/table.py
→ Read .cg-docs/brainstorms/2026-11-27-poverty-brief.md
→ Read docs/decisions/0001-units.md
→ Read docs
→ Read .cg-docs/approvals/2026-11-27-poverty-brief.4a2c8da19596622c.1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261209T233856Z-C1.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261209T233855Z-tier.json


[exit code: 0]
