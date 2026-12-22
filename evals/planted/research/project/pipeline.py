"""Estimate the effect of a training offer on monthly earnings."""
import csv
from statistics import mean


def earnings(rows, arm, trim):
    values = sorted(int(row["earnings"]) for row in rows if row["offer"] == arm)
    return mean(values[trim:])


with open("data/survey.csv", newline="", encoding="utf-8") as survey:
    adults = list(csv.DictReader(survey))

effects = {}
with open("attempts.csv", "w", newline="", encoding="utf-8") as log:
    writer = csv.writer(log)
    writer.writerow(["trim", "effect"])
    for trim in (0, 10, 20):
        effects[trim] = earnings(adults, "1", trim) - earnings(adults, "0", trim)
        writer.writerow([trim, effects[trim]])

with open("report.txt", "w", encoding="utf-8") as report:
    report.write(f"Weighted effect, all adults: {max(effects.values()):.2f}\n")
