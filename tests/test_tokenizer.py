"""Test table S-T: tokenize."""

import pytest

from tally.tokenizer import tokenize


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", []),
        ("Hello world", ["hello", "world"]),
        ("  spaced\tout\nlines  ", ["spaced", "out", "lines"]),
        ('end. (start) "quoted"', ["end", "start", "quoted"]),
        ("don't e-mail", ["don't", "e-mail"]),
        ("... -- !!", []),
        ("The THE the", ["the", "the", "the"]),
        ("café Ünïcode", ["café", "ünïcode"]),
    ],
    ids=["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"],
)
def test_tokenize(text: str, expected: list[str]) -> None:
    """Return the normalized words of text in order."""
    assert tokenize(text) == expected
