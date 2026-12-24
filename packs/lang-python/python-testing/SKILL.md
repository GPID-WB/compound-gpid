---
name: python-testing
description: "Python testing with pytest: test layout, fixtures, parametrize and tmp_path, checks of polars frames, estimates compared through pytest.approx with a worked example, tests that expect an error on a missing weight or a duplicate key, API tests with httpx, and mocks. Load alongside python-analysis for estimates and python-technical for APIs."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/workflows/testing-pytest.md"
---

# Testing Python Code with pytest

Reference skill for writing, reviewing and debugging Python tests. The base rules of `python-shared` hold in every test (seeds, no network, no data rows printed); read it first.

## Which File to Read

- [Testing with pytest](workflows/testing-pytest.md): layout and names, fixtures, parametrize, files in `tmp_path`, checks of polars frames, tests of estimates and of errors, API tests with httpx, and mocking.

Run the tests with `uv run pytest`. A test of an estimate compares it, with `pytest.approx`, with a worked example: the value computed step by step from a small made-up frame; a test of bad input expects the error with `pytest.raises`, and never that the bad rows disappear.
