"""The `Harness` port on Claude Code (the design's part 4).

`launch` gives the line a login shell runs to start a task's session (`claude_launch`), with
`--plugin-dir` only where the project loads no installed plugin of Lem (`plugin_folder`,
`claude_plugin`), and `plugin_release` the release of the plugin that session loads. On a Mac
that runs Lem's own build of `main`, `--plugin-dir` names its link `current` whatever the project
installs, and the line names the build's commit in `LEM_PLUGIN_COMMIT` (`main_plugin`). BRIEF is
the task's `session.md`, whose folder names the task. The line names the file of the standing
texts of the running Lem's root in Lem's home folder (`claude_texts`), which the launch writes
when it is not there. Off `main`, `--plugin-dir` and the root the texts name are the app's root
through Homebrew's `opt` link when that link holds it (`paths.lasting`): an upgrade moves the
link and removes the keg the session started from, and the session's hooks, and each file of Lem
it reads later, follow the link to the new release.

A transcript counts for a task by the rule of the design's part 3: read across every task's
`sessions.jsonl`, each path once, by its first prompt, and by the line's task when the prompt
names none, so that a fork logged under another task counts for the task its first prompt
names (`claude_transcript`). A task that ended keeps its `sessions.jsonl`, so its forks still
count. `transcripts_by_task` gives that rule's answer for every task at once, and `transcripts`
one task's, both from the workspace's map in this process, which reads again only the files whose
stamps moved (`claude_task_map`). The signs of one transcript read its process fresh at each read,
and its end and its subagents' ends again whenever their stamps moved (`claude_signs`,
`claude_tail`); the tokens read every reply once (`claude_tokens`).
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
    claude_task_map,
    claude_texts,
    claude_tokens,
)
from lem.adapters.main_plugin import of_main
from lem.hooks import versions
from lem.kernel import paths
from lem.ports.harness import Missing, Seat, Signs, Tokens, Transcript
from lem.store import places

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.place import Place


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
        texts = claude_texts.file_of(paths.lasting(paths.root()), self.place.home)
        main = of_main(self.place.home) if plugin_dir else None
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
        main = of_main(self.place.home)
        return installed_or(self.place, plugin_dir) if main is None else main.folder

    def transcripts(self, task: str) -> tuple[Transcript, ...]:
        """The transcripts that count for `task`, each once, by the time its first session
        started."""
        return claude_task_map.by_task(self.place.checkout / places.STATE).get(task, ())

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

    def plugin_release(self, plugin_dir: Path, agent: str = "claude") -> str:
        """The release of the plugin a session launched in this checkout loads: the
        installed plugin's, by its folder's manifest, else by the version Claude Code's list
        names; `plugin_dir`'s, which `--plugin-dir` names, where the project loads none; on a
        Mac that runs `main`, that of the link `current` of Lem's own build."""
        main = of_main(self.place.home)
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
        `transcripts`, from one read of the workspace's map, which reads again each
        `sessions.jsonl` and each transcript's first prompt whose stamp moved: a look over all
        the tasks at once reads the map once, not once a task. A task with no transcript is
        not in it."""
        return claude_task_map.by_task(self.place.checkout / places.STATE)


def bind(place: Place) -> ClaudeHarnessLooks:
    """Claude Code for the place's workspace, with this machine's process table."""
    return ClaudeHarnessLooks(place, claude_processes.Machine())


def installed_or(place: Place, plugin_dir: Path | None) -> Path | None:
    """`plugin_dir` for `--plugin-dir` off `main`, named through Homebrew's `opt` link when that
    link holds it (`paths.lasting`), so that the session's hooks outlive the upgrade that removes
    its release's keg; None when there is none, or when the project of `place` loads the
    installed plugin."""
    if plugin_dir is None:
        return None
    if claude_plugin.selected(place.checkout, place.environ) is not None:
        return None
    return paths.lasting(plugin_dir)
