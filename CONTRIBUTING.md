# Contributing

Issues and pull requests are welcome.

1. Run `python tests/test_package.py` (Python 3.8+, no dependencies). It uses temporary folders only.
2. Add a check for any new behaviour.
3. Never test an installer change against your real `~/.claude`; use `--claude-dir`.

Rules for changes:

- Quality first: nothing that blocks or truncates file reads, skips tests, or forces a smaller model.
- No third-party dependencies or network calls.
- No savings claims without a reproducible benchmark.
- The installer must never delete user content it did not create.
- Scope is Claude Code only.
