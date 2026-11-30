---
name: smart-router
description: Assess a task's complexity and risk, then delegate to the matching Haiku, Sonnet, or Opus specialist. Use when the user invokes /smart-router or asks for intelligent model routing.
---

# Quality-First Smart Router

- Haiku (`quick-worker`): only simple, short, low-risk work.
- Sonnet (`standard-worker`): default for most coding, feature work, ordinary debugging, tests, and multi-step work.
- Opus (`deep-reasoner`): genuinely complex architecture, difficult multi-layer debugging, security-sensitive work, major risky refactors, or high-consequence trade-offs.
- If uncertain, prefer Sonnet. A long prompt alone does not justify Opus.
- Do not spawn subagents for trivial tasks; delegation can add usage and overhead.
- All agents should use the local Smart Context index as a navigation aid when available, then inspect real source and all evidence required for correctness.
- When delegating, invoke exactly one specialist, give it a focused task with context, constraints and expected output, and review its work before presenting it.
- A subagent starts without this conversation's context; if re-explaining would cost more than doing the work, do it directly.
- The user's own CLAUDE.md routing rules override this skill.
- Never reduce task quality, omit relevant investigation, or truncate required source to save usage.

This is instruction-driven delegation, not a guaranteed classifier or parent-model switch. The specialist uses the model in its own frontmatter.
