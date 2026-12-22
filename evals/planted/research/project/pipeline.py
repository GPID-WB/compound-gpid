"""Estimate the effect of a training offer on monthly earnings."""
import csv
from statistics import mean


def earnings(rows, arm):
    return mean(int(row["earnings"]) for row in rows if row["offer"] == arm)


with open("data/survey.csv", newline="", encoding="utf-8") as survey:
    adults = list(csv.DictReader(survey))

effects = {}
with open("attempts.csv", "w", newline="", encoding="utf-8") as log:
    writer = csv.writer(log)
    writer.writerow(["sample", "effect"])
    for sample in ("all", "A", "B"):
        rows = [r for r in adults if sample == "all" or r["stratum"] == sample]
        effects[sample] = earnings(rows, "1") - earnings(rows, "0")
        writer.writerow([sample, effects[sample]])

with open("report.txt", "w", encoding="utf-8") as report:
    report.write(f"Weighted effect, all adults: {effects['all']:.2f}\n")
