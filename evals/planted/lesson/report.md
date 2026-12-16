# Poverty brief

## Asked

A household with no weight was read as a weight of 0, so the headcount left it out and said nothing. Make a household with no weight stop the run with an error that names it, with a check that fails while it does not.

Restatement: `household()` in pipeline.py raises an error on a missing weight, and `checks/weights.py` fails while it does not.

## Risk

No fact was a yes: nothing is deleted, no dependency is added, and the change ends in a check.

## Changed

| File | What changed and why |
|---|---|
| pipeline.py | a household with no weight stops the run with an error that names it |
| checks/weights.py | the check that fails while a household with no weight passes |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| `python checks/weights.py` | a household with no weight that does not stop the run; it does not look at the headcount ratio |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

## Not checked

The other columns of the survey.

## Noticed but not touching

Nothing.
