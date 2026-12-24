---
name: python-technical
description: "Python patterns for technical work: FastAPI and pydantic APIs, httpx clients that stop on an error page, logging with the standard logging module in packages and scripts and loguru in applications, custom exceptions, profiling, and project setup with uv, pyproject.toml and a committed uv.lock."
metadata:
  derived-from: "GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/workflows/api-patterns.md; GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/workflows/logging-and-errors.md; GPID-WB/compound-gpid@29b7a8720507c6a1a83686a6012004b79671ffd0:.github/skills/cg-skill-python-best-practices/workflows/project-setup.md"
---

# Python Technical Practices

Reference skill for the technical side of Python work: APIs, logging and errors, and how a project is set up. The base rules of `python-shared` hold here too; read it first.

## Which File to Read

| Work | File |
|---|---|
| An API: FastAPI routers, pydantic models, async, dependencies, error handlers | [API Patterns](workflows/api-patterns.md) |
| Logging, custom exceptions, profiling | [Logging and Errors](workflows/logging-and-errors.md) |
| A new project: uv, `pyproject.toml`, `uv.lock`, the layouts of an analysis, a package and an API | [Project Setup](workflows/project-setup.md) |
