"""Routing evals (#238, slice S18, check C28): which playbook a request typed after /cg opens, and which skill a request
belongs to, held by code with no model.

derived-from: addyosmani/agent-skills@57d90c8:evals/README.md; addyosmani/agent-skills@57d90c8:scripts/run-evals.js

Two parts, each a table in routing.json:
- Playbooks. The rule: the first word after /cg that the guide's table of section 2 names in backticks decides the
  playbook; a bare /cg opens status; any other request is quick work. Code holds the rest: `cg.py status --guide
  --playbook <name>` names the playbook, before setup only setup or understand, and work with no approved plan quick
  work. The guide's table and the playbooks folder are held in step with it.
- Skills. The rule, the source's tier 2 ("Trigger & routing"), ported to Python: each description, ours (packs/*/*/SKILL.md)
  and the made-up ones of skills often installed beside them, is a stemmed list of its words, the name's words twice,
  weighted by how few descriptions hold each (TF-IDF); a request belongs to the description nearest it by cosine. Each
  request's skill must come first, strictly; so no description of ours claims a request that belongs to another skill,
  and the guide, whose description says it runs only on /cg, claims no ordinary request. No two descriptions are 75
  percent alike or more (the source's error level).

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

HUB = Path(__file__).resolve().parents[2]
CORE = HUB / "packs" / "core" / "cg"
TABLE = json.loads((Path(__file__).resolve().parent / "routing.json").read_text(encoding="utf-8"))

# The source's tiny text pipeline: its stop words, its light stemmer, its aliases and its short terms, with "cg" added,
# the name of our guide, which is two letters long.
STOP = set("a an and any are as at be before by for from in into is it its my need needs of on or our so that the "
           "them this to use want we when with you your help me i".split())
ALIASES = {"doc": "document", "docs": "document", "config": "configuration", "configs": "configuration",
           "auth": "authenticate", "authentication": "authenticate", "repo": "repository", "repos": "repository",
           "dep": "dependency", "deps": "dependency"}
SHORT = {"ui", "ux", "ci", "cd", "pr", "db", "qa", "cg"}
COLLISION = 0.75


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

@pytest.mark.parametrize("request_", TABLE["requests"], ids=lambda r: r["skill"])
def test_each_request_belongs_to_its_skill_and_no_description_of_ours_claims_another_skills_request(request_):
    ours, skills = descriptions()
    assert request_["skill"] in skills, request_
    (best, first), (second, runner_up) = ranking(request_["text"], skills)[:2]
    claimed = "a description of ours claims a request of another skill: " if first in ours and request_["skill"] not in \
        ours else ""
    assert first == request_["skill"] and best > second, f"{claimed}{request_['text']!r} goes to {first} ({best:.3f}), " \
        f"then {runner_up} ({second:.3f})"


def test_every_skill_of_ours_and_every_made_up_one_has_a_request_and_no_two_descriptions_collide():
    """The source asks for requests that route to each skill; here one at least for each. And its collision check: two
    descriptions alike at 75 percent or more would split the requests of one between the two."""
    ours, skills = descriptions()
    assert {r["skill"] for r in TABLE["requests"]} == set(skills)
    found, _ = vectors(skills)
    names = sorted(found)
    alike = [(a, b, round(cosine(found[a], found[b]), 2)) for i, a in enumerate(names) for b in names[i + 1:]
             if cosine(found[a], found[b]) >= COLLISION]
    assert not alike, alike


def test_the_rule_fails_on_a_description_that_claims_too_much():
    """The rule can fail: a guide whose description claims any request, not only /cg, takes the request of the
    brainstorming skill installed beside it."""
    ours, skills = descriptions()
    greedy = {**skills, "cg": "The Compound GPID guide. Use for any request on a project, such as an idea to think "
                              "through before any code is written."}
    request_ = next(r for r in TABLE["requests"] if r["skill"] == "brainstorming")
    assert ranking(request_["text"], skills)[0][1] == "brainstorming"
    assert ranking(request_["text"], greedy)[0][1] == "cg"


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


def rule(text, set_up):
    """The rule of the table: the first word after /cg that the guide names; a bare /cg is status; anything else is quick
    work, and so is `work` while no plan is approved, as the guide's row says (no row of routing.json has one). Before
    setup, status opens setup for each but understand, which opens before it."""
    first = (text.split()[1:] or [""])[0]
    asked = guide_rows().get(first, "status" if text.strip() == "/cg" else "quick")
    asked = "quick" if asked == "work" else asked
    return asked if set_up or asked in ("understand", "help") else "setup"


@pytest.mark.parametrize("row", TABLE["playbooks"], ids=lambda r: f"{r['text'][:24]} {'set up' if r['set up'] else 'new'}")
def test_a_request_after_cg_opens_the_playbook_code_names(row, tmp_path):
    """Each request of the table opens its playbook by the rule, and code names that playbook: `cg.py status --guide`,
    with --playbook for the word the guide's table names, prints it, in a project set up or not, with no plan approved."""
    project = tmp_path / "p"
    project.mkdir()
    subprocess.run(["git", "init", "-q", str(project)], check=True, capture_output=True)
    if row["set up"]:
        (project / ".cg-docs").mkdir()
        (project / ".cg-docs" / "config.json").write_text('{"packs": ["core"]}', encoding="utf-8")
    assert rule(row["text"], row["set up"]) == row["playbook"], row
    first = (row["text"].split()[1:] or [""])[0]
    asked = guide_rows().get(first, "status" if row["text"].strip() == "/cg" else None)
    if asked == "help":
        return  # the guide's section Help, which runs no playbook
    done = subprocess.run([sys.executable, str(CORE / "scripts" / "cg.py"), "status", "--guide", *(
        ["--playbook", asked] if asked else []), "--project", str(project)], capture_output=True, text=True)
    opened = re.search(r"^playbook: (.+)$", done.stdout, re.M)
    assert opened and Path(opened.group(1)).name == f"{row['playbook']}.md", done.stdout + done.stderr
    assert Path(opened.group(1)).is_file()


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
