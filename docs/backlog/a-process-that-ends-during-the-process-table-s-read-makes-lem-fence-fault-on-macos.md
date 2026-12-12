---
worth: later
where: src/lem/app/landing/checks_outside.py:counted
added: 2026-12-11
---
# A process that ends during the process table's read makes lem fence fault on macOS

On macOS, `counted` in `src/lem/app/landing/checks_outside.py` reads the process table with
`psutil.process_iter(["cmdline", "cwd"])` at each take of a place. When a process ends while psutil
reads its command line, psutil raises `SystemError: <built-in function proc_cmdline> returned a
result with an exception set`. That is no `psutil.Error`, and nothing between `counted` and the
command catches it: the take of a place (`checks_place.taken`, from `checks_gate.looked`) ends in
the fault `Lem failed: SystemError: ...`, exit 3. The owner's `~/.config/lem/lem.log` holds this
fault twice, once on Lem 0.4.18 and once on 0.4.28. During the build of the task
suite-board-in-the-browser on 2026-12-11, one `lem fence -- COMMAND` ended so, and the same command
passed on the next try. So a test run of a builder, or of the landing's checks, can end in a fault
that has nothing to do with the change it tests.
