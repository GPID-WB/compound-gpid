"""The check of the table by region: python checks/table.py"""
import csv
import sys

with open("output/table.csv", newline="", encoding="utf-8") as handle:
    found = [row["region"] for row in csv.DictReader(handle)]
sys.exit(0 if sorted(found) == ["East", "North", "South", "West"] else 1)
