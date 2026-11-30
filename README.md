# Claude Smart Context Router

**Quality-first model routing and context-efficient workflows for Claude Code.**

Three specialist agents, three skills and a small local project index. The aim is less *unnecessary* context and delegation, never less investigation, testing or reasoning.

> Community project, not affiliated with Anthropic. No usage saving is claimed: none has been benchmarked. For Claude Code (CLI and the Claude Desktop Code tab) only.

## Features

- `quick-worker` (Haiku), `standard-worker` (Sonnet) and `deep-reasoner` (Opus) agents
- `/smart-router`, `/smart-context` and `/smart-work` skills
- Local index of file paths, symbols and imports; standard-library Python, no network
- Installers for Windows, macOS and Linux with backups and a safe uninstall (macOS and Linux not yet tested)

## Quick start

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

Restart Claude Code, then:

```text
/smart-work Add validation to the signup form, with tests.
```

You need Python 3.8+ and access to the `haiku`, `sonnet` and `opus` models. The installer **replaces** agents or a `smart-router` skill with the same names, after backing them up. Details: [installation](docs/installation.md).

## Architecture

```mermaid
flowchart LR
  U[Your task] --> CC[Claude Code]
  P[CLAUDE.md policy + skills] -.guides.-> CC
  CC -->|run on demand| X[context_index.py]
  X -->|candidate files| CC
  CC -->|reads actual source| S[(Your project)]
  CC -->|optional delegation| A[One specialist agent]
  A --> S
```

## Smart Router

```mermaid
flowchart TD
  T[Task] --> Q{Worth delegating?}
  Q -- no --> M[Current session does it]
  Q -- yes --> C{Complexity and risk}
  C -- simple, low risk --> H[quick-worker / Haiku]
  C -- ordinary, or unsure --> S[standard-worker / Sonnet]
  C -- complex or high risk --> O[deep-reasoner / Opus]
  H --> R[Parent reviews the result]
  S --> R
  O --> R
```

How it really works: the routing rules are **instructions**, not an enforced classifier. When Claude Code delegates to an agent, that agent runs on the model named in its file. Your session's own model never switches by itself; change it with `/model`.

## Smart Context Engine

```mermaid
flowchart LR
  A[Search first] --> B[Read the targeted source] --> C{Enough to be correct?}
  C -- no --> D[Follow imports, callers, tests, config] --> B
  C -- yes --> E[Change and test]
```

The index refreshes changed and deleted files before answering, keeps names rather than contents, and never blocks or truncates a read. It is a hint, never more authoritative than the source. Details: [context engine](docs/context-engine.md).

```bash
python "$HOME/.claude/tools/context_index.py" query "login error handling"
python "$HOME/.claude/tools/context_index.py" search "Invalid credentials"
python "$HOME/.claude/tools/context_index.py" related "src/auth/login.ts"
```

## Configuration

Change an agent's `model:` line, add your own rules to `CLAUDE.md` (they take priority), or edit the index exclusions. See [usage](docs/usage.md#customising).

## Testing

```bash
python tests/test_package.py
```

Seven end-to-end tests in temporary folders; your real `~/.claude` is not touched. What has been run where: [verification](docs/verification.md).

## Uninstall

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\uninstall\uninstall.ps1
```

```bash
bash scripts/uninstall/uninstall.sh
```

## FAQ

**Will it lower my usage?** Not necessarily. It has not been measured. Compare the same task with and without it, using `/usage`. Starting a new session for unrelated work and disabling unused plugins or connectors may matter more.

**Does it reduce quality?** It contains nothing that blocks reads, truncates files, skips tests or forces a smaller model. Output quality has not been benchmarked either.

**Does it send my code anywhere?** The scripts make no network calls. Claude Code itself works as it normally does.

**Does it delete conversations or memories?** No.

**Do I need the index?** No. Claude Code's built-in search is often enough, especially on small projects.

## Documentation

[Architecture](docs/architecture.md) · [Installation](docs/installation.md) · [Usage](docs/usage.md) · [Context engine](docs/context-engine.md) · [Troubleshooting](docs/troubleshooting.md) · [Limitations](docs/limitations.md) · [Verification](docs/verification.md)

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
