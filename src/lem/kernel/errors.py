"""What a command of Lem ends with when it does not succeed."""


class Refusal(Exception):
    """A step that may not run now: a short code, why, and the fix that names the way on; and,
    for a refusal that leaves the task waiting for the owner, the one line the session says
    (`say`)."""

    def __init__(
        self, code: str, why: str, fix: str, *, say: str | None = None
    ) -> None:
        """Keep the parts of the refusal."""
        super().__init__(why)
        self.code = code
        self.why = why
        self.fix = fix
        self.say = say


class Fault(Exception):
    """A failure of Lem itself: its traceback goes to `lem.log`, the owner reads one line."""
