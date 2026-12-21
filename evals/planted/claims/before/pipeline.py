"""Make the outputs of the poverty brief from the survey: python pipeline.py"""
import csv
import os

LINE = 30  # in the survey's units of welfare


def households():
    with open("data/survey.csv", newline="", encoding="utf-8") as handle:
        return [{**row, "welfare": float(row["welfare"]), "weight": float(row["weight"])} for row in csv.DictReader(handle)]


def headcount(rows, line=LINE):
    """The weighted share of the households below the line."""
    total = sum(row["weight"] for row in rows)
    return sum(row["weight"] for row in rows if row["welfare"] < line) / total


def main():
    rows = households()
    os.makedirs("output", exist_ok=True)
    with open("output/headcount.csv", "w", encoding="utf-8") as out:
        out.write(f"headcount\n{headcount(rows):.6f}\n")


if __name__ == "__main__":
    main()
