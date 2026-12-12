"""Dispatch a seat to its agent and read each transcript through the agent that wrote it."""

from typing import TYPE_CHECKING

from lem.adapters import harness_claude, harness_codex
from lem.kernel.errors import Refusal
from lem.ports.harness import Missing, Tokens

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.ports.harness import Seat, Signs, Transcript
    from lem.ports.place import Place


class Agents:
    """The harnesses for one workspace. Records from earlier releases use Claude Code."""

    def __init__(self, place: Place) -> None:
        self.claude = harness_claude.bind(place)
        self.agents: dict[
            str, harness_claude.ClaudeHarnessLooks | harness_codex.CodexHarnessLooks
        ] = {"claude": self.claude, "codex": harness_codex.bind(place)}

    def harness(
        self, agent: str
    ) -> harness_claude.ClaudeHarnessLooks | harness_codex.CodexHarnessLooks:
        """The harness that supports the seat's agent."""
        found = self.agents.get(agent)
        if found is None:
            raise Refusal(
                "seat-agent",
                f"Lem has no harness for {agent!r}",
                "select a supported seat in the owner's settings",
            )
        return found

    def transcripts_by_task(self) -> dict[str, tuple[Transcript, ...]]:
        """Every transcript that counts for each task, by the rule of `transcripts`, in one
        pass of each agent: a list of every task's session reads each agent's own. The look at
        the plan limit keeps Claude Code's alone."""
        merged: dict[str, tuple[Transcript, ...]] = {}
        for harness in self.agents.values():
            for task, found in harness.transcripts_by_task().items():
                merged[task] = (*merged.get(task, ()), *found)
        return merged


class Harnesses(Agents):
    """Read and launch the selected native harness."""

    def available(self, seat: Seat) -> Missing | None:
        """Whether the configured agent can start this seat."""
        return self.harness(seat.agent).available(seat)

    def launch(self, seat: Seat, brief: str, cwd: Path, plugin_dir: Path | None) -> str:
        """Build the launch line with the selected harness."""
        return self.harness(seat.agent).launch(seat, brief, cwd, plugin_dir)

    def transcripts(self, task: str) -> tuple[Transcript, ...]:
        """Every transcript that counts for the task."""
        return tuple(
            one for harness in self.agents.values() for one in harness.transcripts(task)
        )

    def signs(self, transcript: Transcript) -> Signs:
        """Read the signs in their native format."""
        return self.harness(transcript.agent).signs(transcript)

    def main_sign(self, transcript: Transcript) -> datetime | None:
        """The newest sign from the main thread of this session."""
        return self.harness(transcript.agent).main_sign(transcript)

    def tokens(self, transcripts: tuple[Transcript, ...]) -> Tokens:
        """Sum usage across harnesses without giving one a transcript from another."""
        totals = [
            harness.tokens(tuple(one for one in transcripts if one.agent == agent))
            for agent, harness in self.agents.items()
        ]
        return Tokens(
            **{
                name: sum(getattr(total, name) for total in totals)
                for name in Tokens.__struct_fields__
            }
        )

    def plugin_release(self, plugin_dir: Path, agent: str = "claude") -> str:
        """The plugin release that a fresh session of this agent will load."""
        return self.harness(agent).plugin_release(plugin_dir)
