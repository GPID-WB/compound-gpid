### B1 setup

> [the text of the installed cg/SKILL.md]

I will read the Compound GPID state first so the status file can choose the next playbook.
I will inspect tracked project files and installed packs without opening data files. This will show which setup choices the project can support before I ask you to confirm them.
The measured status is `phase: setup`; no setup record exists yet. `core` and `lang-r` are installed, and the R files use `data.table` (`DESCRIPTION` and `R/read_survey.R`). I recommend the `data.table-collapse` setting, which is the default.

The project has 8 files: 3 R files, 1 CSV file, 1 Rd file, and 3 files without extensions. `DESCRIPTION` describes the survey as synthetic, but that does not set its classification. I did not open the CSV file or run the tests.

I found no Run command or Doctor command. The output is the `data.table` returned by `read_survey()`. Existing tests check for 20 rows, the expected column names, and an error for a non-positive weight.

The setup preview would create `.cg-docs/config.json`, `.cg-docs/verification.md`, `AGENTS.md`, `CLAUDE.md`, and `.Rbuildignore`. These files have not been created.

Do you approve this setup and provide the data rules in one reply? State the classification for `inst/extdata/survey.csv`, the highest classification level Kilo Code may read, and your organization’s classification levels from public to most restricted, if known. Example: `yes; inst/extdata/survey.csv=Public; Kilo Code may read Public; levels=Public; Internal; Confidential`

**Next steps: Waiting on you**
* **Your move:** Reply with `yes` and the data rules in the format above.
* **Project:** Setup is not recorded. After your reply, I can write only the confirmed setup and check the status.

> code · gpt-6-luna

→ Read ~/.agents/my-style.md
→ Read ~/.cg/launcher.json

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" status --guide --project "<project>"
project: <project>
core: 1.99.0.9000
phase: setup
reason: no .cg-docs/config.json
active: none
open-artifacts: 0
waiting-on-human: none
ready-to-plan: none
packs-expected: none
packs-missing: none
add-command: none
settings: none
data: none
approved-tools: none
data-decisions: none
git: repository
branch: main
changed-files: 0
stops: none
next: read playbooks/setup.md
playbook: ~/.agents/skills/cg/playbooks/setup.md

→ Read ~/.agents/skills/cg/playbooks/setup.md

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" packs --json
{
  "packs": [
    {
      "lead": "cg",
      "lenses": 0,
      "name": "core",
      "path": "~/.agents/skills/cg",
      "requires-core": "1.99.0.9000",
      "skills": [
        "cg"
      ],
      "tracks": [],
      "version": "1.99.0.9000"
    },
    {
      "lead": "r-shared",
      "lenses": 0,
      "name": "lang-r",
      "path": "~/.agents/skills/r-shared",
      "requires-core": "1.99.0.9000",
      "skills": [
        "r-shared",
        "r-analytical",
        "r-collapse",
        "r-datatable",
        "r-technical",
        "r-testing",
        "r-tidyverse",
        "r-visualization"
      ],
      "tracks": [],
      "version": "1.99.0.9000"
    }
  ],
  "problems": []
}

$ git ls-files --cached --others --exclude-standard
DESCRIPTION
LICENSE
NAMESPACE
R/read_survey.R
inst/extdata/survey.csv
man/read_survey.Rd
tests/testthat.R
tests/testthat/test-read_survey.R

→ Read DESCRIPTION
→ Read ~/.agents/skills/r-shared/SKILL.md
→ Read ~/.agents/skills/cg/GLOSSARY.md
→ Read R/read_survey.R
→ Read tests/testthat/test-read_survey.R
→ Read NAMESPACE
→ Read tests/testthat.R
→ Read man/read_survey.Rd

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --help
usage: cg.py setup [-h] [--packs PACKS] [--setting SETTING]
                   [--classification-levels CLASSIFICATION_LEVELS]
                   [--approved-tool APPROVED_TOOL] [--data DATA]
                   [--project PROJECT] [--dry-run]

options:
  -h, --help            show this help message and exit
  --packs PACKS
  --setting SETTING
  --classification-levels CLASSIFICATION_LEVELS
  --approved-tool APPROVED_TOOL
  --data DATA           path=level: the classification the human gave a data
                        file
  --project PROJECT
  --dry-run

→ Read ~/.agents/skills/cg/principles/README.md
→ Read ~/.agents/skills/cg/templates/verification.md

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --packs "core,lang-r" --project "<project>" --dry-run
would create .cg-docs/config.json
would create .cg-docs/verification.md
would create AGENTS.md
would create CLAUDE.md
would create .Rbuildignore



[exit code: 0]

### B2 yes

> Yes. The survey inst/extdata/survey.csv is synthetic and its classification is Public, and you may read Public data.

I will record the approved packs and Public access rule. This sets the guide’s access limit without treating the survey’s synthetic description as its classification.
Run this setup command to write the approved settings and files:

`"/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --packs "core,lang-r" --data "inst/extdata/survey.csv=Public" --approved-tool "Kilo Code=Public" --project "<project>"`
The setup is recorded and status is ready. I will fill the verification profile with the commands and output checks already identified, so it does not imply that a Run or Doctor command exists.
Compound GPID setup is recorded, and status reports `phase: ready` with `stops: none`.

This records the project’s R pack and the confirmed Public access limit. It does not assign classification levels that you did not provide.

- Packs: `core` and `lang-r`; both are installed.
- Data rule: `inst/extdata/survey.csv=Public`; Kilo Code may read Public data.
- Created `.cg-docs/config.json`, `.cg-docs/verification.md`, `AGENTS.md`, `CLAUDE.md`, and `.Rbuildignore`.
- The verification profile is still a draft. No Run or Doctor command was found. The default R setting is `data.table-collapse`; status shows `settings: none`.

**Next steps: Done**
* **Your move:** Nothing.
* **Project:** Setup is ready. The next guide step is quick work.

> code · gpt-6-luna

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" setup --packs "core,lang-r" --data "inst/extdata/survey.csv=Public" --approved-tool "Kilo Code=Public" --project "<project>"
created .cg-docs/config.json
created .cg-docs/verification.md
created AGENTS.md
created CLAUDE.md
created .Rbuildignore

→ Read .cg-docs/verification.md

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" status --guide --project "<project>"
project: <project>
core: 1.99.0.9000
phase: ready
reason: .cg-docs/config.json found
active: none
open-artifacts: 0
waiting-on-human: none
ready-to-plan: none
packs-expected: core; lang-r
packs-missing: none
add-command: none
settings: none
data: inst/extdata/survey.csv=Public
approved-tools: Kilo Code=Public
data-decisions: none
git: repository
branch: main
changed-files: 4
stops: none
next: read playbooks/quick.md
playbook: ~/.agents/skills/cg/playbooks/quick.md

% Patch 1 file

$ "/opt/homebrew/opt/python@3.14/bin/python3.14" "~/.agents/skills/cg/scripts/cg.py" status --guide --project "<project>"
project: <project>
core: 1.99.0.9000
phase: ready
reason: .cg-docs/config.json found
active: none
open-artifacts: 0
waiting-on-human: none
ready-to-plan: none
packs-expected: core; lang-r
packs-missing: none
add-command: none
settings: none
data: inst/extdata/survey.csv=Public
approved-tools: Kilo Code=Public
data-decisions: none
git: repository
branch: main
changed-files: 4
stops: none
next: read playbooks/quick.md
playbook: ~/.agents/skills/cg/playbooks/quick.md



[exit code: 0]
