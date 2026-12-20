# init: onboarding a repository

`/lem init` takes a repository from nothing to a first task: it checks the machine, examines the
project, asks the owner three questions about what only he knows, and writes the project's
settings and profiles as drafts he adjusts. Everything else is read from the repository or
defaulted, and the hand-over page shows it as an assumption he corrects with one word. It runs
once per repository and stops before any task. The audit of 2026-11-16 counted about ten
questions and several offers before the first task, each a page, and 20 to 40 minutes to it (an
unmeasured estimate).

Keep the onboarding's notes in a private directory from `mktemp -d`, outside the repository.
Use its absolute path for the hand-over and the draft files. The onboarding branch has no Lem
task: its pull request goes through the onboarding's harness, before the base has Lem's settings.

Run step 1 in every repository. If `.lem/settings.toml` is there and the check has no
`settings of Lem 0.3` row, `/lem init` finishes an onboarding. Skip the command of step 4.
Do steps 2, 3 and 5 only for what is missing or
unfinished: a place `lem settings show` marks as not existing, and a cast of fewer than two
personas, which the `project personas` row of step 1 shows. That row never stops the
onboarding: writing the personas is what this stage is for.

The owner may ask for it from a session that started in another folder. Work in the repository
he names, and give every command its root. Before step 1, tell him that root as an absolute
path and put the repository's name on the session (the harness file says how): he may have
several sessions open, and one named "init" belongs to none of his repositories.

## 1. Check the machine

```bash
lem doctor
```

The result's `brew` lines install each required or recommended program that is absent and that
Homebrew ships. Give them to the owner as they are, in one block, above the rows they install. A
row whose program Homebrew does not ship keeps its own way in its `without_it` and its `guide`.

A required tool that is absent stops the onboarding: say which, what it is used for and how it is
installed, and end. A required row that a recipe installs comes first, below. Every other row is
no question now: an optional tool that is absent is one line of the hand-over page (the row's
`without_it`), except cronn, which step 7 checks only when the owner wants the night or the retro;
a recommended tool that is absent is an offer in the short list at the end of
that page, and the correction queue is one question of step 6, on the first onboarding of a
machine only. A `correction hook` row (a settings file that also names the hook) is one line of
that page too, with each file and the entry its guide says to delete by hand.

**The recipes.** A required row that is not found and names a `recipe` is installed by that
recipe, which this session can follow. Two rows may name the same recipe, a program and its
skill: that is one recipe. When there is at least one, do not stop yet. Name each recipe with its
link, and what it writes and where (a program, a skill's folder, a hook in an agent's settings),
as the recipe says, and offer the owner one word: `install`. Install nothing without that word.
A recipe whose rows are all found is not named and not changed: no update of what is there.

**Codex's sign-in.** The `codex login` row says whether Codex is signed in, apart from the `codex`
row of its program. Step 1 found no usable Codex when the `codex` row is not found, or when the
`codex login` row has `signed_in` false: a confirmed missing login. Then this onboarding writes
no Codex seat (the `--codex no` of steps 2 and 4). A `codex login` row with no `signed_in` is a
status the check could not read, which proves nothing: count Codex as found. A login proves no
access to a model, so say nothing more of it than the row says. A missing login is no offer of
the page: the word of step 6 says it.

**Claude's login in Lem's roles.** A required `Claude login of ...` row that is not found stops
the onboarding as a required tool does, with the row's `without_it` as the fix: a role that Lem
starts with its own flags, or the reviewer's pane with its guard, has no login there, or Claude
Code is not signed in at all (`Claude login of Lem's roles` with `signed_in` false). A `Claude
login source of ...` row is one line of the page. Copy no value of the owner's settings anywhere
to repair either.

On `install`, read each recipe at its link and follow its steps, one recipe after the other. A
write that your agent refuses you (the harness file says which) ends that recipe: give the owner
its remaining commands, each on one line, and go on to the next. Then run `lem doctor` again and
show what is still absent. A required row that is still not found stops the onboarding, as
above. Without his word, the recipes' rows stop it the same way.

## 2. Examine the project

Before any question, read what the repository already says, and write `examined.md` in the
onboarding directory, every line with the path it was read from:

- what the product is and who uses it: `README`, `AGENTS.md` or another agent document, the
  package metadata, the top of the documentation;
- the stack and its versions: the dependency and tool-version files;
- how it is checked: the test configuration, the CI files, a `Makefile` or task runner, and the
  git hooks: a `.pre-commit-config.yaml`, a `.husky/` folder, a `lefthook.yml`, the folder that
  `git config core.hooksPath` names, and each executable file that is no `.sample` in the hooks
  folder of the git directory (`git rev-parse --git-path hooks`). Write which hooks run at a
  commit and what each one runs. Note a sign of a suite that needs the machine to itself too: a
  Playwright, Cypress or Selenium configuration, a compose file for the tests. These become the
  commands of the checks;
- how work lands: the default branch, the branches the last fifty merges went into, whether
  commits are squashed, the form of the commit subjects, whether the remote is GitHub, and any
  branch nothing lands on (a release branch frozen for a rewrite);
- where the work is kept, from two facts and no other: Linear ticket keys (`ABC-12`) in branch
  names or commit subjects, with the team key they show; and, when none shows and the remote is
  GitHub, what the GitHub tracker's "check" gives (`load-skill` the skill `lem-github`, its
  "check", which writes nothing): whether the repository's issues are on and whether it holds at
  least one issue of any state, or what is missing, with its fix. A link to a tracker in a
  document is no evidence of one;
- where a defect costs most: migrations, money, authentication, anything that writes data which
  cannot be rebuilt, private data, the checks themselves. Most products have most of these, so
  look for each. They become the proposals of what must never go wrong: each one sentence in
  the terms of this product, of what a person would see go wrong ("a merchant's customer is
  charged the wrong price", not "money"), with the code you read it from beside it in
  `examined.md`. No path goes into the settings: an agent reads each change against the
  sentences;
- the conventions the code already keeps: how modules are laid out, how errors are raised, how
  tests are named and what they touch. Note one only where several files agree;
- the files Lem reads that the repository keeps in another place than Lem's: a cast or a profile
  outside `.lem/` (`.personas/cast`, `.personas/profile.md`), worktrees outside `.lem/worktrees`,
  rules for the code outside `.claude/rules`, a backlog outside `docs/backlog`. Each has one place
  and no setting (`lem settings show`, `places`), so Lem links none: each is a move of the owner's,
  `git mv FROM TO`, which the hand-over page names with both paths. The review tool's folder is
  `.revmux`, that tool's own.

In a large repository, `fan-out` one reader per area and merge what they return. A reader reports
what it read and where; it proposes nothing.

A repository with no code yet (`git ls-files` lists nothing beyond a README, a license or an
ignore file) has nothing to examine. Write that one line in `examined.md`. Its first question in
step 3 is about what the owner plans to build.

When step 1 shows `settings of Lem 0.3`, use `branch.base` from `.lem/settings.toml` if it is
set, then from `.lem/project.toml`, then the base in `examined.md`. In the main checkout, create
`chore/lem-onboarding` from that base if the branch does not exist. Switch to the onboarding
branch. Record the keys `.lem/settings.toml` already holds, if the file is there. Run
`lem init --codex yes`, or `lem init --codex no` if step 1 found no usable Codex. The old base
is a default. The command writes a Codex or Claude seat only where neither file names one: a seat
the owner set in either file stays as he wrote it. When `.lem/settings.toml` is there, `--codex no`
writes only the Claude experts, and none when `~/.config/lem/settings.toml` or
`.lem/settings.local.toml` names experts; Lem's default reviewer is Claude. If the command
refuses `no-base`, use the base from `examined.md` in the command of step 4. If the command still
refuses, stop and give its fix.

Keep `migration` from the result for the hand-over. `imported` names the settings that came
from `.lem/project.toml`, `kept` names the keys with a current choice, and `dropped` names the
keys with no place in the team's file. The command removes the old file after it writes the
checked draft. Use the draft for the settings the owner will see, including the topics as the
proposal in step 3. Ask only the questions that are still open.

## 3. Three questions

Ask only what only the owner knows, one question at a time in the conversation, each with your
own proposal from `examined.md` so that he corrects a draft instead of composing one, by the
method of the `lem-interview-me` skill (`load-skill`). Three questions, and no fourth: what the
examination answered, and every setting with a default, is an assumption of the hand-over page.

An interview question goes straight to the owner. It does not pass the question gate or the
persona panel, its card gets no framing check, and its answer is not tested for a ruling: it
asks what the owner wants, which no ruling, probe or persona knows. Each answer has a place
already, the settings file or the profile, so no ruling is written for it. The first
onboarding through Lem put its five questions through the gate: 11m 54s passed between the
owner's first answer and the second question, and three rulings repeated three lines of the
settings (a scratch repository, 2026-11-15; the time is that session's status line as another
session read it).

1. **What the product is, and who it is for**: what it is judged against and how big it is meant
   to get. The code shows what exists; only the owner knows the rest. A new project, with no
   code to guess from, answers here what he plans to build, the first thing its person should be
   able to do with it (the first task after onboarding), and the stack he wants or "choose for
   me"; then propose one with its reason and what it costs to change later.
2. **The people a change affects**: a customer, an operator, a partner, the engineer on call.
   Each becomes a persona, and every project of Lem has them: before a hard question reaches the
   owner, an agent answers it as each person the decision affects. Propose two or more from what
   you examined, because a panel of one has nobody to disagree: the people the product serves,
   and, where there is no second kind of user, the people who run it or build the next change on
   it. Two people are worth it only when they would notice different things about the same
   change. The first onboarding wrote one persona, "a shop employee who reads report headings",
   and its own page said that this person could not tell the options of a question apart (a
   scratch repository, 2026-11-15).
3. **What must never go wrong here?** Your proposals from the code, each a sentence of what a
   person would see go wrong, with the code each came from beside it. Ask what is wrong or
   missing. No path is proposed or asked: a sentence still holds after the code moves, and an
   agent reads every ask, plan and diff against it. In a repository with no code, propose them
   from his description of the product.

An answer of "whatever you think" is not an answer to the third: say what you will assume and ask
for a yes. Stop after the third.

## 4. Write the settings

If step 2 imported settings, skip this command. Keep the imported keys as defaults, and keep
the keys the current file already held. Use the following proposals only for keys that neither
file held. Take any change to those values from the owner's answers or his `change` at hand-over.

```bash
lem init --base BRANCH --codex yes
```

Then edit `.lem/settings.toml` with the three answers and the assumptions of step 6:

- the commands of the checks from `examined.md`. `checks.commands` is the whole suite, which runs one time,
  in the checks before the pull request; no builder runs it. When git hooks run at a commit,
  propose only the test commands: the hooks run the formatter, the linter and the type check at
  each commit of a builder, and the checks need not run them again ("test runs only", the owner,
  2026-11-17). With no hooks, propose the linter and the type check the repository has as well;
- `checks.tests`, from the test commands of `checks.commands` and `checks.serial`: for each, the
  start that every test run of its suite shares, with the words that pick a part of the suite
  left out (a level, a marker, a path). `uv run pytest tests` gives `uv run pytest`, so that a
  builder's `uv run pytest tests/test_cart.py` starts with it; `go test ./...` gives `go test`.
  When the test configuration in `examined.md` shows that the suite's runner is also called alone
  (`uv run pytest` beside `make test`, `npx vitest` beside `npm test`), propose that start too.
  A linter, a type check or a command of `checks.setup` is no entry. Lem never runs these: a
  Bash command of a task's agent that starts with one runs as `lem fence -- COMMAND`, which
  takes a place of the test runs (`load.slots`, the load fence), and with no entry the fence holds
  nothing. With no test command in the checks the list stays empty;
- `checks.serial`, only when `examined.md` shows a sign of a suite that two tasks cannot run at
  the same time: the test command of that suite, your guess from the file the sign is in, out of
  `checks.commands`. The checks run it after `checks.commands` pass, under one lock for the
  repository, and a builder runs a test of it through the same lock. With no sign it stays empty
  and nothing about it is said;
- `checks.setup`: what a new worktree needs before its tests can run (`uv sync`, `npm ci`), from
  the lock files and the test configuration in `examined.md`. `lem task worktree` runs it one
  time in each worktree it makes, and Lem runs it again after each rebase, merge or sync that
  brings commits of the base into a worktree, whatever files they change. So each command is one
  that can run again and again, and costs little when it has nothing to do (in Lem's own
  repository, `uv sync --locked` and `npm ci` took under two seconds together, 2026-12-01);
- the sentences of what must never go wrong (`flow.topics`) the owner confirmed;
- `branch.land = "agent"`: the merge agent reads each proposed task and merges a green one that it
  finds right, a careful one too after the full review, and calls the owner for every other one,
  until he says that he merges each one;
- `branch.history`: `squash`, Lem's default, unless the last fifty merges in `examined.md` kept the
  commits of each branch: then `keep`;
- `branch.protected`: the branches nothing lands on that `examined.md` found, or none;
- `[tracker]`: none, unless the facts of "where the work is kept" show one. When they show
  Linear keys, propose `kind = "linear"` alone, and run the tracker's "check" (`load-skill` the
  skill `lem-linear`) with the team key the repository shows before you write the table: a
  connection that sees no team shows now, and a check that fails leaves the table out and says
  why on the page. The table has no other key: the check's two statuses go on the page as what
  Lem will use, and a status the names do not settle is said there in one line, with no question.
  When no Linear key shows and the GitHub tracker's check says that the issues are on and hold at
  least one issue, propose `kind = "github"` alone: that check ran before the table is written,
  and a check that fails leaves the table out and says on the page what it found missing, with the
  fix it named (issues off in the repository's settings among them). The table has no other key: the page
  names origin's repository, as the check gave it, as the one whose issues Lem reads, and says
  what Lem writes to an issue a task came from (an assignee at the start, one comment at the end,
  the close at a landing), which the repository shows to everyone who can read it. For a
  repository on GitHub whose issues are on and hold no issue, the page says so in one line, and
  that `[tracker]` with `kind = "github"` in `.lem/settings.toml` connects them later;
- the seats, each whole, as `agent/model:effort`: the command writes them, with `--codex no` when
  step 1 found no usable Codex. The reviewer is Codex when step 1 found it, since two model
  families disagree more usefully than one family twice and a reviewer on another provider's quota
  does not spend the builders'; otherwise a second Claude. Keep the three lines as written;

Lem assumes that Claude Code and Codex run in auto mode: a builder works in the background, and a
permission prompt stops it until someone answers. Lem never writes `.claude/settings.json` or any
other file of permission rules: an agent does not write its own permissions, and auto mode refuses
the write (a scratch repository, 2026-11-21). In the `default` or `acceptEdits` mode each command
that no rule allows asks for permission in the task's session, where the task waits, at night with
nobody to answer (the machine check's `permission mode` row says which mode a new session starts in
here). For a developer in such a mode the rules are an offer of step 6: write
`settings.proposed.json` in the onboarding's directory, his `.claude/settings.local.json` as it is
(`{}` when there is none) with these rules added to `permissions.allow`, each one that is not there
yet, and no rule taken out and no other key changed:

- `Bash(lem *)`;
- `Bash(agst lem land round *)`, the review round's line when `agst` is on the `PATH`;
- `Bash(git worktree add *)`, `Bash(git add *)`, `Bash(git commit *)`, `Bash(git rm *)`, `Bash(git mv *)`;
- the calls of agterm the harness file makes: `Bash(agtermctl msg send *)`, `Bash(agtermctl session
  overlay open *)`, `Bash(agtermctl session new *)`, `Bash(agtermctl session split *)`,
  `Bash(agtermctl session type *)`, `Bash(agtermctl session close *)`, `Bash(agtermctl session
  rename *)`, `Bash(agtermctl session context *)`, `Bash(agtermctl session text *)`,
  `Bash(agtermctl session status *)`, `Bash(agtermctl tree *)`;
- `Bash(mailbox-chat.py *)`, `Bash(revmux *)`, and `Bash(codex exec *)` for the experts;
- `Edit(/.lem/worktrees/**)`, the worktrees' one place (`/` is the root of the project in a rule
  of its settings file);
- one rule for each command of `checks.commands`, `checks.serial` and `checks.setup`, the command
  as written: `Bash(COMMAND)`. A command joined with `&&` needs each of its parts allowed, so
  write one rule for each part.

They allow no push, no merge and no command of the project beyond its checks. No rule asks the
owner at a merge: every merge goes through the task's pull request on GitHub, under GitHub's own
rules.

Run each command of the checks once, at the root, for the last line the hand-over page shows, and each
`checks.serial` command through `lem serial -- COMMAND`. Then look at
what they left that git neither tracks nor ignores (`git status --porcelain --untracked-files=all`):
a cache of a compiler or a test runner, a coverage file, a build folder. Propose an ignore line for each kind
in the repository's ignore file, `.gitignore` when it has none, in the onboarding's commit, and
list them on the hand-over page among the assumptions ("change ignore none" leaves them out). The
checks remove such files after every run anyway (`stages/land.md`, step 4), so the lines keep the
developer's own checkout tidy and nothing waits on them. Then remove what the commands left, the
way it came: the files they wrote, never a file that was there before. In a Python module with
no `.gitignore`, the checks' `python3 -m unittest` left two `__pycache__` folders, the checks of that
day refused the tree, and the first task on the fast track ended in a second task for the ignore rule (a
scratch repository, 2026-11-17).

## 5. Generate what is absent

For each place of `lem settings show` (`places`) that is marked as not existing, write a draft,
except where step 2 found the same files in another place: those are the owner's move, named on
the page, and no draft takes their place. A cast of fewer than two personas is completed, and no
persona file that is there is overwritten.

- **The profile**, from `templates/profile.md`: the three answers and the examined facts,
  one page.
- **The personas**, two or more: one file per person of the second question, from
  `templates/persona.md`, and a `README.md` that lists them with one line each. A persona you
  could fill only by guessing (the owner named the role and nothing more, or you proposed it and
  he only nodded) says so in its first line, as the template shows, and its line in the
  `README.md` says it too: a thin persona answers every question the same way, and only the
  owner can make it a person.
- **No rules for the code.** They are the harness's, in `.claude/rules`, which Claude Code loads by
  itself: Lem writes none and offers none, and only names the files that cover a change to the
  agents that load nothing by themselves (`lem rules`).
- **A paragraph for the project's agent document**, as a proposal: that the rules are in
  `.claude/rules`, that a file's `paths:` says which files it covers and a file without it covers
  all, and that an agent reads the ones that cover what it changes. With it an agent that runs
  without Lem finds the rules; with Lem, `lem rules` hands them over. Show the paragraph on the hand-over page and put
  it into the agent document, on the onboarding's branch, only on the owner's yes.
- **The checks of a new project** do not exist yet. When neither file named `checks.commands`,
  leave it empty and name "set up the checks" (formatter, linter, type checker, a first test)
  as the task to run first: no task
  lands through this skill before it. That task's branch writes the commands into
  `checks.commands` of its own `.lem/settings.toml`, and the landing checks it with them
  (`stages/land.md`, step 1); its pull request is not green, so that the owner reads the checks. The onboarding's own branch is not a task: it holds
  settings and drafts, and step 6 lands it.
- **The review configuration**: the review tool's own starter set, in the review tool's own
  folder, which the settings' `review` path names (the harness file says how it is made), and its
  project profile: what the project is, what a reviewer
  here must read first, and an empty list of rejected findings.
- **The lessons file**, with one line that says what it is for and nothing else.

## 6. Hand over

Commit the settings and the generated files on a branch of their own, `chore/lem-onboarding`.
It is not landed yet: the owner's read of the drafts is the review.
For an import, include the removal of `.lem/project.toml` in the commit that adds or updates
`.lem/settings.toml`. Show the keys from `imported`, `kept` and `dropped` on the hand-over page.

`.claude/settings.json` goes into that commit when git does not track it yet and it holds only what
`claude plugin marketplace add` and `claude plugin install lem@lem --scope project` wrote there:
`extraKnownMarketplaces` with the one entry `lem`, and `enabledPlugins` with the one entry
`lem@lem`. The file installs nothing by itself: each person who clones the repository installs Lem
once in their own clone, unless they have it for every repository already (the user or the managed
scope). A file that holds anything
else, or that git tracks already, is the developer's: leave it out of the commit, and name it on the
page with the keys it holds beside the plugin's. He commits it himself, and nothing waits for it.

**The correction queue, one time for this machine.** Its switch is the machine's, for every
repository on it. When `lem settings show`
gives `corrections.collect` in `from` as "Lem's default", ask the owner before the page (`ask-owner`), yes
recommended, in these words or closer ones: with the queue on, each message he types, in every
repository on this machine that uses Lem, other than a command that starts with `/`, goes with the
agent's message before it to the provider of the Jev model, OpenRouter or the one `JEV_API_URL`
names, under the key of whoever typed it, and the ones that may hold a lesson are kept for the
retro in a file of that repository that is never committed; without it, nothing he types goes to
that provider, and the retro still reads his words on this machine.
The line `collect = false` under `[corrections]` in
`~/.config/lem/machine.toml` turns it off, and `lem settings set corrections.collect no --machine`
writes that line. The
check's "Jev key" row says whether this session has a key (`JEV_API_KEY`); without one the queue
stays empty and its log fills, so say that too. Run `lem settings set corrections.collect yes --machine` or
`lem settings set corrections.collect no --machine` with his answer, so no
later onboarding asks again. When `from` names a file for `corrections.collect`, ask nothing about the queue and write nothing: one line of
the page says what the machine's switch says, its file, and the command that changes it. The hook
comes with the plugin, so nothing is registered and he has nothing to run.

`show-page` one page to the owner, a companion beside the session, built from the pattern `SKILL_DIR/assets/handover.html`: copy
that file, `SKILL_DIR/assets/lem.css` and `SKILL_DIR/assets/lem.js` into the onboarding's directory, put the facts in the
place of its words in capitals and of its example rows, repeat a block as the content needs and
remove a section that has nothing to say. Keep its classes and add no style of your own. The
stylesheet and the script are the ones the board uses, so the page looks like the same tool, in the same colors; the first
onboarding's page was written by hand, and the owner found it "a bit old school" (2026-11-15).
Its title names the repository and its first line is the
root as an absolute path: every other path on the page is relative to it, and a page without it
cannot be checked against any folder. Then what the machine has and lacks, what was there and
what was generated, each move of the owner's that step 2 found with its `git mv FROM TO`, and the
settings file. The machine's part lists the tools the check lists and
no part of Lem itself. Say there that the project may bring a
builder of its own, and how (the harness file, `spawn-builder`).

**The assumptions**, each one line with its value, where it came from, and the words that change
it: who merges (`agent`, the merge agent, which merges a green change it finds right, a careful one
after the full review, calls the owner for one that is not green, and the owner reads what merged
afterwards; "change land owner", and then the owner merges each one after its review), what lands,
the closed
branches, the tracker (`linear`, `github`, or none with the fact that left it out), the reviewer and the defender with their models, and each command of the
checks. Three more lines are always there. How Lem asks: "Each question of a task has one place.
While the task talks with you (its request, its order, its interview or its criteria wait for your
answer), it asks one line in the terminal of its session at the Mac, or its criteria on one
Plannotator page over the session, and nothing of them goes to your Inbox until you are away from
the Mac: then they move once to the task's thread in your Inbox, and nothing moves back. A page of
questions goes to the task's thread in your Inbox, which shows alone over the session. Every other question goes to
the task's thread in your Plannotator Inbox alone, and you may also type your answer in the task's
session", with no word that
changes it, since a personal rule of his that names another asker would otherwise meet Lem's
questions turn by turn and wonder which one holds. The three models a task runs on: the builder on Opus at high effort
(`agents/lem-builder.md`; a project's own `lem-builder.md` in `.claude/agents/` replaces it), and
the experts, the newest Fable of Anthropic through Claude Code and the newest Astra of OpenAI
through Codex (`seats.experts`; "change experts SEAT SEAT"), with a word when the machine check
found no usable Codex: then one expert answers alone and its pick settles a decision the experts
take, green with a line that one lab settled it unless `branch.one_lab` is `owner`, and the
panel's second family does not answer. When Codex is installed and its `codex login` row says it
is not signed in, that word says so, with the reviewer and the experts as `lem settings show`
gives them now (`seats.reviewer` and `seats.experts`, each with its file in `from`), never the
seats you expect the command to have written: a seat that either file named stays as it was.
Name the line that signs it in, `codex login`, and how to switch
Codex on after it: "change reviewer SEAT" and "change experts SEAT SEAT" with the Codex seats that
`lem init --codex yes` writes, or later the same two keys under `[seats]` of `.lem/settings.toml`.
A seat the owner set himself that names Codex stays: say that it needs `codex login` before its
first task. And the plugin's file: "the file installs nothing by itself;
each person who clones this repository installs Lem once in their own clone, unless they have it
for every repository already" (`.claude/settings.json`, in the commit; "change plugin mine"
takes it out of the commit and leaves it untracked), or the line that names the file as his to
commit. With git hooks, one line says, in these words, why the
checks have only tests: "the git hooks run the rest at each commit of a builder" (the hook files;
"change checks add COMMAND"). With a sign of a suite that needs the machine to itself, one line
names your guess for `checks.serial` with the file the sign is in ("change serial COMMAND", "change
serial none"): that line is the one question about it, and it waits for no answer either. One
line names the starts of `checks.tests`, or that there are none, and says in these words what
they do: "a test run of a builder that starts with one of these waits while the machine is
loaded" ("change tests COMMAND", "change tests none"). He
corrects one with "change" and what; nothing on the list waits for an answer. One line of it says, in these
words, what his "land" approves: "Lem pushes each task's branch and opens its pull request on GitHub
without asking", with no word that changes it: a GitHub pull request is the one way a task lands.
That line makes the settings his standing word for the push, so that no task stops before its pull
request to ask for it.

A list of file names is not a hand-over. Every generated file is a draft, and three are read
first: what must never go wrong, the checks, the personas. Name each persona that is a thin guess, as the
one the owner should correct first. Offer to open each for him to mark up (`show-page`), one
after the other, and take the owner's notes
as corrections: edit, commit on the same branch, say for each file what changed.

**The offers**, last, as one short list, never a question each; he takes one by its name:

- **each recommended tool that is absent**: what it gives and its guide (the row's `guide`). Lem
  brings none of them, and installs one only on his yes; a guide copies a skill into the owner's
  own skills folder, so where your agent refuses you the step, give him the guide's commands;
- **the night and the retro on a schedule** (step 7), whatever step 1 showed of cronn;
- **a paragraph for the project's agent document** (step 5);
- **the allow rules**, only when the `permission mode` row shows no auto mode: their count, what they
  let a builder run with no question, and the one line he types to take them, with `DRAFT`
  replaced by the absolute path of `settings.proposed.json`:
  `! cp "DRAFT" .claude/settings.local.json`;
- **naps**: now and then, after a task ends, a fresh agent reads the recent tasks, dreams, and
  writes the dream down for the retro (`stages/nap.md`). What it
  costs: an agent's session of some minutes, a few times a day while Lem works. Nobody has shown
  that it helps. On his yes, set `naps.on = true` in the settings draft.

The page and your last message end with the three replies you take, in these words:

- **land**: you land the branch on GitHub yourself, where every task starts from origin's base:
  push it, open its pull request, merge it, and bring the local base branch up to origin's, as the
  harness file's part for the onboarding says. When origin has no commit of the base branch yet (a
  new repository), push the base once first, and say so. That is the one push to the base branch that Lem
  makes itself, here and on his word only: all else reaches it through a merged pull request. It holds whatever `branch.land` says: the owner's read was the
  review and this word is his go-ahead. It does not go through `stages/land.md`, which reads
  settings the base branch does not have yet. When the
  settings name commands of the checks, run them on the branch first and do not land on a red result; a
  new project names none, and its onboarding lands without them. Never hand him git commands to
  type. Open your answer with what you did
  ("Landed: pull request #N, `main` is at ..."). On the first onboarding
  the answer to "land it" opened with "It is not a Lem task, so /lem land does not apply", and
  the owner took it for a refusal of a landing that then happened (2026-11-15).
- **change** and what: you edit, commit, and show the file again.
- **drop**: you remove the branch and the onboarding's directory, and say what stays on the
  machine: Lem's plugin and a scheduled job. When the branch holds `.claude/settings.json`, the file
  leaves the working tree as the base branch is checked out: write it back as it was, untracked, so
  that the plugin stays installed here.

The first onboarding ended on "Read these three first" over a list of paths and on a
`git switch` and `git merge` line for the owner, in a project whose settings said the agent
lands. He wrote: "I have no idea what to do about it and whether its correct, I don't even see
what repo it belongs to" (2026-11-15).

## 7. Scheduled work for this repository

An item of the offers of step 6. Say nothing of cronn before the owner takes it: cronn is
optional, and only a scheduled job needs it. Two jobs that belong to this repository, each a session started in it with nobody at the terminal, which closes
itself at its end (`lem session close-job`) once he is not looking at it, but for a retro that sent
him a review, whose session stays open for his reply in the review's thread until he or the
job's next run closes it:

- a retro each morning (`/lem retro`), which proposes a change for a correction that came back.
  The review in his Inbox asks Keep or Drop on the most harmful findings. Only his Keep writes
  an item in `docs/backlog/`, under "Later" on the board.
- a night run (`/lem night`), which takes the smallest backlog item without the owner and
  leaves its pull request for the morning.

Offer a job only when its first run has something to read, and say what that is. A retro reads
landed tasks, their transcripts, the queue when it is on, and the owner's words from each channel
(`lem corrections said`) always: in a repository with no landed task and no words of his, say it
is worth adding after the first landing, and add nothing. A night run reads the backlog: with no
item in it, say the same of the first item.

On his yes to a job, read the `cronn` row of step 1, or of a new `lem doctor` when he installed
something since:

- **not found**: give him the line `brew install FORMULA`, with the row's `formula`, and its
  guide, since its agent starts at login. The job waits until he says that cronn runs, and nothing
  else waits for it;
- **found and not running** (`running` is false): start it through the `cronn` skill when that
  skill is there, only on his yes; the harness file says which steps he has to run himself;
- **running**: add the job.

Add a job only on the owner's yes, through the `cronn` skill when it is installed, and name the
job after the repository. When the step is refused to you, give the owner the command. A scheduled job starts an agent that nobody watches: that choice is
never the agent's.
