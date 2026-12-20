# The free hour and Lem

This page is for a session that maintains Lem, in the repository of Lem. It is not for a user of
Lem.

An agent's free hour is a scheduled session with nobody at the terminal. Here it is the night's:
the scheduled `/lem night` of this repository takes it, and the scheduled `/lem retro` takes none
(`AGENTS.md`). The owner's ruling is short: the free hour searches and proposes, and makes no
branch. What it finds reaches him only after the reviewer's read: as a finding of the review in
his Inbox, which he keeps or drops. This page is how. A
session of another repository never edits Lem (`skills/lem/stages/learn.md`).

## Why the hour makes no branch

Every repository installs Lem as a plugin from the newest release tag of this repository: the
`lem` entry of `.claude-plugin/marketplace.json` names it as its `ref`, and an update takes it when
the `version` changed. A commit on `main` reaches no project until a release is cut from it,
except on a Mac that runs `main` (`lem use main`, `docs/update.md`, "Run main"): there each
merge of Lem that lands on that Mac reaches its app, its board and each task session opened after it, in every
project. A release is one commit that comes to `main` as the squash merge of a version pull
request, and its tag, made nightly and by hand with `scripts/release.py` (`AGENTS.md`, "A
release"): by hand on the owner's word, and at night by the night's job, a script with no
session, once its full run on `main` is green. That release, its version branch, the merge of its
pull request and its tag, is the one push a night makes, with the push of the tap's formula, the
GitHub release and the start of the site's build that come with it. The hour makes none, and pushes nothing. A session that loads this clone with
`claude --plugin-dir` reads the files of the main checkout as they are saved. So a change of a
branch in the main checkout changes the running Lem of that session too.

A branch of the hour would come to a merge with no reviewer's read and no yes of the owner before
it. What Lem finds about itself reaches a project only through the agreed paths
(`docs/rulings/rulings.md`, "A project that uses Lem gets Lem's improvements only through the agreed
paths"). So the hour writes one thing: its proposals, into the night's file of the day,
`.lem/state/night/DATE.json`, which git ignores.

## The rules of the hour

- **One proposal for each finding, with what showed the need.** A session that went wrong, a
  measurement, a correction that came back, a check that failed by chance: the proposal names its
  place, its reason and its source with the date. A change nobody needed is not proposed
  (`docs/rulings/rulings.md`, "Opinionated").
- **Search with what reads.** Read the tasks' records and journals, the naps' waking notes, and
  the files of the clone. Run `.venv/bin/python -I -B tests --level full` for the checks.
  `git status --short` of the main checkout shows the same after the hour as before it.
- **Compare one part of the documents with the code.** The day of the month of the night's date,
  modulo 5, picks the part, so that an hour reads under about 40,000 words (a guess, from `wc -w`
  of 2026-12-11): 0, the pages of `docs/` that the site builds, `README.md` and `landing/`; 1,
  `skills/lem/SKILL.md`, `skills/lem/commands.md` and the files of `skills/lem/stages/` from `a`
  to `k`; 2, those from `l`
  to `z`; 3, `skills/lem/prompts/`, `skills/lem/harness/` and `skills/lem/templates/`; 4, the
  other skills of `skills/`, and `agents/`. A finished plan of `docs/plans/` is history, not a
  document to compare. A difference is a sentence that names a command, a key, a file, a setting
  or a behavior of the app that the code does not have. In a skill text, check only a sentence
  that names a command, a key, a file or a setting, by a search for that name; a rule for an agent
  has no code of its own, and that is no difference. Each difference is one proposal. Its
  `source` gives two cites: the document's `PATH:LINE`, and the code's `PATH:LINE` or each search
  that found nothing, with its folder and its words ("searched `src/lem/cli/` for `--port`: no
  match"). Its `body` gives one class: "not built", "changed on purpose" with its record (a
  commit, a ruling or a plan), or "changed with no record". Before "changed with no record",
  search `docs/plans/`, `docs/rulings/` and `git log -S` for a record. Its `where` is the
  document's path. The document stays as it is. This search does not wait for the full run.
- **A proposal keeps the rules of a change here** (`AGENTS.md`, "Rules for a change here"): a
  number carries its source and date, a stage names a capability and never a tool, a change gets
  a test only for a silent break of a topic or of the two-release rule, or as the one journey of a
  main path, and a docstring keeps to its cap (`AGENTS.md`, "Checks" and "Rules for a change
  here").
- **Write each proposal through the command `skills/lem/stages/night.md` names**, never the file
  by hand.
- **Change no file that git tracks, make no branch and no worktree, and never push.** Never check
  out another branch in the main checkout, and never commit, stash or reset there.
- **The owner's rulings are not the hour's to change** (`AGENTS.md`, "The owner's rulings").
- **This page adds its own limit**: a proposal leaves alone the choices of the maintaining session
  that `docs/rulings/rulings.md` lists as open to the owner, the model and effort of the builder,
  tester and writer agents, and the defaults of the settings template. Those are not rulings. They are choices a person
  should see being made, and the hour runs with nobody there. A doubt about one is a proposal that
  names the doubt for the owner and proposes no change of it.

## What waits, and who decides

In the morning, after the retro, a fresh reviewer reads the night's proposals with the retro's
against the backlog bar (`skills/lem/stages/learn.md`, "retro"). A proposal it refutes stays with its reason
in the file that holds it: a night's proposal in the night's file, `.lem/state/night/DATE.json`.
It gets no backlog item. A proposal that passes gets no item either: the reviewer gives it a harm
from 1 to 5 and a line of why, and it waits as an open finding in
`.lem/state/review/findings.json`. After the reviewer, the retro's `lem proposals review` chooses
at most 5 open findings of the night and the retro, the most harmful, and `lem proposals tell`
sends them to his Inbox as the repository's one review, which asks Keep or Drop on each. The
review replaces the one before it in the same thread, attaches the explainer page of its findings
and the night's file, the record of the run for agents, and no new review goes when its 5 did not
change.

Only the owner's **Keep** writes a file in `docs/backlog/` of the main checkout.
The board shows it under **Later** on **Backlog**.
**Copy start command** copies `/lem new PATH`. The owner starts the task in a session.
It lands as any task of Lem does, through its pull request.
