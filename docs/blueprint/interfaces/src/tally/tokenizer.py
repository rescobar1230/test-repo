"""Text to normalized words."""


def tokenize(text: str) -> list[str]:
    """Return the words of text: split on whitespace, edge punctuation stripped, lowercased.

    A character is punctuation when ``not ch.isalnum()``. Only leading and trailing
    punctuation is stripped; inner characters (``don't``, ``e-mail``) are kept.
    Tokens left empty after stripping are dropped. Order is preserved.
    """
    raise NotImplementedError
