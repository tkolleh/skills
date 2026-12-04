# Portable Harnesses & Routing Decision Table

This skill targets OpenCode first (core memory blocks + Graphiti MCP), while
remaining directly usable in Claude Code, Codex, and other MCP-capable
harnesses. Map the four logical tiers to whichever mechanisms exist in the
active environment.

## Cross-Harness Tier Mapping

| Logical Tier | OpenCode | Claude Code | Codex / Generic Agent |
| --- | --- | --- | --- |
| **1. Always-in-context personal/project memory** | Core memory blocks (`persona`, `human`, `project` via `memory_get`/`memory_replace`/`memory_set`) | Auto-memory index (`MEMORY.md`, ~200-line budget) + topic markdown files | Harness-provided user/project memory file (if available) |
| **2. Long-term searchable knowledge graph** | Graphiti MCP (`tools.graphiti.*`, FalkorDB, `group_id: "opencode"`) | Graphiti MCP (direct MCP tool calls, if configured) or topic markdown files | Graphiti MCP (if configured) or user-configured knowledge store |
| **3. Repository-tracked team truth** | `AGENTS.md`, ADRs, `docs/` | `CLAUDE.md` (or `@AGENTS.md`), ADRs, `docs/` | `AGENTS.md`, ADRs, `docs/` |
| **4. Ephemeral working state** | In-conversation plan / todo state | Task list / plan mode | In-conversation plan / scratch notes |

Not every harness exposes every tier. When Graphiti is unavailable, fall back
to file-based topic memories (for personal/workspace notes) and repo docs (for
shared repository truth) without lowering selectivity or verification standards.

---

## File-Based Markdown Memory Conventions (Claude Code & Similar)

When working in a harness that stores memory as Markdown files under a memory
directory:

- **One topic per file** with YAML frontmatter (`name`, `description`, `type`:
  `user` | `feedback` | `project` | `reference`).
- **Structure corrections and decisions** with the rule first, followed by
  **Why:** (context/incident) and **How to apply:** (trigger condition).
- **Keep the index (`MEMORY.md`) pointer-only**: one line per file under ~150
  characters (`- [Title](file.md) — one-line hook`). Never dump memory bodies
  into the index.
- **Link related files** with `[[other-memory-name]]` targeting the `name:`
  frontmatter field rather than duplicating prose across files.
- **Edit in place when facts evolve** and note what changed rather than
  silently deleting context other notes reference.
- **Audit links mechanically** with the bundled read-only scanner:
  `main.py check-links --memory-dir <path>` (invoked with Python). It reports
  dangling `[[links]]`, malformed frontmatter (missing `name:`), and
  unreferenced orphan files without modifying anything.

---

## Full Information-to-Tier Decision Table

| Candidate Information | Best Tier | Why |
| --- | --- | --- |
| "User prefers concise responses and Conventional Commits with no trailing summary" | **Tier 1** (`human` core block) + optional Graphiti `Preference` | Applies on almost every turn across all projects; tiny and always relevant. |
| "In `diffnotes.nvim`, run tests via `busted` and never touch `review.nvim` databases" | **Tier 3** (`AGENTS.md`) or **Tier 1** (`project` core block) | Shared repo invariant belongs in `AGENTS.md`; private per-repo shortcuts fit in `project` core block. |
| "Internal deploy CLI silently skips migrations when folder name contains `stage` or `prod`" | **Tier 2** (Graphiti `add_memory`, `group_id: "opencode"`) | Cross-project tool quirk that saves time on future repos, but does not need to sit in every prompt's system context. |
| "On 2026-10-14 we switched Skillshare to sync skills via `universal` (`~/.agents/skills`) and kept `opencode` skills-off" | **Tier 2** (Graphiti `add_memory` with `reference_time`) | Dated environment decision with rationale; bi-temporal graph preserves history if the setup later changes. |
| "Multi-week migration of auth service from v1 to v2 across 4 sessions" | **Tier 2** (Graphiti `add_memory` with `saga: "auth-v2-migration"` + `summarize_saga`) | Ordered multi-episode narrative across sessions without bloating core blocks. |
| "Subtask 3 of the current refactor is waiting on the schema test" | **Tier 4** (ephemeral session state) | Live working state; meaningless once the task finishes. |
| "Function `parse_diff()` at `lua/diffnotes/diff.lua:42` parses hunks" | **None — do not persist** | Cheaply re-derivable by reading the file; rots immediately on edit. |
| "A blog post mentioned Postgres advisory locks auto-release on disconnect (unconfirmed)" | **Verify first — do not persist unverified** | Verify against official Postgres docs before saving as a settled fact. |
| "Production API key / bearer token / customer email" | **None — hard security boundary** | Secrets, credentials, and sensitive PII never enter any memory tier. |
