"""The `Harness` port on Claude Code (the design's part 4).

`launch` gives the line a login shell runs to start a task's session (`claude_launch`), with
`--plugin-dir` only where the project loads no installed plugin of Lem (`plugin_folder`,
`claude_plugin`), and `plugin_release` the release of the plugin that session loads. On a Mac
that runs Lem's own build of `main`, `--plugin-dir` names its link `current` whatever the project
installs, and the line names the build's commit in `LEM_PLUGIN_COMMIT` (`main_plugin`). BRIEF is
the task's `session.md`, whose folder names the task. The line names the file of the standing
texts of the running Lem's root in Lem's home folder (`claude_texts`), which the launch writes
when it is not there.

A transcript counts for a task by the rule of the design's part 3: read across every task's
`sessions.jsonl`, each path once, by its first prompt, and by the line's task when the prompt
names none, so that a fork logged under another task counts for the task its first prompt
names (`claude_transcript`). A task that ended keeps its `sessions.jsonl`, so its forks still
count. `transcripts_by_task` gives that rule's answer for every task at once, in one pass. The
signs of one transcript read its end, its subagents and its process (`claude_signs`); the
tokens read every reply once (`claude_tokens`).
"""

import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import (
    claude_launch,
    claude_plugin,
    claude_processes,
    claude_signs,
    claude_tail,
    claude_texts,
    claude_tokens,
    claude_transcript,
    main_plugin,
)
from lem.hooks import versions
from lem.kernel import paths
from lem.ports.harness import Missing, Seat, Signs, Tokens, Transcript
from lem.store import places, sessions

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.place import Place
    from lem.records.sessions import SessionLine


class ClaudeHarness:
    """Claude Code for the seats of one workspace, and its transcripts."""

    def __init__(self, place: Place, table: claude_processes.Table) -> None:
        """Keep where the adapter works, and the machine's process table."""
        self.place = place
        self.table = table

    def launch(self, seat: Seat, brief: str, cwd: Path, plugin_dir: Path | None) -> str:
        """The line a login shell runs to start the seat's agent on `brief`, in `cwd`; refused
        when the `claude` on the PATH is older than the floor of the line's flags; on a Mac
        that runs `main`, with the link `current` and the commit of its build, read once."""
        refused = claude_launch.floor_refusal(self.place.environ)
        if refused is not None:
            raise refused
        texts = claude_texts.file_of(paths.root(), self.place.home)
        main = main_plugin.of_main(self.place.home) if plugin_dir else None
        if main is None:
            plugin = installed_or(self.place, plugin_dir)
            words = claude_launch.launch_words(seat, Path(brief), plugin, texts)
        else:
            words = claude_launch.launch_words(
                seat, Path(brief), main.folder, texts, main.commit
            )
        return " ".join(claude_launch.shell_word(word) for word in words)

    def plugin_folder(self, plugin_dir: Path) -> Path | None:
        """The folder `--plugin-dir` names for this checkout: on a Mac that runs `main`, the
        link `current` of Lem's own build; else `plugin_dir`, or None when the project loads
        the installed plugin."""
        main = main_plugin.of_main(self.place.home)
        return installed_or(self.place, plugin_dir) if main is None else main.folder

    def transcripts(self, task: str) -> tuple[Transcript, ...]:
        """The transcripts that count for `task`, each once, by the time its first session
        started."""
        named: dict[str, str | None] = {}
        found: dict[str, Transcript] = {}
        for line in logged(self.place.checkout / places.STATE):
            path = line.transcript
            if path not in named:
                named[path] = claude_transcript.task_named(Path(path))
            if (named[path] or line.task) == task:
                found.setdefault(path, Transcript(path=path, claude=line.claude))
        return tuple(found.values())

    def signs(self, transcript: Transcript) -> Signs:
        """The newest sign of the transcript and its subagents, whether a shell command of its
        session runs, and whether its turn runs."""
        return claude_signs.signs_of(transcript, self.table)

    def tokens(self, transcripts: tuple[Transcript, ...]) -> Tokens:
        """The tokens the transcripts and their subagents spent."""
        return claude_tokens.tokens_of(transcripts)

    def available(self, seat: Seat) -> Missing | None:
        """Whether the seat's agent can run here: Claude Code on the PATH."""
        if seat.agent != claude_launch.AGENT:
            return Missing(error="missing", said=f"{seat.agent} is no Claude Code")
        path = self.place.environ.get("PATH", "")
        found = shutil.which(claude_launch.AGENT, path=path)
        return None if found else Missing(error="missing", said="no claude on the PATH")


class ClaudeHarnessLooks(ClaudeHarness):
    """The port whole, with the release of the plugin a session loads, and what a task's
    session reads beside it."""

    def plugin_release(self, plugin_dir: Path) -> str:
        """The release of the plugin a session launched in this checkout loads: the
        installed plugin's, by its folder's manifest, else by the version Claude Code's list
        names; `plugin_dir`'s, which `--plugin-dir` names, where the project loads none; on a
        Mac that runs `main`, that of the link `current` of Lem's own build."""
        main = main_plugin.of_main(self.place.home)
        if main is not None:
            return versions.version_of(str(main.folder))
        install = claude_plugin.selected(self.place.checkout, self.place.environ)
        if install is None:
            return versions.version_of(str(plugin_dir))
        folder = install.folder
        if isinstance(folder, str) and Path(folder, versions.MANIFEST).is_file():
            return versions.version_of(folder)
        listed = install.version
        return listed if isinstance(listed, str) else f"{versions.UNREADABLE} release"

    def main_sign(self, transcript: Transcript) -> datetime | None:
        """The newest sign of the transcript's main thread alone, beside the port: the
        session's turn is that of the transcript whose main thread wrote the newest turn."""
        return claude_tail.file_sign(Path(transcript.path))

    def transcripts_by_task(self) -> dict[str, tuple[Transcript, ...]]:
        """The transcripts that count for each task of the workspace, by the rule of
        `transcripts`, in one pass of every `sessions.jsonl` and one read of each transcript's
        first prompt: a look over all the tasks at once reads each file once, not once a
        task. A task with no transcript is not in it."""
        named: dict[str, str | None] = {}
        found: dict[str, dict[str, Transcript]] = {}
        for line in logged(self.place.checkout / places.STATE):
            if line.transcript not in named:
                named[line.transcript] = claude_transcript.task_named(
                    Path(line.transcript)
                )
            found.setdefault(named[line.transcript] or line.task, {}).setdefault(
                line.transcript, Transcript(path=line.transcript, claude=line.claude)
            )
        return {task: tuple(paths.values()) for task, paths in found.items()}


def logged(state: Path) -> list[SessionLine]:
    """Every session line of every task of the workspace, by the time each started."""
    folder = state / "tasks"
    if not folder.is_dir():
        return []
    named = (path.name for path in folder.iterdir())
    slugs = sorted(name for name in named if places.SLUG.fullmatch(name))
    lines = [line for slug in slugs for line in sessions.read(folder / slug)]
    return sorted(lines, key=lambda line: line.at)


def bind(place: Place) -> ClaudeHarnessLooks:
    """Claude Code for the place's workspace, with this machine's process table."""
    return ClaudeHarnessLooks(place, claude_processes.Machine())


def installed_or(place: Place, plugin_dir: Path | None) -> Path | None:
    """`plugin_dir` for `--plugin-dir` off `main`; None when there is none, or when the project
    of `place` loads the installed plugin."""
    if plugin_dir is None:
        return None
    if claude_plugin.selected(place.checkout, place.environ) is not None:
        return None
    return plugin_dir
