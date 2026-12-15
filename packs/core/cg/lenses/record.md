---
name: record
principle: P8
derived-from: "docs/philosophy.md (principles 5 and 7)"
---

# Lens: record

This lens is for the verifier of P8. It says what code holds, what is left to your judgement, how each flag is proved and the change each fix proposes. It adds to the section "Verifier" of your principle file and takes nothing from it.

## What code holds

- `cg.py validate` held each artifact of the work to its schema: its sections, its frontmatter and its links, each to a file that is there. Each yes of the human is a record under `.cg-docs/approvals/`.
- `cg.py route --stage sign-off` lists each of your findings as K1, K2 and so on. The coordinator fixes what a finding names where writing the record fixes it, and then runs you once more, on the work as it then is; it accepts or drops each one of P2 or P3 left with a written reason, and code names one left with no decision; one of P0 or P1 left goes to the human, never accepted or dropped by the coordinator. So name in each finding the record to write or the line to correct.
- `cg.py decide` wrote each decision record under `.cg-docs/decisions/` only with a reason for each of P8's three conditions, and `validate` holds any record to them. Whether each reason is true is yours.
- No code reads whether a record says why, or whether it says what the code does: you do.

## What you read

As a reader who was not present: the intent, the plan, the work report with its decisions list and its final report, the decision records, and each text the work wrote or changed for its readers, such as a README or a codebook, against the code of the change your kickoff names. Take each row of the decisions list in turn, and each sentence of a text for readers that says what the code does: one finding does not show that there is no other.

## The flags

| Flag | You judge | Fix: the change to propose | Priority |
|---|---|---|---|
| A decision with no reason | a row of the decisions list or a decision record that gives the choice with no option set aside or no reason, where the choice is hard to reverse, surprising or a real trade-off | the options and the reason, in that row or record | P2 |
| A decision with no record | a choice that meets the three conditions of P8 and that no row, no record and no line of the plan holds | a decision record, or a row of the decisions list, with the choice, the options and the reason | P2 |
| A record the code contradicts | a line of a record or of a text for readers that says what the code does, and the code does otherwise: an order, a filter, a unit, a file it writes | the line corrected to what the code does, or the code to the record where the plan holds the record's | P1 |
| The problem, the approaches or the limits not found | the intent, the plan and the work report together do not say precisely what the problem was, which approaches were weighed, why this one, or which risks were known and which limits accepted | the missing part, in the artifact that should hold it | P2 |
| A pointer that shows something else | a path or a line that a record names, which opens on something other than what the record says | the pointer to what shows it | P2 |

## Prove and propose

- Point at the line where the information should be: the row of the decisions list or the line of the record. For two places that disagree, point at the line of the record, and name in your sentence the line of code it contradicts, `path:line`.
- Write each finding as rule 4 of `verifier.md` says, with the priority of its row and `fix:` with the change of its row, in so many words: the record to write, or the line as it should read, so that the coordinator can fix it by writing.
- A choice that nobody made, as opposed to one nobody wrote down, is P2's: leave it to the verifier of ownership.

## Leave alone

Decisions that are easy to reverse; detail the code already makes obvious; the words of a record, which are P11's; and whether a choice was right, which is the human's. Say in your note what you left and why.
