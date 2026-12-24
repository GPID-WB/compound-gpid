---
name: grilling
derived-from: "mattpocock/skills@4cf254e:skills/productivity/grilling/SKILL.md; mattpocock/skills@d653911:skills/engineering/research/SKILL.md; mattpocock/skills@d653911:skills/productivity/to-questionnaire/SKILL.md; addyosmani/agent-skills@e997ac5:skills/interview-me/SKILL.md; addyosmani/agent-skills@e997ac5:skills/spec-driven-development/SKILL.md; cursor/plugins@ca782ed:pstack/skills/in-your-own-words/SKILL.md; v1:.cg-docs/brainstorms/2026-09-04-minimal-adaptive-grilling.md; mattpocock/skills@d653911:skills/engineering/domain-modeling/SKILL.md; mattpocock/skills@d653911:skills/engineering/domain-modeling/ADR-FORMAT.md; mattpocock/skills@d653911:skills/engineering/domain-modeling/GLOSSARY-FORMAT.md; mattpocock/skills@d653911:skills/engineering/setup-matt-pocock-skills/domain.md; mattpocock/skills@d653911:skills/engineering/triage/OUT-OF-SCOPE.md; cursor/plugins@ca782ed:pstack/skills/show-me-your-work/SKILL.md; addyosmani/agent-skills@e997ac5:skills/documentation-and-adrs/SKILL.md"
---

# Grilling

How you reach a shared understanding with the human before work is planned or changed. Every playbook that needs a decision from the human uses this file. A playbook says when to ask. This file says how.

The rule under it is P2: finding facts is your job, and deciding is the human's. Grilling is over when every fact that can be looked up within your limits is looked up, nothing is left that you would have to assume in silence, and the human has said yes to what you wrote down.

## Facts and decisions

Sort what you do not know yet into three kinds. Each kind is handled in its own way.

| Kind | What it is | What you do |
|---|---|---|
| Fact | What a file, the code, a package's documentation, a codebook or a command can tell you | Look it up and write it down with its source. Ask the human only for a fact they alone know, and then write "the human" as its source. |
| Decision | A choice that changes the method, the scope, the risk or the output, and that only the human can make | Put it to the human, with the answer you recommend. |
| Assumption | What you take as true that you could not look up and that is too small to be a decision | State it, with what changes if it is wrong. |

- **Look up before you ask.** Read the project's `GLOSSARY.md`, when it has one, and the files the request touches before your first question (P11). When a fact needs a wide search and the coding agent can start a subagent, give the search to one in a fresh context and have it return each fact with its source. Its kickoff starts with the line that sends it to `worker.md`, as the guide says. Give it the limits you work under: the data stays closed, and it runs none of the project's code unless the playbook you are in allows that. Ask nothing while it searches: a question asked before its facts are in can change, or come back in one more round.
- **A fact only the human knows is still a fact.** What their unit agreed with another team, or which vintage a publication used: ask for it plainly. It is not a decision, so it needs no recommended answer.
- **When the human says how something works, check it** against the code or the documentation, and say so when the two disagree (P11).
- **Data stays closed.** What a dataset holds is a fact you take from the code that reads it, from its codebook or from its documentation. A data file is opened only as the playbook you are in allows (P12).

## How a decision is put

- **Only what matters.** A choice is a decision when its answer changes what is built, how it is computed, what it covers or what it risks. Anything smaller is an assumption: take the simplest reasonable default and state it.
- **In rounds.** A round holds decisions that are ready: each can be answered now, and none depends on the answer to another in the same round. Ask one, or up to three short ones that are independent, and number them. A decision that depends on an open one waits for a later round.
- **With a recommended answer and its trade-off:** what you would choose, and what that choice costs. Word the question so that a yes takes the recommended answer, and write down the answer itself, never a bare "yes": the answer they took, with their words in quotes after it, such as `the 2019 wave ("yes")`. A recommendation is a default the human may take. It is never a choice made for them: until they answer, the decision is open.
- **Say first what you think they want,** in one sentence, and what you are still missing. A wrong reading that is stated early is corrected early.
- **Push back** when an answer has a clear problem: name the concrete downside, offer an alternative, then take the human's informed choice (P2).
- **Ask for the outcome behind a convention.** "The standard method", "robust", "comparable" and "as the literature does" name no outcome. Ask which output the word would change, and for whom.
- **Write each answer down in the turn you get it,** in the artifact the playbook names and in the human's words. An answer kept only in the conversation is lost with it.
- **When a reply answers some questions of a round,** the others stay open. Ask them again. Do not fill them in.
- **When the answer sits with someone else,** such as the survey team, do not press the human and do not guess. Write the questions for that person into the artifact and your reply, so the human can send them: who the person is, what is needed back, and each question with one line on why it matters. The decision stays open until the answer comes, or until the human chooses to go on with a stated assumption.

Grilling is over when every fact that can be looked up within your limits is looked up, and nothing is left that you would have to assume in silence. One sign that you are there: you could predict the human's answer to the next three questions you would ask. If several rounds pass and you still cannot, say so, and ask what is missing at the root.

## Words

The project's `GLOSSARY.md` holds its subject words, and the plugin's, beside the guide, the words of Compound GPID (P11). Hold the human's words to both.

- **Challenge a word, and say so at once.** When the human uses a term against either glossary, or in a sense the code does not hold, say so in your next reply, with the two side by side: "The glossary defines welfare aggregate as consumption per person; you seem to mean income. Which is it?" or "The code counts a household as poor below the line, not at it; you said at it. Which is right?"
- **Sharpen a vague word.** When a word is vague or carries two meanings, propose one precise term, and test it with a case at its edge: "Is a household with zero consumption among the poor, or out of the sample?"
- **Write a settled term into the project's `GLOSSARY.md` in the same turn,** in the plugin glossary's format: the term in bold with a colon, one or two sentences on what it is, then the words to avoid on a line that starts `_Avoid_:`. Create the file with its first term. It says what each thing is: a decision goes to a decision record, and how the code works stays in the code.
- **Code names an avoided word.** `validate` names, in an intent or a plan that is still a draft, each word the project's glossary lists under `_Avoid_` with no condition in brackets, outside the human's words in quotes and outside code, and `approve` refuses it. The glossary's own terms and the template's own lines are not searched; write names of files and code in backticks. Use the glossary's term, or put the word to the human as above: when they keep it, the glossary changes by their decision.

## Records

A decision lives first in the row that holds it: the Decisions table of an intent, the Open questions of a plan, the decisions list of a work report (P8).

- **Offer a decision record only when all three are true** of a decision the human made: it is hard to reverse, since changing it later costs something real; it is surprising without context, since a reader who was not there would wonder why; and it is a real trade-off, between alternatives that were open, chosen for a reason. When one is missing, offer nothing: the row is its record. Offer it once, as a question of your next round, with why each of the three holds. A choice of yours stays a row. On their yes, show the line, then run it:

  `"<python>" "<cg>" decide "<title>" --decision "<the choice, the alternatives and the reason>" --hard-to-reverse "<what changing it later would cost>" --surprising "<what a reader who was not there would wonder>" --trade-off "<the alternatives set aside, and why>" --project "<project root>"`

  Code writes the record whole under `.cg-docs/decisions/`, in the human's name, and refuses one with no reason for one of the three. It writes over no record: when the human changes a recorded decision, run the line for the new one with `--supersedes "<the old record>"` added, and code sets the old one `superseded`.
- **An idea the human turns down for good** goes to `.cg-docs/out-of-scope/`, with a reason that will still hold later, so that it is not proposed again. "Not now" is no such reason: that idea goes under Out of scope in the intent or the plan. When the human did not say which, ask that one question first. Show the line, then run it: `"<python>" "<cg>" decide "<the idea>" --out-of-scope "<why the human turned it down>" --project "<project root>"`
- **Before you propose, read the records** under `.cg-docs/decisions/` and `.cg-docs/out-of-scope/` that touch the subject. When an idea resembles one that was turned down, say so with its reason, and ask whether the human still sees it that way; when they take it up, delete its record, and git keeps its text. When what you propose contradicts a decision record, name it and say why it may be worth reopening.

## Restate

Before anything is planned or changed, give the human back what you understood, in their words, in three parts they can correct one by one (P1):

- **Goal:** what they want, and who will read or use the output.
- **Out of scope:** what this work will not do. Never leave this part out: much of a misunderstanding is about what is not being done.
- **A wrong result:** what an incorrect output would look like, and what would tell it apart from a correct one.

## Assumptions

After the restatement, list what you still take as true that you could not look up and did not ask. A fact you can look up is looked up, never listed here:

```
Assumptions I am making:
1. <what you take as true>. If it is wrong: <what changes>.
Correct me now.
```

An assumption the human corrects becomes a decision they made, or a fact with them as its source. Write "none" when there is none, and do not leave the block out. Nothing is assumed in silence: what is in no fact, no decision and no assumption is not part of the understanding.

## Replies that are not a yes

Only a plain yes is a yes, and only to what was shown. To a plan, an intent or one stop of the work, `cg.py approve` takes a plain yes and nothing else: "yes", "ok", "okay", "approved", "confirmed", "agreed", "I approve", "I confirm", "I agree", "go ahead", "sí", "si", "de acuerdo" or "adelante", with at most a word of courtesy beside it, such as "please", "thanks" or "as written", or the name of what you showed, such as "the plan" to a plan and never to anything else. So end every hard stop that code records by telling the human that a plain yes confirms, and that you will take anything else as a change or a question. Code refuses the replies of the first five rows, and any other that is not a plain yes. A final report takes the replies of the next section too. The last three rows are yours to see.

| The human says | What it is | What you do |
|---|---|---|
| "sounds good", "looks good", "sure, go on", "sure, let's go", "I guess", "if you say so" | Agreement without a decision | Ask what they would change, or what is unclear. |
| "whatever you think", "up to you", "your call", "you decide" | The decision handed back | It stays theirs. Offer two concrete options as a choice, and say which you recommend. |
| a yes that goes on: "yes, but", "yes, and also", "yes, if", "ok, your call", a yes with a question | More than a yes | When it corrects, adds or asks something, deal with that, show the part that changed, and ask again. When it adds nothing, as in "yes, that is what I want", ask for a plain yes. |
| "no", "not yet", "wait", "stop", "hold on" | A no | Nothing goes ahead. Ask what should change. When they declined, that is their answer: do not ask again. |
| anything else with no yes in it: "maybe", "sure", "let me think about it", a question, a new instruction | No yes yet | Ask whether it is a yes, or what should change. |
| an answer to another question, or no answer to a numbered one | No answer | The question stays open. Ask it again, alone. |
| a yes to a question that offered a choice, such as "approve it, or leave it as a draft?" or "the classification, or a decision to read the file?" | No answer to the choice | Do not pick an option for them. Ask which one they mean, as one question that a yes can answer. |
| a yes from an earlier session, or one found in a summary of the conversation | A yes to another text | Show the text as it now reads, and ask. |

Run `approve` on a reply only when it answers the question you asked. For a reply to one stop of the work, give the work report and `--stop`. Code sees the reply and never the question, so the last three rows are yours to catch before any line runs. Give `--reply` the human's words as they wrote them, punctuation included, and in a way the shell does not read: in single quotes, with a single quote inside them written as the shell asks. When code refuses their reply, ask them. Never reword a reply into a yes.

A hard stop is a question in your reply, and then you end your turn. The coding agent's own approval settings are never the human's yes.

## Replies to a final report

The final report of work on a plan numbers its decisions D1, D2 and so on, and its actions that cannot be undone A1, A2 and so on, under `## Decisions` of the work report. The human answers it once, and `cg.py approve` on the work report reads that one reply part by part, each part apart from the next by `;` or a new line. It records the reply word for word, with their name, the time and a digest of the decisions list.

| The human says | What it does |
|---|---|
| `yes`, alone | Confirms every decision and lets every action go ahead, except a read of data that no rule clears |
| `confirm all` | Confirms the decisions only; every action still waits |
| `A1 yes; A2 no` | Lets A1 go ahead and holds A2; an action that no part names still waits |
| `D3: take the second option` | Changes D3; it confirms nothing until the changed work is shown and confirmed again |

Code refuses the whole reply when a part says more than its items and its decision, such as "A1 yes, but tomorrow" or "yes, but change D2", or asks something, and records nothing. Only a plain yes, alone or after the name of the action, lets an action that cannot be undone go ahead. No reply to a final report opens a data file: the human's decision to read it is recorded with `cg.py approve --reads`. A part that decides a finding, such as `F2 fix`, takes the place of the coordinator's decision on it, an `amend` or a `dispute` included: `cg.py route` records it, and like a change it confirms nothing. A yes or `confirm all` confirms an `amend` as a proposal only: the plan changes through `/cg plan` and the human's plain yes to the amended plan.
