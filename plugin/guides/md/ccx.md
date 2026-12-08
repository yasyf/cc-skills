## Compact Context (ccx)

Use `ccx` (CLI and `cc-context` MCP) as the first stop for targeted code, VCS, and web reads — token-bounded output with explicit overflow instead of raw dumps. Avoid piping `ccx` through `head`/`tail`; raise `--budget` or narrow with `--section`/`-g`.

- **Repo:** `ccx repo overview`, `find <glob...>`, `locate <name>`
- **Code:** `ccx code search "<intent>"`, `symbol <name>`, `grep <text>`, `outline <path>`, `read <file> --section A-B`, `edit <file> --at A-B#hash`
- **VCS:** `ccx vcs diff`, `show`, `history <path>`, `ship`, `status`, `info`
- **Web & compose:** `ccx web outline|read|search <url>`, `ccx exec '<python>'`, `ccx format`

Cite durable code references as `path:line#hash`. See the `ccx` skill for flags, `-g` globs, and stack workflows.

Use **LSP** and direct file verification for exhaustive structural sets (every caller, subclass, or importer) — bounded views optimize for precision, not exhaustiveness. Use `Grep`/`Glob` directly for non-source files (logs, JSON, YAML).
