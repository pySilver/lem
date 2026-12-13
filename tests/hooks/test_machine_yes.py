"""The correction hook's read of the machine's yes and the app's: the two say yes to the same
machine files."""

import tomllib
from typing import TYPE_CHECKING

import pytest

from lem.hooks import machine_yes
from lem.kernel.errors import Refusal
from lem.settings import load, places

if TYPE_CHECKING:
    from pathlib import Path

YES = "[corrections]\ncollect = true\n"
# Each machine's file, and whether both reads say yes to it.
MACHINE_FILES = {
    "yes": (YES, True),
    "no": ("[corrections]\ncollect = false\n", False),
    "empty": ("", False),
    "yes-with-a-machine-table": (f"[load]\nstart = 3\n{YES}", True),
    "unknown-table": (f"{YES}[tools]\nwebrev = true\n", False),
    "table-of-another-file": (f"{YES}[seats]\nreviewer = 'codex/a:high'\n", False),
    "unknown-key-of-corrections": (f"{YES}send = true\n", False),
}


def app_says_yes(home: Path, text: str) -> bool:
    """The app's yes: the machine's file loads and says `collect = true`."""
    home.mkdir(parents=True)
    (home / places.MACHINE).write_text(text)
    try:
        return load.machine_of(home, {"HOME": str(home.parent)}).corrections.collect
    except Refusal:
        return False


@pytest.mark.parametrize(
    ("text", "yes"), MACHINE_FILES.values(), ids=MACHINE_FILES.keys()
)
def test_the_hook_and_the_app_say_yes_to_the_same_machine_files(
    tmp_path: Path, text: str, *, yes: bool
) -> None:
    hook_says = machine_yes.said_yes(tomllib.loads(text))
    assert (hook_says, app_says_yes(tmp_path / "lem", text)) == (yes, yes)
