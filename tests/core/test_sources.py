"""Tests for #283, the fixes taken from the sources' newer commits (ADR 0002): agent-skills fc5e54c, 98fcd37 and
3ae8214, and mattpocock dc4eb4d, 72188b2, 1fffdf0 and 6227b3e. One test for each fix in code, one for the wordings."""
from test_artifacts import INTENT_BODY, env, front, load_cg  # noqa: F401  (env is a fixture)


def test_a_quote_that_closes_before_the_end_of_its_value_is_read_whole_and_named(env):
    """`read_value` cut `'don't cut'` at its inner quote in silence: it is read as typed, named, and `validate` refuses
    it; the escapes YAML allows are read as YAML reads them."""
    fields, _, problems = load_cg().read_frontmatter("---\na: 'don't cut'\nb: 'it''s' # x\nc: \"a \\\"b\\\"\"\n---\n")
    assert fields == {"a": "'don't cut'", "b": "it's", "c": 'a "b"'} and len(problems) == 1, (fields, problems)
    assert problems[0].startswith("line 2: the quote of 'a' does not close at the end of its value"), problems
    env["put"]("intent", front("intent", "draft").replace('"Headcount"', '"The "poor" count"') + INTENT_BODY)
    code, out = env["cg"]("validate")
    assert code == 1 and "the quote of 'title' does not close at the end of its value" in out, out
