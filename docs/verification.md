# Verification

Version 1.0.0 candidate (not yet released). Re-run the automated part with `python tests/test_package.py`; it uses temporary folders only. There is no CI workflow yet.

## Run by hand on Windows 11, Python 3.12.10 (30 November 2026)

| Check | Result |
|---|---|
| The 7 tests: fresh install and uninstall; byte-for-byte restore of an existing setup after two installs; later edits kept; missing backup keeps the file; non-UTF-8 `CLAUDE.md` changes nothing; agent and skill definitions; index build, query, search, related, refresh, deletion and exclusions | Pass |
| `install.ps1` / `uninstall.ps1`, Windows PowerShell 5.1, into an empty folder | Pass |
| Same scripts on a copy of a real configuration (pre-release build, before the folder reorganisation) | Pass |
| `install.sh` / `uninstall.sh`, Git Bash | Pass |
| Pre-release build installed into a real `~/.claude`: user text in `CLAUDE.md` unchanged, replaced files backed up, new skills listed by Claude Code | Pass |
| Delegation in the Claude Desktop Code workflow: `quick-worker` reported `claude-haiku-5-5`, `standard-worker` `claude-sonnet-5-5`, `deep-reasoner` `claude-opus-5-5` | Pass (self-reported by each agent; the session had loaded the earlier agent files, which have the same `model:` lines) |

## Not tested

- macOS and Linux (the shell scripts have run only in Git Bash on Windows).
- Claude Code CLI as a separate client.
- Following the skills on real tasks over time (whether routing and search-first behaviour are applied).
- Usage savings or output quality. Nothing has been benchmarked.
