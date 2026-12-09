"""Errors raised by tally. Final: no bodies to fill."""


class TallyError(Exception):
    """Base class for every tally failure the CLI reports."""


class InputNotFoundError(TallyError):
    """The input file does not exist."""

    def __init__(self, path: str) -> None:
        super().__init__(f"file not found: {path}")
        self.path = path


class InvalidTopError(TallyError):
    """The requested number of top words is below 1."""

    def __init__(self, top: int) -> None:
        super().__init__(f"--top must be at least 1, got {top}")
        self.top = top


class InputTimeoutError(TallyError):
    """No input arrived on stdin within the wait."""

    def __init__(self, seconds: int) -> None:
        super().__init__(f"no input within {seconds}s")
        self.seconds = seconds


class InputReadError(TallyError):
    """The input file exists but cannot be read."""

    def __init__(self, path: str, reason: str) -> None:
        super().__init__(f"cannot read {path}: {reason}")
        self.path = path
        self.reason = reason


class OutputWriteError(TallyError):
    """Writing the result to stdout failed."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"cannot write output: {reason}")
        self.reason = reason
