"""The tab Checks and review of a task, `/HOST/WORKSPACE/tasks/SLUG/checks`: the overview of the
newest run of the checks, the review and the merge, then each command of that run with its
output and its last line folded."""

from lem.board.inputs.parts import Input, Link
from lem.board.inputs.task.glance import Glance, LastLine
from lem.board.inputs.task.overview import Went
from lem.board.inputs.text import Icon, Look, Plain


class Command(Input, frozen=True, kw_only=True):
    """A command of the newest run: its id, its look and icon, its word (`passed`, `exit 1`, or
    `failed` where the end kept no exit), the command, the link to its output, its last line
    in a closed fold, and the run's start in the board's clock (`at 07:52`)."""

    id: Plain
    look: Look
    icon: Icon
    word: Plain
    command: Plain
    output: Link | None = None
    last: LastLine | None = None
    time: Plain | None = None


class Checks(Input, frozen=True, kw_only=True):
    """The tab: its overview (the result of the newest run, the review's newest round, who
    merges, the exceptions, and the rounds and the proposal folded), the card of the commands
    (its line and its rows), the words of a task that ended with neither checks nor review, and
    what went with a pruned task's events."""

    glance: Glance | None = None
    commands_said: Plain | None = None
    commands: tuple[Command, ...] = ()
    ended: Plain | None = None
    went: Went | None = None
