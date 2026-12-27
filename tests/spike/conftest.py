"""No test depends on how much of the ChatGPT allowance is used on the machine it runs on (D742)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spike" / "gate"))


@pytest.fixture(autouse=True)
def no_allowance_record(monkeypatch, tmp_path):
    import run_cli_gate as gate
    monkeypatch.setattr(gate, "CHATGPT", (tmp_path / "no sessions", tmp_path / "no archives"))
