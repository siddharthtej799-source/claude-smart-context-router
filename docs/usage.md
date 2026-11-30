# Usage

## In Claude Code

```text
/smart-work Add validation to the signup form, with tests.
/smart-context Where are login errors handled? Explain the flow.
/smart-router Review this payment webhook for security problems.
```

You can also name an agent: "Use the deep-reasoner agent to plan this migration."

## The index by hand

From a project root (use `python3` where `python` is missing):

```bash
python "$HOME/.claude/tools/context_index.py" build
python "$HOME/.claude/tools/context_index.py" query "payment webhook signature"
python "$HOME/.claude/tools/context_index.py" search "signature mismatch"
python "$HOME/.claude/tools/context_index.py" related "src/payments/webhook.ts"
python "$HOME/.claude/tools/context_index.py" status
```

## Customising

- **Models:** edit `model:` in `.claude/agents/*.md`, then reinstall. Edits made directly in `~/.claude` are backed up and overwritten by a reinstall.
- **Routing rules:** your own `CLAUDE.md` text outside the markers takes priority.
- **Index exclusions:** the sets at the top of `scripts/context/context_index.py`.

## Useful Claude Code commands

`/context` shows what fills the context window, `/usage` shows usage where your plan supports it, `/compact` summarises a long task, `/clear` starts fresh for unrelated work. This package never runs them for you.
