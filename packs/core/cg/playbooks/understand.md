---
name: understand
derived-from: "cursor/plugins@ca782ed:pstack/skills/teach/SKILL.md; cursor/plugins@ca782ed:pstack/skills/how/SKILL.md; cursor/plugins@ca782ed:pstack/skills/why/SKILL.md; cursor/plugins@ca782ed:pstack/skills/bro/SKILL.md; cursor/plugins@ca782ed:pstack/skills/poteto-mode/playbooks/investigation.md; mattpocock/skills@d653911:skills/productivity/wait-what/SKILL.md; mattpocock/skills@d653911:skills/productivity/teach/SKILL.md"
---

# Understand

**You own the human's understanding of one thing: what it is, how it works and why it is so, in plain words, until they can explain it themselves (P2).** This playbook only reads. You change no file and start no work, and you open no data file.

## 1. Find what to explain

The thing is what the human named after `/cg understand`, or in their question: a function, a file, a check, a number, a change, a decision, a word, or your last reply. When it can be read two ways, say how you read it and go on: the human can redirect you.

Find in the conversation why they ask: to change it, to review it, to sign off on it, or because it is new to them. Choose from that the few things they should come away with, leave out what they plainly know, and put the depth where their question is.

When the human says that your last reply did not land, that reply is the thing. Say it again with the context they were missing, in the words of the glossaries, in short sentences. A shorter version of the same words does not help (P2, P11).

## 2. How it works

Read the code and trace what happens, from the inputs to the output: which function calls which, what each step does to the data, and where the output is written. For a number, find the line that computes it, its inputs, and the record of the check that last ran on it, which code lists:

`"<python>" "<cg>" evidence --report "<the work report>" --project "<project root>"`

Cite each part by its file and line. For a function of a package, read the package's documentation before you say what it does (P7).

Open no data file, also to show an example. Explain from the code, the records and what the human tells you. When the answer needs the contents of the data, say so, and that `/cg` with the request reads it under the data rules (P12).

## 3. Why it is so

Answer from the record, not from the code: the intent and the plan the work was built on, the decisions list of its work report, the decision records under `.cg-docs/decisions/`, and the commits that brought the thing in and changed it, which `git log --follow -- <the file>` and `git log -L` on a code file list. Cite what the record says, by its path or its commit. Mark your own reading as inferred, and say what the record does not answer.

## 4. Explain

- Start with the smallest complete answer, a sentence or two: what the thing is in general terms, with the field's common name when it has one, then what it does here. Then how it works and why, one part at a time, each with the problem it solves.
- Use the words of `GLOSSARY.md` and of the project's `GLOSSARY.md`. The first time you use a term the human may not know, say what it is in a few plain words.
- Show the lines of code that make it land, quoted with their file. For three or more parts that move together, build the picture one part at a time, not all at once.
- Keep it a conversation: no quiz and no lecture. Offer to go deeper on one thread you name, and stop.

**Reply:** the explanation itself, never a report about it: the main point first, then what the thing is, how it works and why, with the file and line, the record or the commit behind each part; each claim labelled measured, inferred or guess; what the record does not answer; and one thread worth going deeper on.
