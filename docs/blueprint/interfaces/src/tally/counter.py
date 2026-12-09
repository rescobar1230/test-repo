"""Normalized words to totals and ranked top words."""

from dataclasses import dataclass


@dataclass(frozen=True)
class WordCount:
    """One word and how many times it occurs."""

    word: str
    count: int


@dataclass(frozen=True)
class Tally:
    """The total word count and the ranked top words."""

    total: int
    top: tuple[WordCount, ...]


def count(words: list[str], top: int = 5, *, stop_words: frozenset[str] = frozenset()) -> Tally:
    """Return the total word count and the ``top`` most frequent words, excluding stop words.

    Every word equal to a member of ``stop_words`` is left out of the total and the
    ranking. Matching is exact equality against the tokens, never a prefix or pattern.
    Ranking: count descending, then word ascending (alphabetical) to break ties.
    Fewer than ``top`` distinct words returns all of them.
    Raises ``InvalidTopError`` when ``top < 1``.
    """
    raise NotImplementedError
