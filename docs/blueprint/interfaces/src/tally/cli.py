"""Command-line entry point and composition root."""

from collections.abc import Sequence


def main(argv: Sequence[str] | None = None) -> int:
    """Run tally and return the process exit code.

    Usage: ``tally [FILE] [--top N] [--json]``. Reads FILE, or stdin when FILE is omitted.
    ``--top`` is an int >= 1 (argparse rejects others with exit 2); default 5.
    Text output, one line each: ``total: <n>`` then ``<word> <count>`` per top word.
    JSON output: ``json.dumps({"total": n, "top": [{"word": w, "count": c}, ...]})`` on one line.
    A ``TallyError`` prints ``tally: <message>`` to stderr and returns 1.
    ``FileNotFoundError`` while reading FILE raises ``InputNotFoundError(path)``; any
    other ``OSError`` while reading FILE raises ``InputReadError(path, exc.strerror or str(exc))``.
    """
    raise NotImplementedError
