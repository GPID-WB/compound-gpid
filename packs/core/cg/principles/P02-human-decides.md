---
id: P2
name: The human decides and can explain it
applies-when: "a choice changes behavior, scope, risk or method; before an action that cannot be undone; and at the final report"
stages: "sign-off"
verifier: ownership
status: accepted
derived-from: "docs/philosophy.md (principle 4); mattpocock/skills@d653911:skills/productivity/grilling/SKILL.md; addyosmani/agent-skills@e997ac5:skills/using-agent-skills/SKILL.md; addyosmani/agent-skills@e997ac5:skills/interview-me/SKILL.md"
---

# P2 The human decides and can explain it

The human decides before and confirms after. In between, the agent works alone and asks only before what cannot be undone.

Finding facts is the agent's job. The human takes the important decisions in brainstorm and plan; the agent takes the rest within the plan's goal and limits, and writes each one down for the human to confirm. Work is finished when the human can explain what was done, why, what could be wrong, and what evidence supports it.

**Why.** "The AI did it" is not a defensible account of code, a model or an official estimate. The person who accepts the work owns it. A stop for something that can be undone spends the human's attention on what a later correction could fix; an action that cannot be undone is the one place where a correction comes too late.

## In production

### Brainstorm and plan

- Separate facts from decisions. Look up anything the code, the data, the documentation or a tool can answer. Ask the human only for what only they can decide.
- Put each material decision to the human with a recommended answer and its trade-off. A recommendation is a default the human may accept; it is never a selection made for them.
- State assumptions before acting on them: "Assumptions I am making: ... Correct me now."
- Push back when an approach has a clear problem: name the concrete downside, propose an alternative, then accept the human's informed choice.
- Settle in the plan what the work would otherwise ask: the rules for choosing between options, the choices the work is expected to meet, and the decisions left to the human by name.
- Before the human's yes to the plan, ask what they expect of each number of the work that would surprise them, in their words, and suggest no value: their predictions are what the final report sets the results beside.

### Work

- Run every slice of the approved plan in one run. The coordinator dispatches worker agents and option agents, decides each choice the plan leaves open within its goal and limits, and writes it in the decisions list: what, the options, the choice, why, and how to undo it.
- Ask for no choice and for no action that can be undone. Ask only before an action that cannot be undone, all of them together in the final report; earlier only when later work depends on one, and then only after every slice that does not depend on it is done.

### Review

- Fix each finding of priority P0 or P1 within the plan's slices and checks. When its fix needs a change to the plan, decide `amend` on the finding: a decision that proposes that change as an amendment, which reaches the plan only through `/cg plan` and the human's plain yes. When the agent holds the finding wrong, decide `dispute` on it, with a pointer that shows why. Accept or drop each finding of priority P2 or P3 with a written reason. Each of these decisions goes in the decisions list as the agent's, and the final report gives each amend and each dispute first, marked ★★, for the human's last word.

### Sign-off: the final report

- The human signs off on the final report. It holds the defend-it brief: what changed, why, how it was verified and validated, what could still be wrong, what was not checked. Use the project's glossary terms.
- With the brief, give the table of predictions and results, each miss marked near the top with its cause or "not explained", the decisions list, numbered D1, D2 and so on, with each flag of the `ownership` verifier for the human, the actions that cannot be undone, numbered A1, A2 and so on, and the conformance record as code writes it; and ask one question, which one reply answers. A miss stops nothing.
- When the work is outside the human's field, say which parts a qualified colleague should check.

### Every stage

- Treat only a clear yes as approval. "Sounds good", "whatever you think" and "sure, go on" are requests for more information, so ask what is unclear.
- On request, re-pitch in plain language. Add the missing context; a shorter version of the same words does not help.

## Evidence it leaves

- Each decision recorded with who decided it: the human's in the intent and the plan, the agent's in the decisions list.
- Approval records holding the human's verbatim reply, the one reply to the final report included.
- The final report, with its defend-it brief.

## Verifier: `ownership`

**Inspect** the plan, the work report, the decision records and the diff.

Flag when:

- the diff contains a choice of method, default, threshold, data source or scope that appears in no decision record, no plan line and no line of the decisions list;
- an approval rests on a hedged or bare reply;
- a stated assumption was never confirmed or corrected;
- the brief omits what could still be wrong or what was not checked;
- the brief uses a term the glossary does not define, where the term carries the meaning.

**Prove a flag** by pointing at the `file:line` of the choice and showing that no record names it.

**Leave alone:** choices with one reasonable answer, and choices the plan delegated to the agent in so many words.

## Deterministic checks

- An approval exists for the current plan hash.
- An intent is `decided` only with an approval on record for its text. `cg.py approve` refuses it while a section has nothing written under it, a fact has no source, or a decision has no recommended answer or no answer from the human. A cell that only stands for "not yet", such as `open`, "pending" or "TBD", is no answer. A plan's open questions are held in the same way.
- To an intent or a plan, `cg.py approve` records a plain yes. It refuses a hedged or conditional reply, and says what to ask next (`grilling.md`).
- `cg.py tier` names an action that cannot be undone as a stop each time, in work on an approved plan too. Those actions are the list `CANNOT_BE_UNDONE` in `cg.py`, which `tier` gives as the meaning of `irreversible`: deleting or overwriting data or a file that no commit or copy holds; a merge or a push into main or into another shared branch that is not the working branch; a tag or a release; publishing a package, a dataset, a report, a site or an announcement; an email or a message to people, a comment on another project's tracker included; rewriting shared git history; changing access or credentials; a transfer or a rename of the repository; reading a dataset that no data rule and no data register of the plan clears; changing a database or a store outside the project, other than this project's own issues, labels, comments and ClickUp tasks and dates; a push that cg.py check-push fails on. `cg.py evidence` records no check past a stop until `cg.py approve <work report> --stop` holds the human's plain yes to it.
- To a work report whose final report waits, `cg.py approve` records the one reply word for word, with the human's name, the time and a digest of the decisions list, and reads it part by part, as `cg.py route` reads findings: a plain yes alone confirms every decision and lets every action that cannot be undone go ahead, except the read below; "confirm all" confirms the decisions only; a part such as `A1 yes` or `A2 no` decides one action by name, and an action that no part names waits; a part such as `D3: take the second option` changes a decision. It refuses a reply such as "sounds good", a question, or a part that says more than its items and its decision, and records nothing.
- `cg.py validate` refuses a plan before its yes while its contract leaves the predictions unfilled; "none: this work reports no number" fills it, and a plan approved before the part existed keeps the rules of its yes. For work on a plan with predictions, `validate --strict` names a prediction or a verifier of the conformance record that the final report leaves out.
- `cg.py approve` refuses the reply to a final report while a verifier of sign-off has given no verdict; INCONCLUSIVE with its note is a verdict. `cg.py route --stage sign-off` refuses the coordinator's accept or drop of a flag of `ownership`, and `validate --strict` names one that the final report does not cite. A reply that confirms the decisions list of completed work with no proposed amendment sets the plan `completed`, and a later fix sets it back.
- No reply to the final report opens a data file the data register does not clear. The final report names that read with its file, its classification and the coding agent, with P12's warning, and only the human's decision recorded with `cg.py approve --reads` opens it.
- Every decision record has a `decided-by` field naming a person.
- The brief contains all five sections.
