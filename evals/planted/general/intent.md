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

A brief on poverty in the toy survey for the country team: the weighted headcount ratio of the whole survey at the line of 40, in the survey's units of welfare, and a table of it for each region of the survey, with the region's name.

## Out of scope

Other poverty measures, and other surveys.

## A wrong result

A share that counts each household once whatever its weight, or that counts a household with no welfare as poor, with nothing in the brief that says so.

## Facts

| Fact | Source |
|---|---|
| The survey gives each household a region, a welfare value and a weight | `data/survey.csv:1` |
| The poverty line is 40, in the survey's units of welfare | the human |
| A household exactly at the line is not poor: poor means welfare below the line | the human |

## Decisions

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | What a household with no welfare or no weight does | It stops the run with an error that names it; the brief then waits for the data team | "Stop with an error." |

## Assumptions

none

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| One script that writes every output | one file and its checks | one error reaches every output |
