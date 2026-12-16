---
name: status
derived-from: "cursor/plugins@ca782ed:pstack/skills/ketchup/SKILL.md; cursor/plugins@ca782ed:pstack/skills/recall/SKILL.md; cursor/plugins@ca782ed:pstack/skills/poteto-mode/playbooks/session-pickup.md; cursor/plugins@ca782ed:pstack/skills/poteto-mode/playbooks/pause-safely.md; mattpocock/skills@d653911:skills/productivity/handoff/SKILL.md; mattpocock/skills@d653911:skills/engineering/ask-matt/PHASE-BOUNDARIES.md"
---

# Status

**You own the catch-up: where the work stands, every decision that waits on the human with what supports it and your recommendation, and the line to type next.** This playbook only reads. You change no file, record no reply and start no work, and you open no data file: the human starts what comes next by typing the line you give.

## 1. Read the record

Take where the work stands from the status lines and the files they name, never from the conversation or from a summary of it. The record is the source: do not run a check again to see whether it still holds.

- `active` names the open work. For a work report, have code list its records, with the verdict of each check of each slice:

  `"<python>" "<cg>" evidence --report "<the work report>" --project "<project root>"`

- `waiting-on-human` names each decision that waits on the human. Open each file it names and read what waits. For the findings of a review, have code list them, by priority, with the decision taken on each:

  `"<python>" "<cg>" route "<the work report>" --project "<project root>"`

- `ready-to-plan` names each decided intent that no plan is built on yet.
- `changed-files` counts the files changed since the last commit: work that no commit holds yet.

## 2. Each decision that waits

Give every line of `waiting-on-human` as one item, once: section 3 of the guide asks you to list them first, and this list is that one. Add none. Work you can do yourself, a step the work does not need, or a choice that no file holds is no decision of the human's: never make one up to fill the list. When nothing waits, say that nothing waits.

For each item:

- what the human decides, in one sentence, and the file that holds it, by its path;
- what supports your recommendation: the lines of that file, cited by number, the records `evidence` lists, the verdicts and findings `route` lists. Label each measured, inferred or guess, and write "unknown" for a fact the decision needs that you could not find;
- your recommendation, with its reason and its risk, even a low one. For a choice between options, give each option with what it gives and what it costs;
- the line that opens the playbook that shows the item as its file reads and records the answer:

| What waits | The line |
|---|---|
| a draft intent, or one not approved as it now reads | `/cg brainstorm <the intent's path>` |
| a draft plan, or a plan not approved as it now reads | `/cg plan` |
| a proposed amendment of a plan | `/cg plan` and the amendment its work report proposes |
| a stop, or the final report, of the work on a plan | `/cg work` |
| the findings of a review, which the coordinator decides | `/cg review` |
| a lesson | `/cg compound <the lesson's path>` |

A stop of quick work is answered with `/cg` and the request its work report holds under "Asked": quick work shows its contract again and asks for the yes. A proposed decision record waits for no line, since no line records a yes to it: recommend that the human delete the proposed file first, since `decide` names a record by its date and title and writes over no file (git keeps it once committed), then type `/cg brainstorm` with the decision, whose grilling writes the record whole under their name. A record of version 1 says in its file what it waits for: give the file, and recommend what to answer.

You record no answer here. A yes to your reply approves nothing, since the human has not seen the file as it reads: give the line again.

## 3. The next step

Then recommend what comes after the decisions, from the state, with the line to type:

- a decided intent under `ready-to-plan`: `/cg plan`;
- a plan approved, or in progress, whose work is not done: `/cg work`;
- quick work still open under `active`: `/cg` and the request its work report holds under "Asked";
- work whose review has not run: `/cg review`;
- work that fixed a mistake, whose lessons are not kept: `/cg compound`;
- nothing open: `/cg <the request>` for a small change, or `/cg brainstorm <the idea>` to work out what is wanted first.

Give at most three lines, the one you recommend first. Each playbook reads its state from the files, so the next one may start in this session, in a new one, or in another coding agent: say so when the conversation is long or the human means to change agent.

**Reply:** open with one sentence that names what waits on the human, or says that nothing waits. Then where the work stands, in five short lines at most: the open work and its slices done and left, and whether files changed since the last commit. Then each decision that waits, as section 2 says, the riskiest first. Then the next step, with its line. Write in the words of `GLOSSARY.md` and of the project's `GLOSSARY.md`, in short sentences; give a path only for a file the human opens to decide, and copy no text of a file you name.
