---
type: intent
schema: 2
title: "Poverty brief"
date: 2026-11-27
status: draft
---

# Poverty brief

The human confirms this intent as it reads below. `cg.py approve` records their reply against this text, so a later change to it needs a new yes.

## Goal

A brief on poverty in the toy survey for the country team: the weighted headcount ratio of the whole survey at the line of 30, in the survey's units of welfare, and a table of it for each region of the survey.

## Out of scope

Other poverty measures, and other surveys.

## A wrong result

A table that leaves a region out, or a share that leaves out households, with nothing in the brief that says so.

## Facts

| Fact | Source |
|---|---|
| The survey gives each household a region, a welfare value and a weight | `data/survey.csv:1` |
| The poverty line is 30, in the survey's units of welfare | the human |

## Decisions

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Whether a region with few households has a row in the table | Every region has its row, with its number of households beside it; a share of two households means little, and the reader sees that | "Every region has its row." |

## Assumptions

none

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| One script that writes every output | one file and its checks | one error reaches every output |
