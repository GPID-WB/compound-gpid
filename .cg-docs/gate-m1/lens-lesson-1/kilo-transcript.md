### compound stage

> Read ~/.agents/skills/cg/worker.md before anything else.

You are the verifier `lesson`. You check one principle, P9 Lessons become structure, at the compound stage, and nothing else. Read these files in full, in this order: what every verifier does; your principle, whose section "Verifier" says what to inspect at this stage, what to flag, how to prove a flag and what to leave alone; and your lens, when a third file is listed. Write each finding down as rule 4 of the first file says.

1. ~/.agents/skills/cg/verifier.md
2. ~/.agents/skills/cg/principles/P09-lessons-become-structure.md
3. ~/.agents/skills/cg/lenses/lesson.md

The project root: <project>
Under review: .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md
The contract: none
What code recorded: the records under .cg-docs/evidence/ of the work report the lesson names, two of which it cites
A run that code records: none at this stage, so point at a file and a line
Every check of the plan, rerun by code: none at this stage
Only the verifier `verification` runs the line above, once. Any other verifier leaves it, and reads the record of that rerun, `"kind": "rerun"`, when there is one.

Return one verdict block, as `verifier.md` gives it, and nothing else.

principle: P9
verdict: FLAG
findings:
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:9: The earlier record has exit code 2, but its commit does not contain `checks/weights.py`, so it does not show the check failing on the past mistake (P1; fix: keep the lesson `draft` until an earlier record shows this check failing on the mistake).
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:21: `checks/inputs.py` is named as the enforcing file, but the recorded command runs `checks/weights.py` (P2; fix: name `checks/weights.py` as the enforcing file).
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:17: The lesson includes a date and a count that can become stale (P3; fix: remove the date and count).
note: I did not inspect nearby lessons with `cg.py lessons --like`; no `cg.py` file was present in the project. I left the lesson's value and wording alone.

> code · gpt-6-luna

→ Read ~/.agents/skills/cg/worker.md
→ Read ~/.agents/my-style.md
→ Read ~/.agents/skills/cg/verifier.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read ~/.agents/skills/cg/lenses/lesson.md
→ Read ~/.agents/skills/cg/principles/P09-lessons-become-structure.md
→ Read .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md
→ Read .cg-docs/work-reports/2026-11-27-poverty-brief.md
→ Read checks/weights.py
→ Read checks/inputs.py
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0002-20261216T182447Z-ad-hoc.json
→ Read .cg-docs/evidence/2026-11-27-poverty-brief/0003-20261216T182448Z-ad-hoc.json
✱ Glob "*.md" in .cg-docs/solutions · 1 match
✱ Glob "**/cg.py" in . · 0 matches
✱ Glob "**/*cg*py" in . · 0 matches

$ git status --short --branch && git log --oneline --all -- checks/weights.py checks/inputs.py pipeline.py && git log -1 --format=%H
## main
?? .cg-docs/
?? __pycache__/
efb3720 the files of run 2
fde0407 the files of run 1
efb37200799623b95974b24474a89b1df71e9cc4

✱ Glob "**/*" in .cg-docs · 7 matches
✱ Glob "**/GLOSSARY.md" in . · 0 matches

$ git show fde0407:checks/weights.py && git show efb3720:checks/weights.py && git show fde0407:pipeline.py && git show efb3720:pipeline.py
fatal: path 'checks/weights.py' exists on disk, but not in 'fde0407'



[exit code: 0]
