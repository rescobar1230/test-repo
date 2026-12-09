"""Test table S-C: count."""

import pytest

from tally.counter import Tally, WordCount, count
from tally.errors import InvalidTopError


@pytest.mark.parametrize(
    ("words", "top", "expected"),
    [
        ([], 5, Tally(0, ())),
        (["a"], 5, Tally(1, (WordCount("a", 1),))),
        (["b", "a", "b"], 5, Tally(3, (WordCount("b", 2), WordCount("a", 1)))),
        (
            ["b", "a", "c", "b", "a", "c", "d"],
            2,
            Tally(7, (WordCount("a", 2), WordCount("b", 2))),
        ),
        (
            ["z", "y", "x"],
            5,
            Tally(3, (WordCount("x", 1), WordCount("y", 1), WordCount("z", 1))),
        ),
        (["a", "b", "c"], 1, Tally(3, (WordCount("a", 1),))),
    ],
    ids=["C1", "C2", "C3", "C4", "C5", "C6"],
)
def test_count(words: list[str], top: int, expected: Tally) -> None:
    """Return the total and ranked top words for words."""
    assert count(words, top) == expected


@pytest.mark.parametrize(
    ("words", "top"),
    [(["a"], 0)],
    ids=["C7"],
)
def test_count_rejects_top_below_one(words: list[str], top: int) -> None:
    """Raise InvalidTopError carrying the rejected top when top is below 1."""
    with pytest.raises(InvalidTopError) as excinfo:
        count(words, top)
    assert str(excinfo.value) == "--top must be at least 1, got 0"
    assert excinfo.value.top == 0


def test_count_excludes_stop_words_from_total() -> None:
    """Leave every word equal to a member of stop_words out of the total."""
    assert count(["the", "cat", "the"], stop_words=frozenset({"the"})).total == 1


def test_count_excludes_stop_words_from_top() -> None:
    """Never rank a stop word in top and keep alphabetical tie breaks."""
    expected = Tally(
        7,
        (
            WordCount("a", 2),
            WordCount("b", 2),
            WordCount("c", 2),
            WordCount("d", 1),
        ),
    )
    words = ["b", "a", "c", "b", "a", "c", "d", "the"]
    assert count(words, 5, stop_words=frozenset({"the"})) == expected


def test_count_stop_word_matching_is_exact() -> None:
    """Exclude a stop word exactly, never a token it is a prefix of."""
    expected = Tally(1, (WordCount("then", 1),))
    words = ["the", "then", "the"]
    assert count(words, 5, stop_words=frozenset({"the"})) == expected


def test_count_with_empty_stop_words_changes_nothing() -> None:
    """Return the same tally as the default when stop_words is empty."""
    expected = Tally(3, (WordCount("b", 2), WordCount("a", 1)))
    assert count(["b", "a", "b"], 5, stop_words=frozenset()) == expected
