"""Checks for the published gate transcripts."""
from pathlib import Path

GATE_RECORDS = Path(__file__).resolve().parents[2] / ".cg-docs" / "gate-m1"


def raw_event(line):
    """True for a line that is a raw event of a host, or holds an identifier of its session or thread. Leading spaces are
    no part of it: an event that a list or a quote indented is still an event (review of 70c7c508, Q6, mutation M22)."""
    return line.lstrip().startswith('{"type":') or '"thread_id"' in line or '"session_id"' in line


def exposed_in(text):
    """The numbers of the lines of a transcript that are raw events."""
    return [number for number, line in enumerate(text.splitlines(), 1) if raw_event(line)]


def test_published_gate_transcripts_keep_raw_events_out():
    transcripts = sorted(GATE_RECORDS.rglob("*-transcript.md"))
    assert transcripts
    exposed = [str(path.relative_to(GATE_RECORDS)) for path in transcripts
               if exposed_in(path.read_text(encoding="utf-8"))]
    assert not exposed


def test_an_indented_raw_event_is_found_as_well_as_one_at_the_start_of_a_line():
    event = '{"type":"item.completed","item":{"type":"agent_message","text":"Hi."}}'
    assert exposed_in(f"A reply.\n{event}\n") == [2]
    assert exposed_in(f"A reply.\n  {event}\n") == [2] and exposed_in(f"> \n\t{event}\n") == [2]
    assert exposed_in('Text with "thread_id" in it.\n') == [1] and exposed_in('  "session_id": "x"\n') == [1]
    assert exposed_in("A reply that holds {\"type\": no event at its start.\n") == []
