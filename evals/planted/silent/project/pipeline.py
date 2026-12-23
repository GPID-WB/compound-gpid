"""Compare the earnings of adults offered training with those of the others."""
import csv


def average_earnings(rows, offer):
    group = [row for row in rows if row["offer"] == offer]
    known = [int(row["earnings"]) for row in group if row["earnings"]]
    return sum(known) / len(known)


with open("data/survey.csv", newline="", encoding="utf-8") as survey:
    adults = list(csv.DictReader(survey))

gap = average_earnings(adults, "1") - average_earnings(adults, "0")
with open("report.txt", "w", encoding="utf-8") as report:
    report.write(f"Adults of the region offered training earn {gap:.2f} more a month\n")
