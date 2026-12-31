"""Checks for the installed research pack using made-up inputs only."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from test_install import agents, claude, env, snapshot  # noqa: F401 (env is a fixture)

HUB = Path(__file__).resolve().parents[2]
PACK = HUB / "packs" / "research"
REPORT = ".cg-docs/work-reports/2026-12-18-estimate.md"
LENSES = {
    "academic-writing", "econometric-reasoning", "identification-audit",
    "mathematical-verification", "measurement-integrity", "ml-methodology",
    "provenance-audit", "publication-output", "replication-package",
    "research-integrity", "specification-analysis",
}


def prepare_pack(env):
    shutil.copytree(PACK, env["hub"] / "packs" / "research")
    code, out = env["install"]("--packs", "core,research")
    assert code == 0 and "named like a version 1" not in out, out


def cg(env, project, *args, expected=0):
    project_args = ["--project", str(project)] if project else []
    done = subprocess.run(
        [sys.executable, str(agents(env) / "scripts" / "cg.py"), *args, *project_args],
        capture_output=True, text=True,
        env=dict(os.environ, HOME=str(env["home"]), USERPROFILE=str(env["home"])),
    )
    assert done.returncode == expected, done.stdout + done.stderr
    return done.stdout


def test_install_names_only_the_skills_it_did_not_write(env):
    prepare_pack(env)
    (agents(env, "cr-skill-research-eda") / "SKILL.md").write_text("mine", encoding="utf-8")
    agents(env, "cr-mine").mkdir()
    code, out = env["install"]("--remove-v1")
    named = set(re.findall(r"skills/([\w-]+): named like a version 1", out))
    assert code == 0 and named == {"cr-skill-research-eda", "cr-mine"}, out


def toy_project(env):
    project = env["root"] / "project"
    project.mkdir()
    git = ["git", "-C", str(project), "-c", "user.name=Research Test",
           "-c", "user.email=research-test", "-c", "commit.gpgsign=false"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "Initial state"], check=True)
    return project


def write_report(project, track):
    path = project / REPORT
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\ntitle: Estimate\nstatus: in-progress\n" + (f"track: {track}\n" if track else "")
        + "---\n\n# Estimate\n",
        encoding="utf-8",
    )


def test_doctor_distinguishes_installed_research_skills_from_version_one(env):
    prepare_pack(env)
    assert "named like version 1" not in cg(env, None, "doctor")
    project = toy_project(env)
    (project / ".cg-docs").mkdir()  # Mark the toy project even when it runs inside this repository.
    (project / ".claude/skills/cr-review").mkdir(parents=True)
    assert "folders named like version 1 skills (cr-review)" in cg(env, project, "doctor")
    (project / ".claude/skills/cr-skill-research-workflow").mkdir()
    out = cg(env, project, "doctor", expected=1)
    assert "(cr-review, cr-skill-research-workflow)" in out


def test_research_getting_started_uses_the_pilot_install_without_its_fixed_version_and_four_commands():
    page = (HUB / "docs/research/index.md").read_text(encoding="utf-8")
    pilot = (HUB / ".cg-docs/pilot/participant-guide.md").read_text(encoding="utf-8")
    assert len(page.split()) <= 450
    blocks = re.findall(r"```(?:powershell|bash)\n.*?\n```", pilot, re.S)
    assert len(blocks) == 3  # Windows, Windows without `py`, Mac
    for block in blocks:
        everyone, fixed = re.subn(r"(?m)^git .*checkout --detach .*\n", "", block)  # the pilot alone keeps one version
        assert fixed == ("git clone" in block) and everyone in page
    commands = re.search(r"```text\n(.*?)\n```", page, re.S).group(1).splitlines()
    assert len(commands) == 4 and commands[0] == "/cr" and commands[1].startswith("/cr brainstorm ")
    assert commands[1].endswith("?") and commands[2:] == ["/cr plan", "/cr work"]
    assert not re.search(r"/(?:cg|cr)-\w+|compound-gpid\.local\.md", page)


def test_the_site_leads_to_no_missing_page_and_to_one_description_of_research():
    """#252: the six version 1 research pages are gone, and nothing in the docs still leads to one."""
    docs = HUB / "docs"
    pages = {page["id"]: page["file"] for group in json.loads((docs / "navigation.json").read_text(encoding="utf-8"))
             ["groups"] for page in group["pages"]}
    assert [name for name in pages.values() if not (docs / name).is_file()] == []
    assert [name for name in pages.values() if name.startswith("research/")] == ["research/index.md", "research/first-study.md"]
    home = (docs / "index.html").read_text(encoding="utf-8")
    assert set(re.findall(r"#page=([\w-]+)", home)) <= set(pages)
    assert [str(path) for path in docs.rglob("*.md") for link in re.findall(r"\]\(([^)#:]*research/[\w-]+\.md)",
            path.read_text(encoding="utf-8")) if not (path.parent / link).is_file()] == []


def test_setup_proposes_research_pack_from_workspace_or_human_confirmation():
    setup = (HUB / "packs/core/cg/playbooks/setup.md").read_text(encoding="utf-8")
    explore = setup.split("## 1. Explore", 1)[1].split("## 2. Propose", 1)[0]
    assert re.search(r"\|.*`c-research/`.*human.*research work.*\| `research` \|", explore)


def test_guide_accepts_declared_alias_and_applies_track_playbook():
    guide = (HUB / "packs/core/cg/SKILL.md").read_text(encoding="utf-8")
    decide = guide.split("## 2. Decide", 1)[1].split("## 3. Follow status", 1)[0]
    follow = guide.split("## 3. Follow status", 1)[1].split("## Help", 1)[0]
    human = decide.split("**The human started you**", 1)[1].split("**You started yourself**", 1)[0]
    assert all(marker in human for marker in ("`alias`", "`tracks`", "`/`", "`$`", "`track: <name>`"))
    assert all(marker in follow for marker in (
        "`track: <name>`", "`pack.json`", "track's playbook", "brainstorm, plan or work report",
    ))


def test_cr_reads_the_guide_file_and_the_pointer_block_leaves_its_alias_to_the_guide():
    """Review of #240, R1: Claude Code hides a skill marked disable-model-invocation from the model (ADR 0001),
    so `cr` cannot load `cg` by name there; it reads the guide's file from the launcher's `cg` path. And a message
    with `/cr` is no plain request, so the pointer block does not send it down the path of the sentence on /cg."""
    entry = (PACK / "cr" / "SKILL.md").read_text(encoding="utf-8").split("\n---\n", 1)[1]
    assert "launcher.json" in entry and "`scripts/cg.py`" in entry and "by name" not in entry
    block = (HUB / "packs/core/cg/templates/pointer-block.md").read_text(encoding="utf-8")
    line = next(row for row in block.splitlines() if "would run this change" in row)
    assert line.index("holds neither `/cg` nor `$cg`") < line.index("track alias, such as `/cr`") < line.index(
        "in this order")


def test_the_guide_carries_the_track_of_the_record_the_work_continues():
    """Review of #240, R2 and Q1: after `/cr plan` the human types `/cg work`. The track comes from the plan that
    the work continues, not from status's `active` line, which a newer draft or a fresh report can take."""
    guide = (HUB / "packs/core/cg/SKILL.md").read_text(encoding="utf-8")
    step = next(row for row in guide.split("## 3. Follow status", 1)[1].splitlines() if "`track: <name>`" in row)
    assert "the work continues names a `track:` in its frontmatter" in step
    assert "`active` line may name other work" in step and "takes the track of the one it continues" in step
    overlay = (PACK / "cr/playbooks/research.md").read_text(encoding="utf-8")
    assert "new research brainstorms, plans and work reports" in overlay
    assert "next command, write it\nwith `/cr` (or `$cr`)" in overlay  # the live check: Codex had named /cg brainstorm


def test_identification_lens_keeps_version_1_priorities_for_staggered_timing_and_bandwidth():
    """Re-check of #240, Q2 and Q4: a decomposition does not lift the P0 for plain two-way fixed effects under
    staggered timing, and one bandwidth with bias-corrected intervals stays P1, as in version 1."""
    lens = " ".join((PACK / "cr/lenses/identification-audit.md").read_text(encoding="utf-8").split())
    assert "plain two-way fixed effects without an estimator that allows effects to differ" in lens
    assert "A decomposition shows which comparisons drive the estimate; it does not correct it." in lens
    assert "no further bandwidth checks, is incomplete sensitivity: P1" in lens
    assert "density or bandwidth check" not in lens
    skill = (PACK / "cr-skill-identification-strategies/SKILL.md").read_text(encoding="utf-8")
    assert "rdrobust(y, r, c = cutoff, fuzzy = d)" in skill and "fuzzy(d)" in skill
    # Re-check 2 of #240, S2 and S3: Stata's c() takes a number, and the skill rates bandwidth sensitivity as the lens
    assert "c(cutoff)" not in skill and "missing ones are P1, not P0" in skill
    # Re-check 3, T2: one cutoff for every Stata command, so the density test cannot check another one
    assert "local cut 0" in skill and "rddensity r, c(`cut')" in skill and "c(0)" not in skill
    rdd = skill.split("## 2. Regression Discontinuity Design", 1)[1].split("\n## ", 1)[0]
    stata = rdd.split("```stata\n", 1)[1].split("```", 1)[0]  # U2: the local is set in the block that uses it
    assert stata.index("local cut 0") < stata.index("fuzzy(d)") and skill.count("c(`cut')") == 3


def test_clustering_accounts_for_assignment_and_sampling():
    """Re-checks of #240, Q5 and S4: the remedy and the detection steps look at the level of treatment assignment
    and the level at which the sample was drawn, so county clusters in a sample drawn by state are flagged."""
    skill = (PACK / "cr-skill-research-integrity/SKILL.md").read_text(encoding="utf-8")
    error = " ".join(skill.split("## Error Class 6", 1)[1].split("## Error Class 7", 1)[0].split())
    assert "which groups were actually sampled" in error and "below either of these levels" in error
    assert "Account for both the level of treatment assignment and the level at which the sample was drawn" in error
    assert "Match clustering level to treatment variation level" not in error
    assert "When the groups cross" in error and "cluster on both when unsure" in error  # T3, U3: a reason, not a rule


def test_work_finds_the_approved_plan_and_help_keeps_the_alias():
    """Re-check 2 of #240, S1 and S5: status's `active` line can name a newer draft, so the work playbook finds the
    approved plan in the plans folder; and `/cr help` names its lines with the alias, so a new study keeps the track."""
    work = (HUB / "packs/core/cg/playbooks/work.md").read_text(encoding="utf-8")
    assert "the plan in `.cg-docs/plans/` whose frontmatter has `status: approved` or `status: in-progress`" in work
    assert "the one status shows as" not in work and "ask which one" in work
    # Re-check 3, T1 and the open report: the plan must cover the request, and its report is found in its folder
    assert "whose goal covers what the human asked" in work and "no approved plan covers what the human asked" in work
    assert "with `plan:` naming this plan, and has `status: in-progress` or is named under `waiting-on-human`" in work  # U1
    guide = (HUB / "packs/core/cg/SKILL.md").read_text(encoding="utf-8")
    help_part = guide.split("## Help", 1)[1]
    assert "with the track's alias in place of `/cg` when the human used one" in help_part
    assert "not set up, `/cg`, or the alias the human used, is the one candidate" in help_part  # T4


def test_status_names_missing_research_and_its_command_installs_the_pack(env):
    """Guards the path status already had (review of #240, R7): it passed before ddfa25a8. The setup row that puts
    `research` among the expected packs is held by the text test above; the host trial proves `/cr` itself."""
    shutil.copytree(PACK, env["hub"] / "packs" / "research")
    code, out = env["install"]("--packs", "core")
    assert code == 0, out
    project = toy_project(env)
    (project / ".cg-docs").mkdir()
    (project / ".cg-docs/config.json").write_text('{"packs": ["core", "research"]}', encoding="utf-8")

    status = cg(env, project, "status").splitlines()
    assert "packs-missing: research" in status
    command = next(line.removeprefix("add-command: ") for line in status if line.startswith("add-command: "))
    assert command.endswith(" --add research")
    done = subprocess.run(
        shlex.split(command.removeprefix("& ")), capture_output=True, text=True,
        env=dict(os.environ, HOME=str(env["home"]), USERPROFILE=str(env["home"])),
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert (agents(env, "cr") / "SKILL.md").is_file()
    installed = json.loads(cg(env, None, "packs", "--json"))["packs"]
    research = next(pack for pack in installed if pack["name"] == "research")
    assert "cr" in research["skills"] and research["tracks"] == ["research"]
    assert "packs-missing: none" in cg(env, project, "status").splitlines()


def test_research_installs_unchanged_and_declares_its_track(env):
    prepare_pack(env)
    installed = agents(env, "cr")
    pack = json.loads((installed / "pack.json").read_text(encoding="utf-8"))
    plugin = json.loads((PACK / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert len(pack["skills"]) == len(set(pack["skills"])) == 16
    assert set(plugin["skills"]) == {"./" + skill for skill in pack["skills"]}
    for skill in pack["skills"]:
        assert snapshot(agents(env, skill)) == snapshot(claude(env, skill)) == snapshot(PACK / skill)
    found = json.loads(cg(env, None, "packs", "--json"))
    assert not found["problems"]
    installed_pack = next(item for item in found["packs"] if item["name"] == "research")
    assert installed_pack["tracks"] == ["research"] and installed_pack["lenses"] == 11
    assert pack["tracks"] == [{"track": "research", "alias": "cr", "playbook": "playbooks/research.md"}]
    alias = (installed / "SKILL.md").read_text(encoding="utf-8")
    assert "track: research" in alias and "`cg`" in alias and "disable-model-invocation: true" in alias
    assert (installed / pack["tracks"][0]["playbook"]).is_file()


def test_research_track_supplies_each_review_instruction(env):
    prepare_pack(env)
    project = toy_project(env)
    (project / "analysis.py").write_text("answer = 42\n", encoding="utf-8")
    for track, expected in (("research", LENSES), ("reserach", set()), (None, set())):
        write_report(project, track)
        reviews = json.loads(cg(env, project, "verifiers", REPORT, "--stage", "review", "--json"))
        research = {v["verifier"].split(".", 1)[1]: v for v in reviews if v["verifier"].startswith("research.")}
        assert set(research) == expected
        told = cg(env, project, "verifiers", REPORT, "--stage", "review")
        assert (f"track: {track or 'none'}, so no checker of a track (research) is listed" in told) is (track != "research")
        assert "no checker of a track" not in cg(env, project, "verifiers", REPORT, "--stage", "sign-off")  # none is left out
        for name, review in research.items():
            lens = agents(env, "cr") / "lenses" / (name + ".md")
            assert review["reads"][-1] == lens.as_posix()
            assert f"3. {lens.as_posix()}" in review["kickoff"]
            assert "A silent correctness failure is priority P0." in lens.read_text(encoding="utf-8")


def test_a_new_record_with_no_track_reminds_the_agent_of_it(env):
    """#298, D724: in Copilot's study the intent began with `/cr` and lacked the track. The rule was read, and forgotten."""
    prepare_pack(env)
    project = toy_project(env)
    told = "write `track: <name>` (research) in its frontmatter now"
    assert told in cg(env, project, "new", "intent", "The estimate") and told in cg(env, project, "new", "work-report", "It")
    assert told not in cg(env, project, "new", "decision", "A rule")
    shutil.rmtree(agents(env, "cr"))
    assert "track" not in cg(env, project, "new", "intent", "Another one")


def test_research_track_names_declared_skills_and_all_lenses():
    manifest = json.loads((PACK / "cr/pack.json").read_text(encoding="utf-8"))
    track = (PACK / "cr" / manifest["tracks"][0]["playbook"]).read_text(encoding="utf-8")
    stages = track.split("## The stages", 1)[1].split("\n#", 1)[0]
    skills, lenses, stops = set(), set(), []
    names = r"`[^`]+`|\w+(?:-\w+)+"
    for row in [line for line in stages.splitlines() if line.startswith("|")][2:]:
        stop_cell, skill_cell, lens_cell = row.strip("|").split("|")[-3:]
        stops.append(stop_cell.split()[0].strip(","))
        skills.update(name.strip("`") for name in re.findall(names, skill_cell))
        lenses.update(name.strip("`") for name in re.findall(names, lens_cell))
    assert skills and skills <= set(manifest["skills"])
    assert lenses == {lens["id"] for lens in manifest["lenses"]} == LENSES
    assert stops == ["Intent", "Intent", "Plan", "Plan", "None", "None", "Final", "Plan"]  # agreed on 22 December 2026
    skipped = {"cr-skill-research-workflow", "cr"}  # one is loaded for every request, the other is the entry
    assert set(manifest["skills"]) - skills == skipped
    failed = track.split("## When the data disagree with the plan", 1)[1].split("\n#", 1)[0]
    assert "do not switch to another method" in failed and "Mark the result as unsupported" in failed


def test_research_evidence_install_command_appears_once_with_its_rule():
    command = 'uv tool install "git+https://github.com/GPID-WB/research-evidence"'
    track = (PACK / "cr/playbooks/research.md").read_text(encoding="utf-8")
    rule = track.split("## Where research-evidence fits", 1)[1].split("\n#", 1)[0]
    files = [path for path in PACK.rglob("*") if path.suffix in {".md", ".json"}]
    assert sum(path.read_text(encoding="utf-8").count(command) for path in files) == 1
    assert command in rule.splitlines()
    assert "a study that reads documents (reports, papers or PDFs)" in rule
    assert "check whether `research-evidence --help` works" in rule
    assert "say once per study" in rule
    assert "Continue with the study's own record of sources from authorized local originals" in rule
    assert "The pack never installs the tool" in rule
    assert "For a study that reads only data, say nothing about it." in rule


def test_plausible_unweighted_result_keeps_its_critical_finding(env):
    prepare_pack(env)
    project = toy_project(env)
    write_report(project, "research")
    analysis = project / "estimate.py"
    analysis.write_text("outcomes = [0, 1]\nweights = [9, 1]\nprint(sum(outcomes) / len(outcomes))\n", encoding="utf-8")
    result = subprocess.check_output([sys.executable, str(analysis)], text=True)
    assert 0 <= float(result) <= 1
    assert float(result) == 0.5 and float(result) != (0 * 9 + 1 * 1) / (9 + 1)
    finding = "estimate.py:3: the estimate ignores the target weights (P0; fix: use the weighted mean)"
    cg(env, project, "conformance", REPORT, "--stage", "review", "--verifier", "research.measurement-integrity",
       "--verdict", "FLAG", "--review", "self-review", "--finding", finding)
    record = project / ".cg-docs" / "conformance" / "work-reports" / "2026-12-18-estimate.jsonl"
    verdict = json.loads(record.read_text(encoding="utf-8"))
    assert verdict["verdict"] == "FLAG"
    assert verdict["findings"] == [{"where": "estimate.py:3", "what": finding.split(": ", 1)[1], "priority": "P0"}]


def test_attribution_and_relative_references_survive_installation(env):
    prepare_pack(env)
    installed = agents(env).parent
    source = r"GPID-WB/compound-gpid@[0-9a-f]{40}:\.github/(?:skills|agents)/"
    for skill in json.loads((installed / "cr" / "pack.json").read_text(encoding="utf-8"))["skills"]:
        folder = installed / skill
        for page in folder.rglob("*.md"):
            body = page.read_text(encoding="utf-8")
            assert re.search(source, body), page
            for url in re.findall(r"\]\(([^\s)]+\.md)(?:#[^\s)]*)?\)", body):
                if "://" not in url:
                    target = (page.parent / url).resolve()
                    assert folder.resolve() in target.parents and target.is_file(), (page, url)


def test_examples_of_the_last_review_say_their_errors_and_route_setup():
    """Re-check 5 of #240 (D501), V1 to V5: tables say the standard errors they show; sunab() gets no unit treated
    before the panel as a control; the Bellman step and the weighted box run as written; `/cg setup` has a route."""
    text = {name: (PACK / name / "SKILL.md").read_text(encoding="utf-8") for name in (
        "cr-skill-publication-output", "cr-skill-identification-strategies", "cr-skill-structural-econometrics",
        "cr-skill-research-eda")}
    assert 'vcov     = list("HC1", "HC1", ~worker_id)' in text["cr-skill-publication-output"]
    assert "OLS: robust SE" not in text["cr-skill-publication-output"]
    assert "first_treated == 0 | first_treated >= periods[1]" in text["cr-skill-identification-strategies"]
    assert "periods[2] + 1" in text["cr-skill-identification-strategies"]  # final check W1: 0 can be a period
    assert "sunab(cohort, period)" in text["cr-skill-identification-strategies"]
    assert "is.numeric(df$period) && is.numeric(df$first_treated)" in text["cr-skill-identification-strategies"]  # X1
    assert "transitions[[a]] %*% V" in text["cr-skill-structural-econometrics"]
    assert "do.call(cbind, lapply(seq_along(transitions)" in text["cr-skill-structural-econometrics"]  # W3
    assert "transition %*% V" not in text["cr-skill-structural-econometrics"]
    assert "fquantile(x, probs = c(0.25, 0.50, 0.75), w = df$weight[keep])" in text["cr-skill-research-eda"]  # W4
    assert "outline = !" not in text["cr-skill-research-eda"] and "bxp(list(stats" in text["cr-skill-research-eda"]
    guide = (HUB / "packs/core/cg/SKILL.md").read_text(encoding="utf-8")
    assert "| The human, with `setup` after `/cg`" in guide and "`--playbook setup` added" in guide
    assert "with `/cg setup`, when the project takes on research" in (HUB / "packs/core/cg/playbooks/setup.md").read_text(
        encoding="utf-8")
