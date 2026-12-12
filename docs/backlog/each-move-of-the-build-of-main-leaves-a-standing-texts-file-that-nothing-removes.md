---
worth: later
where: src/lem/adapters/claude_texts.py:file_of
added: 2026-12-12
---
# Each move of the build of main leaves a standing-texts file that nothing removes

`claude_texts.file_of` puts the root (`builds/COMMIT`) into the header of the standing texts, so on a Mac that runs `main` each merge writes a new file of about 81 KB to `~/.config/lem/system-prompts/`, and nothing removes the old ones: about 1.4 MB a day at 17 merges (the merge agent's figures, an unmeasured estimate). A session opened by a process still on the build before (a board server before its hand-over) also sees a root that is not the one `lem version` prints, which costs one needless hand-over.

Seen by the merge agent's read of task fresh-lem-after-each-merge (2026-12-12, finding 2), in the conflict resolution with the base at d213bc014 (decision 27).
