"""The check of the columns of the survey: python checks/inputs.py"""
import csv
import sys

with open("data/survey.csv", newline="", encoding="utf-8") as handle:
    header = next(csv.reader(handle))
sys.exit(0 if header == ["hhid", "region", "welfare", "weight"] else 1)
