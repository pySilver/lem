# A task's probe folder stays off the owner's list of workspaces

careful: no, because the change touches only `workspaces.json`, Lem's own list in Lem's home folder that only Lem writes: it adds no folder inside another repository's `.lem/` and takes off only a path whose folder is gone. I read each topic against the two tasks; none is in reach: no file of the owner's is written, no task record, settings, check or merge changes.

## Acceptance criteria

Size: full, because two rules change: which folders a `lem` command puts on the list, and what the board server keeps on it.

1. A `lem` command run in a repository of its own that sits inside the `.lem` folder of another repository leaves the list of workspaces as it was: a clone in a task's folder under `.lem/state/`, and a clone under `.lem/worktrees/` that is no worktree. A task's own worktree under `.lem/worktrees/` is no such repository: criterion 2 holds for it.
   1. The list holds the checkout `lem` and nothing else.
   2. An agent of a task clones the repository into `lem/.lem/state/tasks/settings-careful-agent-and-built-file/settings-probe`, with `careful = "agnet"` in its settings.
   3. It runs `lem --repo` on that clone with `settings show`, and Lem refuses the value at `$.branch.careful`.
   4. The list still holds the checkout `lem` and nothing else.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_listing.py::test_a_clone_inside_a_lem_folder_leaves_the_list_as_it_was` in `tests/unit/board/service/test_listing.py`
2. A `lem` command run in a repository of the owner's still puts its main checkout on the list, the file `~/.config/lem/workspaces.json` of the machine, also when it runs in a worktree of that repository; `lem serve remove` takes a checkout off the list by hand.
   1. The list holds `lem`.
   2. `lem task open gift-note` runs in the checkout `lem-scratch`. The list holds `lem` and `lem-scratch`.
   3. A `lem` command runs in that task's worktree, `lem-scratch/.lem/worktrees/gift-note`. The list still holds `lem` and `lem-scratch`, and no line for the worktree.
   4. `git worktree add ../lem-scratch-fix` makes a worktree beside the checkout, and a `lem` command runs in it. The list still holds `lem` and `lem-scratch`, and no line for that worktree.
   - no test: the change keeps behavior; the suite holds it
3. The board server takes off the list each workspace whose folder is gone, at the next run of its duties (every 20 seconds), keeps every other one in its order, and writes one line in its log for each one it takes off. It removes only the line of the list, never a folder, a branch or a worktree, and the next `lem` command in a checkout that comes back puts it on the list again.
   1. The list holds `lem-scratch`, `probe-settings`, `settings-probe` and `lem`, in that order.
   2. The folders `probe-settings` and `settings-probe` are gone. The other two are there.
   3. The board server runs its duties once.
   4. The list holds `lem-scratch` and `lem`, in that order, and the board shows only those two. The server's log has one line for each of the two folders: it names the folder, says that it is gone, and says that a `lem` command in it puts it back on the board.
   5. Later the folder `lem-scratch` is gone for a while, and the next run of the duties takes it off the list, with its line in the log. No folder, branch or worktree is removed.
   6. The folder comes back, and a `lem` command runs in it. The list holds `lem-scratch` again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_runner.py::test_a_workspace_whose_folder_is_gone_leaves_the_list_at_the_next_tick_and_comes_back` in `tests/unit/board/duties/test_runner.py`
4. The board's guide says that a repository whose folder is gone leaves the board, and that a `lem` command in it brings it back: `docs/board.md` has that sentence under the list of repositories.
   - no test: the criterion is a sentence of a document, `docs/board.md`

## Tasks

1. **No probe joins the list.** `workspaces.noted` (`src/lem/board/workspaces.py`), the one place every automatic add goes through (`cli/listing.py`, `board/ensure.py`, `cli/serve/run.py`), skips a main checkout that has a folder named `.lem` among its parent folders. A worktree resolves to its main checkout before the check (`places.workspace`), so a task's worktree and a worktree made with git elsewhere still put their main checkout on the list. `lem serve add DIR` (`board/editing.py`) stays as it is: an add by hand is the owner's own word. The docstrings of `workspaces.py` and `cli/listing.py` say the rule. Tests: a clone under `.lem/state/tasks/SLUG/` and a clone under `.lem/worktrees/` leave the list as it was (criterion 1); the cases of criterion 2 hold the behavior that stays, from the checkout, from a task's worktree and from a worktree made with git beside the checkout. Serves criteria 1 and 2. Files: `src/lem/board/workspaces.py`, `src/lem/cli/listing.py`, `tests/unit/board/service/test_listing.py`.
2. **The server drops a gone workspace.** At the start of each tick of the duties (`src/lem/board/duties/runner.py`, `tick`), before the workspaces run, the list loses each path that is no folder, under the list's lock, by `workspaces.changed(..., add=False)` or a function beside it in `workspaces.py`. For each path it takes off, one line goes to the server's log, as `context.said` writes one: the folder, that it is gone, and that a `lem` command in it puts it back on the board. The docstrings of both modules say the rule. Tests: the list of criterion 3, its order, its log lines, no folder removed, and the return at the next `lem` command. Serves criterion 3. Files: `src/lem/board/duties/runner.py`, `src/lem/board/workspaces.py`, `tests/unit/board/duties/test_runner.py`.
3. **The board's guide.** `docs/board.md`, under the paragraph that says the first page lists the repositories that use Lem: one sentence that a repository whose folder is gone leaves the board, and that a `lem` command in it brings it back. Serves criterion 4. Files: `docs/board.md`.

## Decisions of the plan

- **A probe is a repository inside a `.lem` folder.** A task keeps the files a later step needs in its task directory, `.lem/state/tasks/SLUG/` (`skills/lem/SKILL.md`, "Where a task keeps its state"), and both probes of today were there. A rule on the machine's temp folder is left out: the test entry sets its own `TMPDIR`, and the journeys open tasks in throwaway repositories there, which the server of their own home must still list.
- **"Gone" means the path is no folder.** A folder that is there with no `.lem/` stays on the list: the duties already skip it (`runner.spaces`, `workspaces.found`), and it may be set up again. A checkout on a volume that is not mounted leaves the list too; the next `lem` command in it puts it back.
- **The drop runs in the duties' tick**, every 20 seconds (`TICK`), and never in `workspaces.listed`, so a read writes nothing.
- **A name can move after a drop.** The names of the addresses follow the list's order (`workspaces.named`), so when two listed checkouts share a folder name and the first one is gone, the second one's address goes from `NAME-2` to `NAME`. This needs two checkouts of one folder name, one of them gone; the plan accepts it.
- **`push.json` keeps its memory of a dropped workspace** (`seen`, keyed by the path). It sends nothing for a workspace off the list, so it stays as it is.

## What it will not verify

- The owner's own `~/.config/lem/workspaces.json`: its two probe folders leave it at the first tick of a server on the release that carries this change. The tests use a home of their own, and the landing never touches the owner's home.
