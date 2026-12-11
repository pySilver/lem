# Claude Code: the onboarding

A part of `../claude-code.md`, read by `/lem init`.

## A session's name

`agtermctl session rename "Lem init · REPO" --target "$AGTERM_SESSION_ID" --socket "$AGTERM_SOCKET"`
names this session, and `agtermctl session context 'TEXT' --target ...` puts one line about the
work into the title bar. A stage that runs for a repository the session did not start in (the
onboarding) does both, with the repository's name in each.

## The recipes

On the owner's `install` (`stages/init.md`, step 1). A recipe writes into his own folders: a
program into a folder on the `PATH`, a skill into `~/.claude/skills/`, a hook into
`~/.claude/settings.json`. Claude Code may refuse the agent a write under `~/.claude/`, its own
settings and skills, also after his word: an agent does not write its own permissions, and auto
mode refused the write of `.claude/settings.json` (a scratch repository, 2026-11-21). When it
refuses one, give him the recipe's commands for that write, each on one line with `!` before it,
which he types in this session. A skill that installs as a plugin (`claude plugin marketplace
add`, then `claude plugin install`) takes those two commands as its recipe gives them.

Not run yet: a refused write of a recipe.

## The onboarding's pull request

On the owner's "land" (`stages/init.md`, step 6). `ROOT` is the repository's root, `BASE` the
settings' base branch, and `OWNER/NAME` the repository on GitHub, from origin's URL; `gh` takes it
with `-R`, since the session may stand in another folder. Run each line alone:

1. `git -C ROOT ls-remote --exit-code --heads origin BASE`. Exit 2 is an origin with no such branch
   (a new repository): `git -C ROOT push origin BASE`, once, and the answer says so.
2. `git -C ROOT fetch origin`, with no branch named: a plain fetch records origin's default
   branch (`refs/remotes/origin/HEAD`), which a repository made with `git init` and a push lacks,
   and with no record of it every `lem` command refuses while `chore/lem-onboarding` holds the
   team's file; `git fetch origin BASE` records none (git 2.55.0, 2026-12-11). When origin's base
   moved since the branch was made, `git -C ROOT rebase origin/BASE chore/lem-onboarding`.
3. `git -C ROOT push -u origin chore/lem-onboarding`.
4. `gh pr create -R OWNER/NAME --base BASE --head chore/lem-onboarding --title "chore: set up Lem"
   --body-file FILE`, with FILE a short body in the onboarding's directory: the root, what was
   generated, the assumptions. It prints the pull request's URL.
5. `gh pr merge URL -R OWNER/NAME --squash --subject "chore: set up Lem" --delete-branch`, with
   `--rebase` in the place of `--squash --subject ...` where `branch.history` is `"keep"`. A merge
   GitHub refuses (a review its rules require, a check that runs there) is no step to go around:
   tell the owner in one line, with GitHub's message, that the pull request waits for his merge
   there.
6. `git -C ROOT switch BASE` and `git -C ROOT pull --ff-only origin BASE`: the local base is then
   origin's, which a task's worktree starts from.

From a session that started in another folder, auto mode may refuse the push as one to another
repository than the session's own ("Auto mode" in the core): give him that line, as it says.

Not run yet: these steps.
