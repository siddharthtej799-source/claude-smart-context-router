---
name: smart-work
description: Combine the local Smart Context index with quality-first model routing for a task, while preserving correctness and output quality.
---

# Smart Work

1. Understand the requested outcome and acceptance criteria.
2. Use the local context index as a navigation aid when available; search filenames, declarations, literal strings, and file relationships.
3. Inspect actual source and follow relevant dependencies, callers, tests, types, configuration, and docs. Expand investigation whenever needed for confidence.
4. Route substantial work to one appropriate specialist: Haiku only for simple/low-risk work, Sonnet by default, Opus for genuinely difficult/high-risk work. Avoid unnecessary subagents because they can add usage.
5. Never limit investigation, skip tests, truncate source, or compromise quality just to reduce tokens.
6. Validate the result and report what was inspected, changed, and tested.

The index does not replace code review and routing is instruction-driven, not guaranteed automation.
