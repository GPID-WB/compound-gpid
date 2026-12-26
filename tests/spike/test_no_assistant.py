"""The lock of `tests/conftest.py`."""
import subprocess

import pytest


@pytest.mark.parametrize("command", [["copilot", "--version"], ["/opt/homebrew/bin/codex", "--version"], "claude"])
def test_no_test_can_start_a_real_assistant(tmp_path, monkeypatch, command):
    monkeypatch.chdir(tmp_path)  # a bare name is refused in a temporary folder too
    with pytest.raises(RuntimeError, match="real assistant"):
        subprocess.run(command)
