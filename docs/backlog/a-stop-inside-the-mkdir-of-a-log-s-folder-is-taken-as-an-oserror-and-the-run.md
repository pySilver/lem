---
worth: later
where: src/lem/app/landing/checks_red_words.py:End.made
added: 2026-12-21
---
# a stop inside the mkdir of a log's folder is taken as an OSError, and the run goes on to its record

a developer who stops lem criteria red with SIGTERM at the moment the run makes red/ (or again/red/) before a log write has the stop raised inside os.mkdir by the Stopper; Path.mkdir(parents=True, exist_ok=True) takes that InterruptedError as an OSError, finds the folder there and goes on, and Stopper.stopping stays true, so the run writes its logs, its record and its prune as if it was not stopped; the run ends as it would a moment later, its record names its own logs, and a refused record removes only files this run linked new; the base's End.write made the folder with the same call

Seen outside the change by review round 2 of task keep-recorded-output (2026-12-21); the base commit has it.
