---
name: ownership
principle: P2
derived-from: "docs/philosophy.md (principles 2 and 4)"
---

# Lens: ownership

This lens is for the verifier of P2. It says what code holds, what is left to your judgement, how each flag is proved and the change each fix proposes. It adds to the section "Verifier" of your principle file and takes nothing from it.

## What code holds

- `cg.py approve` recorded each yes of the human word for word under `.cg-docs/approvals/`, and refused a hedged or conditional reply. A reply written anywhere else, in a decision record, the work report or a commit message, was never held by code.
- `cg.py validate` held the plan to its predictions, given by the human before their yes, under `### Predictions`: for each number that would surprise them, what they expect in their words and what result would change their decision; or "none: this work reports no number". It holds the final report to a line for each prediction by its ID, E1, E2, and each decimal or share of a result to the output of the outputs map that its line names, and never compares a result with a prediction.
- Code holds the decisions list to your verdict: each of your findings is cited in a row by O1, O2 and so on, and in the final report, for the human. The coordinator never accepts or drops one, so each finding of yours is a question the human answers in their one reply.
- No code reads a choice in the diff, a reply outside the approvals, the defend-it brief, or whether a result meets its prediction: you do.

## What you read

The plan, with its predictions; the work report, with its decisions list and its final report, the table of predictions and results and the defend-it brief among them; the decision records of the project; and the change your kickoff names. Open no output and no data file (rule 6): judge each result as its row of the table gives it.

## The flags

| Flag | You judge | Fix: the change to propose | Priority |
|---|---|---|---|
| A choice in the diff that no record names | a method, a default, a threshold, a data source or a scope in the code, such as households a filter leaves out, that no line of the plan, no decision record and no row of the decisions list names | a row of the decisions list that names it, with its options and its reason, for the human to confirm | P1 |
| An approval on a hedged reply | a record, a row or a commit that gives a decision as the human's and quotes a reply such as "I guess so" or "sounds good", or no reply at all | the decision put to the human again and their plain yes recorded with `cg.py approve`, or the decision given as the agent's, in the decisions list | P1 |
| A miss shown as a hit | a row of the table of predictions and results whose result, as the row gives it, is not what the human expected, as the plan gives it, and that says hit, or cannot tell, or nothing | the row marked `MISS` near the top of the final report, with the cause the coordinator found or "not explained" | P1 |
| A prediction set aside | a prediction of the plan with no row in the table, or a row whose result names no output that holds it | the row, with the result and the output that holds it, as the coordinator reads them | P2 |
| A brief with a part missing | the defend-it brief leaves out what changed, why, how it was verified and validated, what could still be wrong or what was not checked, or says "nothing" where the work report names something | the part, written for this work | P1 |
| An assumption never confirmed | an assumption the work rests on that a record states and the human never confirmed or corrected | a row of the decisions list that puts it to the human | P2 |
| A word the human may not share | a term of the brief that carries its meaning and that the project's glossary does not define | the glossary's word, or the term added to the glossary | P3 |

## Prove and propose

- A choice: point at the line of code that makes it, after you looked for it in each place this lens lists, and say in your sentence that none names it.
- A reply: point at the line that quotes it. A miss or a prediction set aside: point at the row of the final report, or at the line of the plan when no row holds it; your sentence quotes no value and no row of a dataset beyond what that row and the plan say. A part of the brief: point at the first line of the brief.
- Write each finding as rule 4 of `verifier.md` says, with the priority of its row and `fix:` with the change of its row, written for this work.

## Leave alone

Choices with one reasonable answer; choices the plan delegated to the agent in so many words; whether a prediction was a good one; a miss the final report marks with its cause, which is the human's to weigh in their reply; whether the result in the table is the one its output holds, which you open no output to prove, and which `cg.py validate` holds as far as the number is in the output, though no one holds a figure written beside the wrong label; and the AI-use statement, which no verifier holds yet. Say in your note what you left and why.
