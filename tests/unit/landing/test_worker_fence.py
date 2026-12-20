"""`lem fence` and `lem serial` of a Codex worker run its command in the worker's write profile
with the network off (criterion 5, and the plan talk's questions 1 and 8); the command inside
holds the place already, and a `lem` inside the worker's own sandbox is refused with the rule
that the owner adds. `tests/contract/test_worker_profile.py` runs the profile in `codex`."""

from typing import TYPE_CHECKING

import pytest

from lem.adapters import seat_profile
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

TABLE = '{":root" = "read", "/repo/.lem/worktrees/one" = "write"}'


def test_a_codex_workers_test_runs_in_its_profile_without_the_network_and_held(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    words, environ = seat_profile.sandboxed(
        ["pytest", "-q"],
        {seat_profile.ENV: TABLE, "LEM_TASK": "one", "FAKE_SECRET": "fixture"},
    )
    assert words[:4] == ["codex", "sandbox", "-P", "lem_worker"]
    assert f"permissions.lem_worker.filesystem={TABLE}" in words
    assert "permissions.lem_worker.network.enabled=true" not in words
    assert "FAKE_SECRET" not in environ
    assert words[words.index("-C") + 1] == str(tmp_path)
    assert words[words.index("--") :] == ["--", "pytest", "-q"]
    assert environ[seat_profile.HELD] == "1"
    assert environ["LEM_TASK"] == "one"
    assert seat_profile.held({**environ, seat_profile.SANDBOX: "seatbelt"})


@pytest.mark.parametrize(
    "environ",
    [
        {},
        {seat_profile.ENV: TABLE, seat_profile.SANDBOX: "seatbelt"},
    ],
)
def test_a_run_of_no_codex_worker_or_inside_its_profile_runs_as_it_is(
    environ: dict[str, str],
) -> None:
    assert seat_profile.sandboxed(["pytest"], environ) == (["pytest"], environ)


def test_a_lem_inside_the_workers_own_sandbox_is_refused_with_the_rule() -> None:
    assert not seat_profile.held({seat_profile.ENV: TABLE})
    assert not seat_profile.held({seat_profile.SANDBOX: "seatbelt"})
    with pytest.raises(Refusal) as refused:
        seat_profile.held({seat_profile.ENV: TABLE, seat_profile.SANDBOX: "seatbelt"})
    assert refused.value.code == "worker-sandbox"
    assert seat_profile.RULE in refused.value.fix
