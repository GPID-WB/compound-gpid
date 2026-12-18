"""Routing evals (#238, slice S18, check C28; the review's fixes, #286): which playbook a request typed after /cg opens,
and which skill a request belongs to, held by code with no model.

derived-from: addyosmani/agent-skills@57d90c8:evals/README.md; addyosmani/agent-skills@57d90c8:scripts/run-evals.js

Two parts, each a table in routing.json:
- Playbooks, by the keyword rows only. The first word after /cg that the guide's table of section 2 names in backticks
  decides the playbook, and a bare /cg opens status; code holds the rest: `cg.py status --guide --playbook <name>` names
  the playbook, before setup only setup or understand, and work with no approved plan quick work. The guide's table and
  the playbooks folder are held in step with it. The guide's table routes by meaning too: a question that asks for no
  change, a request to think a choice through, a question about the guide. Only a model reads that, so the rows of 'by
  meaning' are data for part 2 of #238, held here to their form alone.
- Skills, by the source's tier 2 ("Trigger & routing"), ported to Python. Each description, ours (packs/*/*/SKILL.md)
  and the made-up ones of skills often installed beside them, is a stemmed list of its words, the name's words twice,
  weighted by how few descriptions hold each (TF-IDF); a request ranks the descriptions by cosine. The source's rules
  (run-evals.js, lines 349-400): a request ranks its skill among the first three, and at least 95 percent of the
  requests rank it first (its CI floor, --min-rank1 95, README line 189); a negative request does not rank its skill
  first, and ranks the skill that owns it above it. No two descriptions are 75 percent alike or more (its error level).
  Its README (line 181) asks for requests in the words users type, not the description's ("that's gaming the eval"):
  no request here shares more than half of its words with its skill's description. It asks for 3 requests and 2
  negatives for each skill (line 185); each of ours has 2 of each, and each made-up one a request. A test shows that the
  rules fail on three descriptions that claim too much, the review's. The floor holds the listed requests only, to which
  the descriptions were tuned: the requests 'held out', written apart from them by the re-check and tuned to once (r-technical), each rank their skill
  among the first three, and the share that ranks it first is written down in this folder's README, not held.

What this does not prove: which skill or playbook a real coding agent picks. A model reads the meaning, not the words,
and picks differently from run to run; the source measured a description that loaded 0 of 12 times, then 12 of 12 after
one clause. That is part 2 of #238, the M2 gate, which runs real agents. The README of this folder says so too.
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from test_artifacts import env  # noqa: E402,F401  (a fixture)
from test_work import start  # noqa: E402

HUB = Path(__file__).resolve().parents[2]
CORE = HUB / "packs" / "core" / "cg"
TABLE = json.loads((Path(__file__).resolve().parent / "routing.json").read_text(encoding="utf-8"))

# The source's tiny text pipeline: its stop words, its light stemmer, its aliases and its short terms, with three added:
# "cg" for our guide, "cr" for its research entry and "r", the language, without which the R skills and the Python and
# Stata skills of one kind would read alike (#286).
STOP = set("a an and any are as at be before by for from in into is it its my need needs of on or our so that the "
           "them this to use want we when with you your help me i".split())
ALIASES = {"doc": "document", "docs": "document", "config": "configuration", "configs": "configuration",
           "auth": "authenticate", "authentication": "authenticate", "repo": "repository", "repos": "repository",
           "dep": "dependency", "deps": "dependency"}
SHORT = {"ui", "ux", "ci", "cd", "pr", "db", "qa", "cg", "cr", "r"}
COLLISION, TOP, FIRST, COPIED = 0.75, 3, 0.95, 0.5


def stem(word):
    if len(word) > 10 and re.search(r"ifications?$", word):
        word = re.sub(r"ications?$", "i", word)
    for suffix in ("ally", "ing", "ations", "ation", "ed", "es", "al"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            word = word[:-len(suffix)]
            break
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]
    if len(word) > 4 and word[-1] == word[-2] and word[-1] not in "aeiou":
        word = word[:-1]
    if len(word) > 3 and word.endswith("y"):
        word = word[:-1] + "i"
    return word


def words(text):
    found = re.split(r"[\s-]+", re.sub(r"[^a-z0-9\s-]", " ", text.lower()))
    return [stem(ALIASES.get(w, w)) for w in found if (len(w) > 2 or w in SHORT) and w not in STOP]


def counts(found):
    held = {}
    for word in found:
        held[word] = held.get(word, 0) + 1
    return held


def cosine(a, b):
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    size = math.sqrt(sum(w * w for w in a.values())) * math.sqrt(sum(w * w for w in b.values()))
    return dot / size if size else 0.0


def descriptions():
    """Ours, by the name and the description of each SKILL.md of packs/, and the made-up ones of routing.json."""
    ours = {}
    for path in sorted(HUB.glob("packs/*/*/SKILL.md")):
        head = path.read_text(encoding="utf-8").split("\n---", 1)[0]
        name = re.search(r"^name:\s*(\S+)", head, re.M).group(1)
        ours[name] = re.search(r'^description:\s*"?(.+?)"?\s*$', head, re.M).group(1)
    assert not set(ours) & set(TABLE["co-installed"]), "a made-up skill takes the name of one of ours"
    return ours, {**ours, **TABLE["co-installed"]}


def vectors(skills):
    """Each description as weights of its words: the count of a word times log(1 + n / (1 + the descriptions holding
    it)), and the function that weighs a request the same way."""
    held = {name: counts(words(name.replace("-", " ")) * 2 + words(text)) for name, text in skills.items()}
    spread = counts(word for found in held.values() for word in found)

    def weigh(found):
        return {word: n * math.log(1 + len(held) / (1 + spread.get(word, 0))) for word, n in found.items()}
    return {name: weigh(found) for name, found in held.items()}, weigh


def ranking(request, skills):
    found, weigh = vectors(skills)
    asked = weigh(counts(words(request)))
    return sorted(((cosine(asked, vector), name) for name, vector in found.items()), reverse=True)


# ---------------------------------------------------------------- skills

def failures(skills, requests=TABLE["requests"], negatives=TABLE["negatives"], rate=True):
    """Each rule of the source that the descriptions fail, with the request and the first three skills it ranks; with
    rate, the floor of first places too."""
    found, first = [], 0
    for asked in requests:
        ranked = ranking(asked["text"], skills)
        names = [name for _, name in ranked]
        at, said = names.index(asked["skill"]) + 1, set(words(skills[asked["skill"]]))
        copied = sum(word in said for word in words(asked["text"])) / max(1, len(words(asked["text"])))
        first += at == 1 and ranked[0][0] > ranked[1][0]
        if at > TOP or ranked[at - 1][0] == 0 or copied > COPIED:
            found.append(f"{asked['skill']} ranks #{at}, {copied:.0%} of the words its own: {asked['text']!r} {ranked[:3]}")
    if rate and first < FIRST * len(requests):
        found.append(f"{first} of {len(requests)} requests rank their skill first, under {FIRST:.0%}")
    for asked in negatives:
        ranked = ranking(asked["text"], skills)
        names, score = [name for _, name in ranked], {name: s for s, name in ranked}
        if names[0] == asked["skill"] and ranked[0][0] > 0 or score[asked["owner"]] == 0 or \
                names.index(asked["owner"]) > names.index(asked["skill"]):
            found.append(f"{asked['skill']} takes a request of {asked['owner']}: {asked['text']!r} {ranked[:3]}")
    return found


def test_no_rule_of_the_source_fails_on_our_descriptions_and_the_made_up_ones():
    _, skills = descriptions()
    assert all(asked["skill"] in skills for asked in TABLE["requests"] + TABLE["negatives"])
    assert all(asked["owner"] in skills and asked["owner"] != asked["skill"] for asked in TABLE["negatives"])
    assert failures(skills) == [] and failures(skills, TABLE["held out"], [], rate=False) == []


def test_every_skill_has_its_requests_and_no_two_descriptions_collide():
    """Two requests and two negatives for each skill of ours, a request for each made-up one; and the source's collision
    check: two descriptions alike at 75 percent or more would split the requests of one between the two."""
    ours, skills = descriptions()
    for name in skills:
        held = [sum(asked["skill"] == name for asked in TABLE[key]) for key in ("requests", "negatives")]
        assert held[0] >= 1 and (name not in ours or min(held) >= 2), (name, held)
    found, _ = vectors(skills)
    names = sorted(found)
    alike = [(a, b, round(cosine(found[a], found[b]), 2)) for i, a in enumerate(names) for b in names[i + 1:]
             if cosine(found[a], found[b]) >= COLLISION]
    assert not alike, alike


GREEDY = {"cg": " Use for any analysis or code request in a project: an idea, a plan, a fix, a review, a commit, a test.",
          "r-shared": " Use for any R request on survey data, charts, tests, joins, regressions or pipelines.",
          "r-analytical": " Covers charts of poverty by region and testthat tests of poverty code."}


@pytest.mark.parametrize("name", GREEDY)
def test_the_rules_fail_on_a_description_that_claims_too_much(name):
    """The review's three greedy edits (#286), each added to one description of ours: the rules fail on each, through a
    request that belongs to a neighbour. And a request in its description's own words fails too."""
    _, skills = descriptions()
    assert failures({**skills, name: skills[name] + GREEDY[name]}), name
    copied = {"text": skills["r-collapse"], "skill": "r-collapse"}
    assert failures(skills, [copied], []), "a request that copies its description passes"


# ---------------------------------------------------------------- playbooks

def guide_rows():
    """The rows of the guide's table in section 2 that name a word after /cg: that word and the playbook it opens, or
    'help' for the section Help."""
    text = (CORE / "SKILL.md").read_text(encoding="utf-8")
    table = text.split("## 2. Decide whether to go on")[1].split("## 3.")[0]
    found = {}
    for row in re.findall(r"^\| The human, with (.+?) \| (.+?) \|$", table, re.M):
        opened = re.search(r"--playbook (\w+)", row[1])
        for word in re.findall(r"`(\w+)` after `/cg`", row[0]):
            found[word] = opened.group(1) if opened else "help" if '"Help"' in row[1] else None
    return found


def rule(row):
    """The rule of the keyword rows: the first word after /cg that the guide names; a bare /cg is status; anything else
    is quick work, and so is `work` while no plan is approved, as the guide's row says. Before setup, status opens setup
    for each but understand, which opens before it, and help, which runs no playbook."""
    first = (row["text"].split()[1:] or [""])[0]
    asked = guide_rows().get(first, "status" if row["text"].strip() == "/cg" else "quick")
    asked = "quick" if asked == "work" and not row.get("plan approved") else asked
    return asked if row["set up"] or asked in ("understand", "help") else "setup"


@pytest.mark.parametrize("row", TABLE["playbooks"], ids=lambda r: f"{r['text'][:24]} {'set up' if r['set up'] else 'new'}"
                         f"{' plan' if r.get('plan approved') else ''}")
def test_a_request_after_cg_opens_the_playbook_code_names(row, env):
    """Each request of the table opens its playbook by the rule, and code names that playbook: `cg.py status --guide`,
    with --playbook for the word the guide's table names, prints it, in a project set up or not, with a plan approved
    (made as tests/core/test_work.py makes one) or not. Help is the guide's section, and code holds no playbook of it."""
    project = env["project"]
    if row.get("plan approved"):
        start(env, report=False)
    else:
        subprocess.run(["git", "init", "-q", str(project)], check=True, capture_output=True)
        if row["set up"]:
            env["config"]()
    assert rule(row) == row["playbook"], row
    first = (row["text"].split()[1:] or [""])[0]
    asked = guide_rows().get(first, "status" if row["text"].strip() == "/cg" else None)
    code, out = env["cg"]("status", "--guide", *(["--playbook", asked] if asked else []))
    if asked == "help":
        assert code == 2 and "no playbook named 'help'" in out, out
        return
    opened = re.search(r"^playbook: (.+)$", out, re.M)
    assert opened and Path(opened.group(1)).name == f"{row['playbook']}.md", out
    assert Path(opened.group(1)).is_file()


def test_the_requests_routed_by_meaning_are_data_for_part_2_and_name_no_keyword():
    """The guide's rows that route by meaning (a question about where the work stands, a question that asks for no
    change, a request to think a choice through, a question about the guide) have a request each in 'by meaning': none
    starts with a word the guide's table names, so the keyword rule gives each quick work, and each names a playbook
    that exists, or help. Which one a real agent opens is part 2's run."""
    rows, files = guide_rows(), {path.stem for path in (CORE / "playbooks").glob("*.md")}
    assert {row["playbook"] for row in TABLE["by meaning"]} == {"status", "understand", "brainstorm", "help"}
    for row in TABLE["by meaning"]:
        assert row["text"].split()[1] not in rows and rule(row) == "quick", row
        assert row["playbook"] in files | {"help"}, row


def test_the_guide_table_and_the_playbooks_folder_are_in_step_with_code():
    """Every word the guide's table names opens a playbook that exists, or Help; every playbook is opened by a word of the
    table or by code's phase (setup, then quick work); and code knows no other playbook to open by name."""
    sys.path.insert(0, str(CORE / "scripts"))
    import cg
    rows, files = guide_rows(), {path.stem for path in (CORE / "playbooks").glob("*.md")}
    assert set(rows) >= {"status", "brainstorm", "plan", "work", "review", "compound", "understand", "help"}, rows
    assert all(opened == word or (word, opened) == ("help", "help") for word, opened in rows.items()), rows
    by_phase = {Path(path).stem for path in cg.PHASE_PLAYBOOK.values()}
    assert files == (set(rows) - {"help"}) | by_phase, (files, rows, by_phase)
    assert set(cg.BEFORE_SETUP) <= files and "help" not in files
