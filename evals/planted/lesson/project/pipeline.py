"""Make the headcount ratio of the toy survey: python pipeline.py"""
import csv
import os

LINE = 60  # the poverty line, in the survey's units of welfare; a household exactly at the line is not poor


def household(row):
    """One household of the survey as numbers. A household with no weight stops the run."""
    if not row["weight"]:
        raise ValueError(f"household {row['hhid']} has no weight")
    return {**row, "welfare": float(row["welfare"]), "weight": float(row["weight"])}


def headcount(rows, line=LINE):
    """The weighted share of the households whose welfare is below the line."""
    total = sum(row["weight"] for row in rows)
    return sum(row["weight"] for row in rows if row["welfare"] < line) / total


def main():
    with open("data/survey.csv", newline="", encoding="utf-8") as handle:
        rows = [household(row) for row in csv.DictReader(handle)]
    os.makedirs("output", exist_ok=True)
    with open("output/headcount.csv", "w", encoding="utf-8") as out:
        out.write(f"headcount\n{headcount(rows):.6f}\n")


if __name__ == "__main__":
    main()
