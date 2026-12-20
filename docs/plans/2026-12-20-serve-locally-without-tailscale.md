# The board server serves this Mac when its tailnet door cannot open

careful: yes, because the change touches the start of the tailnet door and the choice of `lem
serve ensure` to keep or replace a server, which reaches the owner's ruling "Only his tailscale
login gets in, never through Funnel, and Tailscale is not required" (`docs/rulings/rulings.md`,
the bullet on his phone and the board's door): a defect here could open a listener the ruling
does not allow, or keep the board down while Tailscale is off.

The request: task `serve-locally-without-tailscale`, from the backlog item
`docs/backlog/proposal-night-2026-12-18-16.md` (untracked, kept by the owner in the review of
2026-12-18), with the maintainer's ask under the owner's backlog delegation.

## Acceptance criteria

Size: full, because the change touches the server's start, the choice of `lem serve ensure` to replace a server, and the explicit door command, and the request is somebody else's.

1. When this Mac's own setting (`serve.tailscale = true` in Lem's machine settings, not a file of the repository) turns on the door, the board's access from the phone through Tailscale, and Tailscale is stopped, `lem serve ensure` still starts the board server (the start of a session in a repository with Lem's settings runs it, and the owner may type it): it prints `running: true`, the board answers at `http://127.0.0.1:4536/` on this Mac only, nothing listens on the door's port 4537, and nothing is published through `tailscale serve`.
   1. `~/.config/lem/machine.toml` says `serve.tailscale = true`, with the board on port 4536 and the door on port 4537.
   2. Tailscale reports `Stopped`.
   3. `lem serve ensure` runs.
   4. It prints `running: true`, and the board answers at `http://127.0.0.1:4536/`.
   5. Nothing listens on port 4537, and this start adds no entry to `tailscale serve`.
   - no test: loud: with Tailscale stopped, the base's lem serve ensure refuses with server-start and the board does not load at http://127.0.0.1:4536/; the bug reaches the ruling "Tailscale is not required", but a break of the fix (the refusal of Tailscale in opening.door_of raised again) brings back that same loud refusal, never a silent start
2. That start writes one line into `serve.log` in Lem's home folder, once for the start and not again at each later `lem serve ensure` that keeps the server, with the cause, the board's local address and the two ways to open the door again, for example: `the door to the phone did not open: Tailscale is not connected (Stopped); the board serves this Mac only, at http://127.0.0.1:4536/. Once the owner connects Tailscale, the next lem serve ensure opens the door, or the owner runs lem serve door on.`
   - no test: a line of serve.log for a person, whose words rule 5 gives no test, and no topic reaches it; the build's check reads it (check/serve-check.out, "one line in serve.log", "no second line in serve.log")
3. While Tailscale stays stopped, each later `lem serve ensure` (each new session's start) leaves the running server with no door as it is; once the owner, the person whose Mac this is, connects Tailscale, the next `lem serve ensure` replaces it with a server that also serves the door, and `lem serve door on` does so at once, by the rules of any replacement of the server today: while a merge of the server runs, both keep it as they do now.
   1. The server of criterion 1 runs with no door, with process id 7001.
   2. Another session starts, and `lem serve ensure` runs; Tailscale still reports `Stopped`.
   3. The server with process id 7001 still serves, and no new server started.
   4. The owner connects Tailscale, and it reports `Running`.
   5. The next `lem serve ensure`, or `lem serve door on`, stops process 7001 and starts a server that serves the door at `https://studio.example.ts.net:4537/`.
   - no test: a break of Wanted.differs in ensure.py either replaces the doorless server at each lem serve ensure, a restart under the replacement rules of today (a server whose merge runs refuses its stop, ensure.halted), or keeps it once Tailscale runs, which is loud: the board does not load through the door on the phone; neither reaches a topic; the build's check ran both steps with a stand-in Tailscale (check/serve-check.out)
4. When the owner runs `lem serve door on` himself while Tailscale is stopped, it refuses with the code `tailnet` and a fix that says to connect Tailscale, and leaves `serve.tailscale` in this Mac's settings as it was; when Tailscale is running and the server has no door, it opens the door and prints its address, unless a merge of the server runs, when it refuses as it does today and leaves the setting as it was.
   - no test: loud: lem serve door on refuses with tailnet while Tailscale is stopped; the restore of serve.tailscale on a refusal is door_setting.confirmed's and door_setting.opened's, which the change does not touch, and with the new check deleted the command still refuses (door-not-open) and restores the setting; the build's check ran it (check/door-check.out)
5. Every limit stays: the door listens on `127.0.0.1` only, and so does the server that `lem serve ensure` starts, while `lem serve run --host` still serves the board at the address the owner names; a port this home folder of Lem may not use, or the same port for both, still refuses at the start; the door lets in only the Tailscale login this Mac is signed in with, the owner's, and never a request through Funnel; and a home folder of Lem that is not the owner's own (a test's or a trial's) never runs this Mac's `tailscale` command.
   - no test: the change keeps behavior: the start's port checks (checked_door_port, machine.guarded in ensure.held), its listeners on 127.0.0.1 and tailscale.cli are as on the base, and the new check of ensure.held reaches the CLI only through tailscale.needed and runs only tailscale status; the suite holds the login and Funnel limit (test_door_lets_in_only_the_request_its_listener_reads in tests/unit/board/service/test_read_contract.py), and the build's check ran the start's other limits with a disposable home (check/serve-check.out: door-port, owner-port, no tailscale ran)

## How it works

What a normal start and `lem serve ensure` do when the settings turn the door on.

```mermaid
flowchart TD
  A["lem serve ensure runs"] --> B{"A server of this install runs?"}
  B -->|"no"| S["Start a server"]
  B -->|"yes, with its door"| K["Keep it"]
  B -->|"yes, with no door"| C{"Can the door open now?"}
  C -->|"no, Tailscale is not connected"| K
  C -->|"yes"| R["Stop it and start a server"]
  R --> S
  S --> D{"Can the door open at the start?"}
  D -->|"yes"| O["Serve the board and the door"]
  D -->|"no: Tailscale is missing, stopped or not ready"| L["Serve the board only, and write the cause and the way back into serve.log"]
  D -->|"no: a port this home may not use"| X["Refuse, as today"]
```

## Rules and their places

- **The door can open only when this home's Tailscale CLI answers `Running` for a named Mac with
  the owner's login, no tag and HTTPS certificates; one check in `src/lem/board/opening.py` says
  so, at the wait `tailscale.WAIT`, for the start, for `lem serve ensure` and for `lem serve door
  on` alike.** The search: `tailnet.facts`, `tailnet.status` and `tailscale.needed`, and one layer
  up their callers (`server.run`, `ensure.held`, `ensure.managed`, `ensure.rebound`,
  `doorway.opened`, `door_setting.confirmed`, `cli/uninstall/computer.py`). The places:
  - `opening.door_of` (task 1): a refusal of this check gives no door at the start;
  - `ensure.held` (task 1): it runs the check once, before any connection to a server opens,
    only when the settings want a door, and passes its result through `managed` and `rebound` to
    `kept`, where it decides whether a server with no door stays (decision 9);
  - `doorway.opened` (task 2): it calls the same check in place of its own two lines, with no
    change of what it refuses;
  - `door_setting.confirmed` (task 2): a start that the check let through in `doorway.opened` and
    that then has no door (Tailscale stopped in between) refuses with `door-not-open`, which is
    among `REFUSALS`, so `opened` restores the setting, as today.
  Not places: `opening.login_now` reads the login again for an open door; `tailnet.name_of` reads
  the name for the board's addresses at `NAME_WAIT`; `doorway.closed` and
  `cli/uninstall/computer.py` read the name to remove the door's entry. None decides whether the
  door opens.
- **A running server with no door, while the settings want one and the door cannot open, stays;
  every other difference of the door replaces it as today.** The search: `found.door`,
  `settings_differ` and `install.replaces`, and one layer up `kept`'s three callers and
  `cli/doctor/board_rows.py`, which passes `settings_differ=False` and is not a place. The one
  place is `ensure.kept` (task 1).

## Tasks

1. **The server starts with no door when Tailscale cannot open it, and `lem serve ensure` keeps
   it until the door can open.** Serves criteria 1, 2, 3 and 5. Tests after: no criterion takes
   a new test, and the builder's check (below) is the evidence.
   - `src/lem/board/opening.py`, `door_of`: the port checks (`checked_door_port`) refuse as
     today. A refusal of Tailscale itself (`no-tailscale` from `tailscale.needed`, `tailscale`
     from `tailnet.status`, `tailnet` from `tailnet.facts`) gives no door: the server writes the
     line of criterion 2 into `serve.log` with `start.logged` and starts with `door = None`. The
     caller is `server.run` (`src/lem/board/server.py:59`). The check of Tailscale is the one
     check of the first rule above; `doorway.opened` calls it too (task 2). A refusal of the
     door's entry in `tailscale serve` (`opening.published`) still ends the start, as today.
   - The line of criterion 2 names the board's address as this server serves it, from the host
     and the port of `server.run`: `http://127.0.0.1:PORT/` on a normal start, and the host that
     `lem serve run --host` names on such a start. The example of criterion 2 is the normal start.
   - `src/lem/board/ensure.py`, `kept`: today a server whose `door` differs from the door the
     settings want is replaced (`differ = moved or found.door != door`, line 78), so a server
     with no door would be replaced at each `lem serve ensure` while Tailscale is stopped. The
     one exception, the second rule above: a found server with `door` None, while `door` is not
     None and the check of the first rule refuses, does not count as a difference. Every other
     difference counts as today: a door the settings close (`lem serve door off`, which
     `doorway.closed` makes through this replacement) and a door on another port. The check runs
     once, in `held`, before any connection to a server opens, and only when the settings want a
     door; its result goes through `managed` and `rebound` to `kept` (decision 9). It never runs
     inside `kept`: `managed` and `rebound` stop a server on the connection they read it on, and
     uvicorn closes that connection after 5 s idle (`uvicorn/config.py:234`), so a slow `tailscale
     status` there would break the stop.
   - The refusal's fix text that says `STILL_LOCAL` stays: it is now true at a start too.
   - The builder's check, a script in the task directory, run with its working folder in a
     disposable folder outside any repository: `ensure.managed` puts the repository of the folder
     it runs in on the server's list (`workspaces.noted`), and from the task directory or the
     worktree that is the real main checkout, whose landed tasks the test server's duties would
     then clean. Its environment: `XDG_CONFIG_HOME` set to a disposable folder, as `env` of
     `tests/journeys/test_server.py` sets it (`paths.home` reads `XDG_CONFIG_HOME` or `HOME`, and
     no `LEM_HOME`), its `machine.toml` written as `machine` there writes it; `LEM_TAILSCALE` set
     to the stand-in of `tests/unit/board/service/tailscale_stand_in.py`; and two free ports that
     are not 4536 or 4537. The steps: a normal start with the stand-in `Stopped` (criteria 1 and
     2, and no `serve --bg` among the stand-in's calls); a second `lem serve ensure` (criterion 3,
     the same pid serves); the stand-in moved to `Running` and one more `lem serve ensure` (the
     door opens, and `lsof -nP -iTCP:DOOR -sTCP:LISTEN` shows it on 127.0.0.1 only). Then the
     limits of criterion 5 that a start reaches, since its `no test` line says the suite holds
     them and the suite holds only the door's login and Funnel limits
     (`test_door_lets_in_only_the_request_its_listener_reads` in
     `tests/unit/board/service/test_read_contract.py`): the same port for the board and the door
     refuses at the start; port 4536 in the disposable home refuses with `owner-port`; and a
     disposable home with no `LEM_TAILSCALE` starts with no door and runs no `tailscale` (the
     line of criterion 2 names `no-tailscale`'s cause). It runs `tests/journeys/test_server.py`
     and the unit cases of the files it changes, then stops every server it started, by its pid,
     with SIGTERM.
2. **`lem serve door on` stays as it is, checked on its own.** Serves criterion 4. Tests after,
   as for task 1. `doorway.opened` calls the check of the first rule in place of its own two
   lines (`src/lem/board/doorway.py:64-65`), with the same refusals. With the same disposable
   home, working folder and stand-in as task 1: `lem serve door on` with the stand-in `Stopped`
   refuses with `tailnet` and leaves `serve.tailscale` as it was; with the stand-in `Running` and
   a server with no door, it opens the door. While a merge of the server runs, `ensure` keeps the
   server (`ensure.halted`, `src/lem/board/ensure.py:109-124`) and the command refuses with
   `door-not-open` and restores the setting, as today: the build keeps that path as it is and
   never stops a server whose merge runs. The same path restores the setting when the new server
   starts with no door after the command's own check passed (`door_setting.confirmed`, the first
   rule's last place); the builder reads it in the code. A change of code beyond the shared check
   is needed only when the check fails; the files would be `src/lem/board/doorway.py` and
   `src/lem/board/door_setting.py`.
3. **Documentation.** `docs/phone.md`, "If you cannot open the board or answer": one line for a
   board that the phone cannot open while Tailscale is off on the Mac (the board still serves the
   Mac; connect Tailscale, and the next session or `/lem serve tailscale` opens it again). And
   `skills/lem/stages/status.md`, "The board's server": its sentence "The door stays open across
   restarts, since the machine's settings keep it" says that the setting stays on across
   restarts, and that a server started while Tailscale is not connected serves the Mac alone
   until the next `lem serve ensure` or `lem serve door on` once it is. The writer takes both.

## Decisions

- A server with no door is kept by `lem serve ensure` while the door cannot open, and replaced
  once it can. The other way, no change to `ensure`, would replace the server at each `lem serve
  ensure` while Tailscale is stopped: on 2026-12-17 the SessionStart hook ran three of them in
  four seconds, after the server before had ended (`serve.log`: its `Served` record, then the
  calls at 15:11:05, :07 and :09Z), so that day would have had a start and two replacements
  (decision 10). That each replacement cuts the board's open streams is reasoning from a stopped
  process, not measured. The check costs one call of `tailscale status` at each `lem serve
  ensure` while the settings want a door, run before any connection opens; it waits at most
  `tailscale.WAIT` (20 s), the wait of the start and of `lem serve door on`, so that the three
  never disagree on a slow CLI (decision 9). With Tailscale stopped the CLI answers at once
  (unmeasured estimate).
- A refusal of Tailscale gives no door at the start; a refusal of a port does not, and neither
  does a refusal of the door's entry in `tailscale serve`. The ports are the limits of this home
  of Lem (`machine.guarded`, `serve_ports`), Funnel and another entry on the door's port are the
  door's limits (criterion 5), and the ask keeps them.

## What it will not verify

- The owner's own server, his `~/.config/lem`, his Tailscale and his network settings: every
  check runs with a disposable home, a stand-in Tailscale and ports of its own.
- A real Tailscale that stops while the server runs: the door's listener then stays bound, as
  today, and this task does not change it.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.3-astra` at `high` (its pane's status line: "GPT
6.3 Astra high"; the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, another
family than the defender's); the defender, Claude Code, Opus 5.5 at high (its status line:
"Opus 5.5 high"). Four turns. The reviewer's say-back agreed with the criteria and the code, so
there is no question 1.

The list, as the reviewer gave it:

2. The check named `LEM_HOME`, which `paths.home` does not read. Settled, repaired in b93b7c9e7:
   `XDG_CONFIG_HOME`, as `env` of `tests/journeys/test_server.py` sets it. Settled by the two, not
   checked by the review.
3. A check run in the task directory or the worktree puts the real main checkout on the test
   server's list (`ensure.managed`, `workspaces.noted`), whose duties could clean real landed
   tasks. Settled, repaired in b93b7c9e7: every call runs in a folder outside any repository
   (`places.mark_of` refuses there). Settled by the two, not checked by the review.
4. A refusal of `tailscale serve` (`opening.published`) after a stop of a doorless server leaves
   no board. Settled, repaired in b93b7c9e7 by scope: that refusal ends the start as today, and no
   case ends worse than today. Settled by the two, not checked by the review.
5. "Count the difference only when the door can open" would keep an old door after `lem serve
   door off` or a port change. Settled, repaired in b93b7c9e7: only a missing door that the
   settings want and that cannot open is no difference. Settled by the two, not checked by the
   review.
6. The short wait `NAME_WAIT` in `ensure` against `tailscale.WAIT` in `lem serve door on`.
   Repaired in b93b7c9e7 (one check at `tailscale.WAIT`), then held on the repair's own text: in
   `ensure.managed` and `ensure.rebound` the check sits between `client.looked` and `halted` on one
   connection, which uvicorn closes after its keep-alive of 5 s (`uvicorn/config.py:234`; the
   reviewer reproduced `stop-refused` with a status delayed 6 s on a socket pair); and a recorded
   `::1` listener is checked twice (`addresses.alternate`, `held`, `rebound`; untested). A design
   choice between the shared check inside `kept` and the short wait of `ensure`; the ladder's
   gate (decision 9, checkable) took a third way: the check runs once in `held`, before any
   connection opens. Task 1 and the rules part say so.
7. No `## Rules and their places` for a rule two tasks share. Settled, repaired in b93b7c9e7: the
   part names two rules and their places, `door_setting.confirmed` among them. Settled by the
   two, not checked by the review.
8. Criterion 5's `no test` line says the suite holds the limits; the suite holds only login and
   Funnel. Settled, repaired in b93b7c9e7: the builder's check runs the start's other limits.
   Settled by the two, not checked by the review.
9. The log line's address for `lem serve run --host ::1`. Settled, repaired in b93b7c9e7: the line
   takes the host and the port of `server.run`. Settled by the two, not checked by the review.
10. `skills/lem/stages/status.md` says the door stays open across restarts. Settled, repaired in
    b93b7c9e7: task 3 changes that sentence too. Settled by the two, not checked by the review.
11. "Three restarts" rests on three ensures whose first may have found no server. Repaired in
    b93b7c9e7, then held: with no server at the first call, `ensure.managed` starts one with no
    stop (`src/lem/board/ensure.py:165`), and the item leaves pid 4821's state unknown. A design
    choice; the ladder's gate (decision 10, checkable) read `serve.log`: pid 4821's `Served`
    record, which `server.run` prints when a server ends, comes before the first call, so that day
    counts a start and two replacements. The first decision says so.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word: the
exception of `ensure.kept` (question 5) sits on the first decision ("A server with no door is
kept"), closed at the cause; the one check of Tailscale shared by the start, `ensure` and `lem
serve door on` (question 6) sits on the same decision, held at the cause and open as above; the
check's disposable home and working folder (questions 2, 3) and its runs of criterion 5's limits
(question 8) sit on the task's own ask, closed at the cause.

Raised, not argued: criterion 5 reaches past the start. With a peer, the board's peer duty
(`src/lem/addons/peers/registry.py`, `Registry.due`, then `address.py`, `Address.__call__`, then
`local.py`, `executable`) runs the machine's own lookup in a trial home. It predates the plan; the
review before the pull request checks it as a claim.

Refused as unpriced: none.

What changed, by task: task 1 took the shared check, the narrowed exception, the log line's
address, the check's disposable home, working folder and limits; task 2 calls the shared check
and reads the restore of `door_setting.confirmed`; task 3 also changes the status stage. The plan
gained `## Rules and their places`, and its decisions name the wait, the scope of a refusal of
`tailscale serve` and how the count of replacements was derived.
