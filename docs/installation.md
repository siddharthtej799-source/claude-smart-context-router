# Installation

Requirements: Claude Code (CLI or the Claude Desktop Code tab), Python 3.8+, and access to the `haiku`, `sonnet` and `opus` models. Git is optional.

```bash
git clone https://github.com/siddharthtej799-source/claude-smart-context-router.git
cd claude-smart-context-router
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install\install.ps1
```

macOS / Linux:

```bash
bash scripts/install/install.sh
```

Restart Claude Code afterwards.

## Options

`--claude-dir <folder>` installs somewhere else, which is a safe way to look first. `CLAUDE_CONFIG_DIR` is also honoured.

## What changes

| Path under `~/.claude` | Change |
|---|---|
| `agents/quick-worker.md`, `standard-worker.md`, `deep-reasoner.md` | Added or **replaced** |
| `skills/smart-router/`, `smart-context/`, `smart-work/` | Added or **replaced** |
| `tools/context_index.py` | Added or replaced |
| `CLAUDE.md` | Only the block between the `SMART-CONTEXT-ROUTER` markers |
| `smart-context-router-manifest.json` | Record used by uninstall |
| `backups/smart-context-router-<time>/` | Copies of anything replaced |

Settings, hooks, memories, conversations and projects are not touched.

## Update

`git pull`, then run the installer again. The original backups are kept.

## Uninstall

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\uninstall\uninstall.ps1
```

```bash
bash scripts/uninstall/uninstall.sh
```

Restores the state before the first install. Files you edited afterwards are kept and listed. Backups are not deleted.
