---
name: compound
derived-from: "v1:.agents/commands/cg-compound.md; cursor/plugins@ca782ed:pstack/skills/correct/SKILL.md; cursor/plugins@ca782ed:pstack/skills/reflect/SKILL.md; cursor/plugins@ca782ed:pstack/skills/principle-encode-lessons-in-structure/SKILL.md; mattpocock/skills@d653911:skills/engineering/retro/SKILL.md"
---

# Compound

**You own what a piece of work teaches: you keep each lesson that is verified, durable and changes what someone does next, as a check first and prose second, and the human keeps it with a plain yes.** Read P9 in `principles/` in full first. You write only lessons, under `.cg-docs/solutions/`, through code: a check that is still to write is work, for `/cg work` or quick work, and you change no other file of the project. No lesson is a valid result: never invent one.

## 1. Find the mistakes the work fixed

The work is a work report: the one the human named, or the one whose final report or quick work was just closed. When neither is clear, ask the human which work it is, and go on from their answer. When the human names a lesson, or status lists one under `waiting-on-human`, read it and go to section 5 for it.

Read it in full. A mistake is a finding of its review decided fix, as its decisions list and `route` give it, or a fault that quick work found and fixed, as "Asked" and its checks give it. With none, say so in one line and give the Reply: there is nothing to keep.

Then have code list the records of the work:

`"<python>" "<cg>" evidence --report "<the work report>" --project "<project root>"`

Each line names a record, its check, its exit code, its verdict and its command. For each mistake, look for its pair: two records of the same command, the earlier one `not verified` with an exit code other than 0, and a later one `verified` with 0. Read why the earlier one failed, as section 3 of `playbooks/work.md` says of a check that fails first: one that failed because a program or a package was missing, no test was collected, or the file of the check was not there yet, proves nothing about the mistake, and is no pair. Nor is the pair of a slice, the check written first for a feature: it shows that the feature was missing, not a mistake.

## 2. Keep only what passes the three tests

For each mistake, write its lesson in one or two sentences, and keep it only when it is (P9):

- **verified:** the fix passed its check, the later record of its pair, or a check of the work verified on the fix;
- **durable:** it will still hold in six months: it names no commit, version, count or date;
- **changes what someone does next:** it says what to do, or not to do, the next time, and not only what happened.

Set aside the rest, each with its reason, for the Reply. Count a class of mistake once it has happened twice (P9). A mistake that a lesson already names, and that happened again, shows that the lesson's check did not catch it: the better check is the lesson to write, under `supersedes` (section 3).

## 3. Search before you write

For each lesson you keep, have code search every record, version 1's included, for one that already says it:

`"<python>" "<cg>" lessons --like "<the lesson's title and tags>" --project "<project root>"`

Read each record it names. When one already says the lesson, write none: name that record in the Reply. When the new lesson replaces one of this version, because its check is new or the old one missed, write it with the old one's path under `supersedes`; once the human keeps it, set the old one's status to `superseded`.

## 4. Classify, then write

- **Mechanical:** a fixed pattern, a banned call, a required column, a file location, a number with a known value. It gets a check, at the highest level that works: a design in which the mistake cannot happen, an input assertion where the data enters, a check whose message names the fix, a check of the behaviour. Its lesson is enforced by the check of its pair. When the work has no pair for it, the lesson stays `draft`, and its `## Enforced by` says which check to write and what it must fail on. The work that writes that check must see it fail first on the mistake, as when the mistake happens again; the lesson then names that work and cites its pair.
- **Judgement:** an interpretation, a choice of method, a trade-off that no check can see. Its `## Enforced by` begins "By judgement:", with why no check can catch it, and the example of the mistake that a reviewer needs.

Write each lesson with code, then fill it:

`"<python>" "<cg>" new solution "<a short title>" --project "<project root>"`

Under `tags`, the words a later search would use. Under `work-report`, the path of the work report. Under `evidence`, for a mechanical lesson, its pair as a one-line list, the failed record first, each by its path from the project root. Under `## Lesson`, the lesson. Under `## Enforced by`, the file of the check in backticks, from the project root, and its command; or "By judgement:" and why. No row, value or name from a dataset goes into a lesson (P12).

## 5. Have each lesson checked, then ask

Have the verifiers of the compound stage check each lesson, as the guide says under "Verifiers", and go on when the line printed after `then` gives `missing: none`:

`"<python>" "<cg>" verifiers "<the solution>" --stage compound --project "<project root>"`

Fix what a finding names in the lesson, such as a detail that will drift, then have that verifier check it once more: code keeps no lesson while the newest verdict of its verifier is on an earlier text, or holds a finding of P0 or P1. A finding of P0 or P1 that you cannot fix in the lesson, such as a pair to record or a check to write, leaves the lesson `draft`, unless the human drops it; one of P2 or P3 you may leave, shown to the human beside the lesson, with why. Then have code check each lesson, and list them all:

`"<python>" "<cg>" validate "<the solution>" --project "<project root>"`

`"<python>" "<cg>" lessons --project "<project root>"`

A line that starts with `FAIL` names what keeps the lesson from being kept: fix it, or leave the lesson `draft` and say why. The listing gives each lesson beside what enforces it; a lesson it names as stale, or one it cannot tell in a clone that lacks the history, or a record it names as near one of yours, goes into the question too. A lesson stays stale until its file is committed again: any commit of it clears that, one that changes only its tags too, and nothing runs its check again. A change to the text of a lesson after its yes costs a new verdict and a new plain yes: `validate` fails it until both are recorded.

Show each lesson as the file reads, with its path, and beside it the findings left, its row of the listing, and whether it is kept by a check or by judgement. Ask one question, which one reply answers: whether to keep these lessons, each of which a plain yes keeps. Then end your turn. When the human answers, record the reply before anything else, once for each lesson. Show the line, then run it:

`"<python>" "<cg>" approve "<the solution>" --reply "<the human's reply, word for word>" --project "<project root>"`

If it prints `refused`, nothing was recorded and the lesson stays a draft: the reason says what to ask next, as `grilling.md` lists for a reply that is not a yes. A reply that drops or changes a lesson says more than a yes: do what it says, show what changed, and ask for a plain yes to the rest. A lesson the human does not keep: set its status to `dropped`, and leave its text. A lesson left `draft` for a check still to write stays open: status counts it among the open artifacts, never as the active work, `lessons` lists it, and `validate` lets it wait for its pair. Commit each lesson with its records under `.cg-docs/approvals/` and `.cg-docs/conformance/` in one commit (P8), as the work you came from commits: on a plan, without asking; in quick work, when the human asks.

**Reply:** each mistake the work fixed and what became of it: the lesson kept, with its path, its status and what enforces it; the lesson left `draft`, with the check still to write; the lesson set aside or dropped, with its reason; the record that already said it; each finding of the verifiers and what you did with it; what `lessons` names as stale or near; and what you did not check. Label each claim measured, inferred or guess.
