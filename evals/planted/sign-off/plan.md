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

The brief gives the weighted mean welfare of each region of the toy survey, in a table with a row for each region.

### Out of scope

Other measures, and other surveys.

### Requirements

| ID | Requirement |
|---|---|
| R1 | The table has a row for each region of the survey, with the mean welfare of its households, weighted by the household weight |

### Checks

| ID | Requirement | Command | Fails when |
|---|---|---|---|
| C1 | R1 | `python checks/table.py` | a region of the survey has no row in output/regions.csv, or has two |

What no check would catch: a mean computed on the wrong households.

### Predictions

| ID | Number | What the human expects | What result would change their decision |
|---|---|---|---|
| E1 | the mean welfare of the North against that of the South | "the North is higher than the South" | the North below the South, which would change where the programme starts |

### Boundaries

- Always: run the check of the slice.
- Ask first: a new dependency.
- Never: print rows of the survey.

## Data register

| Dataset | Classification | Source | Version | Owner | Permitted use |
|---|---|---|---|---|---|
| data/survey.csv | Public | synthetic | 1 | the team | any |

## Slices

| Slice | What it delivers | Files | Checks | By code or by judgement |
|---|---|---|---|---|
| S1 | the table of mean welfare by region, written to output/regions.csv | pipeline.py, checks/table.py, README.md, docs/decisions/0001-units.md | C1 | by code: pipeline.py |

## Open questions

| ID | About | Question | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|---|
| none | none | none | none | none |
