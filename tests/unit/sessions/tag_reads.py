"""What Lem 0.4.37 reads of a task's folder: each line of `sessions.jsonl` as its reader decodes
it, each act of `session-acts.jsonl`, and the line its `reply_line.reached` names, the newest line
of the task that is no fork and not older than the open. The code is the tag's `src`, extracted by
`git archive` (`unit/store/before_tree.py`) and run in a child Python, so that a key this release
renames or a form it raises shows as a line the tag skips. 0.4.37 is the release before the launch
mark: `BEFORE` names 0.4.36 until the release after this change moves it, so the tag is named here.
"""

import json
import subprocess
import sys
from typing import TYPE_CHECKING, Any

from unit.store.before_tree import tree

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

TAG = "v0.4.37"
# The child: the tag's reads of one task folder, as JSON; it stops when the `lem` it imported is
# not the tag's.
CHILD = """
import json
import sys
from datetime import datetime
from pathlib import Path

src, folder, slug, since = sys.argv[1:]
sys.path.insert(0, src)
import lem
import msgspec
from lem.app.sessions import log, reply_line
from lem.store import sessions

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
task = Path(folder)
line = reply_line.reached(task, slug, datetime.fromisoformat(since)) if since else None
print(json.dumps({
    "lines": [msgspec.to_builtins(one) for one in sessions.read(task)],
    "acts": [msgspec.to_builtins(one) for one in log.read(task)],
    "reached": None if line is None else [line.agent, line.session_id],
}))
"""


def tag_src(folder: Path) -> Path:
    """The `src` of the tag `TAG`, extracted into `folder`."""
    return tree(folder, ("src",), TAG) / "src"


def read_by_tag(
    src: Path, folder: Path, slug: str, since: datetime | None = None
) -> dict[str, Any]:
    """What the tag's code at `src` reads of the task folder `folder` of the task `slug`: its
    decoded `lines` and `acts`, and the `reached` pair (agent, id) of the open at `since`."""
    moment = "" if since is None else since.isoformat()
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src), str(folder), slug, moment],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    return json.loads(ran.stdout)
