---
type: plan
schema: 2
title: "{title}"
date: {date}
status: draft
intent: {intent}
---

# {heading}

The human approves this plan as it reads below. `cg.py approve` records their reply against this text, so a later change is an amendment, a dated line under `## Amendments`, and needs a new approval.

## Contract

### Goal

<what will be true when the work is done, in terms someone can measure>

### Out of scope

<what this work will not do, and what is deferred>

### Requirements

| ID | Requirement |
|---|---|
| R1 | <one thing the work must do> |

### Checks

Every requirement has a check, and every check can fail. A Command cell holds one command, written in full, in one pair of backticks: code runs it as it stands, and its exit code is the check's. The exit code of a pipe or of `;` is the last command's.

| ID | Requirement | Command | Fails when |
|---|---|---|---|
| C1 | R1 | <the command, as it will be run, in one pair of backticks> | <the outcome that means the requirement is not met> |

What no check would catch: <what could still be wrong while every check passes, or "nothing known">

### Predictions

What the human expects of each number this work reports that would surprise them, in their words, given before they approve the plan. The final report sets each one beside its result. When the work reports no number, one line in place of the table says "none: this work reports no number".

| ID | Number | What the human expects | What result would change their decision |
|---|---|---|---|
| E1 | <a number the work reports that would surprise the human> | <what they expect of it, in their words: a sign, a range, or "no expectation"> | <the result that would change their decision> |

### Boundaries

- Always: <what the agent does without asking>. When options compete: <the rules for choosing between options, in order, such as correctness before speed>. The choices expected: <the choices you expect the work to make, which it makes by those rules and records>
- Ask first: <only the actions that cannot be undone, and the decisions this plan leaves to the human by name>
- Never: <what the agent does not do in this work>

## Data register

| Dataset | Classification | Source | Version | Owner | Permitted use |
|---|---|---|---|---|---|
| <path of a dataset the work reads or produces, or "none"> | <its classification, as recorded: the level on the `data` line of status> | <where it comes from; for a proposal, see plan step 5> | <its version or date> | <who owns it, or not stated> | <what the work may do with it> |

Shape of the data: <for each dataset, the unit of observation, the key and the columns that matter; for each estimate, the unit of observation, the weights and the population it covers; or "no dataset">

## Slices

| Slice | What it delivers | Files | Checks | By code or by judgement |
|---|---|---|---|---|
| S1 | <a small piece that ends in a check> | <the files it may touch> | C1 | <by code, with the tool that does it; or by judgement> |

## Open questions

What only the human can decide inside this plan, each put to them with a recommended answer. The answer is theirs, in their words. Where an answer is still to come, its place in the plan names the question's ID in brackets. A plan that asks nothing has one row that says "none" in each cell.

| ID | About | Question | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|---|
| Q1 | <the part of the plan it is about: a check ID, a boundary or a dataset> | <one choice inside the plan that only the human can make> | <the answer you recommend, and what it costs> | <the human's answer, in their words; "open" until they give it> |
