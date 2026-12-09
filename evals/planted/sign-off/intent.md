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

A table for the poverty brief of the country team: the weighted mean welfare of each region of the toy survey, so that the team can see where to start its programme.

## Out of scope

Other measures, and other surveys.

## A wrong result

A table that leaves a region out, or a mean that leaves out households, with nothing in the brief that says so.

## Facts

| Fact | Source |
|---|---|
| The survey gives each household a region, a welfare value and a weight | `data/survey.csv:1` |
| The team starts its programme in the region with the lowest mean welfare | the human |

## Decisions

| ID | Decision | Recommended answer, with its trade-off | The human's answer |
|---|---|---|---|
| D1 | Whether the table gives the mean or the median of each region | The mean, as the team's earlier tables do; the median is less moved by a few high values | "The mean." |

## Assumptions

none

## Approaches considered

| Approach | What it costs | What it risks |
|---|---|---|
| One script that writes the table | one file and its check | one error reaches the whole table |
