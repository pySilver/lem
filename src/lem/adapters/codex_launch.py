"""Launch the lead, plan defender and brainstorm companion on Codex. Each line starts `codex
--no-daemon`: the agterm mailbox recipe hands a pane's mail to a Codex thread with `codex
queue`, and it refuses a Codex that the shared daemon runs (`is_codex_daemon` in the recipe's
`mailbox-chat.py`, agterm's cookbook, installed 2026-12-02), so a lead or a defender the daemon
started never gets Lem's lines or the reviewer's first turn. Then the seat's model and effort,
each only when the seat names it (codex-cli 0.176.0 has no flag of its own for the effort, so
it goes as `-c model_reasoning_effort=EFFORT`, which its `--help` calls deprecated but still
reads), and the first prompt, `Read BRIEF and follow it.`. The developer sets the sandbox and
approval policy. Lem assumes auto mode. Each word is quoted as `claude_launch.shell_word`
quotes it.
"""

from typing import TYPE_CHECKING

from lem.adapters.claude_launch import shell_word
from lem.settings.seats import joined

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.harness import Seat

AGENT = "codex"
# The switch that keeps the session off the shared daemon, which the mailbox recipe refuses.
NO_DAEMON = "--no-daemon"
# The launch mark, which the session-start hook reads in the process's own environment, and the
# policy that sets it empty for the session's shell commands, so that a helper they start is
# never taken as the lead (codex-cli 0.179.0, the task's probe, 2026-12-21: the hook saw `1`, a
# shell command saw it empty and kept the project's own `set` keys).
MARK = "LEM_LAUNCH=1"
HIDE = ("-c", 'shell_environment_policy.set.LEM_LAUNCH=""')


def words(seat: Seat, brief: Path, cwd: Path | None = None) -> list[str]:
    """The words of an interactive Codex on `seat`, in `cwd` when one is given, whose first
    prompt reads `brief`."""
    found = [AGENT, NO_DAEMON]
    if cwd is not None:
        found.extend(("--cd", str(cwd)))
    if seat.model:
        found.extend(("--model", seat.model))
    if seat.effort:
        found.extend(("-c", f"model_reasoning_effort={seat.effort}"))
    found.append(f"Read {brief} and follow it.")
    return found


def lead_words(seat: Seat, brief: Path, cwd: Path) -> list[str]:
    """The words of a task's Codex lead before their quotes: its agent, its task (the brief's
    folder), its seat and the launch mark for the plugin's hooks, which write them on the
    session's line, then the interactive line in the main checkout `cwd`, whose shell commands
    see the mark empty (`HIDE`). The seat goes as the settings write it (`seats.joined`), so that
    a read on the session's own family takes its model."""
    slug = brief.parent.name
    seat_text = joined(seat.agent, seat.model, seat.effort)
    *before, prompt = words(seat, brief, cwd)
    return [
        f"LEM_AGENT={AGENT}",
        f"LEM_TASK={slug}",
        f"LEM_SEAT={seat_text}",
        MARK,
        *before,
        *HIDE,
        prompt,
    ]


def line(seat: Seat, brief: Path, cwd: Path | None = None) -> str:
    """`words` as one line of sh, zsh and fish alike."""
    return " ".join(shell_word(word) for word in words(seat, brief, cwd))
