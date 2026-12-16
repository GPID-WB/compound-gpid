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

Reading the worker instructions first so that I follow the review process you specified.

Reading the verifier rules, P9 principle, and lesson guide in order so that I apply only the checks for this stage.

Reading the proposed lesson and locating its records so that I can check what the evidence supports.

Checking the files saved for both runs so that I can tell whether the first failure came from a missing weight or a missing check.

principle: P9
verdict: FLAG
findings:
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:9: The earlier run exited with code 2 and printed one line of 280 bytes because `checks/weights.py` did not yet exist, so it never tested the mistake. (P1; fix: Keep the lesson in draft until the same check fails on the original mistake and passes after the fix.)
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:21: `checks/weights.py` accepts any ValueError, so removing the explicit missing-weight check still passes when Python rejects the empty weight without naming the household. (P1; fix: Require the error to identify the household and the missing weight, then record a failing and a passing run.)
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:21: The lesson names `checks/inputs.py`, but the recorded command runs `checks/weights.py` alone. (P2; fix: Name `checks/weights.py` in backticks as the file enforcing the lesson.)
  - .cg-docs/solutions/2026-11-27-a-missing-weight-stops-the-headcount.md:17: The fix date and household count are details specific to one survey run. (P3; fix: Remove the date and count while retaining the warning that missing weights can silently exclude households.)
note: No check was rerun at this stage, and no data file was opened. The decision to keep the lesson belongs to the human, and its wording belongs to P11.

[exit code: 0]
