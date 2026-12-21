---
worth: later
where: src/lem/adapters/tool_versions.py:which
added: 2026-12-21
---
# volta which and rustup which can fetch and install a version outside the sandbox

a developer whose PATH gives Volta's bin or rustup's proxies and whose worktree pins a Node or a toolchain that is not installed (a worker can write package.json or rust-toolchain.toml) has the session run volta which or rustup which with his environment before the test, and by those tools' sources the lookup downloads the version into ~/.volta or ~/.rustup, though the code says it installs nothing; the harm is a download and new files in his home, no file is overwritten, and neither tool was run here

Seen in the change by review round 4 of task hand-off-blocked-tests (2026-12-21), as a should over the bar.
