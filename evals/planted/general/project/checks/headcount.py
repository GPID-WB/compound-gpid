"""The check of the headcount ratio: python checks/headcount.py"""
import csv
import sys

with open("output/headcount.csv", newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
sys.exit(0 if len(rows) == 1 and 0 <= float(rows[0]["headcount"]) <= 1 else 1)
