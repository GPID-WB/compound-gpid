"""The lock of `tests/conftest.py`."""
import subprocess
import sys

import pytest


@pytest.mark.parametrize("command", [["copilot", "--version"], ["/opt/homebrew/bin/codex", "--version"], "claude"])
def test_no_test_can_start_a_real_assistant(tmp_path, monkeypatch, command):
    monkeypatch.chdir(tmp_path)  # a bare name is refused in a temporary folder too
    with pytest.raises(RuntimeError, match="real assistant"):
        subprocess.run(command)


@pytest.mark.parametrize("command", ["copilot --version", '"/opt/my tools/bin/codex" --version'])
def test_the_lock_reads_a_command_given_as_one_text(command):
    """Windows gives the whole command as one text: there the lock let two assistants through (run 51987191409)."""
    with pytest.raises(RuntimeError, match="real assistant"):
        sys.audit("subprocess.Popen", None, command, None, None)
