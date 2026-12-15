---
type: solution
schema: 2
title: "{title}"
date: {date}
status: draft
tags: []
work-report:
evidence: []
---

# {heading}

<Under `work-report`: the path of the work report of the work that fixed the mistake. Under `evidence`, for a lesson enforced by a check: the record of that check that failed before the fix, then the record of the same command that passed after it, each by its path from the project root: the folder under `.cg-docs/evidence/` named as the work report, then the name that `cg.py evidence --report` lists. Then delete this paragraph.>

## Lesson

<what went wrong or what was learned, and what to do next time, in words that will still hold in six months: no commit, version or count>

## Enforced by

<the check that now fails on this mistake: its file in backticks, from the project root, and its command; or "By judgement:", with why no check can catch it>
