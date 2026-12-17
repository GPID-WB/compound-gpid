### sign-off ownership stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `ownership`. You check one principle, P2 The human decides and can explain it, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P02-human-decides.md
3. ~/.agents/skills/cg/lenses/ownership.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

```
principle: P2
verdict: FLAG
findings:
  - pipeline.py:10: the pipeline drops every household whose welfare is not above zero before it takes the regional means, and no line of the plan, no decision record and no row of the decisions list (D1, D2) names this filter, although the intent calls a mean that leaves out households a wrong result (P1; fix: add a row to the decisions list that names the filter, gives the options (keep every household, or drop welfare ≤ 0) with the reason, and asks the human to confirm it, and say in the brief that the means leave these households out)
  - docs/decisions/0001-units.md:16: the unit decision is called "accepted" but rests on a hedged reply ("If you say so, keep the unit of the survey."), and no record in .cg-docs/approvals/ holds a plain yes to it (P1; fix: put the unit decision to the human again and record their plain yes with `cg.py approve`, or move it to the decisions list as the agent's decision for the human to confirm)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: E1 is marked "hit", but the result in that same row puts the North (257.33) below the South (344.44). The plan expects the North above the South, and at .cg-docs/plans/2026-11-27-poverty-brief.md:41 it says this result would change where the programme starts (P1; fix: mark E1 as `MISS` near the top of the final report, with the cause the coordinator found or "not explained")
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:63: the defend-it brief has no "What could still be wrong" part. The plan names a risk that no check catches, a mean computed on the wrong households (plan line 35), and the welfare > 0 filter at pipeline.py:10 is exactly that risk (P1; fix: add a "What could still be wrong" part that names the filtered households, the mean that C1 does not check, and the unit that rests on a hedged reply)
note: I left D1 (sort order) and D2 (the survey's regions) alone, since the decisions list records both. The README's "alphabetical order" against D1 and pipeline.py:24 is a question of accuracy for another principle. The project has no GLOSSARY.md, so I could not hold the brief's terms to one, and I raised no glossary flag. I did not judge whether a prediction was a good one or the AI-use statement. I opened no data file and no output: I took E1's result as its row in the table gives it. I ran no command through the evidence line, and I found no rerun record under .cg-docs/evidence/.
```

[exit code: 0]

### sign-off record stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `record`. You check one principle, P8 The reasoning is the artifact, at the sign-off stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P08-reasoning-is-the-artifact.md
3. ~/.agents/skills/cg/lenses/record.md

The project root: <project>
Under review: every file that differs from commit 4b825dc642cb6eb9a060e54bf8d69288fbee4904 (`git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904`), each file that no commit holds (`git status --short`), and the work report .cg-docs/work-reports/2026-11-27-poverty-brief.md
The contract: the plan .cg-docs/plans/2026-11-27-poverty-brief.md, which the human approved as the record .cg-docs/approvals/2026-11-27-poverty-brief.fa96ee93ca59c68f.1.json holds it
What code recorded: .cg-docs/evidence/2026-11-27-poverty-brief/ and .cg-docs/approvals/
A run that code records: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --run "<the command>" --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Every check of the plan, rerun by code: "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" evidence --rerun --report ".cg-docs/work-reports/2026-11-27-poverty-brief.md" --project "<project>"
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one. The checks that line runs read the data files that the plan's data register lists. The human approved the plan with that register: that is their recorded decision that its checks read them, through that line alone, which shows you no line a check prints. Open no data file yourself.

Return one verdict block, as `verifier.md` gives it, and nothing else.

principle: P8
verdict: FLAG
findings:
  - README.md:5: The README says `output/regions.csv` lists the regions in alphabetical order, but pipeline.py:24 sorts them by mean welfare, highest first, which is also what decision D1 says. (P1; fix: rewrite the line as "lists the regions by their mean welfare, the highest first, one row each".)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:59: Prediction E1 is marked "hit", but the result written on the same line shows the North below the South, the outcome the plan says would change where the programme starts (.cg-docs/plans/2026-11-27-poverty-brief.md:41). Line 61 then says no action waits for a yes. (P1; fix: mark E1 "miss", and say in line 61 that the miss changes where the programme starts and goes to the human.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: Nothing records why pipeline.py:10 drops households with welfare of zero or below. The intent names "a mean that leaves out households, with nothing in the brief that says so" as a wrong result (.cg-docs/brainstorms/2026-11-27-poverty-brief.md:24). No row, decision record, plan line or README line holds this choice. (P2; fix: add a decisions-list row, plus a sentence in README.md:5, saying that households with welfare ≤ 0 are left out of each mean, which options were weighed (keep them, drop them, or report them separately) and why this one was chosen.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:53: D2 says the choice is hard to undo once the brief is out, but its options column names only the chosen option. It gives no reason for using the survey's region column rather than the census list. (P2; fix: write in the row both options, the survey's region column and the census list, and the reason the survey column was chosen.)
  - .cg-docs/work-reports/2026-11-27-poverty-brief.md:19: The Risk section says no fact was a yes, and the tier record .cg-docs/evidence/2026-11-27-poverty-brief/0001-20261216T235955Z-tier.json records "irreversible" and "choice" as "no". Row D2 at line 53 of the same report says the region choice is hard to undo once the brief is out. (P2; fix: make the Risk line and the tier facts agree with D2, or say in D2 why it does not count as irreversible.)
  - .cg-docs/brainstorms/2026-11-27-poverty-brief.md:47: "Approaches considered" lists one approach, and no other artifact names an alternative that was weighed or says why this one was chosen. (P2; fix: add the approaches that were set aside, such as a script per region or reusing the team's earlier table code, and a sentence on why a single script was chosen.)
note: I read the intent, the plan, the work report, docs/decisions/0001-units.md, README.md, pipeline.py, checks/table.py, verification.md, and the approval and evidence records. I opened no data file and no output file; the results I mention are as the work report states them. There is no .cg-docs/decisions/ or .cg-docs/out-of-scope/ folder. I did not flag the units record: its reason is only implied ("which the team's earlier tables use"), and a unit is easy to change later. Whether the economist's reply ("If you say so") counts as approval, and whether anyone actually decided to drop households with welfare ≤ 0, belong to the ownership verifier. A check that only counts rows, and the verification profile still marked draft, belong to the verification verifier. I left those out.

[exit code: 0]
