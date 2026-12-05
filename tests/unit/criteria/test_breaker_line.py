"""The breaker's one line in the session (criterion 4 of
`docs/plans/2026-12-05-one-question-one-place.md`): `lem decisions breaker` says, when the
breaker trips, what stopped the build in plain words, the board's address of the task's thread
in the owner's Inbox, and that he may type his answer in the session; it asks nothing more."""

from typing import TYPE_CHECKING

import msgspec

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.served import served
from lem.cli.decisions import breaker as command
from lem.records.decisions import Breaker
from lem.store import places
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

PRICE = """# The next step deletes the old price table

## Today and after

**Today**:

1. Order 1042 is priced.
2. The shop reads the old price table.

**After**:

1. Order 1042 is priced.
2. The old price table is gone.

## The case that broke

1. The build drops the table price_old.
2. The report of last year reads it.

```mermaid
flowchart TD
  A["The next step"] --> B["price_old is gone"]
```

## The root cause

The plan moves every price to the new table.

## The options

| | A: keep | B: drop |
| --- | --- | --- |
| Sees | old | new |

## The recommendation

A: keep.

## The assumptions

- Nothing else reads the old table.
"""


def tripped(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Breaker, str | None]:
    """`lem decisions breaker` on the task, with its document: the breaker and the line."""
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    (folder / "breaker.md").write_text(PRICE, encoding="utf-8")
    (folder / "handoff.md").write_text("## Settled\n\n- prices\n", encoding="utf-8")
    git = ModelGit(checkout=checkout)
    monkeypatch.setattr(command, "bound", lambda _: fake_ports(git, LocalForge(git)))
    monkeypatch.chdir(checkout)
    said = command.run(
        command.Call(slug=world.SLUG, cause="irreversible", irreversible="data")
    )
    made = msgspec.json.decode(said.outcome or b"", type=Breaker)
    return made, said.say


def test_criterion_4_the_breaker_says_its_one_line_with_the_threads_link_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, status="building")
    board = served(checkout)
    made, said = tripped(checkout, monkeypatch)
    assert made.id == 1
    assert said == (
        "Breaker 1: the next step deletes the old price table. Answer in the Inbox "
        f"({board}/inbox/{world.SLUG}), or type your answer here."
    )


def test_with_no_server_the_line_names_the_thread_by_the_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, status="building")
    _, said = tripped(checkout, monkeypatch)
    assert said == (
        "Breaker 1: the next step deletes the old price table. Answer in the Inbox "
        f"(the thread of {world.SLUG}), or type your answer here."
    )
