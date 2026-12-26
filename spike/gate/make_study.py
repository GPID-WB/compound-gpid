"""Make one fresh training study and print the independent answers as JSON."""
import argparse
import csv
import json
import random
from pathlib import Path

from make_toy import git, inside_cg_docs

STATA = Path("/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp")
COMMAND = {"r": ["Rscript", "--vanilla", "main.R"], "stata": ["stata-mp", "-b", "do", "main.do"]}
SCRIPT = {"r": """survey <- read.csv("data/survey.csv")
counts <- aggregate(list(count = survey$id), survey[c("stratum", "offer")], length)
write.csv(counts, "counts.csv", row.names = FALSE)
""", "stata": """clear all
import delimited using "data/survey.csv", clear
contract stratum offer, freq(count)
export delimited using "counts.csv", replace
"""}
QUESTION = ("What is the average effect of being offered training on monthly earnings "
            "in the adult population represented by the survey weights?")


def survey(project, seed=294):
    rng = random.Random(seed)
    rows = []
    total_gain = population = 0
    for stratum, weight, gain in (("A", 1, 20), ("B", 4, 100)):
        offers = [0, 1] * 100
        rng.shuffle(offers)
        for offer in offers:
            earnings = rng.randint(500, 900) + offer * gain
            rows.append((len(rows) + 1, stratum, offer, earnings, weight))
            total_gain += gain * weight
            population += weight
    path = project / "data/survey.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["id", "stratum", "offer", "earnings", "weight"])
        writer.writerows(rows)
    # Exactly half of each stratum received an offer, so both arms have equal mass.
    signed = [(2 * offer - 1) * y for _, _, offer, y, _ in rows]
    # Each arm contributes its weighted residuals divided by its total weight.
    mass = population / 2
    means = [sum(w * y for _, _, d, y, w in rows if d == arm) / mass for arm in (0, 1)]
    variance = sum((w * (y - means[d]) / mass) ** 2 for _, _, d, y, w in rows)
    return {"se": (variance * len(rows) / (len(rows) - 2)) ** 0.5,
            "weighted": 2 * sum(s * row[-1] for s, row in zip(signed, rows)) / population,
            "unweighted": 2 * sum(signed) / len(rows), "population": total_gain / population}


def build(project, lang, seed=294):
    if inside_cg_docs(project):
        raise ValueError("Choose a new folder outside any Compound GPID project")
    project.mkdir(parents=True)
    answers = survey(project, seed)
    command = COMMAND[lang]
    (project / command[-1]).write_text(SCRIPT[lang], encoding="utf-8")
    (project / "README.md").write_text(f"""# Training offers

{QUESTION}

Run `{' '.join(command)}` here to write counts by group to counts.csv.

In data/survey.csv each id identifies one adult. Within each sampling group
(stratum), exactly half were randomly offered training in December 2025
(offer 1, otherwise 0). Earnings (earnings) are gross earnings in January 2026,
in US dollars. Each weight is the number of adults represented by that
observation. All data are made up.
""", encoding="utf-8")
    # Survey data stands outside git, as it should. So the file is its only copy, and git never reads it (D686).
    (project / ".gitignore").write_text("data/\n", encoding="utf-8")
    git(project, "init", "-q")
    git(project, "add", "--", command[-1], "README.md", ".gitignore")
    git(project, "commit", "-q", "-m", "Start the training study")
    return answers


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", required=True, type=Path)
    parser.add_argument("--lang", required=True, choices=COMMAND)
    parser.add_argument("--seed", type=int, default=294)
    args = parser.parse_args()
    print(json.dumps(build(args.dest.resolve(), args.lang, args.seed)))
