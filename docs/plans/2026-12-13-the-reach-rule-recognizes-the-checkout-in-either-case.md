# The reach rule recognizes the checkout in either case

careful: yes, because the change is the guard of the topic "A builder or a lead works outside its brief: it edits the main checkout, another task's worktree or a branch it does not own", and of Lem's own records of a task ("A task's record is lost or wrong"); a defect in it lets an agent's write through.

## Acceptance criteria

Size: full, because the one rule of where an agent may write is read in two places, the edit tools and git, and each place gets the same fix.

1. On a volume where letter case does not tell two names apart, an edit tool's write to a file of the main checkout through a path in another case is refused, as with the path in its own case: a builder of the task `gift-note-in-export`, whose main checkout is `/tmp/w/repo`, that writes `/tmp/w/REPO/README.md` is refused with the same reason as for `/tmp/w/repo/README.md`.
2. A new file in an existing folder of the main checkout, written through a path in another case, is refused the same way: `/tmp/w/REPO/docs/new-note.md`, where `docs/` exists and `new-note.md` does not, is refused.
3. On a volume where letter case does not tell two names apart, an edit tool's write of Lem's own records of the task (its `task.json`, its `.jsonl` journals and its `.lock` files) is refused through a path or a file name in another case: `/tmp/w/REPO/.lem/state/tasks/gift-note-in-export/task.json`, `Task.JSON` and `sessions.JSONL` there are refused, and another file of that folder, such as `notes.md`, stays writable, as it is today.
4. A git command that changes a repository, such as commit, checkout, reset, branch deletion or push, is refused when it points at the main checkout or at another task's worktree through a path in another letter case, the same as when the path is in its own case; a command that only reads, like status, goes through:
   1. `git -C /tmp/w/REPO commit -m x` is refused.
   2. `cd /tmp/w/REPO/.lem/worktrees/invoice-dates && git commit -m x` is refused.
   3. `git -C /tmp/w/REPO status` goes through, since it changes nothing.
5. The task's own worktree, named in another case, stays the agent's: a write of `/tmp/w/REPO/.lem/worktrees/gift-note-in-export/src/app.py` goes through, and so does `git -C /tmp/w/REPO/.lem/worktrees/gift-note-in-export commit -m x`.
6. On a volume where letter case tells two names apart, `/data/Repo` is a different folder from the checkout at `/data/repo`, so this rule does not stop a write of `/data/Repo/notes.md`.

## How it works

A place is the checkout, the task's worktree or the task's folder when its path names that folder, or when the folder that the path names, or the nearest folder above it that exists, is that same folder on the disk (the same device and the same file number). The name in another case is the same folder on a volume that does not tell case apart, and another folder on one that does.

```mermaid
flowchart TD
  A["An agent writes a path"] --> B{"Its text is under the checkout?"}
  B -->|"yes"| D["Under the checkout"]
  B -->|"no"| C{"It, or the nearest folder above it that exists, is the checkout's folder on the disk?"}
  C -->|"yes"| D
  C -->|"no"| E["Outside the checkout: it goes through"]
  D --> F{"Under the task's worktree, the same two ways?"}
  F -->|"yes"| G["It goes through"]
  F -->|"no"| H["Refused, but for a file of the task's folder that is not Lem's record"]
```

The text and the chart above are the approved criteria's explainer, and they stop too early: the nearest folder above the path that exists is where the look at the disk starts, not where it ends. The rule compares that folder and each folder above it, up to `/`, with the checkout (and with the task's worktree and its folder). Criterion 2 needs it: for `/tmp/w/REPO/docs/new-note.md` the nearest folder that exists is `REPO/docs`, which is not the checkout's folder, and only `REPO` one step up is. Criterion 3 needs it too: for `REPO/.lem/state/tasks/gift-note-in-export/task.json` the nearest folder is the task's folder, and `REPO` is three steps up.

## Tasks

1. **The reach rule compares folders by what they are on the disk** (criteria 1 to 6). Tests first: a red test of criteria 1 to 4 tells the builder what to make, on the fixtures of `tests/unit/hooks/reach_world.py` in a temporary folder.
   - `src/lem/hooks/reach_place.py`: `inside(path, folder)` holds when the text matches, as now, or when `path`, or any folder above it that exists, from the nearest one up to `/`, is the same file as `folder` (the walk goes on past the nearest existing folder: see "How it works") (`os.stat` device and file number, `os.path.samestat`); `kind_of` compares the checkout of the place with `task.main`, and its own checkout with the task's worktree, by the same test of sameness and not by text. The docstring says why.
   - `src/lem/hooks/reach_edit.py`: `recorded` reads the file's name with no regard to case (`casefold`), so that `Task.JSON` and `sessions.JSONL` are Lem's records too.
   - `docs/backlog/the-reach-rule-compares-checkout-paths-as-case-sensitive-text.md`: removed, since this task does the item's whole work.
   - two facts of today's code, read on 2026-12-13: `git commit` in another task's worktree named in another case (criterion 4, example 2) is refused today already only while the session's folder, `CLAUDE_PROJECT_DIR`, names the main checkout in its own case: `where.checkout_of` reads the main checkout from the worktree's `gitdir` file in its own case, and `task_of` takes `task.main` from `CLAUDE_PROJECT_DIR` as written. With `CLAUDE_PROJECT_DIR=/tmp/w/REPO`, `task.main` takes the case `REPO`, the other worktree's checkout read from its `gitdir` file is `/tmp/w/repo`, and `kind_of` calls the place `OUTSIDE`, so the commit goes through today (the reviewer's run in the plan talk, question 4). The fix holds for both, since sameness on the disk does not care which side carries which case. And `git commit` in the task's own worktree named in another case (criterion 5) is refused today as `OTHER`, since `kind_of` compares the worktree's path as text. So criterion 5 is a change too, and the case of example 2 of criterion 4 with the session's folder in its own case holds on the base.
   - a folder that does not stat (`folder` gone, or a worktree before its make) is no match, and the look returns False there and never raises: an `OSError` out of the rule faults the guard, and `reach.faulted` lets the call through with a warning.
   - criterion 5: no test, because its break (the task's own worktree, named in another case, still refused as `OTHER`, or refused by an edit) lets no write through and reaches no topic. A fault of the new look on that path would pass the call with a warning, but the cases of criteria 1 and 4 run the same look on the same fixture (`inside` of the task's worktree in `reach_edit.free`, and `kind_of`'s compare with the worktree for `git -C /tmp/w/REPO commit`) and fail on a fault, since a fault turns their refusal into a pass. The builder checks criterion 5 once on the fixture of `tests/unit/hooks/reach_world.py` (the edit of `REPO/.lem/worktrees/gift-note-in-export/src/app.py` and `git -C REPO/.lem/worktrees/gift-note-in-export commit -m x`) and writes the hook's two answers into its report: each is the clean pass `{}`, with no `systemMessage` of a fault.
   - the tests, by the tester: cases in `tests/unit/hooks/test_reach.py` for criteria 1 to 4, each in a disposable folder, criterion 2 also with a new file in a folder that does not exist yet (`REPO/newdir/note.md`, from the developer persona's second read), criterion 4's example 2 also with the session's folder in the other case (`CLAUDE_PROJECT_DIR=/tmp/w/REPO`, and `cd /tmp/w/REPO/.lem/worktrees/invoice-dates && git commit -m x`), the form of that example that goes through on the base; a case skips with its reason when the temporary folder's volume tells case apart, since there the path in another case names no checkout.

## Decisions

- **Sameness on the disk, not a folded name.** The rule asks the disk whether two paths are one folder (`samestat`), and never folds the case of a path. A folded compare would take `/data/Repo` for `/data/repo` on a volume that tells them apart (criterion 6), and would miss other names of the same folder (a firmlink of macOS, a bind mount). It rests on `os.stat`, which a hook may use (the standard library only).
- **A record's name is read with no regard to case.** On a volume that tells case apart, `Task.JSON` in the task's folder is no record of Lem's and its refusal costs nothing; on one that does not, it is `task.json`. One rule for both is simpler than a look at the disk.
- **The text match stays first.** A path whose text is under the folder needs no look at the disk, and a folder that does not exist yet (a worktree before its make) keeps today's answer.

## What it will not verify

- Criterion 6 on a real volume that tells case apart: this Mac's temporary folder does not, and a disk image made in a test leaves a mounted volume behind on a failure. It holds by construction (sameness by device and file number names one folder), and its break would refuse more, which reaches no topic.
- Names of the same folder other than letter case (Unicode forms, firmlinks): the same test of sameness covers them, but no criterion asks for them (out of scope, decision 2 of the task).
- A file that a shell command writes (`sed -i`, `cat >`): the edit rule does not see it today, and this task does not change that.
