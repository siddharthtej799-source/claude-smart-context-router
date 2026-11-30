---
name: smart-context
description: Use a local read-only code index to locate relevant project files and reduce repeated or unrelated context loading without compromising correctness.
---

# Smart Context — quality-preserving mode

The objective is **less unnecessary context, not less investigation**. Never sacrifice correctness, completeness, safety, or output quality to save tokens. Do not block reads, truncate source, or skip relevant tests/dependencies.

## Workflow

1. Scope the task and acceptance criteria. Check applicable `CLAUDE.md` instructions and the current git diff/status where relevant.
2. Find files before reading them. A known path: open it. Otherwise use the built-in Grep/Glob tools; the local helper adds ranked symbol/import hints and is most useful on larger or unfamiliar projects. Run it from the project root (use `python3` where `python` is missing; use `$CLAUDE_CONFIG_DIR` instead of `$HOME/.claude` if you set it):
   - `python "$HOME/.claude/tools/context_index.py" query "<task concepts>"`
   - `python "$HOME/.claude/tools/context_index.py" search "<distinctive error or string>"`
   - `python "$HOME/.claude/tools/context_index.py" related "<candidate path>"`
3. Treat results only as navigation hints. Open actual source files and inspect enough context to understand behavior. Do not rely on symbol names or the index alone.
4. Follow imports, call sites, interfaces/types, tests, configuration, migrations, and docs when relevant. Search further if initial results are incomplete or ambiguous.
5. If the task needs broad exploration, a security review, full audit, migration, or cross-cutting refactor, do the broader investigation. Quality takes priority over context minimization.
6. Do not re-read a file already in this session's context unless it changed (your edit, another process, a branch switch) or the context was compacted. Do not repeat a search whose result you already have.
7. Keep command output focused where possible, but never suppress test failures, important warnings, or evidence needed for a correct result.

## Cache freshness

The helper incrementally refreshes its local index when querying. Rebuild with `python "$HOME/.claude/tools/context_index.py" build --full` when needed. The index is local metadata and is not an authoritative source of truth.

## Transparency

For substantial work, report relevant paths inspected and important checks performed. Do not claim exact token savings unless a reliable meter measured them. Never claim the helper guarantees fewer tokens or identical model outputs.
