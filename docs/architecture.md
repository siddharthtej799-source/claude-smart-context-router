# Architecture

```mermaid
flowchart LR
  subgraph repo[This repository]
    A[.claude/agents]
    S[.claude/skills]
    C[context_index.py]
    I[installer.py]
  end
  A --> I
  S --> I
  C --> I
  I -->|copy, with backups| H[(~/.claude)]
  H --> CC[Claude Code]
  CC -->|runs| C
  C -->|reads| P[(your project)]
  C -->|writes names only| X[(~/.claude/context-index)]
```

| Piece | Kind | Enforced? |
|---|---|---|
| Agents | Claude Code subagent files; `model:` frontmatter picks the model | Claude Code applies the model when the agent runs |
| Skills and `CLAUDE.md` block | Instructions | No. Claude decides whether to follow them |
| `context_index.py` | Local Python script, run on demand | Its exclusions apply to its own output only |
| `installer.py` | Install and uninstall logic for all platforms | Yes |

There are no hooks, background services, network calls or third-party dependencies. The session's own model never changes automatically.
