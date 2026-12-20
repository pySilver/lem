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
   - no test: the bug was loud, a `server-start` refusal with status 1 in `serve.log`, and it reaches none of the project's topics; the build's check runs this case with a disposable home, a stand-in Tailscale and ports of its own
2. That start writes one line into `serve.log` in Lem's home folder, once for the start and not again at each later `lem serve ensure` that keeps the server, with the cause, the board's local address and the two ways to open the door again, for example: `the door to the phone did not open: Tailscale is not connected (Stopped); the board serves this Mac only, at http://127.0.0.1:4536/. Once the owner connects Tailscale, the next lem serve ensure opens the door, or the owner runs lem serve door on.`
   - no test: a line of the log, which the build's check reads; no topic reaches it
3. While Tailscale stays stopped, each later `lem serve ensure` (each new session's start) leaves the running server with no door as it is; once the owner, the person whose Mac this is, connects Tailscale, the next `lem serve ensure` replaces it with a server that also serves the door, and `lem serve door on` does so at once, by the rules of any replacement of the server today: while a merge of the server runs, both keep it as they do now.
   1. The server of criterion 1 runs with no door, with process id 7001.
   2. Another session starts, and `lem serve ensure` runs; Tailscale still reports `Stopped`.
   3. The server with process id 7001 still serves, and no new server started.
   4. The owner connects Tailscale, and it reports `Running`.
   5. The next `lem serve ensure`, or `lem serve door on`, stops process 7001 and starts a server that serves the door at `https://studio.example.ts.net:4537/`.
   - no test: the build's check runs both steps with a stand-in Tailscale; a break restarts the server or leaves the door closed, and no topic reaches it
4. When the owner runs `lem serve door on` himself while Tailscale is stopped, it refuses with the code `tailnet` and a fix that says to connect Tailscale, and leaves `serve.tailscale` in this Mac's settings as it was; when Tailscale is running and the server has no door, it opens the door and prints its address, unless a merge of the server runs, when it refuses as it does today and leaves the setting as it was.
   - no test: the refusal is loud, and the build's check runs this command apart from the normal start, with a disposable home and a stand-in Tailscale
5. Every limit stays: the door listens on `127.0.0.1` only, and so does the server that `lem serve ensure` starts, while `lem serve run --host` still serves the board at the address the owner names; a port this home folder of Lem may not use, or the same port for both, still refuses at the start; the door lets in only the Tailscale login this Mac is signed in with, the owner's, and never a request through Funnel; and a home folder of Lem that is not the owner's own (a test's or a trial's) never runs this Mac's `tailscale` command.
   - no test: the change keeps behavior; the suite holds it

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

## Tasks

1. **The server starts with no door when Tailscale cannot open it, and `lem serve ensure` keeps
   it until the door can open.** Serves criteria 1, 2, 3 and 5. Tests after: no criterion takes
   a new test, and the builder's check (below) is the evidence.
   - `src/lem/board/opening.py`, `door_of`: the port checks (`checked_door_port`) refuse as
     today. A refusal of Tailscale itself (`no-tailscale` from `tailscale.needed`, `tailscale`
     from `tailnet.status`, `tailnet` from `tailnet.facts`) gives no door: the server writes the
     line of criterion 2 into `serve.log` with `start.logged` and starts with `door = None`. The
     caller is `server.run` (`src/lem/board/server.py:59`); `doorway.opened` does not call
     `door_of` and keeps its own checks.
   - `src/lem/board/ensure.py`, `kept`: today a server whose `door` differs from the door the
     settings want is replaced (`differ = moved or found.door != door`, line 78), so a server
     with no door would be replaced at each `lem serve ensure` while Tailscale is stopped. Count
     that difference only when the door can open now: the same check of Tailscale as the start
     makes, with the short wait of `tailnet.NAME_WAIT`. `kept` has three callers in that file
     (`rebound`, `held`, `managed`), and each gets what the check needs.
   - The refusal's fix text that says `STILL_LOCAL` stays: it is now true at a start too.
   - The builder's check, in the task directory, with a disposable `LEM_HOME`, `LEM_TAILSCALE`
     set to the stand-in of `tests/unit/board/service/tailscale_stand_in.py`, and two free ports
     that are not 4536 or 4537: a normal start with the stand-in `Stopped` (criteria 1 and 2), a
     second `lem serve ensure` (criterion 3, the server stays), the stand-in moved to `Running`
     and one more `lem serve ensure` (the door opens). It runs `tests/journeys/test_server.py`
     and the unit cases of the files it changes, then stops every server it started, by its pid,
     with SIGTERM.
2. **`lem serve door on` stays as it is, checked on its own.** Serves criterion 4. Tests after,
   as for task 1. With the same disposable home and stand-in: `lem serve door on` with the
   stand-in `Stopped` refuses with `tailnet` and leaves `serve.tailscale` as it was; with the
   stand-in `Running` and a server with no door, it opens the door. While a merge of the server
   runs, `ensure` keeps the server (`ensure.halted`, `src/lem/board/ensure.py:109-124`) and the
   command refuses with `door-not-open` and restores the setting, as today: the build keeps that
   path as it is and never stops a server whose merge runs. A change of code here is
   needed only when the check fails; the files would be `src/lem/board/doorway.py` and
   `src/lem/board/door_setting.py`.
3. **Documentation.** `docs/phone.md`, "If you cannot open the board or answer": one line for a
   board that the phone cannot open while Tailscale is off on the Mac (the board still serves the
   Mac; connect Tailscale, and the next session or `/lem serve tailscale` opens it again). The
   writer takes it.

## Decisions

- A server with no door is kept by `lem serve ensure` while the door cannot open, and replaced
  once it can. The other way, no change to `ensure`, would restart the server at each session's
  start while Tailscale is stopped (three restarts in four seconds on 2026-12-17, by the three
  `lem serve ensure` runs of `serve.log`), each one cutting the board's streams. The check costs
  one call of `tailscale status` of at most `NAME_WAIT` (3 s) in `ensure`, and only while a
  server runs with no door that the settings want.
- A refusal of Tailscale gives no door at the start; a refusal of a port does not. The ports are
  the limits of this home of Lem (`machine.guarded`, `serve_ports`), and the ask keeps them.

## What it will not verify

- The owner's own server, his `~/.config/lem`, his Tailscale and his network settings: every
  check runs with a disposable home, a stand-in Tailscale and ports of its own.
- A real Tailscale that stops while the server runs: the door's listener then stays bound, as
  today, and this task does not change it.
