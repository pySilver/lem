"""How the `gh` adapter reads gh's JSON into a typed struct: an answer of another shape (`null`
for a pull request or a commit GitHub has none of, a field of another type) is `Unanswered` with
what was asked and the decoder's words, as every answer of gh with no use is
(`ports/faults.py`), so that a caller, the board's look at the forge among them, takes it as it
takes every other answer that failed.
"""

import msgspec

from lem.ports.faults import Unanswered


def decoded[Shape](said: str, shape: type[Shape], what: str) -> Shape:
    """`said`, gh's JSON, as `shape`; `what` names what was asked, for the fault."""
    try:
        return msgspec.json.decode(said, type=shape)
    except msgspec.DecodeError as error:
        raise Unanswered("gh", f"no {what} in its answer: {error}") from error
