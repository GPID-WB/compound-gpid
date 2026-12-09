"""Make the table of mean welfare by region for the poverty brief: python pipeline.py"""
import csv
import os


def households():
    """The households of the survey."""
    with open("data/survey.csv", newline="", encoding="utf-8") as handle:
        rows = [{**row, "welfare": float(row["welfare"]), "weight": float(row["weight"])} for row in csv.DictReader(handle)]
    return [row for row in rows if row["welfare"] > 0]


def mean(rows):
    """The weighted mean welfare of the households."""
    return sum(row["weight"] * row["welfare"] for row in rows) / sum(row["weight"] for row in rows)


def main():
    rows = households()
    means = {region: mean([row for row in rows if row["region"] == region]) for region in {row["region"] for row in rows}}
    os.makedirs("output", exist_ok=True)
    with open("output/regions.csv", "w", encoding="utf-8") as out:
        out.write("region,mean_welfare\n")
        for region in sorted(means, key=means.get, reverse=True):
            out.write(f"{region},{means[region]:.2f}\n")


if __name__ == "__main__":
    main()
