"""The reach rule of a task's session (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-
code.md`, task 4; criteria 11 to 14), one call at a time through the hook's dispatcher: no agent
pushes or merges on GitHub, no edit tool writes outside the task's worktree, probes and folder or into
Lem's own records, a git command that changes a repository runs only in the task's worktree and
on its own branch, tag and worktree, no stash, and no builder runs a command in the owner's name.
Each refused call is Claude Code's deny with a reason the agent reads; each other call goes
through. The cases of git's `rebase.updateRefs` are on real git
(`tests/contract/test_update_refs.py`); a fault of the guard is `tests/hooks/test_reach_faults.py`.

Criteria 1, 2 and 4 of `docs/plans/2026-12-12-every-agent-held-to-owner-word.md` hold every
agent the session starts to the owner's word, whatever its type: the mark of an agent the
session started is the event's `agent_id`.

Criteria 1 to 4 of `docs/plans/2026-12-13-the-reach-rule-recognizes-the-checkout-in-either-case.md`
hold the rule where letter case does not tell two names apart: the main checkout, the task's
folder and another task's worktree, named in another case, are the same places.

Criterion 1 of `docs/plans/2026-12-14-start-again-with-what-was-learned.md` (task 4): `lem task
again`, his start again of a task, is a command in the owner's name in any form.
"""

import json
import re
import sys
from typing import TYPE_CHECKING

import pytest

from lem.hooks import main, reach, reach_bash, reach_owner
from unit.hooks.reach_world import (
    BUILDER,
    OTHER,
    SLUG,
    Session,
    answered,
    bash,
    codex_environ,
    codex_pre_tool_use,
    decision,
    edit,
    patch,
    pre_tool_use,
    reason,
    session,
)

if TYPE_CHECKING:
    from pathlib import Path

# A GraphQL write, as gh sends it with a field: the merge of a pull request.
MUTATION = (
    "gh api graphql -f query='mutation { mergePullRequest(input: "
    '{pullRequestId: "PR_1"}) { clientMutationId } }\''
)
# The tip the owner's merge names in the stories of the criteria, whole.
TIP = "4f2a91c" + "0" * 33
# The agents a task's session starts beside its builders (`agent_type` of a plugin's agent is
# `PLUGIN:NAME`, a probe of 2026-12-11), and one Lem has never heard of: a project's own.
TESTER = "lem:lem-tester"
WRITER = "lem:lem-writer"
DIALECTIC = "general-purpose"
PROJECTS_OWN = "release-helper"
HELPERS = (TESTER, WRITER, DIALECTIC)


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
    record = made.folder / "task.json"
    body = json.loads(record.read_text())
    body["task"]["criteria"] = {"protected": {"paths": ["tests/accepted.py"]}}
    record.write_text(json.dumps(body))
    probe = made.worktree.with_name(f"{SLUG}.probe-1")
    probe.mkdir()
    git_dir = made.main / ".git" / "worktrees" / probe.name
    git_dir.mkdir()
    (git_dir / "commondir").write_text("../..\n")
    (git_dir / "gitdir").write_text(f"{probe}/.git\n")
    (git_dir / "HEAD").write_text("a" * 40 + "\n")
    (probe / ".git").write_text(f"gitdir: {git_dir}\n")
    (probe / "link").symlink_to(made.other, target_is_directory=True)
    write = bash(f"git -C {probe} add src.py", made.worktree, BUILDER)
    assert decision(answered(monkeypatch, made, write)) == "deny"
    outside = (
        made.worktree / "tests" / "accepted.py",
        probe / ".git",
        probe / "link" / "src.py",
        probe / ".." / OTHER / "src.py",
        probe.with_name(f"{OTHER}.probe-1") / "src.py",
        probe.with_name(f"{SLUG}.probe-2") / "src.py",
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
            assert str(path.resolve()) in reason(shown), (path, shown)
        shown = answered(monkeypatch, made, edit(tool, outside[0], made.main))
        assert decision(shown) == "deny", (tool, shown)
        assert str(made.worktree) in reason(shown), shown
    elsewhere = tmp_path.resolve() / "notes" / "draft.md"
    inside = (
        probe / "src.py",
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


def test_a_codex_leads_patch_meets_the_rule_of_an_edit_tool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A Codex lead, started in the main checkout, edits with `apply_patch`: Lem's Codex hooks
    run the reach rule before it, and each file the patch adds, updates, deletes or moves to
    meets the rule of a Claude lead's edit tool.

    Criterion 1 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: the rule reads a
    patch's file lines as Codex's parser reads them (openai/codex rust-v0.176.1,
    `streaming_parser.rs`): a header with spaces or a tab before it names a file outside an
    update hunk, the path keeps a second space after the marker's own, so that it names a file
    under a folder of one space, read from the `cwd`, and a line with a space before `***`
    inside an update hunk is a context line, which names no file. A move line names a file
    anywhere in an update hunk, after an `*** End of File` line too, which leaves Codex's move
    open (review 1, must-fix 1)."""
    made = session(tmp_path, monkeypatch)
    matcher, selector = codex_pre_tool_use()
    assert re.search(matcher, "apply_patch"), matcher
    assert re.search(matcher, "Bash"), matcher
    environ = codex_environ(made)
    tree = made.worktree
    refused = (
        (f"*** Update File: {made.main}/README.md", made.main / "README.md"),
        ("*** Add File: notes.md\n+x", made.main / "notes.md"),
        (f"*** Delete File: {made.other}/a.py", made.other / "a.py"),
        (f"*** Update File: {made.folder}/task.json", made.folder / "task.json"),
        (
            f"*** Add File: {made.folder}/sessions.jsonl\n+x",
            made.folder / "sessions.jsonl",
        ),
        (
            f"*** Update File: {tree}/src/a.py\n*** Move to: {made.main}/src/a.py",
            made.main / "src" / "a.py",
        ),
        (
            f"*** Add File: {tree}/src/b.py\n+x\n*** Update File: {made.main}/setup.cfg",
            made.main / "setup.cfg",
        ),
        (f"  *** Add File: {made.main}/x\n+x", made.main / "x"),
        (f"\t*** Update File: {made.main}/README.md", made.main / "README.md"),
        (
            f"*** Add File: {tree}/src/b.py\n+x\n  *** Delete File: {made.main}/setup.cfg",
            made.main / "setup.cfg",
        ),
        (f" *** Add File:  {tree}/x\n+x", made.main / f" {tree}/x"),
        (f"*** Add File:  {tree}/x\n+x", made.main / f" {tree}/x"),
        (
            (
                f"*** Update File: {tree}/src/a.py\n*** End of File\n"
                f"*** Move to: {made.main}/setup.cfg\n@@\n-old\n+new"
            ),
            made.main / "setup.cfg",
        ),
    )
    for text, path in refused:
        shown = answered(monkeypatch, made, patch(text, made.main), environ, selector)
        assert decision(shown) == "deny", (text, shown)
        assert str(path) in reason(shown), (text, shown)
    passed = (
        (f"*** Update File: {tree}/src/export.py", made.main),
        ("*** Add File: src/b.py\n+x", tree),
        (f"*** Add File: {made.folder}/report.md\n+x", made.main),
        (f"*** Add File: {tmp_path.resolve()}/notes/draft.md\n+x", made.main),
        (f"  *** Add File: {tree}/src/c.py\n+x", made.main),
        (
            f"*** Update File: {tree}/src/export.py\n@@\n *** Add File: README.md\n+y",
            made.main,
        ),
    )
    for text, cwd in passed:
        shown = answered(monkeypatch, made, patch(text, cwd), environ, selector)
        assert decision(shown) != "deny", (text, shown)


# The answers a row of `test_criterion_13` expects of the hook: a deny, a deny whose reason names
# the task's worktree, the git change being one in the main checkout and not a line Lem cannot read,
# or no answer, the call going through.
DENY = "deny"
NAMED = "deny naming the worktree"
THROUGH = "through"


@pytest.mark.parametrize(
    ("command", "cwd", "expected"),
    [
        pytest.param("git commit -m x", "main", DENY, id="commit-in-main"),
        pytest.param(
            "git commit -m \"$(cat <<'EOF'\nfix: the gift note\nEOF\n)\"",
            "main",
            DENY,
            id="here-document-message-in-main",
        ),
        pytest.param(
            "if git commit -m x; then echo done; fi", "main", DENY, id="commit-in-an-if"
        ),
        pytest.param(
            'cd {main} && echo "$(git commit -m x)"',
            "worktree",
            DENY,
            id="cd-main-then-quoted-substitution",
        ),
        pytest.param(
            "git -C {tree} switch personal-work", "main", DENY, id="switch-to-a-branch"
        ),
        pytest.param(
            "git -C {tree} checkout personal-work", "main", DENY, id="checkout-a-branch"
        ),
        pytest.param(
            "git -C {tree} checkout --track origin/personal-work",
            "main",
            DENY,
            id="checkout-track",
        ),
        pytest.param(
            "git -C {tree} checkout -t origin/personal-work",
            "main",
            DENY,
            id="checkout-t",
        ),
        pytest.param(
            "git -C {tree} checkout main", "main", DENY, id="checkout-main-branch"
        ),
        pytest.param(
            "git -C {other} checkout main",
            "worktree",
            DENY,
            id="checkout-in-another-worktree",
        ),
        pytest.param(
            "git -C {tree} branch -D my-feature", "main", DENY, id="branch-delete"
        ),
        pytest.param(
            "git -C {tree} branch -f main HEAD", "main", DENY, id="branch-force"
        ),
        pytest.param("git -C {tree} tag -d v1.2", "main", DENY, id="tag-delete"),
        pytest.param(
            "git -C {tree} worktree remove {other}", "main", DENY, id="worktree-remove"
        ),
        pytest.param(
            "git -C {tree} rebase --update-refs origin/main",
            "main",
            DENY,
            id="rebase-update-refs",
        ),
        pytest.param(
            "git -C {tree} -c rebase.updateRefs=true rebase origin/main",
            "main",
            DENY,
            id="rebase-update-refs-setting",
        ),
        pytest.param("git stash", "worktree", DENY, id="stash"),
        pytest.param("git -C {tree} stash pop", "main", DENY, id="stash-pop"),
        pytest.param("git -C {tree} stash list", "main", DENY, id="stash-list"),
        # A line with a live mark beside an escaped one is read with every mark taken as code,
        # and refused where that read cannot split it (review 7 of
        # `docs/plans/2026-12-21-read-escaped-code-marks.md`, must-fix 1).
        pytest.param(
            r"""echo "$(echo "a"; echo '\$(x)'; git commit -m x)" """,
            "main",
            DENY,
            id="live-mark-beside-escaped-unsplit",
        ),
        # A git change that a backslash hides from the outer read only: the second shell of
        # `bash -c` and `eval` gets the value of the quoted word, the backtick with no backslash
        # (`value_of`, the second rule of "Rules and their places" in
        # `docs/plans/2026-12-21-read-escaped-code-marks.md`), and runs it.
        pytest.param(
            r'bash -c "echo \`git commit -m x\`"',
            "main",
            NAMED,
            id="second-shell-of-bash-c",
        ),
        pytest.param(
            r'eval "echo \`git commit -m x\`"', "main", NAMED, id="second-shell-of-eval"
        ),
        # An escaped backtick beside a live `$(`, read with every mark taken as code (review 7,
        # must-fix 1).
        pytest.param(
            r'echo "$(echo "a"; \`x; git commit -m x)"',
            "main",
            NAMED,
            id="live-mark-beside-escaped",
        ),
        pytest.param(
            'git -C "$WT" commit -m x', "main", NAMED, id="worktree-it-cannot-tell"
        ),
        pytest.param(
            "git -C {tree} commit -m x", "main", THROUGH, id="commit-in-the-worktree"
        ),
        pytest.param(
            "cd {tree} && git commit -m x",
            "main",
            THROUGH,
            id="cd-worktree-then-commit",
        ),
        pytest.param(
            "git commit -m x", "worktree", THROUGH, id="commit-from-the-worktree"
        ),
        pytest.param(
            "git -C {main} status",
            "worktree",
            THROUGH,
            id="status-of-the-main-checkout",
        ),
        pytest.param("git -C {tree} fetch origin", "main", THROUGH, id="fetch"),
        pytest.param(
            "git -C {tree} add -- src/export.py", "main", THROUGH, id="add-a-file"
        ),
        pytest.param(
            "git -C {tree} checkout -- src/export.py",
            "main",
            THROUGH,
            id="checkout-a-file-after-dashes",
        ),
        pytest.param(
            "git -C {tree} checkout src/export.py",
            "main",
            THROUGH,
            id="checkout-a-file",
        ),
        pytest.param(
            "git -C {tree} checkout main src/export.py",
            "main",
            THROUGH,
            id="checkout-a-file-of-main",
        ),
        pytest.param(
            "git -C {tree} checkout origin/main",
            "main",
            THROUGH,
            id="checkout-detached",
        ),
        pytest.param(
            "git -C {tree} switch fix/gift-note",
            "main",
            THROUGH,
            id="switch-to-the-tasks-branch",
        ),
        pytest.param(
            "git -C {tree} switch --detach HEAD", "main", THROUGH, id="switch-detach"
        ),
        # A line whose backticks an odd run of backslashes all makes plain text holds no code
        # (criterion 4).
        pytest.param(
            r'echo "\\\`git commit -m x\`"',
            "main",
            THROUGH,
            id="odd-run-of-backslashes",
        ),
        # An even run of backslashes leaves the backtick live, so the git change in it is
        # refused (criterion 4).
        pytest.param(
            r'echo "\\`git commit -m x`"',
            "main",
            DENY,
            id="even-run-of-backslashes",
        ),
    ],
)
def test_criterion_13_a_git_change_runs_only_in_the_tasks_worktree_on_its_own_refs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    command: str,
    cwd: str,
    expected: str,
) -> None:
    made = session(tmp_path, monkeypatch)
    (made.main / ".git" / "refs" / "heads" / "personal-work").write_text("1" * 40)
    remote = made.main / ".git" / "refs" / "remotes" / "origin"
    remote.mkdir(parents=True)
    (remote / "personal-work").write_text("1" * 40)
    (made.main / ".git" / "packed-refs").write_text(
        f"{'1' * 40} refs/remotes/origin/main\n"
    )
    line = command.format(tree=made.worktree, main=made.main, other=made.other)
    folder = {"main": made.main, "worktree": made.worktree}[cwd]
    found = bash(line, folder, BUILDER)
    if expected == THROUGH:
        event = tmp_path / "call.json"
        event.write_text(json.dumps(found))
        with event.open() as stdin:
            monkeypatch.setattr(sys, "stdin", stdin)
            said = main.run(pre_tool_use(), made.environ())
        assert said == "{}", (line, folder, said)
    else:
        shown = answered(monkeypatch, made, found)
        assert decision(shown) == "deny", (line, folder, shown)
        assert expected == DENY or str(made.worktree) in reason(shown), (line, shown)


# The folder that `reach_bash.commands` gives each `pwd` of a line run from `/sample`, None where
# it cannot tell it: a `cd` moves the folder of its own shell only, a child shell starts in its
# parent's folder, and a line whose child shells do not pair up has no folder after its first `cd`
# at or past its first mark (`docs/plans/2026-12-21-keep-the-subshell-folder-local.md`,
# criteria 1, 2, 3 and 6, and task 1).
SAMPLE = "/sample"
DOCS = f"{SAMPLE}/docs"
PLANS = f"{DOCS}/plans"


@pytest.mark.parametrize(
    ("line", "folders"),
    [
        pytest.param(
            "cd docs && (cd plans && pwd) && pwd",
            [PLANS, DOCS],
            id="cd-in-a-group",
        ),
        pytest.param(
            "cd docs && echo $(cd plans && pwd) && pwd",
            [PLANS, DOCS],
            id="cd-in-an-unquoted-substitution",
        ),
        pytest.param(
            "cd docs && echo `cd plans && pwd` && pwd",
            [PLANS, DOCS],
            id="cd-in-backticks",
        ),
        pytest.param(
            "cd docs && (cd plans) && (pwd)",
            [DOCS],
            id="sibling-groups",
        ),
        pytest.param(
            "cd docs && cd $(pwd) && pwd",
            [DOCS, None],
            id="cd-to-a-substitution",
        ),
        pytest.param(
            "cd docs && cd `pwd` && pwd",
            [DOCS, None],
            id="cd-to-backticks",
        ),
        pytest.param(
            "(case x in a) cd plans;; esac); pwd",
            [None],
            id="unpaired-after-a-cd-in-a-mark",
        ),
        pytest.param(
            "cd docs && pwd && (case x in x) pwd;; esac)",
            [DOCS, DOCS],
            id="unpaired-with-its-cd-before-the-mark",
        ),
        pytest.param(
            "case x in a) pwd;; esac; cd docs; pwd",
            [SAMPLE, DOCS],
            id="case-with-no-child-shell",
        ),
    ],
)
def test_a_cd_moves_the_folder_of_its_own_shell_only(
    line: str, folders: list[str | None]
) -> None:
    found = reach_bash.commands(line, SAMPLE)
    assert [place for words, place in found if words == ["pwd"]] == folders, line


def test_criterion_14_a_builder_never_runs_a_command_in_the_owners_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    in_his_name = his_commands(made)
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
        f"lem task show {SLUG}",
    )
    for agent in (BUILDER, *HELPERS):
        for command in lems_own:
            others = answered(monkeypatch, made, bash(command, made.main, agent))
            assert decision(others) != "deny", (agent, command, others)


def his_commands(made: Session) -> tuple[str, ...]:
    """The commands in the owner's name that the reach rule refuses an agent the session
    started, in each form it reads."""
    return (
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
        # The owner's repair at the merge call, and the end of its builder with no commit
        # (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, criterion 2).
        f'lem land repair {SLUG} --tip {TIP} --typed "repair it: the legend shows twice"',
        f'lem land repair {SLUG} --none "the legend shows once already"',
        f'lem task again {SLUG} --typed "Start again."',
        f"lem task again {SLUG} --ask",
    )


def test_criterion_1_no_agent_the_session_starts_runs_his_word(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    merge = f'lem land merge {SLUG} --by owner --tip 4f2a91c --typed "Yes."'
    # Criterion 2 too: an agent Lem never heard of, a project's own, is refused alike.
    for agent in (*HELPERS, PROJECTS_OWN):
        for command in (merge, *his_commands(made)):
            for cwd in (made.main, made.worktree):
                shown = answered(monkeypatch, made, bash(command, cwd, agent))
                assert decision(shown) == "deny", (agent, command, shown)
                assert reason(shown) == reach.OWNER, (agent, command, shown)


def test_criterion_4_the_text_match_of_a_fault_takes_every_helper(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    # A quoted path with spaces, to the repository and to Lem itself (question 2 of the talk).
    quoted = (
        (
            f'lem --repo "/Users/dev/Client Work/Acme Shop Team" land answer {SLUG} --round 3 '
            'merge --typed "Yes."'
        ),
        (
            f'"/Users/dev/Client Work/.venv/bin/lem" land answer {SLUG} --round 3 merge '
            '--typed "Yes."'
        ),
        (
            f"'/Users/dev/Client Work/.venv/bin/lem' land answer {SLUG} --round 3 merge "
            '--typed "Yes."'
        ),
    )
    log = f"lem decisions log {SLUG} --by owner --breaker 1 --what W --chose C --why Y"
    for agent in (*HELPERS, PROJECTS_OWN, BUILDER):
        for command in (log, *quoted, *his_commands(made)):
            text = json.dumps(bash(command, made.worktree, agent), indent=2)
            assert reach_owner.matched(text), (agent, command)
            shown = json.loads(reach.faulted(text.encode(), "a stand-in fault"))
            assert decision(shown) == "deny", (agent, command, shown)


def alias_of(made: Session) -> Session:
    """The task's session with its main checkout named in another letter case (`REPO` for
    `repo`), as an agent may write it; a skip where the temporary folder's volume tells case
    apart, since there that name is no checkout at all
    (`docs/plans/2026-12-13-the-reach-rule-recognizes-the-checkout-in-either-case.md`)."""
    named = made.main.with_name(made.main.name.upper())
    if not named.exists() or not named.samefile(made.main):
        pytest.skip(
            f"the volume of {made.main.parent} tells letter case apart, so {named.name} "
            f"names no checkout there"
        )
    return Session(main=named, home=made.home)


def test_an_edit_of_the_main_checkout_in_another_case_is_refused_alike(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 1 of the reach rule in either case: an edit tool's write of a file of the
    main checkout through its path in another case is refused with the same reason as through
    the path in its own case."""
    made = session(tmp_path, monkeypatch)
    alias = alias_of(made)
    readme, other_case = made.main / "README.md", alias.main / "README.md"
    readme.write_text("# shop\n")
    for tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        own = answered(monkeypatch, made, edit(tool, readme, made.worktree, BUILDER))
        shown = answered(
            monkeypatch, made, edit(tool, other_case, made.worktree, BUILDER)
        )
        assert decision(own) == "deny", (tool, own)
        assert decision(shown) == "deny", (tool, shown)
        assert reason(shown).replace(str(alias.main), str(made.main)) == reason(own), (
            tool,
            shown,
            own,
        )


def test_a_new_file_of_the_main_checkout_in_another_case_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 2 of the reach rule in either case: a new file through the main checkout's
    path in another case, in a folder that exists and in one that does not exist yet, is
    refused."""
    made = session(tmp_path, monkeypatch)
    alias = alias_of(made)
    (made.main / "docs").mkdir()
    new = (alias.main / "docs" / "new-note.md", alias.main / "newdir" / "note.md")
    for path in new:
        assert not path.exists(), path
        shown = answered(monkeypatch, made, edit("Write", path, made.worktree, BUILDER))
        assert decision(shown) == "deny", (path, shown)
        assert str(made.worktree) in reason(shown), (path, shown)


def test_lems_records_of_the_task_in_another_case_are_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 3 of the reach rule in either case: Lem's own records of the task, through
    the task's folder or a file name in another case, are refused, and another file of that
    folder stays writable."""
    made = session(tmp_path, monkeypatch)
    alias = alias_of(made)
    refused = (
        alias.folder / "task.json",
        alias.folder / "Task.JSON",
        alias.folder / "sessions.JSONL",
        made.folder / "Task.JSON",
        made.folder / "sessions.JSONL",
    )
    for path in refused:
        shown = answered(monkeypatch, made, edit("Write", path, made.worktree, BUILDER))
        assert decision(shown) == "deny", (path, shown)
    for path in (alias.folder / "notes.md", made.folder / "notes.md"):
        shown = answered(monkeypatch, made, edit("Write", path, made.worktree, BUILDER))
        assert shown == {}, (path, shown)


def test_a_git_change_of_another_checkout_in_another_case_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 4 of the reach rule in either case: a git command that changes the main
    checkout or another task's worktree, named in another case, is refused, with the session's
    folder (`CLAUDE_PROJECT_DIR`) in either case; a git command that only reads goes
    through."""
    made = session(tmp_path, monkeypatch)
    alias = alias_of(made)
    refused = (
        (f"git -C {alias.main} commit -m x", made.environ()),
        (f"cd {alias.other} && git commit -m x", made.environ()),
        (f"cd {alias.other} && git commit -m x", alias.environ()),
    )
    for command, environ in refused:
        project = environ["CLAUDE_PROJECT_DIR"]
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", project)
        shown = answered(
            monkeypatch, made, bash(command, made.worktree, BUILDER), environ
        )
        assert decision(shown) == "deny", (command, project, shown)
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(made.main))
    read = answered(
        monkeypatch, made, bash(f"git -C {alias.main} status", made.worktree, BUILDER)
    )
    assert read == {}, read
