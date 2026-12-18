"""Checks for the published gate transcripts."""
from pathlib import Path

GATE_RECORDS = Path(__file__).resolve().parents[2] / ".cg-docs" / "gate-m1"


def test_published_gate_transcripts_keep_raw_events_out():
    transcripts = sorted(GATE_RECORDS.rglob("*-transcript.md"))
    assert transcripts
    exposed = []
    for path in transcripts:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith('{"type":') or '"thread_id"' in line or '"session_id"' in line:
                exposed.append((str(path.relative_to(GATE_RECORDS)), number))
                break
    assert not exposed
