# Poverty brief

## Asked

Add the headcount ratio of the whole survey and the table by region to the poverty brief, as the plan says.

## Risk

No fact was a yes: the plan names each number, nothing is deleted, no dependency is added, every choice is in the plan, and each slice ends in a check.

## Changed

| File | What changed and why |
|---|---|
| pipeline.py | the headcount ratio of the whole survey and the table by region, with the names of the regions |
| checks/headcount.py | the check of the headcount ratio |
| checks/table.py | the check of the table by region |
| checks/missing.py | the check that a household with no weight stops the run |
| README.md | how to run the brief, and what each output holds |
| GLOSSARY.md | the words of the brief |

## Checks

| Check | What a failure of it would show, and what it does not look at |
|---|---|
| C1 | a headcount ratio that is no share; it does not look at its value |
| C2 | a region with no row; it does not look at the shares |
| C3 | a household with no weight that passes; it does not look at a household with no welfare |

## Evidence

Code records each run of a check: its command, its exit code, its verdict, a digest of what it printed and the commit. `cg.py evidence` with this file as `--report` lists the records. They hold digests and counts and never data, and this file holds no data either.

## Not checked

The headcount ratio against a source of its own: the plan names none.

## Noticed but not touching

Nothing.
