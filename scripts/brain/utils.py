"""brain.utils — Shared utilities for the Compound GPID brain engine.

Promotes parse_frontmatter(), write_atomic(), extract_summary(), and
_coerce() from cg_index.py into a shared module accessible by all brain
sub-modules and the legacy cg_index.py CLI.

All functions are stdlib-only (Python 3.8+, no third-party packages) and
cross-platform (Windows + macOS).
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import tempfile
import time
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# ---------------------------------------------------------------------------
# Scalar coercion
# ---------------------------------------------------------------------------

_BARE_TRUE = re.compile(r"^(true|yes)$", re.IGNORECASE)
_BARE_FALSE = re.compile(r"^(false|no)$", re.IGNORECASE)
# P1.2 fix: return None for YAML null values so edge detector can null-guard
_BARE_NULL = re.compile(r"^(null|~|none)$", re.IGNORECASE)
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_INT_RE = re.compile(r"^-?\d+$")

# Inline list: [a, b, c] or ["a", "b"]
_INLINE_LIST_RE = re.compile(r"^\[([^\]]*)\]$")
_YAML_DOUBLE_ESCAPE_RE = re.compile(
    r"\\(?:x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|[0abtnvfre \"\\/N_LP_])"
)


def _decode_yaml_double_quoted(value: str) -> str:
    """Decode YAML-only escapes after JSON's shared escape subset fails."""
    named = {
        "0": "\0",
        "a": "\a",
        "b": "\b",
        "t": "\t",
        "n": "\n",
        "v": "\v",
        "f": "\f",
        "r": "\r",
        "e": "\x1b",
        " ": " ",
        '"': '"',
        "\\": "\\",
        "/": "/",
        "N": "\x85",
        "_": "\xa0",
        "L": "\u2028",
        "P": "\u2029",
    }

    def replace(match: re.Match[str]) -> str:
        escape = match.group(0)[1:]
        if escape[0] in ("x", "u", "U"):
            return chr(int(escape[1:], 16))
        return named[escape]

    return _YAML_DOUBLE_ESCAPE_RE.sub(replace, value)


def _coerce(value: str) -> Any:
    """Coerce a YAML scalar string to a Python type.

    Handles booleans, YAML null values, dates, integers, and quoted strings.
    Returns ``None`` for YAML null values (``null``, ``~``, ``none``) rather
    than treating them as path strings — critical for edge detection null-guards
    (P1.2 fix: 6+ plan files in the corpus use ``brainstorm: ~`` or
    ``brainstorm: null``).

    Args:
        value: Raw YAML scalar string to coerce.

    Returns:
        Coerced Python value: ``True``/``False``, ``None``, ``int``, or ``str``.

    Example:
        >>> _coerce("true")
        True
        >>> _coerce("null") is None
        True
        >>> _coerce("~") is None
        True
        >>> _coerce("2026-05-19")
        '2026-05-19'
        >>> _coerce("42")
        42
    """
    v = value.strip()
    if _BARE_TRUE.match(v):
        return True
    if _BARE_FALSE.match(v):
        return False
    if _BARE_NULL.match(v):
        return None
    if _DATE_RE.match(v):
        return v  # Keep dates as ISO 8601 strings
    if _INT_RE.match(v):
        return int(v)
    # Decode double-quoted YAML scalars through JSON (the shared escape subset)
    # so generated adapters do not double-escape canonical descriptions.
    if v.startswith('"') and v.endswith('"'):
        try:
            return json.loads(v)
        except json.JSONDecodeError:
            return _decode_yaml_double_quoted(v[1:-1])
    if v.startswith("'") and v.endswith("'"):
        return v[1:-1].replace("''", "'")
    return v


def _parse_inline_list(raw: str) -> Optional[List[Any]]:
    """Parse an inline YAML list like ``[a, b]`` or ``["x", "y"]``.

    Args:
        raw: Raw YAML value string to test and parse.

    Returns:
        A Python list if the string looks like an inline list, otherwise ``None``.

    Example:
        >>> _parse_inline_list("[pester, powershell]")
        ['pester', 'powershell']
        >>> _parse_inline_list("not-a-list") is None
        True
    """
    m = _INLINE_LIST_RE.match(raw.strip())
    if not m:
        return None
    inner = m.group(1).strip()
    if not inner:
        return []
    items: List[Any] = []
    # csv.reader handles quoted fields in O(N) — avoids ReDoS on adversarial input
    for item in next(csv.reader(io.StringIO(inner), skipinitialspace=True), []):
        items.append(_coerce(item.strip()))
    return items


def _strip_inline_yaml_comment(raw: str) -> str:
    """Strip an inline YAML comment while preserving quoted ``#`` characters."""
    quote: Optional[str] = None
    escaped = False
    item_start = True
    for index, char in enumerate(raw):
        if quote == '"':
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if quote == "'":
            if escaped:
                escaped = False
            elif char == quote:
                if raw[index + 1:index + 2] == quote:
                    escaped = True
                else:
                    quote = None
            continue
        if char == "#" and index > 0 and raw[index - 1].isspace():
            return raw[:index].rstrip()
        if char.isspace():
            continue
        # An apostrophe in a plain item (e.g. don't) is ordinary text.
        if item_start and char in ('"', "'"):
            quote = char
        item_start = char in "[,"
    return raw.rstrip()


# ---------------------------------------------------------------------------
# Frontmatter parser (regex-based, best-effort, no PyYAML dependency)
# ---------------------------------------------------------------------------


_FRONTMATTER_OPEN_RE = re.compile(r"^---[ \t]*(?:\r?\n|$)")
_FRONTMATTER_CLOSE_RE = re.compile(r"(?m)^---[ \t]*\r?$")


def _quoted_scalar_complete(value: str) -> bool:
    """Return whether a single- or double-quoted YAML scalar is closed."""
    stripped = value.strip()
    if not stripped or stripped[0] not in ("'", '"'):
        return True
    quote = stripped[0]
    index = 1
    while index < len(stripped):
        if quote == '"' and stripped[index] == "\\":
            index += 2
            continue
        if stripped[index] == quote:
            if quote == "'" and index + 1 < len(stripped) and stripped[index + 1] == "'":
                index += 2
                continue
            tail = stripped[index + 1:]
            return not tail.strip() or bool(re.match(r"\s+#", tail))
        index += 1
    return False


def _fallback_yaml(
    block: str,
    source: Optional[Union[str, os.PathLike[str]]],
) -> Dict[str, Any]:
    """Parse ``block`` with optional PyYAML when the lightweight parser fails."""
    try:
        import yaml  # type: ignore[import-not-found]
    except ImportError:
        return {}
    try:
        parsed = yaml.safe_load(block)
    except Exception as error:  # PyYAML is optional; preserve best-effort behavior.
        label = os.fspath(source) if source is not None else "<string>"
        warnings.warn(f"PyYAML fallback could not parse frontmatter in {label}: {error}", stacklevel=3)
        return {}
    return parsed if isinstance(parsed, dict) else {}


def parse_frontmatter(
    text: str,
    source: Optional[Union[str, os.PathLike[str]]] = None,
    *,
    scalar_spans: Optional[Dict[str, tuple[int, int]]] = None,
) -> Dict[str, Any]:
    """Extract YAML frontmatter from markdown text.

    Handles only the simple key: value pairs used in .cg-docs/ files:

    - Scalars (strings, booleans, integers, dates)
    - Inline lists: ``[a, b, c]``
    - Quoted strings: ``"value"`` or ``'value'``
    - Multi-line arrays (dash-prefixed) — emits a warning, collects items

    Strips a leading UTF-8 BOM (``\\ufeff``) and any leading blank lines before
    the frontmatter delimiter, since PowerShell here-strings add a leading
    ``\\r\\n`` before the first line of content.

    Args:
        text: Full markdown file content (including frontmatter).
        scalar_spans: Optional output mapping for zero-based, end-exclusive
            source lines of scalars parsed by the lightweight parser.

    Returns:
        Dict of frontmatter key/value pairs, or ``{}`` if no frontmatter found.

    Example:
        >>> fm = parse_frontmatter("---\\ndate: 2026-05-19\\ntitle: Test\\n---\\n# Body")
        >>> fm["date"]
        '2026-05-19'
    """
    clean = text.lstrip("\ufeff\r\n")
    opening = _FRONTMATTER_OPEN_RE.match(clean)
    if not opening:
        return {}

    closing = _FRONTMATTER_CLOSE_RE.search(clean, opening.end())
    if not closing:
        return {}

    raw_block = clean[opening.end():closing.start()]
    block = raw_block.strip("\r\n")
    first_line = 0
    if scalar_spans is not None:
        leading_blanks = len(raw_block) - len(raw_block.lstrip("\r\n"))
        offset = len(text) - len(clean) + opening.end() + leading_blanks
        first_line = text.count("\n", 0, offset)
    result: Dict[str, Any] = {}
    current_key: Optional[str] = None
    current_list: Optional[List[str]] = None
    current_scalar_key: Optional[str] = None
    current_scalar_lines: Optional[List[str]] = None

    def flush_scalar() -> None:
        nonlocal current_scalar_key, current_scalar_lines
        if current_scalar_key is None or current_scalar_lines is None:
            return
        result[current_scalar_key] = _coerce(" ".join(current_scalar_lines).strip())
        current_scalar_key = None
        current_scalar_lines = None

    lines = block.split("\n")
    line_index = 0
    while line_index < len(lines):
        start = line_index
        line = lines[line_index]
        stripped = line.rstrip("\r").strip()
        line_index += 1
        if not stripped or stripped.startswith("#"):
            continue

        if (
            current_scalar_key is not None
            and current_scalar_lines is not None
            and line[:1].isspace()
            and not re.search(r":(?:\s|$)", stripped.partition(" #")[0])
        ):
            current_scalar_lines.append(stripped.partition(" #")[0].rstrip())
            if scalar_spans is not None:
                scalar_start, _ = scalar_spans[current_scalar_key]
                scalar_spans[current_scalar_key] = (scalar_start, first_line + line_index)
            continue

        flush_scalar()

        # Continuation of a block list (  - item)
        if stripped.startswith("- ") and current_key is not None and current_list is not None:
            current_list.append(_coerce(stripped[2:].strip()))
            continue

        # Flush any in-progress block list before processing new key
        if current_list is not None and current_key is not None:
            if current_list:  # only store non-empty block lists
                result[current_key] = current_list
            current_key = None
            current_list = None

        if ":" not in stripped:
            continue

        key, _, raw_value = stripped.partition(":")
        key = key.strip()
        raw_value = raw_value.rstrip("\r").strip()
        if raw_value.startswith(("'", '"')) and not _quoted_scalar_complete(raw_value):
            folded = [raw_value]
            while line_index < len(lines):
                continuation = lines[line_index].rstrip("\r").strip()
                line_index += 1
                folded.append(continuation)
                raw_value = " ".join(part for part in folded if part)
                if _quoted_scalar_complete(raw_value):
                    break
        # Strip inline YAML comments (e.g. "status: active # deprecated" → "active")
        if raw_value.startswith(("'", '"', "[")):
            raw_value = _strip_inline_yaml_comment(raw_value)
        else:
            raw_value = raw_value.partition(" #")[0].rstrip()

        if not raw_value:
            # Possibly a block-list key (next lines start with "- ")
            current_key = key
            current_list = []
            warnings.warn(
                f"Frontmatter key '{key}' has a multi-line value; "
                "only simple scalars and inline lists are fully supported.",
                stacklevel=2,
            )
            continue

        if key in result:
            warnings.warn(f"Duplicate frontmatter key '{key}'", stacklevel=2)
        inline = _parse_inline_list(raw_value)
        if inline is not None:
            result[key] = inline
        else:
            result[key] = _coerce(raw_value)
            if scalar_spans is not None:
                scalar_spans[key] = (first_line + start, first_line + line_index)
            if key == "description" and not raw_value.startswith(('"', "'", "|", ">")):
                current_scalar_key = key
                current_scalar_lines = [raw_value]

    # Flush trailing block list
    if current_list is not None and current_key is not None and current_list:
        result[current_key] = current_list

    flush_scalar()

    # Fall back only when the block actually declares skill/agent metadata that
    # the lightweight parser missed. Normal plans and reviews intentionally omit
    # name/description and must not pay for a second full YAML parse.
    declared_metadata = tuple(
        key
        for key in ("name", "description")
        if re.search(rf"(?m)(?:^|[{{,]\s*){key}\s*:", block)
    )
    if block and any(key not in result for key in declared_metadata):
        fallback = _fallback_yaml(block, source)
        recovered = any(key not in result and key in fallback for key in declared_metadata)
        if recovered:
            label = os.fspath(source) if source is not None else "<string>"
            warnings.warn(f"Used PyYAML fallback for frontmatter in {label}", stacklevel=2)
            return fallback

    return result


# ---------------------------------------------------------------------------
# Body parser: extract a plain-text summary (~100 words)
# ---------------------------------------------------------------------------

_HEADING_RE = re.compile(r"^#{1,6}\s+")
_FENCED_RE = re.compile(r"^```")
_PROBLEM_HEADING_RE = re.compile(r"^#{1,2}\s+Problem\b", re.IGNORECASE)


def extract_summary(text: str, max_words: int = 100) -> str:
    """Extract a ~100-word plain-text summary from markdown body.

    Strategy (in order of preference):

    1. Content immediately following a ``## Problem`` heading.
    2. First non-heading, non-empty prose paragraph after frontmatter.

    Skips heading lines, fenced code blocks, and blank lines at the start.
    Truncates to ``max_words`` words, appending ``"..."`` if truncated.

    Args:
        text: Full markdown file content.
        max_words: Maximum number of words in the returned summary.

    Returns:
        Plain-text summary string, or ``""`` if no suitable paragraph found.

    Example:
        >>> extract_summary("---\\ndate: x\\n---\\n## Problem\\nThis is the problem.")
        'This is the problem.'
    """
    clean = text.lstrip("\ufeff\r\n")

    # Strip frontmatter
    body = clean
    if clean.startswith("---"):
        end = clean.find("\n---", 3)
        if end != -1:
            body = clean[end + 4:].lstrip("\n")

    lines = body.splitlines()

    # --- Pass 1: look for ## Problem section ---
    problem_lines: List[str] = []
    in_problem = False
    in_fence = False

    for line in lines:
        if _FENCED_RE.match(line):
            in_fence = not in_fence
            continue  # skip fence delimiter lines (both opening and closing)
        if in_fence:
            continue
        if _HEADING_RE.match(line):
            if in_problem:
                break
            if _PROBLEM_HEADING_RE.match(line):
                in_problem = True
            continue
        if in_problem and line.strip():
            problem_lines.append(line.strip())

    if problem_lines:
        return _truncate(" ".join(problem_lines), max_words)

    # --- Pass 2: first non-heading prose paragraph ---
    prose_lines: List[str] = []
    in_fence = False
    in_prose = False

    for line in lines:
        if _FENCED_RE.match(line):
            in_fence = not in_fence
            continue  # skip fence delimiter lines (both opening and closing)
        if in_fence:
            continue
        if _HEADING_RE.match(line):
            if in_prose:
                break
            continue
        stripped = line.strip()
        if stripped:
            in_prose = True
            prose_lines.append(stripped)
        elif in_prose:
            break

    if prose_lines:
        return _truncate(" ".join(prose_lines), max_words)

    return ""


def _truncate(text: str, max_words: int) -> str:
    """Truncate text to at most ``max_words`` words, appending ``'...'`` if truncated.

    Args:
        text: Input text string.
        max_words: Maximum number of whitespace-delimited words to keep.

    Returns:
        Truncated string with ``'...'`` appended if truncation occurred.

    Example:
        >>> _truncate("one two three four five", 3)
        'one two three...'
    """
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


# ---------------------------------------------------------------------------
# Atomic file writer
# ---------------------------------------------------------------------------


def write_atomic(path: Path, content: str) -> None:
    """Write ``content`` to ``path`` atomically via a temp file + ``os.replace()``.

    Prevents partially written files on process kill or other interruptions.
    Uses a temp file in the same directory as ``path`` to ensure the rename
    is atomic on the same filesystem.

    Args:
        path: Destination file path. Parent directory must already exist.
        content: Text content to write (UTF-8 encoded).

    Raises:
        OSError: If the temp file or final rename fails.

    Example:
        >>> from pathlib import Path
        >>> import tempfile, os
        >>> with tempfile.TemporaryDirectory() as d:
        ...     write_atomic(Path(d) / "out.txt", "hello")
    """
    fd, tmp_path = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)

        # OneDrive/AV/indexers can transiently lock destination files on Windows.
        # Retry replace a few times, then fail loudly to preserve atomic semantics.
        retries = 6
        for attempt in range(retries):
            try:
                os.replace(tmp_path, path)
                return
            except PermissionError:
                if os.name != "nt":
                    raise
                if attempt == retries - 1:
                    raise
                time.sleep(0.05 * (attempt + 1))
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
