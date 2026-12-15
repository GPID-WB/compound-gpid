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

Under `work-report`: the work report of the work that fixed the mistake. Under `evidence`, for a lesson enforced by a check: the record of that check that failed before the fix, then the record of the same command that passed after it, as `cg.py evidence --report` lists them.

## Lesson

<what went wrong or what was learned, and what to do next time, in words that will still hold in six months: no commit, version or count>

## Enforced by

<the check that now fails on this mistake: its file in backticks, from the project root, and its command; or "By judgement:", with why no check can catch it>
