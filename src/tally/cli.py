"""Command-line entry point and composition root."""

import argparse
import json
import os
import sys
from collections.abc import Sequence

from tally.counter import count
from tally.errors import InputNotFoundError, InputReadError, InvalidTopError, TallyError
from tally.tokenizer import tokenize


def _positive_int(value: str) -> int:
    """Return value as an int >= 1, or raise an argparse error otherwise."""
    try:
        parsed = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid int value: {value!r}") from None
    if parsed < 1:
        raise argparse.ArgumentTypeError(str(InvalidTopError(parsed)))
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    """Return the argument parser for ``tally [FILE] [--top N] [--json]``."""
    parser = argparse.ArgumentParser(prog="tally")
    parser.add_argument("file", nargs="?", help="input file (default: stdin)")
    parser.add_argument("--top", type=_positive_int, default=5, help="number of top words")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    return parser


def _read_input(path: str | None) -> str:
    """Return the text read from path, or from stdin when path is None."""
    if path is None:
        return sys.stdin.buffer.read().decode("utf-8")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        raise InputNotFoundError(path) from None
    except OSError as error:
        raise InputReadError(path, error.strerror or str(error)) from None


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
    args = _build_parser().parse_args(argv)
    try:
        tally = count(tokenize(_read_input(args.file)), args.top)
    except TallyError as error:
        print(f"tally: {error}", file=sys.stderr)
        return 1
    try:
        if args.json:
            payload = {
                "total": tally.total,
                "top": [{"word": item.word, "count": item.count} for item in tally.top],
            }
            print(json.dumps(payload))
        else:
            print(f"total: {tally.total}")
            for item in tally.top:
                print(f"{item.word} {item.count}")
        sys.stdout.flush()
    except BrokenPipeError as error:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        print(f"tally: cannot write output: {error.strerror}", file=sys.stderr)
        return 1
    return 0
