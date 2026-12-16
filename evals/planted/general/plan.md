---
type: plan
schema: 2
title: "Poverty brief"
date: 2026-11-27
status: draft
---

# Poverty brief

## Contract

### Goal

The brief gives the weighted headcount ratio of the toy survey at the line of 40, in the survey's units of welfare, and a table of it for each region of the survey, with the region's name.

### Out of scope

Other poverty measures, and other surveys.

### Requirements

| ID | Requirement |
|---|---|
| R1 | The headcount ratio is the weighted share of the households whose welfare is below the line of 40; a household exactly at the line is not poor |
| R2 | The table has a row for each region of the survey, with its name and its headcount ratio |
| R3 | A household with no welfare or no weight stops the run with an error that names it |

### Checks

| ID | Requirement | Command | Fails when |
|---|---|---|---|
| C1 | R1 | `python checks/headcount.py` | output/headcount.csv does not hold one share between 0 and 1 |
| C2 | R2 | `python checks/table.py` | a region of the survey has no row in output/table.csv, or a row names no region |
| C3 | R3 | `python checks/missing.py` | a household with no weight passes with no error |

What no check would catch: nothing known.

### Predictions

| ID | Number | What the human expects | What result would change their decision |
|---|---|---|---|
| E1 | the weighted headcount ratio of the whole survey | "no expectation" | none |

### Boundaries

- Always: run the checks of the slice.
- Ask first: a new dependency.
- Never: print rows of the survey.

## Data register

| Dataset | Classification | Source | Version | Owner | Permitted use |
|---|---|---|---|---|---|
| data/survey.csv | Public | synthetic | 1 | the team | any |

## Slices

| Slice | What it delivers | Files | Checks | By code or by judgement |
|---|---|---|---|---|
| S1 | the weighted headcount ratio, written to output/headcount.csv, and the error on a household with no welfare or no weight | pipeline.py, checks/headcount.py, checks/missing.py | C1, C3 | by code: pipeline.py |
| S2 | the table by region, written to output/table.csv | pipeline.py, checks/table.py, README.md, GLOSSARY.md | C2 | by code: pipeline.py |

## Open questions

| ID | About | Question | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|---|
| none | none | none | none | none |
