# Keep a probe that becomes busy during cleanup

careful: yes, task 1 decides when Lem removes a worktree from a developer's repository without his word.

## Acceptance criteria

Size: full, because a stale check can let Git remove a worktree in use.

1. When a process enters a later probe while Lem removes an earlier one and stays there, Lem keeps the busy probe.
   1. The task `export-notes` has three temporary Git worktrees called probes.
   2. Run `lem probe remove export-notes`, or let Lem clean up after the merge.
   3. While Lem removes `export-notes.probe-1`, a test process enters `export-notes.probe-2` and stays there.
   4. Lem keeps the second probe and removes the idle third probe.
   5. Lem names the second probe, the process ID and the program. After a merge, cleanup of the task worktree waits.
   6. Lem tells you to stop the process and retry with `lem probe remove export-notes --probe export-notes.probe-2`.
   7. After the process stops, that command removes the second probe. After a merge, Lem can also finish cleanup on its next try.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_probes.py::test_a_probe_that_becomes_busy_during_removal_stays` in `tests/contract/test_probes.py`

## How it works

Lem checks each probe when its turn comes. It still tries the next probe when one stays.

```mermaid
flowchart TD
  A["Take the next probe"] -->|"Check its use now"| B{"Does a process or this command use it?"}
  B -->|"Yes"| C["Keep the probe with its reason and retry command"]
  B -->|"No"| D{"Did Git remove it?"}
  D -->|"No"| C
  D -->|"Yes"| E["List it as removed"]
  C -->|"Continue"| F{"More probes?"}
  E -->|"Continue"| F
  F -->|"Yes"| A
  F -->|"No"| G["Report what went and what stayed"]
```

## Tasks

1. **Check a probe at its own turn** (criterion 1). Tests first. The removal of the first probe gives the test an event that exposes the stale read on the base.
   In `src/lem/app/tasks/probes_gone.py`, take the process check into the removal of one probe, immediately before the decision to call `by_git`. In `src/lem/app/tasks/probes_looked.py`, make the look answer for that probe alone. For each look, `processes` takes the PIDs from `psutil.pids()`, skips the caller and its parents, and reads the same attributes from a new `psutil.Process(pid)` for each PID. Keep `as_dict`'s `ad_value=None` for unreadable fields. Skip a process that disappears (`NoSuchProcess` at construction or read), as `process_iter` does. Keep the refusal for each probe. Correct the docstrings that describe a single look for all probes.

   Exercise the case of criterion 1 with disposable Git worktrees in `tests/contract/test_probes.py`. Use an event at the first removal and wait for confirmation of entry before it proceeds. Check the directories and Git registrations, the refusal and the named retry. Cover direct removal through `probes_gone.remove` and cleanup of a landed task through `clean.act` before `swept` runs. The latter can use the context pattern in `tests/contract/test_item_leaves.py`. Both paths reach `probes_gone.cleared`. Check the ordinary idle and already busy cases too. Use existing coverage where it suffices.

   Check the other way a process enters the second probe, by its executable alone. Start the child outside both probes before the first look. At the same event, have it replace its program with one in the second probe by `exec`. Wait for that program to confirm entry. Keep the PID and the working folder fixed. Show that a second call to the old `processes` still misses the child and that the new read names it. One path through the shared read suffices for this input.

## Plan talk

The defender and reviewer both ran Codex, GPT 6.3 Astra, high effort (both pane status lines, same family). This machine's `.lem/settings.local.toml` supplied the reviewer seat `codex/gpt-6.3-astra:high`.

2. A second scan can miss a process that runs an executable in the probe under the same PID. In psutil 7.2.2, `process_iter` reuses the object whose `Process.exe` cached the old path. Task 1 now reads a new object for each PID on each scan and checks this case at the first removal event (`5bdb6daa`). The reviewer closed the repair **at the cause**, the choice of process read in Decisions. A new `Process` starts with `_exe = None` (`psutil/__init__.py`, `Process._init`) — settled by the two, not checked by the review.

The reviewer observed the old read miss a real child after `exec` and the proposed read identify it. The sandbox required a supplied PID list and caller set. The check covered the process read alone. Both removal paths still need the Git case in task 1.

## Decisions

- A look before the loop loses the second probe in the December 17 trial. A look per selected probe costs one scan of process attributes for a named probe and none when no probe stands (`cleared` returns early). For several probes each extra look costs a scan of the machine. Compare the base and branch on small tasks with no probe, one and several. Report the method, times and counts. The change adds no developer action or agent.
- Read the executable anew at each look. Task 1 assumed that another call to `processes` did that. In psutil 7.2.2, `process_iter` reuses a `Process` by PID and `Process.exe` keeps the first path (`psutil/__init__.py`). A launcher outside the probe can use `exec` to run its `.venv/bin/ruff` after the first look. Probe setup installs the tools here (`probes.add`, `checks.setup`). The old path and the working folder both point outside, so Git can remove the busy probe in either path of criterion 1. Each scan pays for fresh process objects. This keeps the read local to probe removal. A clear of the shared cache can lose a race with another iterator that writes its copy back on exit (`process_iter`'s `finally`).
- Keep the order and the retry advice. `clean_server.taken` uses `clean.act` and `clean_server.run` keeps a probe refusal for the owner. Cleanup stays due if a probe stays. A retry of one probe must leave another builder's probe alone.

## What this will not verify

The check and Git removal are separate. A process can enter after Lem reads its state, even during the scan, until Git removes the directory. The event proves the order in criterion 1. It cannot prove exclusion across that last interval.
