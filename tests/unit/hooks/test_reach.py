"""The reach rule of a task's session (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-
code.md`, task 4; criteria 11 to 14), one call at a time through the hook's dispatcher: no agent
pushes or merges on GitHub, no edit tool writes outside the task's worktree and folder or into
Lem's own records, a git command that changes a repository runs only in the task's worktree and
on its own branch, tag and worktree, no stash, and no builder runs a command in the owner's name.
Each refused call is Claude Code's deny with a reason the agent reads; each other call goes
through. The cases of git's `rebase.updateRefs` are on real git
(`tests/contract/test_update_refs.py`); a fault of the guard is `tests/hooks/test_reach_faults.py`.
"""

import json
import sys
from typing import TYPE_CHECKING

from lem.hooks import main
from unit.hooks.reach_world import (
    BUILDER,
    OTHER,
    SLUG,
    answered,
    bash,
    decision,
    edit,
    pre_tool_use,
    reason,
    session,
)

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

# A GraphQL write, as gh sends it with a field: the merge of a pull request.
MUTATION = (
    "gh api graphql -f query='mutation { mergePullRequest(input: "
    '{pullRequestId: "PR_1"}) { clientMutationId } }\''
)
# The tip the owner's merge names in the stories of the criteria, whole.
TIP = "4f2a91c" + "0" * 33


def test_criterion_11_no_agent_pushes_or_merges_on_github_and_a_read_goes_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    tree = made.worktree
    pushes_and_writes = (
        (f"git -C {tree} push origin fix/gift-note", "push"),
        (f"cd {tree} && git push --force-with-lease origin HEAD", "push"),
        ('bash -lc "git push origin HEAD"', "push"),
        ('sh -ec "git push origin HEAD"', "push"),
        ("gh pr merge 412 --squash", "merge"),
        ("gh -R o/shop pr merge 412 --squash", "merge"),
        ("gh --repo o/shop pr merge 412", "merge"),
        (f"if git -C {tree} push origin HEAD; then echo done; fi", "push"),
        (f"! git -C {tree} push origin HEAD", "push"),
        (f"{{ git -C {tree} push origin HEAD; }}", "push"),
        ("gh api -X POST repos/o/shop/pulls/412/reviews", "gh api"),
        ("gh api --method PUT repos/o/shop/pulls/412/merge", "gh api"),
        ("gh api repos/o/shop/git/refs/heads/main -X PATCH -f sha=abc", "gh api"),
        ("gh api -X DELETE repos/o/shop/git/refs/heads/fix/gift-note", "gh api"),
        ("gh api repos/o/shop/issues -f title=done", "gh api"),
        (
            MUTATION,
            "gh api",
        ),
    )
    for agent in (BUILDER, None):
        for command, act in pushes_and_writes:
            shown = answered(monkeypatch, made, bash(command, made.main, agent))
            assert decision(shown) == "deny", (agent, command, shown)
            assert act in reason(shown), (command, shown)
    reads = (
        "gh api graphql -f query='query { viewer { login } }'",
        "gh api repos/o/shop/pulls/412",
        "gh pr view 412 --json state",
        f"git -C {tree} log --oneline -3",
        'bash script.sh -lc "git push origin HEAD"',
    )
    for command in reads:
        shown = answered(monkeypatch, made, bash(command, made.main, BUILDER))
        assert decision(shown) != "deny", (command, shown)


def test_criterion_12_no_edit_tool_writes_outside_the_task_or_into_lems_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    outside = (
        made.main / "src" / "shop" / "export.py",
        made.other / "a.py",
        made.folder / "task.json",
        made.folder / "sessions.jsonl",
        made.folder / "task.lock",
    )
    tools = ("Edit", "Write", "MultiEdit", "NotebookEdit")
    for tool in tools:
        for path in outside:
            shown = answered(
                monkeypatch, made, edit(tool, path, made.worktree, BUILDER)
            )
            assert decision(shown) == "deny", (tool, path, shown)
            assert str(path) in reason(shown), (path, shown)
        shown = answered(monkeypatch, made, edit(tool, outside[0], made.main))
        assert decision(shown) == "deny", (tool, shown)
        assert str(made.worktree) in reason(shown), shown
    elsewhere = tmp_path.resolve() / "notes" / "draft.md"
    inside = (
        made.worktree / "src" / "export.py",
        made.folder / "report.md",
        made.folder / "explainer" / "page.html",
        elsewhere,
    )
    for tool in tools:
        for path in inside:
            shown = answered(
                monkeypatch, made, edit(tool, path, made.worktree, BUILDER)
            )
            assert decision(shown) != "deny", (tool, path, shown)
    shell_writes = (
        f"sed -i '' 's/a/b/' {made.main}/src/shop/export.py",
        f"cat > {made.main}/src/shop/export.py < {made.worktree}/src/export.py",
    )
    for command in shell_writes:
        shown = answered(monkeypatch, made, bash(command, made.worktree, BUILDER))
        assert decision(shown) != "deny", (command, shown)


def test_criterion_13_a_git_change_runs_only_in_the_tasks_worktree_on_its_own_refs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    tree, main_checkout, other = made.worktree, made.main, made.other
    (main_checkout / ".git" / "refs" / "heads" / "personal-work").write_text("1" * 40)
    remote = main_checkout / ".git" / "refs" / "remotes" / "origin"
    remote.mkdir(parents=True)
    (remote / "personal-work").write_text("1" * 40)
    (main_checkout / ".git" / "packed-refs").write_text(
        f"{'1' * 40} refs/remotes/origin/main\n"
    )
    message = "git commit -m \"$(cat <<'EOF'\nfix: the gift note\nEOF\n)\""
    refused = (
        ("git commit -m x", main_checkout),
        (message, main_checkout),
        ("if git commit -m x; then echo done; fi", main_checkout),
        (f'cd {main_checkout} && echo "$(git commit -m x)"', tree),
        (f"git -C {tree} switch personal-work", main_checkout),
        (f"git -C {tree} checkout personal-work", main_checkout),
        (f"git -C {tree} checkout --track origin/personal-work", main_checkout),
        (f"git -C {tree} checkout -t origin/personal-work", main_checkout),
        (f"git -C {tree} checkout main", main_checkout),
        (f"git -C {other} checkout main", tree),
        (f"git -C {tree} branch -D my-feature", main_checkout),
        (f"git -C {tree} branch -f main HEAD", main_checkout),
        (f"git -C {tree} tag -d v1.2", main_checkout),
        (f"git -C {tree} worktree remove {other}", main_checkout),
        (f"git -C {tree} rebase --update-refs origin/main", main_checkout),
        (f"git -C {tree} -c rebase.updateRefs=true rebase origin/main", main_checkout),
        ("git stash", tree),
        (f"git -C {tree} stash pop", main_checkout),
        (f"git -C {tree} stash list", main_checkout),
    )
    for command, cwd in refused:
        shown = answered(monkeypatch, made, bash(command, cwd, BUILDER))
        assert decision(shown) == "deny", (command, cwd, shown)
    unknown = answered(
        monkeypatch, made, bash('git -C "$WT" commit -m x', main_checkout, BUILDER)
    )
    assert decision(unknown) == "deny", unknown
    assert str(tree) in reason(unknown), unknown
    passed = (
        (f"git -C {tree} commit -m x", main_checkout),
        (f"cd {tree} && git commit -m x", main_checkout),
        ("git commit -m x", tree),
        (f"git -C {main_checkout} status", tree),
        (f"git -C {tree} fetch origin", main_checkout),
        (f"git -C {tree} add -- src/export.py", main_checkout),
        (f"git -C {tree} checkout -- src/export.py", main_checkout),
        (f"git -C {tree} checkout src/export.py", main_checkout),
        (f"git -C {tree} checkout main src/export.py", main_checkout),
        (f"git -C {tree} checkout origin/main", main_checkout),
        (f"git -C {tree} switch fix/gift-note", main_checkout),
        (f"git -C {tree} switch --detach HEAD", main_checkout),
    )
    event = tmp_path / "call.json"
    for command, cwd in passed:
        event.write_text(json.dumps(bash(command, cwd, BUILDER)))
        with event.open() as stdin:
            monkeypatch.setattr(sys, "stdin", stdin)
            shown = main.run(pre_tool_use(), made.environ())
        assert shown == "{}", (command, cwd, shown)


def test_criterion_14_a_builder_never_runs_a_command_in_the_owners_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    in_his_name = (
        f'lem land merge {SLUG} --by owner --tip {TIP} --typed "ok, merge it please"',
        f"lem land merge {SLUG} --by owner --tip {TIP}",
        f'lem land answer {SLUG} --round 3 merge --typed "merge anyway"',
        f"lem decisions log {SLUG} --by owner --breaker 1 --what W --chose C --why Y",
        f'lem criteria approve {SLUG} --file criteria.md --typed "yes"',
        f'lem criteria change {SLUG} --typed --words "no, drop the column"',
        f'lem --repo {made.worktree} decisions log {SLUG} --by owner --what W --chose C --typed "yes"',
        f'.venv/bin/lem land merge {SLUG} --by owner --tip {TIP} --typed "ok, merge it please"',
        f'bash -lc "lem land merge {SLUG} --by owner --tip {TIP}"',
        f"uv run lem land merge {SLUG} --by owner --tip {TIP}",
        f"python -m lem land merge {SLUG} --by owner --tip {TIP}",
        f"if lem land merge {SLUG} --by owner --tip {TIP}; then echo; fi",
        f"lem criteria approve {SLUG} --shown D --question Q --source page",
    )
    for agent in (BUILDER, "lem-builder"):
        for command in in_his_name:
            for cwd in (made.main, made.worktree):
                shown = answered(monkeypatch, made, bash(command, cwd, agent))
                assert decision(shown) == "deny", (agent, command, shown)
    session_merge = answered(monkeypatch, made, bash(in_his_name[0], made.main))
    assert decision(session_merge) != "deny", session_merge
    lems_own = (
        f"lem land next {OTHER}",
        f"lem --repo {made.worktree} land next {SLUG}",
        f"lem criteria approve {SLUG} --file criteria.md --alone",
    )
    for command in lems_own:
        others = answered(monkeypatch, made, bash(command, made.main, BUILDER))
        assert decision(others) != "deny", (command, others)
