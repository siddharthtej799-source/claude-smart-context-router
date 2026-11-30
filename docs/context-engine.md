# Context engine

`context_index.py` is a standard-library Python script. It tells Claude where to look; Claude then reads the real source.

```mermaid
flowchart TD
  T[Task] --> K{Path already known?}
  K -- yes --> R[Read the relevant file or section]
  K -- no --> F[Grep / Glob, or index query and search]
  F --> R
  R --> M{Enough to be correct?}
  M -- no --> D[Follow imports, callers, tests, config; search wider]
  D --> R
  M -- yes --> W[Change, then test]
```

## Commands

| Command | Result |
|---|---|
| `build [--full]` | Create or refresh the index |
| `query "<concepts>" [--limit N]` | Ranked files and symbols (up to 20) |
| `search "<text>" [--limit N]` | Literal, case-insensitive matching lines |
| `related <file>` | Symbols, imports, likely importers and tests |
| `status` | Size and age of the cache |

All take `--root <folder>` (default: current folder).

## What is stored and when it refreshes

Paths, size, modification time, language, symbol names with line numbers, and import strings, in `~/.claude/context-index/<hash>.json`. No file contents.

`query`, `search` and `related` refresh first: only files whose size or modification time changed are parsed again, and deleted files drop out. `search` always reads the current files, so it never returns cached text.

## Excluded from the index

- Folders such as `.git`, `node_modules`, `vendor`, `dist`, `build`, `coverage`, `target`, `bin`, `obj`, virtual environments and caches. If your real source lives in a folder with one of these names, use normal search.
- Binaries, media, archives, databases, files over 2 MB, symlinks, unlisted extensions.
- Minified files, `package-lock.json` and `pnpm-lock.yaml`.
- `.env*`, key and certificate files, and data files named like secrets or credentials.
- In a git repository, anything gitignored.

These exclusions limit the index only. They do not restrict what Claude can read, and they are not a secret scanner: a secret written inside ordinary source can appear in `search` output.
