"""Text to normalized words."""


def tokenize(text: str) -> list[str]:
    """Return the words of text: split on whitespace, edge punctuation stripped, lowercased.

    A character is punctuation when ``not ch.isalnum()``. Only leading and trailing
    punctuation is stripped; inner characters (``don't``, ``e-mail``) are kept.
    Tokens left empty after stripping are dropped. Order is preserved.
    """
    tokens: list[str] = []
    for word in text.split():
        start = 0
        end = len(word)
        while start < end and not word[start].isalnum():
            start += 1
        while end > start and not word[end - 1].isalnum():
            end -= 1
        if start < end:
            tokens.append(word[start:end].lower())
    return tokens
