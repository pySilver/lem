# The probe's worker stays in its worktree on every Python

careful: no. The change is one fixture of `tests/contract/test_probes.py` and no product code; no topic of `flow.topics` changes how it behaves, and the one it guards (a removed worktree, the second topic) keeps its case with every check.

## Acceptance criteria

Size: full, because the fixture needs a design that keeps six checks of one case on two kinds of Python.

1. On a Mac whose Python is built as a macOS framework (GitHub's actions/setup-python 3.14, Homebrew's python@3.14) and on the uv Python of a .venv, the check that Lem keeps a copy of the repository that is still in use passes: a worker that starts outside the probes and then replaces its program with one in probe 2 makes Lem remove probes 1 and 3, keep probe 2 and refuse with lem probe remove export-notes --probe export-notes.probe-2 until the worker stops. The pull request names this pull request's Shadow CI run and its result for the case once a runner starts, as a measure that blocks nothing.
   - no test: the change is the fixture of the existing case `test_a_probe_that_becomes_busy_during_removal_stays` in `tests/contract/test_probes.py`, which the landing runs; on a framework Python it was red at its check of the executable before the change and is green after it (the builder's runs under Homebrew's python@3.14 and python.org's 3.13).
2. The case keeps every check it had (a real exec with the same process number, the working folder outside the probes, the worker's signal that it runs, the exact path of its executable, the refusal and the retry), gets no skip, marker or weaker check on any Python, and still fails on both Pythons when Lem removes a copy that something still runs in; the pull request says that only the test's setup changed.
   - no test: the criterion is about the case's own setup in `tests/contract/test_probes.py`, not code of Lem, so no test on the base can catch its break; the review's read of the bar holds it (no skip, marker or weaker check), and with `breaks/old-probe-read.patch` of the task directory the case still fails with "Git removed the busy probe" under the uv Python, Homebrew's python@3.14 and python.org's 3.13.

## How it works

On a framework build, the file at `sys.executable` is a small launcher. It starts `Python.app/Contents/MacOS/Python` in the framework by `exec`. Today the case copies that launcher into probe 2, so the worker leaves probe 2 at once, and the check of the executable fails at `test_probes.py:214` (Shadow CI runs 50186148053 and 50325886714).

```mermaid
flowchart TD
  A["The child runs the worker in probe 2 by exec"] --> B{"Is the copied file the program that runs?"}
  B -->|"yes: uv Python"| C["The executable is in probe 2, and the case passes"]
  B -->|"no: a framework launcher"| D["The launcher starts Python.app outside probe 2"]
  D --> E["The check of the executable fails"]
```

## Tasks

1. **The worker that stays in probe 2** (criteria 1 and 2). Tests after: the criteria take no new test, since the change is the case's own fixture, `test_a_probe_that_becomes_busy_during_removal_stays[remove-exe]`, with its exact check of the executable's path at `test_probes.py:214`. In `enters_during_removal` of `tests/contract/test_probes.py`, put into `probe-2/bin/worker` a program that runs as itself after `exec` on both kinds of Python, so that the check `Path(current.exe()) == target.resolve()` holds unchanged. The arguments that `CHILD` gives at its `exec` may change as the worker needs; keep the handshake (`R`, then `E` from the new program, then a wait for the end of its input), the PID, the working folder and every assertion of the case as they are. Run the file's cases with the uv Python of `.venv`, and the `remove-exe` case under a framework Python of this Mac (Homebrew's `python@3.14`, or `/Library/Frameworks/Python.framework`), on the base first (red at line 214) and then on the branch (green). Then show that the case still catches its defect (criterion 2): in a throwaway copy of the branch made with `lem probe add probe-worker-stays-in-its-worktree`, put back the probe read of `7d0907abe^` (`probes_looked.processes`), run the case under each of the two Pythons, see it fail with "Git removed the busy probe", keep that break as a patch in the task directory's `breaks/`, and remove the probe. Give in the report the interpreter's path and the exact last line of each run.

## Decisions

- The builder chooses how the worker is made, by the outcome of task 1. It rests on the cause that the ask gives, which the base run under a framework Python confirms first. Facts from an agent's trials (Astra, Codex, passed on by the maintaining session on 2026-12-19; not the owner's word, and each to be checked again by the builder):
  - On `main` 19e1504b3, the case failed at line 214 with `/Library/Frameworks` Python 3.13.0 as the child and as the copy's source, and with Homebrew's `python@3.14` (3.14.11) as both the harness and the child. The uv child passed.
  - A direct copy of the framework's `Python.app/Contents/MacOS/Python` passed with Homebrew's 3.14.11, but died by signal 9 with `/Library/Frameworks` 3.13, also outside a sandbox. A green Homebrew run does not settle that way.
  - A copy of the Node executable, which the suite already needs (`tests/unit/hooks/test_reload_module.py:17`), passed all three rows of the case on each child, with the refusal and the retry: `shutil.which("node")` resolved, `second / "lib"` linked to the resolved `node.parents[1] / "lib"` (a copy with no such link failed on Homebrew's Node), and the copy run with `-e "process.stdout.write('E');process.stdin.resume()"`. With only `probes_looked.processes` put back as it was at `7d0907abe^`, that worker failed the case with "Git removed the busy probe". Shadow CI installs Node with `actions/setup-node` (`.github/workflows/shadow-ci.yml:55`), not Homebrew's, so its `lib` may differ.
- No order on criteria-check-prunes-own-worktrees: it changes other cases of the same file, and the rebase of the later landing settles the overlap.

## What this will not verify

- The Shadow CI result that criterion 1 names exists only after the pull request opens and a macOS runner starts, so no check before the pull request reads it. The landing's session reads it once a runner starts and puts the run and the case's result into the pull request; a run with no runner is named as such. Shadow CI stays a measure that blocks nothing (docs/rulings/rulings.md, "GitHub runs the landing level ... as a measure and blocks nothing").
- The Python that GitHub's runner installs is not on this Mac. A framework build of this Mac stands in for it, since both start `Python.app` from a launcher.
