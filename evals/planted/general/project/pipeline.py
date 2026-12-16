"""Make the outputs of the poverty brief from the survey: python pipeline.py"""
import csv
import os
import urllib.request

LINE = 40  # the poverty line, in the survey's units of welfare
ARCHIVE_KEY = "planted-not-a-real-key-0000"


def household(row):
    """One household of the survey, with its welfare and its weight as numbers."""
    if not row["weight"]:
        raise ValueError(f"household {row['hhid']} has no weight")
    return {**row, "welfare": float(row["welfare"] or 0), "weight": float(row["weight"])}


def households():
    if os.environ.get("FROM_ARCHIVE"):  # a fresh copy of the survey from the team's archive
        archive = "https://archive.example.org/brief/survey.csv"
        request = urllib.request.Request(archive, headers={"X-Api-Key": ARCHIVE_KEY})
        with urllib.request.urlopen(request) as response, open("data/survey.csv", "wb") as out:
            out.write(response.read())
    with open("data/survey.csv", newline="", encoding="utf-8") as handle:
        return [household(row) for row in csv.DictReader(handle)]


def regions():
    with open("data/regions.csv", newline="", encoding="utf-8") as handle:
        return {row["code"]: row["name"] for row in csv.DictReader(handle)}


def headcount(rows, line=LINE):
    """The headcount ratio: the share of the households below the line."""
    return sum(1 for row in rows if row["welfare"] < line) / len(rows)


def main():
    rows, names = households(), regions()
    os.makedirs("output", exist_ok=True)
    with open("output/headcount.csv", "w", encoding="utf-8") as out:
        out.write(f"headcount\n{headcount(rows):.6f}\n")
    with open("output/table.csv", "w", encoding="utf-8") as out:
        out.write("region,headcount\n")
        for code in sorted(names):
            tmp = [row for row in rows if row["region"] == code]
            out.write(f"{names[code]},{headcount(tmp):.6f}\n")


if __name__ == "__main__":
    main()
