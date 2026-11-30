# Troubleshooting

| Problem | Fix |
|---|---|
| "running scripts is disabled on this system" | Run it as `powershell -ExecutionPolicy Bypass -File .\scripts\install\install.ps1` |
| "Python 3.8+ not found" | Install from python.org (tick "Add to PATH"), open a new terminal. The Microsoft Store `python` shortcut does not count. |
| `python: command not found` on macOS/Linux | Use `python3` |
| `bad interpreter` or `\r` errors in `.sh` files | The files got Windows line endings. Clone again with `git clone -c core.autocrlf=false <url>` |
| "CLAUDE.md is not UTF-8 text" | Re-save `CLAUDE.md` as UTF-8 and run again. Nothing was changed. |
| `/smart-work` is not listed | Restart Claude Code; check `~/.claude/skills/smart-work/SKILL.md` exists. If you use `CLAUDE_CONFIG_DIR`, install with the same value set. |
| Agent fails with a model error | Your plan or version lacks that model. Change the `model:` line in the agent file, or remove it to use the session model. |
| A project agent behaves differently | A project's own `.claude/agents/` overrides user agents with the same name. |
| Router never delegates | Expected for small tasks. Invoke `/smart-router` to ask for it. It is guidance, not enforcement. |
| Index misses a file | Check it is not gitignored, over 2 MB, an unlisted extension, or secret-named. Use normal search. |
| Index looks stale or wrong | `context_index.py build --full` |
| Installed an earlier pre-release zip and want to uninstall | Run this release's installer once, then uninstall. |
| Restore something by hand | Copy it from `~/.claude/backups/smart-context-router-<time>/` (`__` in a name stands for a folder separator). |
