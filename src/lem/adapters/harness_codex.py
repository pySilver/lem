"""The Codex CLI seat: open an interactive session and read its native rollout."""

import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import (
    claude_launch,
    codex_launch,
    codex_messages,
    codex_plugins,
    codex_rollout,
    codex_talk,
    codex_tokens,
)
from lem.kernel import paths
from lem.ports.harness import Missing, Seat, Signs, Tokens, Transcript
from lem.store import places, sessions

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.place import Place
    from lem.records.sessions import SessionLine


AGENT = codex_launch.AGENT


class CodexHarness:
    """Codex seats of one workspace."""

    def __init__(self, place: Place) -> None:
        self.place = place

    def launch(self, seat: Seat, brief: str, cwd: Path, plugin_dir: Path | None) -> str:
        """Check the installed SessionStart and `reach` hooks (`codex_plugins.installed`) and give
        the lead's line with its task, agent and seat (`codex_launch`). A version difference
        allows launch: the session reads the app's texts and an older app refuses a missing
        word itself (`cli/older_app.py`).
        """
        plugin = codex_plugins.installed(cwd, self.place.environ)
        words = codex_launch.lead_words(seat, Path(brief), cwd)
        hook = hook_word()
        root = claude_launch.shell_word(str(plugin))
        return " ".join(
            (
                f"LEM_HOOK_BIN={hook}",
                f"LEM_PLUGIN_ROOT={root}",
                *map(claude_launch.shell_word, words),
            )
        )

    def transcripts(self, task: str) -> tuple[Transcript, ...]:
        """Assign each recorded Codex transcript by its launch prompt or recorded task."""
        found: dict[str, Transcript] = {}
        for line in sessions.logged(self.place.checkout / places.STATE, AGENT):
            if line.transcript not in found:
                named = codex_messages.task_named(Path(line.transcript))
                if (named or line.task) == task:
                    found[line.transcript] = Transcript(
                        path=line.transcript, claude=line.claude, agent=AGENT
                    )
        return tuple(found.values())

    def signs(self, transcript: Transcript) -> Signs:
        """Only the main CLI can answer a wake. Its workers can share its pane."""
        path = Path(transcript.path)
        if not codex_talk.belongs(path, transcript.session_id):
            return Signs(sign=codex_rollout.main_sign(path), read=False)
        return codex_rollout.signs(path)

    def main_sign(self, transcript: Transcript) -> datetime | None:
        """The newest sign of the main thread."""
        return codex_rollout.main_sign(Path(transcript.path))

    def tokens(self, transcripts: tuple[Transcript, ...]) -> Tokens:
        """The usage recorded for the native sessions."""
        return codex_tokens.tokens(transcripts)

    def available(self, seat: Seat) -> Missing | None:
        """Executable availability. The invocation reports account and model refusals."""
        if seat.agent == AGENT and shutil.which(
            AGENT, path=self.place.environ.get("PATH", "")
        ):
            return None
        return Missing(
            error="missing", said=f"Codex cannot run {seat.agent} on this PATH"
        )


class CodexHarnessLooks(CodexHarness):
    """The installed plugin used for handoff."""

    def plugin_release(self, plugin_dir: Path) -> str:
        """The release of the enabled Codex plugin in the target checkout."""
        folder = codex_plugins.installed(self.place.checkout, self.place.environ)
        return codex_plugins.version(folder)

    def transcripts_by_task(self) -> dict[str, tuple[Transcript, ...]]:
        """The Codex transcripts that count for each task of the workspace (`by_task`)."""
        return by_task(self.place.checkout / places.STATE)


def by_task(state: Path) -> dict[str, tuple[Transcript, ...]]:
    """The Codex transcripts of each task of the workspace whose state folder is `state`, in
    one pass of every `sessions.jsonl`: each transcript once, for the task its launch prompt
    names, else for the task of its first line. A task with no transcript is not in it."""
    first: dict[str, SessionLine] = {}
    for line in sessions.logged(state, AGENT):
        first.setdefault(line.transcript, line)
    found: dict[str, tuple[Transcript, ...]] = {}
    for one in first.values():
        task = codex_messages.task_named(Path(one.transcript)) or one.task
        found[task] = (
            *found.get(task, ()),
            Transcript(path=one.transcript, claude=one.claude, agent=AGENT),
        )
    return found


def bind(place: Place) -> CodexHarnessLooks:
    """Codex for the workspace."""
    return CodexHarnessLooks(place)


def hook_word() -> str:
    """Use this app's hook, also when a checkout and Homebrew coexist: the `lem-hook` beside
    `sys.executable`, named through Homebrew's `opt` link when that link holds it
    (`paths.lasting`). `hooks/run` tries only `$LEM_HOOK_BIN` when it is set, so a keg path
    there would leave the session's hooks with no app once `brew upgrade` removes that keg."""
    command = paths.lasting(Path(sys.executable).with_name("lem-hook"))
    return claude_launch.shell_word(str(command))
