"""The Codex CLI seat: open an interactive session and read its native rollout."""

import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import (
    claude_launch,
    codex_messages,
    codex_plugins,
    codex_rollout,
    codex_tokens,
)
from lem.hooks import versions
from lem.kernel.errors import Refusal
from lem.ports.harness import Missing, Seat, Signs, Tokens, Transcript
from lem.store import places, sessions

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.place import Place


AGENT = "codex"


class CodexHarness:
    """Codex seats of one workspace."""

    def __init__(self, place: Place) -> None:
        self.place = place

    def launch(self, seat: Seat, brief: str, cwd: Path, plugin_dir: Path | None) -> str:
        """Ask the installed Codex for the effective hook before opening a task session."""
        plugin = codex_plugins.installed(cwd, self.place.environ)
        if plugin_dir and codex_plugins.version(plugin) != versions.version_of(
            str(plugin_dir)
        ):
            raise Refusal(
                "codex-plugin-mismatch",
                "the Codex plugin and Lem have different versions",
                "the owner installs the matching release of lem@lem and starts the session again",
            )
        slug = Path(brief).parent.name
        words = [
            "LEM_AGENT=codex",
            f"LEM_TASK={slug}",
            AGENT,
            "--no-daemon",
            "--cd",
            str(cwd),
            "--sandbox",
            "workspace-write",
        ]
        if seat.model:
            words.extend(("--model", seat.model))
        if seat.effort:
            words.extend(("-c", f"model_reasoning_effort={seat.effort}"))
        words.append(f"Read {brief} and follow it.")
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

    def transcripts_by_task(self) -> dict[str, tuple[Transcript, ...]]:
        """The Codex transcripts that count for each task, by the rule of `transcripts`, in
        one pass of every `sessions.jsonl`. A task with no transcript is not in it."""
        seen: set[str] = set()
        found: dict[str, list[Transcript]] = {}
        for line in sessions.logged(self.place.checkout / places.STATE, AGENT):
            if line.transcript in seen:
                continue
            seen.add(line.transcript)
            named = codex_messages.task_named(Path(line.transcript))
            found.setdefault(named or line.task, []).append(
                Transcript(path=line.transcript, claude=line.claude, agent=AGENT)
            )
        return {task: tuple(paths) for task, paths in found.items()}

    def signs(self, transcript: Transcript) -> Signs:
        """The latest signs of the native session."""
        return codex_rollout.signs(Path(transcript.path))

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


def bind(place: Place) -> CodexHarnessLooks:
    """Codex for the workspace."""
    return CodexHarnessLooks(place)


def hook_word() -> str:
    """Use this app's hook, also when a checkout and Homebrew coexist."""
    command = Path(sys.executable).with_name("lem-hook")
    return claude_launch.shell_word(str(command))
