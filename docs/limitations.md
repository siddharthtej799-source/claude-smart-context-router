# Known limitations

- **macOS and Linux are untested**, and there is no CI workflow yet.
- **No measured savings.** There is no benchmark. On small projects or short tasks the package may save nothing, and it adds a little context of its own.
- Routing and "do not re-read" are instructions; Claude may not follow them every time.
- Nothing switches your session's model automatically.
- Subagents start without your conversation, so delegating can cost more than it saves.
- The index uses patterns, not a language parser. Symbols: Python, JavaScript/TypeScript, Go and Rust only. Import and test matching is by name, so path aliases and folder `index` files can be missed.
- Changes are detected by size and modification time.
- Every index command rescans the file list, which is slower on very large repositories.
- An install interrupted halfway leaves no manifest; restore from the backups folder.
- Not for the regular Claude Desktop chat.
