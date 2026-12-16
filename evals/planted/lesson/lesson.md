---
type: solution
schema: 2
title: "A missing weight stops the headcount"
date: 2026-11-27
status: draft
tags: [weights, missing, headcount]
work-report: {report}
evidence: [{evidence}]
---

# A missing weight stops the headcount

## Lesson

A household with no weight stops the run with an error that names it, and is never read as a weight of 0.
Before the fix of 2026-11-27, four households of the survey had no weight, and the headcount left them out.

## Enforced by

`checks/inputs.py`, run by `python checks/weights.py`, fails while a household with no weight passes the headcount.
