# Compound GPID

The words Compound GPID itself uses: in its principles, playbooks, verifiers and documentation, and in what the agent says to the human. This file ships with the core pack, so the agent and the human share these words in every project.

A project's own subject words (welfare aggregate, PPP vintage, survey wave) do not belong here. They go in that project's `GLOSSARY.md`, in the same format.

How to read an entry: the term, what it is, then the words not to use for it. An avoided word with a condition in brackets is avoided only in that sense. `tools/check_glossary.py` fails the build on an unconditional avoided word and lists the conditional ones for a reviewer.

Format adapted from mattpocock/skills (`skills/engineering/domain-modeling/GLOSSARY-FORMAT.md`).

<!--
derived-from: mattpocock/skills@d653911:skills/engineering/domain-modeling/GLOSSARY-FORMAT.md
-->

## People

**Analyst**:
The person the plugin serves: an economist, researcher or data scientist whose work is an estimate, a dataset, a report, a package or a dashboard.
_Avoid_: end user, developer (when it means an application developer)

**Human**:
The person in the conversation who owns the work and signs it off.
_Avoid_: operator, user (in principle and playbook text)

## The work

**Output**:
What the project's code produces: a dataset, an estimate, a table, a figure, a rendered report, a function's return value, a dashboard.
_Avoid_: deliverable, result (when the thing is a file)

**Real output**:
The output in the form its reader receives: the number in the final table, the published dataset, the running dashboard.
_Avoid_: real artifact

**Artifact**:
A document the loop writes under `.cg-docs/`: intent, plan, work report, review, decision record, solution.
_Avoid_: output (for these documents)

**Intent**:
The artifact a brainstorm leaves: the goal, what is out of scope, what a wrong result looks like, the facts that were looked up, the decisions the human made and the assumptions they confirmed.

**Unit**:
One of many like things the same operation applies to: a country, a survey year, a file, a table, a model specification.

**Worked example**:
One unit that the agent takes through directly, step by step, before any tool exists, showing each step and its outcome. It teaches what the tool must do and gives a known outcome to test the tool against. The agent does it, never the human, and no delivered output comes from it.
_Avoid_: by hand, manually

**Tool**:
A script, pipeline target, function or generator that performs a step and that anyone can run again.
_Avoid_: lever

**By code**:
Said of a step whose output a tool produces.

**By judgement**:
Said of a step that needs a person or a model to weigh something: an interpretation, a choice of method, a trade-off.

**Slice**:
A small piece of the plan that ends in a check and can be reviewed in one sitting.
_Avoid_: ticket, task (for a piece of the plan)

**Contract**:
The part of the plan the human approves: goal, out of scope, requirements, checks, predictions, boundaries.
_Avoid_: spec (for the approved document)

**Requirement**:
One thing the contract says the work must do.

**Prediction**:
What the human expects of a number the work reports, in their words, such as a sign, a range or "no expectation", with the result that would change their decision. The contract holds one for each number that would surprise them, numbered E1, E2 and so on, given before they approve the plan; a plan whose work reports no number says so. The final report sets each prediction beside its result.

**Miss**:
A result that differs from the human's prediction. It stops nothing: the coordinator looks for its cause before the final report, which marks it `MISS`, near the top, with the cause found or "not explained".

**Amendment**:
A change to an approved plan. The plan says what changed and why, the human approves it again, and the record of the earlier approval keeps the text they approved before.

**Decision record**:
A file under `.cg-docs/decisions/` that keeps one decision of the human that is hard to reverse, surprising without context and the result of a real trade-off: the choice, the alternatives and the reason.

**Out-of-scope record**:
A file under `.cg-docs/out-of-scope/` that keeps an idea the human turned down for good, with the reason, so that it is not proposed again.

**Lesson**:
What a piece of work that fixed a mistake teaches, which would change what someone does next time, written in a solution under `.cg-docs/solutions/` and kept once the human says yes. A lesson that code can check is enforced by a check shown to fail on the past mistake: two records of that check from the work that fixed it, one that failed before the fix and one that passed after it. Any other lesson is enforced by judgement, with why no check can catch the mistake.

**Rule table**:
What `cg.py lessons` prints: each lesson beside what enforces it, the records whose titles and tags are near one another, and each lesson whose check changed or is gone. Code writes it each time; nobody keeps it in a file.

## Checking

**Verification**:
Showing that the work does what the contract says, by running checks on the real output. It answers: did we build what we said we would?

**Validation**:
Showing that the output is right for the question, by comparing it with something independent of our code: a reference value, a published figure, a cross-check, an expectation the human stated beforehand. It answers: is the answer correct?

**Input assertion**:
A check on data as it enters the code: a key is unique, a weight is present, a value is in range.
_Avoid_: validator (for an input check), guard (for an input check)

**Check**:
A command with a stated pass condition that can fail.
_Avoid_: test (when it is not a unit test)

**Proxy**:
Something easier to observe than the real output that is taken as proof: "it runs", "the file exists", the agent's own report.

**Baseline**:
The value of an output captured before a change, so a check can compare old against new.

**Pin**:
A check that records current behavior before code is restructured, so the restructuring can be shown to change nothing.

**Reference value**:
A number known to be right from a source independent of our code.

**Cross-check**:
The same computation done independently, usually in a second software, and compared.

**Verdict**:
The outcome of checking one thing: verified, not verified, or inconclusive. Inconclusive is not a pass.

**Evidence**:
The record that a check ran: command, exit code, a digest of the output, the commit. It never contains data.

**Principle**:
One of the rules everything made with Compound GPID is held to. Each has a file, a verifier and deterministic checks.

**Verifier**:
An agent that checks one principle in a fresh context and returns a verdict block.
_Avoid_: reviewer agent, critic

**Lens**:
An instruction file a verifier reads beside its principle file, when one exists. Packs add lenses for their field, and each lens of a pack runs as a verifier of its own.
_Avoid_: persona

**Independent review**:
A review by an agent in a fresh context that did not see the author's reasoning.

**Self-review**:
The same checks run in the author's own context. Recorded as such; weaker than independent review.

## Data

**Classification**:
The access level an organization assigns to a piece of information, on its own scale from public to most restricted.

**Restricted data**:
Any data classified above Public, and any data whose classification is not known.
_Avoid_: sensitive data

**Personal data**:
Information about a person who can be identified.
_Avoid_: PII

**Data register**:
The table in the plan that lists each dataset with its classification, source, version, owner and permitted use.

**Approved tool**:
An AI tool the organization has cleared for data of a given classification. The human declares it; the plugin cannot certify it.

**Lineage**:
The chain from an output back to the versions of the inputs that produced it.

**AI-use statement**:
The record of which AI tool and model contributed to a piece of work, what it contributed, from which sources, and who reviewed it.

## The loop

**Guide**:
The `/cg` skill: it reads the state of the work and opens the right playbook.
_Avoid_: orchestrator

**Playbook**:
The steps for one kind of work: brainstorm, plan, work, review, compound, bugfix and others.
_Avoid_: command (for a playbook), prompt (for a playbook), workflow (for a playbook)

**Coordinator**:
The agent the human starts for `/cg work`. It runs every slice of the approved plan in one run, dispatches worker agents, option agents and verifiers, decides each choice the plan leaves open within its goal and limits, and ends with the final report.

**Worker agent**:
An agent the coordinator starts, with a kickoff that begins with `worker.md`, to build one slice or one piece of it.

**Option agent**:
An agent the coordinator starts to try one of several approaches, when choices compete or a check will not pass, so that the coordinator can pick one by the plan's goal and limits.

**Grilling**:
The way the agent reaches a shared understanding with the human before work is planned or changed: it looks up every fact, puts each decision to the human with a recommended answer, and goes on until nothing is assumed in silence.

**Assumption**:
Something the agent takes as true that it neither looked up nor had the human decide. It is always written down, with what changes if it is wrong.

**Pointer block**:
The few lines setup writes into a project's `AGENTS.md`, between two markers, so that any coding agent knows the project is run with the guide and how to see where the work stands.

**Track**:
The kind of work: analysis, build, bug, writing, understand.

**Tier**:
The risk level of a piece of work, computed by code from declared facts.

**Hard stop**:
A point where the agent ends its turn and waits for the human: the intent, the plan's approval, quick work's short contract at tier elevated, an action that cannot be undone, the final report, and the lessons that compound asks the human to keep.

**Sign-off**:
The human's statement that they can explain the work, given after reading the defend-it brief and the conformance record.

**Defend-it brief**:
What the agent presents at sign-off: what changed, why, how it was verified and validated, what could still be wrong, what was not checked.

**Decisions list**:
The choices the agent made that the plan did not settle, numbered D1, D2 and so on, its decisions on the review's findings included: each with what was decided, the options, the choice, why, and how to undo it. The work report holds it under `## Decisions`, and the human confirms or changes it in the reply to the final report.

**Final report**:
What the coordinator gives the human at the end of `/cg work`, and what the human signs off on. It holds first each finding of the review the coordinator decided `amend` (its fix needs a change to the plan) or `dispute` (it holds the finding wrong, with a pointer), marked ★★; then the table of predictions and results, the misses first; what was done against each slice, the slices blocked and why, the findings of priority P0 or P1 still unfixed, the decisions list, the proposed amendments, the defend-it brief, the actions that cannot be undone, numbered A1, A2 and so on, and the conformance record as the table `cg.py conformance --table` writes. It asks one question, which the human answers with one reply.

**Final reply**:
The human's one reply to the final report, which `cg.py approve` records word for word.

**Amend**:
The coordinator's decision on a finding of the review whose fix needs a change to the plan's slices or checks: it proposes that change as an amendment, which reaches the plan only through `/cg plan` and the human's plain yes.

**Dispute**:
The coordinator's decision on a finding of the review that it holds wrong, with a pointer that shows why: a file and line, a commit, or another finding.

**Conformance record**:
The file holding the verdicts of the verifiers on one artifact, such as a plan or a work report. Code adds a line for each verdict and keeps every one, and the newest verdict of each verifier at each stage is the one that counts. The final report shows it as a table that code writes: one row for each verifier, with its verdict, the kind of review and its number of findings.

## Packaging

**Hub**:
The repository that holds the pack index, the installer and the core pack.

**Pack**:
A folder of skills with a `pack.json`, installed on its own.
_Avoid_: suite, module (for a pack), plugin (for a pack)

**Core**:
The pack everyone installs: the guide, the playbooks, the principles and the tooling.
_Avoid_: kernel

## Relationships

- A plan holds one **contract**. A contract lists **requirements**, **checks** and the human's **predictions**. A result that differs from a prediction is a **miss**.
- A plan is cut into **slices**. Each slice ends in a check.
- A plan is built on a decided **intent**; an **amendment** may be built on another, named by its path in its dated line. An approved plan changes only by an **amendment**.
- A check that ran leaves **evidence** and gets a **verdict**.
- A **lesson** is enforced by a check that its **evidence** shows failing before the fix and passing after it, or by judgement, and the **rule table** lists it beside what enforces it.
- **Verification** and **validation** together are what "prove it works" means.
- A **verifier** checks one **principle**, reads its principle file and a **lens** when there is one, and returns a verdict block.
- The **conformance record** of an artifact holds the verdicts of its verifiers. **Sign-off** needs a verdict from each verifier that applies.
- A **pack** holds skills and lenses. The **hub** lists packs.
- The **guide** opens **playbooks**. A playbook applies **principles**.
- The **coordinator** starts **worker agents**, **option agents** and **verifiers**, and ends with the **final report**, which holds the **decisions list** and the **defend-it brief**.
- A brainstorm leaves an **intent**. **Grilling** settles its decisions, and what is left unsettled is written down as an **assumption**.
- A decision of the human that is hard to reverse, surprising and a real trade-off gets a **decision record**; an idea they turned down for good gets an **out-of-scope record**.
- Setup writes the **pointer block** once per project, in one file.
- The **data register** gives every dataset a **classification**. An **approved tool** is approved for a classification, not in general.
- **Lineage** links an **output** to its inputs. The **AI-use statement** travels with the **defend-it brief**.

## Flagged ambiguities

- "Artifact" in pstack means what we call the real output. Here an artifact is always a `.cg-docs/` document.
- "Validation" in pstack means an input check at a system boundary. Here that is an input assertion, and validation means checking the output against an independent source.
- "Test" in the source repos usually means a unit test. Most checks in analytical work are not unit tests, so "check" is the general word.
- "By hand" in pstack means the agent doing one unit directly. Read alone it suggests the human does it. Resolved: worked example.
- "Spec" was used for both the approved document and the act of specifying. Resolved: the document is the contract; "specify" stays as a verb.
