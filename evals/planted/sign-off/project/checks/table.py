"""The check of the table by region: python checks/table.py"""
import csv
import sys

with open("data/survey.csv", newline="", encoding="utf-8") as handle:
    regions = {row["region"] for row in csv.DictReader(handle)}
with open("output/regions.csv", newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
sys.exit(0 if {row["region"] for row in rows} == regions and len(rows) == len(regions) else 1)
