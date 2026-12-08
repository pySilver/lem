# Claude Code's check of the plugin in the full level

careful: no, because the change adds test cases and one example line of `AGENTS.md`, and changes no file of the plugin: `claude plugin validate` passes on the base as it is (exit 0, read 2026-12-08 with Claude Code 2.1.339), so no repair of `.claude-plugin/`, `skills/`, `agents/` or `hooks/` is in the plan, and a test can not make the plugin fail to load.

## Acceptance criteria

Size: full, because the check has three rules (it passes on a valid plugin, fails on a broken one, and names a missing Claude Code as a fault of the machine) and runs Claude Code under the test's own home.

1. Before each release, the full test run checks the plugin on the checkout with Claude Code's own check, and the case passes when the check exits with 0, warnings included.
   1. The full level runs on `main` as it is on 2026-12-08.
   2. The case runs `claude plugin validate` on the checkout, which reads `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`.
   3. Claude Code prints "Validation passed with warnings" and exits with 0.
   4. The case passes.
   - no test: the change is this check itself, and it can not fail on the base commit: there the plugin is valid and the full level has no such case, so laid over the base the case passes too; `test_claude_code_passes_the_plugin_of_the_checkout` in `tests/journeys/test_plugin_validate.py` (`.venv/bin/python -I -B tests --level journeys tests/journeys/test_plugin_validate.py`) holds it on the branch
2. The check fails when the plugin is broken, and its failure shows Claude Code's own words.
   1. A copy of the checkout has `"name": 5` in `.claude-plugin/plugin.json`.
   2. `claude plugin validate` on that copy prints "name: Invalid input: expected string, received number" and exits with 1.
   3. The check reports a failure with that line in it.
   - no test: the change is this check itself, and it can not fail on the base commit: there the plugin is valid and the full level has no such case, so laid over the base the case passes too; `test_a_broken_manifest_fails_with_claude_codes_own_words` in `tests/journeys/test_plugin_validate.py` holds it on the branch, by the same check that fails on a copy with a broken `plugin.json`
3. The check needs no login and makes no call to a model: it runs in a home folder of its own, with no Claude key or token and with Claude Code's network pointed at a closed port, and it does not change the real home folder or the real environment.
   1. The full level gives the case a home folder of its own with no `.claude` in it, and no Claude key or token reaches the case; the real home folder and the real shell stay as they are.
   2. The case runs `claude plugin validate` there, with `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` and with Claude Code's model address and proxies at `http://127.0.0.1:9`, a closed port.
   3. The check passes as in criterion 1.
   - no test: the change is this check itself, and it can not fail on the base commit: there the plugin is valid and the full level has no such case, so laid over the base the case passes too; `test_the_check_runs_with_no_login_and_no_way_out` in `tests/journeys/test_plugin_validate.py` holds it on the branch
4. When the machine that runs the full test has no Claude Code, the case fails with the message "Claude Code is missing. Run curl -fsSL https://claude.ai/install.sh | bash, then run the full level again.", and the session that makes the release installs it and runs the full test again, which is not counted as a bug in Lem.
   1. The full level runs on a machine with no `claude` in `~/.local/bin` and none on the `PATH`.
   2. The case fails with "Claude Code is missing. Run `curl -fsSL https://claude.ai/install.sh | bash`, then run the full level again."
   3. The session that makes a release installs Claude Code and runs the full level again, as `AGENTS.md` says for a fault of the machine.
   - no test: the change is this check itself, and it can not fail on the base commit: there the plugin is valid and the full level has no such case, so laid over the base the case passes too; `test_a_machine_with_no_claude_code_is_a_fault_of_the_machine` in `tests/journeys/test_plugin_validate.py` holds the message on the branch, and the release step is a sentence of `AGENTS.md`

## Tasks

1. **The cases and the release line.** Serves criteria 1 to 4. A new file `tests/journeys/test_plugin_validate.py` with the cases of the four criteria, and one example more in the release part of `AGENTS.md`. Files: `tests/journeys/test_plugin_validate.py` (new), `AGENTS.md`.
   - The case finds Claude Code's own program first at `~/.local/bin/claude` of the user's home as `pwd` gives it (the native installer's place, https://code.claude.com/docs/en/troubleshoot-install), then as `claude` on the `PATH` (`shutil.which`). The search takes the home and the `PATH` as arguments, so that the case of criterion 4 gives it an empty home and an empty `PATH` and reads the failure's words, with no change to the machine.
   - It runs `[CLAUDE, "plugin", "validate", CHECKOUT]` with the environment the test entry gave (the test's home, the keys and tokens cleared) and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, a time limit, and the output kept for the failure's message. `CHECKOUT` is the repository root of the test file.
   - The case's environment also drops `CLAUDE_CONFIG_DIR`, which the test entry keeps and which moves Claude Code's folder out of the test's home (`src/lem/adapters/claude_plugin.py` reads it), drops `NO_PROXY`, `no_proxy` and every lower-case proxy name, and sets `ANTHROPIC_BASE_URL`, `HTTPS_PROXY`, `HTTP_PROXY`, `https_proxy` and `http_proxy` to `http://127.0.0.1:9`, a closed port: a check that needed a login or a model would fail there, so the pass is the proof of criterion 3. On 2026-12-08 (Claude Code 2.1.339) validate exited 0 in that environment.
   - The case of criterion 2 copies `.claude-plugin/`, `skills/`, `agents/`, `hooks/`, `README.md` and `CLAUDE.md` into `tmp_path`, writes `"name": 5` into the copy's `plugin.json`, and asserts exit 1 and a line of the output that starts with the field `name`: the words after the field are Claude Code's to change, and a new wording must not turn the full level red.
   - The case runs `claude --version` before the check. A program that can not start under the test's home (it exits with anything but 0, or the system can not run it) is a fault of the machine, with the install line of criterion 4 as its fix, and never a refusal of the plugin. A failure of the check names the program's path and its `claude --version`, and holds Claude Code's whole output, so the reader sees which Claude Code refused the plugin and every warning beside the error (the developer persona's ask in the second read).
   - The missing program's failure is `pytest.fail` with the words of criterion 4 as plain text, with no code marks: "Claude Code is missing. Run curl -fsSL https://claude.ai/install.sh | bash, then run the full level again." (the marks of case line 4.2 are the plan's formatting only), the form of `tests/browser/conftest.py` for Chromium.
   - `AGENTS.md`, "A release": "a failure the fixtures give as a fault of the machine (no Chromium for the browser level)" names the missing Claude Code too, or one that can not start under the test's home, as its second example.
   - Run: `.venv/bin/python -I -B tests --level journeys tests/journeys/test_plugin_validate.py`, and `--level gates`.

## Decisions

- **The cases go in `tests/journeys/`.** The ask says "the full level". The journeys level runs in every full run (each night on the owner's Mac, and before each release) and in a landing only when the landing's diff changes `tests/journeys/` (`JOURNEYS` in `tests/levels.py`). A case in a fast level (`contract`) would run in every landing too, and a new level would add a folder to `FOLDERS`, `SLOW` and their unit checks. Rests on: `tests/levels.py` as it is on the base.
- **Not `--strict`.** `claude plugin validate --strict .` exits 1 on the base for one warning: "CLAUDE.md at the plugin root is not loaded as project context". The root `CLAUDE.md` is the `@AGENTS.md` shim that the owner's rule for every repository asks for, so `--strict` would fail for a file that must stay. Rests on: the run of 2026-12-08, Claude Code 2.1.339.
- **The native installer's place first, then the `PATH`.** The test entry gives each run a home of its own (`tests/conftest.py`, `isolate`). A `claude` on the `PATH` that is a wrapper which reads `$HOME` (one is on the owner's Mac: `~/.local/gateway-bin/claude` runs `$HOME/.local/bin/claude`) can not start under that home: it exited with 126 on 2026-12-08. The program at `~/.local/bin/claude` of the user's real home is Claude Code itself. Rests on: Claude Code's install docs and the run of 2026-12-08.
- **Nonessential traffic off.** With an empty home and dead proxies, `claude plugin validate .` passed and wrote a file of failed telemetry events; with `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` it wrote none. Rests on: the runs of 2026-12-08.

## What it will not verify

- Another version of Claude Code than the one on the machine: the ask says no matrix of versions.
- That the plugin loads in a real session: `claude plugin validate` reads the manifests, the skills, the agents and the hooks, and starts no session; the ask names this command alone.
