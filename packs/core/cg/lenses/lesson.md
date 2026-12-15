---
name: lesson
principle: P9
derived-from: "cursor/plugins@ca782ed:pstack/skills/correct/SKILL.md; cursor/plugins@ca782ed:pstack/skills/reflect/SKILL.md; cursor/plugins@ca782ed:pstack/skills/principle-encode-lessons-in-structure/SKILL.md"
---

# Lens: lesson

This lens is for the verifier of P9. It says what code holds, what is left to your judgement, how each flag is proved and the change each fix proposes. It adds to the section "Verifier" of your principle file and takes nothing from it.

## What code holds

- `cg.py validate` held the lesson to the work report it names under `work-report`. A lesson enforced by a check cites under `evidence` two records of that work: one command, the earlier record not verified with an exit code other than 0, the later one verified with 0. A lesson whose `## Enforced by` begins "By judgement" gives a reason and cites no pair. Code reads no word of the reason.
- `cg.py lessons` lists each lesson beside what enforces it, names the records whose titles and tags are near, version 1's under `.cg-docs/solutions/` included, and a lesson whose check's file changed or is gone since the lesson was last committed.
- `cg.py approve` keeps a lesson, `verified`, on the human's plain yes alone, once your newest verdict is on the lesson as it now reads and holds no finding of P0 or P1.
- A record keeps the command, the exit code, the size of what the check printed and the commit, never what it printed. Whether the earlier record failed on the mistake, and not for another reason, no code can tell: you do.

## What you read

The solution under review; the work report it names, with the finding of the review or the fault of quick work the lesson comes from; the two records it cites, under `.cg-docs/evidence/`; the file of the check that `## Enforced by` names, and its history (`git log -- <the file>`, `git show <commit>:<the file>`); and the records near it, which `cg.py lessons --like "<its title and tags>"` names. Open no data file (rule 6).

## The flags

| Flag | You judge | Fix: the change to propose | Priority |
|---|---|---|---|
| A fix never verified | the work report shows the mistake left unfixed, or no check of the fix verified after it | the lesson left `draft` until a check of the fix is verified | P1 |
| A failure for another reason | the earlier record failed on something other than the mistake: a program or a package missing (exit 127), no test collected (pytest's 5), a file or a test not found (pytest's 4, Python's 2) | an earlier record of the same command that failed on the mistake, or the lesson left `draft` with that check to write | P1 |
| A check that passes on the mistake | the command of the pair runs no test that the lesson names, or a test that would still pass with the fix undone | the check rewritten to fail on the mistake, and a new pair | P1 |
| A file that is not the check | the file `## Enforced by` names is not one the command of the pair runs, so `lessons` watches another file | the file the command runs, named in backticks; for a command that names none, such as a test filter, the file of the tests it runs | P2 |
| A record already says it | a record that `lessons --like` names, or a lesson of this version, already holds the lesson | the lesson dropped, or written to supersede that record, under `supersedes`, when its check is new | P2 |
| A mechanical lesson left as prose | "By judgement" for what code could check: a fixed pattern, a banned call, a required column, a file location, a number with a known value | the check named, at the highest level that works, and the lesson left `draft` until its pair exists | P2 |
| A lesson that changes nothing | it says what happened, and not what to do or not to do the next time | the sentence on what to do next time, or the lesson dropped | P2 |
| A detail that will drift | the lesson names a commit, a version, a count, a date or a name that will move | the sentence written without it | P3 |

## Prove and propose

- Point at the line of the solution where the fault shows: its `evidence` line for a record, a line of `## Enforced by` for a check, a line of `## Lesson` for a sentence. A record under `.cg-docs/evidence/` is no pointer here: name in your sentence its exit code and how much it printed, as the record gives them.
- For a test the command does not run, or a file it does not run, point at the line of `## Enforced by` and name the test or the file in your sentence. For a record that already says it, point at its line that holds the lesson.
- Write each finding as rule 4 of `verifier.md` says, with the priority of its row and `fix:` with the change of its row, written for this lesson.

## Leave alone

Judgement calls that truly cannot be checked by code, enforced "By judgement" with that reason; whether the lesson is worth keeping, which the human decides when they answer; and the words of the lesson, which are P11's. Say in your note what you left and why.
