# OpenCode + Graphiti Operational Reference

Exact tool interfaces, entity types, and Code Mode recipes for managing memory
in OpenCode using **core memory blocks** and the **Graphiti MCP** server
(FalkorDB backend, default `group_id: "opencode"`).

## Calling Tools in OpenCode

- **Code Mode enabled**: invoke Graphiti and core memory block tools inside
  `execute` via `tools.graphiti.<tool>({ ... })` and `tools.memory_*({ ... })`.
  Use `Promise.allSettled` for independent parallel reads.
- **Direct MCP / non-Code-Mode harnesses**: invoke the same tool names directly
  through the harness's MCP tool interface with identical arguments.

---

## Core Memory Block Tools (5 Tools)

Core blocks (`persona`, `human`, `project`) are injected into every prompt.
Each block has a soft character limit (~5,000 chars by default); exceeding it
succeeds but flags `over_limit=true` until compacted.

| Tool | Parameters | Notes |
| --- | --- | --- |
| `tools.memory_list` | `{ scope?: "all" \| "global" \| "project" }` | List block labels, descriptions, and sizes. |
| `tools.memory_get` | `{ label, scope?: "global" \| "project" }` | Fresh on-disk value + mtime. Without `scope`, `project` is checked before `global`. Always call before `memory_replace` if exact text is uncertain. |
| `tools.memory_replace` | `{ label, scope?, oldText?, newText?, edits?: [{ oldText, newText }], limit? }` | Preferred for surgical edits. `edits` applies multiple replacements atomically in order. |
| `tools.memory_set` | `{ label, scope?, value, description?, limit? }` | Full overwrite or create new block. Avoid for routine edits to prevent token waste and detail erosion. |
| `tools.memory_oversized` | `{ threshold?: 0..100, scope?: "all" \| "global" \| "project", name? }` | Returns metadata (never contents) for blocks near or over their soft limit, worst first. |

---

## Graphiti MCP Tools (13 Tools)

### Write (2 Tools)

#### `tools.graphiti.add_memory`
Primary ingestion path. Returns immediately and processes LLM entity/fact
extraction asynchronously in the background (sequentially per `group_id` to
prevent race conditions).

```ts
tools.graphiti.add_memory({
  name: string,                              // Descriptive title for the episode
  episode_body: string,                      // Content; escaped JSON string when source="json"
  group_id?: string | null,                  // Default server group ("opencode") if omitted
  source?: "text" | "json" | "message",      // Default: "text"
  source_description?: string,               // Provenance label, e.g. "user preference"
  uuid?: string | null,                      // Optional deterministic episode UUID
  reference_time?: string | null,            // ISO-8601 event time (naive = UTC); default: now
  excluded_entity_types?: string[] | null,   // Configured entity types to skip for this episode
  custom_extraction_instructions?: string | null, // Episode-specific extraction guidance
  previous_episode_uuids?: string[] | null,  // Explicit prior context episode UUIDs
  update_communities?: boolean,              // Incrementally update communities (default: false)
  saga?: string | null,                      // Saga name/id to thread related episodes
  saga_previous_episode_uuid?: string | null // Preceding episode UUID for ordering in saga
})
```

#### `tools.graphiti.add_triplet`
Direct single-fact write bypassing episode extraction. Deduplicates source and
target nodes by name (or reuses explicit UUIDs) and generates embeddings
synchronously so the fact is immediately searchable.

```ts
tools.graphiti.add_triplet({
  source_node_name: string,          // Source entity name
  edge_name: string,                 // Relationship label, e.g. "PREFERS", "USES", "DEPENDS_ON"
  fact: string,                      // Natural-language fact statement
  target_node_name: string,          // Target entity name
  group_id?: string | null,          // Falls back to default group ("opencode")
  source_node_uuid?: string | null,  // Optional existing source node UUID
  target_node_uuid?: string | null   // Optional existing target node UUID
})
// Returns: { result: { message, nodes: [...], edges: [...] } | { error } }
```

### Read / Recall (6 Tools)

#### `tools.graphiti.search_nodes`
Hybrid semantic + keyword + graph search over entities (nodes).

```ts
tools.graphiti.search_nodes({
  query: string,
  group_ids?: string | string[] | null,  // Single string or array; omit for default group
  max_nodes?: number,                    // Default: 10
  entity_types?: string[] | null,        // Filter by configured entity type labels
  center_node_uuid?: string | null       // Re-rank results closer to this node higher
})
```

#### `tools.graphiti.search_memory_facts`
Search over temporal facts (entity edges) with optional bi-temporal filtering.

```ts
tools.graphiti.search_memory_facts({
  query: string,
  group_ids?: string | string[] | null,
  max_facts?: number,                    // Default: 10
  center_node_uuid?: string | null,
  edge_types?: string[] | null,          // Filter by edge type names
  valid_at_after?: string | null,        // ISO-8601 lower bound on valid_at (naive = UTC)
  valid_at_before?: string | null,       // ISO-8601 upper bound on valid_at
  invalid_at_after?: string | null,      // ISO-8601 lower bound on invalid_at
  invalid_at_before?: string | null      // ISO-8601 upper bound on invalid_at
})
```

#### `tools.graphiti.get_episodes`
Retrieve recent raw episodes for inspection or auditing.

```ts
tools.graphiti.get_episodes({
  group_ids?: string | string[] | null,
  max_episodes?: number                  // Default: 10
})
```

#### `tools.graphiti.get_episode_entities`
Trace provenance: given episode UUID(s), return the exact nodes and edges those
episodes produced.

```ts
tools.graphiti.get_episode_entities({
  episode_uuids: string[],
  group_id?: string | null
})
```

#### `tools.graphiti.get_entity_edge`
Fetch a single fact edge by UUID.

```ts
tools.graphiti.get_entity_edge({
  uuid: string,
  group_id?: string | null
})
```

#### `tools.graphiti.get_status`
Check Graphiti MCP server health and FalkorDB database connectivity.

```ts
tools.graphiti.get_status()
// Returns: { status: "ok", message: "..." }
```

### Synthesize (2 Tools)

#### `tools.graphiti.summarize_saga`
Generate or refresh the running narrative summary of an ordered saga keyed by
`(saga_name, group_id)`.

```ts
tools.graphiti.summarize_saga({
  saga_name: string,             // Exact `saga` string used with add_memory
  group_id?: string | null
})
```

#### `tools.graphiti.build_communities`
Detect densely-connected entity communities and build higher-level summaries
across the full group. **Expensive** — processes all entities in the group; run
intentionally during curation rather than after routine writes.

```ts
tools.graphiti.build_communities({
  group_ids?: string | string[] | null
})
```

### Curate / Delete (3 Tools)

#### `tools.graphiti.delete_episode`
Remove an episode and cascade-delete entities and facts created *solely* by
that episode, preserving entities/facts also supported by other episodes.

```ts
tools.graphiti.delete_episode({
  uuid: string,
  group_id?: string | null
})
```

#### `tools.graphiti.delete_entity_edge`
Remove a single incorrect or unwanted fact edge by UUID.

```ts
tools.graphiti.delete_entity_edge({
  uuid: string,
  group_id?: string | null
})
```

#### `tools.graphiti.clear_graph`
**Destructive.** Wipes all graph data for the given `group_ids` (or the default
group if omitted). Require explicit, confirmed user approval before calling.

```ts
tools.graphiti.clear_graph({
  group_ids?: string | string[] | null
})
```

---

## Configured Entity Types

Use these exact labels in `search_nodes.entity_types` or
`add_memory.excluded_entity_types`:

| Entity Type | Typical Use |
| --- | --- |
| `Preference` | User style, tool, editor, and workflow preferences |
| `Requirement` | Hard constraints, compliance rules, non-negotiable invariants |
| `Procedure` | Repeatable workflows, runbooks, verification checklists |
| `Location` | Environments, hosts, clusters, paths, regions |
| `Event` | Incidents, releases, migrations, decisions at a point in time |
| `Organization` | Teams, companies, vendors, services |
| `Document` | Specs, ADRs, RFCs, design docs, external references |
| `Topic` | Domains, technologies, concepts |
| `Object` | Tools, repositories, packages, concrete artifacts |

---

## Code Mode Recipes (`execute`)

### 1. Health Check & Parallel Recall

```js
const [status, facts, nodes] = await Promise.allSettled([
  tools.graphiti.get_status(),
  tools.graphiti.search_memory_facts({
    query: "deployment migration gotchas",
    group_ids: ["opencode"],
    max_facts: 10,
  }),
  tools.graphiti.search_nodes({
    query: "deployment CLI",
    group_ids: ["opencode"],
    entity_types: ["Procedure", "Object", "Requirement"],
    max_nodes: 8,
  }),
]);
return { status, facts, nodes };
```

### 2. Ingest a Plain-Text Episode with Explicit Names & Event Time

```js
return await tools.graphiti.add_memory({
  name: "Internal deploy CLI migration folder skip rule",
  episode_body:
    "The internal deploy CLI silently skips any database migration whose changelog folder name contains 'stage' or 'prod'. Name migration folders after the domain change instead of target environments.",
  group_id: "opencode",
  source: "text",
  source_description: "verified debugging finding",
  reference_time: "2026-12-04T00:00:00Z",
});
```

### 3. Ingest Structured JSON (`JSON.stringify` Required)

```js
const payload = {
  tool: "skillshare",
  opencode_strategy: "universal target (~/.agents/skills) for skills; opencode target with skills disabled for agents",
  reason: "OpenCode scans ~/.claude/skills, ~/.agents/skills, and ~/.config/opencode/skills; disabling skills on opencode avoids duplicates",
};

return await tools.graphiti.add_memory({
  name: "Skillshare OpenCode target layout",
  episode_body: JSON.stringify(payload),
  group_id: "opencode",
  source: "json",
  source_description: "environment configuration",
});
```

### 4. Immediate Deterministic Fact Write (`add_triplet`)

Use when you need a single exact fact stored and queryable right away without
waiting for background extraction:

```js
return await tools.graphiti.add_triplet({
  source_node_name: "TJ",
  edge_name: "PREFERS",
  fact: "TJ prefers concise conventional commit messages without trailing summary paragraphs.",
  target_node_name: "Conventional Commits",
  group_id: "opencode",
});
```

### 5. Bi-Temporal Query (Current vs Historical Facts)

```js
// Facts that became valid in 2026
const recent = await tools.graphiti.search_memory_facts({
  query: "skillshare configuration",
  group_ids: ["opencode"],
  valid_at_after: "2026-01-01T00:00:00Z",
  max_facts: 10,
});
return recent;
```

### 6. Provenance Audit & Surgical Deletion

Always trace what an episode created before deleting it:

```js
const episodes = await tools.graphiti.get_episodes({
  group_ids: ["opencode"],
  max_episodes: 15,
});
// After identifying a bad episode UUID, inspect its provenance first:
// const provenance = await tools.graphiti.get_episode_entities({
//   episode_uuids: ["<episode-uuid>"],
//   group_id: "opencode",
// });
// Then delete either one edge or the whole bad episode:
// await tools.graphiti.delete_entity_edge({ uuid: "<edge-uuid>", group_id: "opencode" });
// await tools.graphiti.delete_episode({ uuid: "<episode-uuid>", group_id: "opencode" });
return episodes;
```

### 7. Core Memory Block Audit & Compaction

```js
const [blocks, oversized] = await Promise.allSettled([
  tools.memory_list({ scope: "all" }),
  tools.memory_oversized({ threshold: 80, scope: "all" }),
]);
return { blocks, oversized };
```

---

## Common Pitfalls

| Pitfall | Fix |
| --- | --- |
| Searching 1 second after `add_memory` and assuming it failed | `add_memory` extracts asynchronously in the background. Check `get_episodes` later or use `add_triplet` when immediate read-after-write is required. |
| Passing a raw JS object to `add_memory` with `source: "json"` | Always serialize with `JSON.stringify(...)` — `episode_body` must be a valid escaped JSON string. |
| Using bare pronouns ("it broke when we upgraded") in `episode_body` | Name the exact project, tool, person, or system so Graphiti resolves nodes cleanly across episodes. |
| Writing to `"my-repo"` and searching default `"opencode"` | Standardize on `"opencode"` unless strict per-project graph isolation is intentionally configured; pass matching `group_id`/`group_ids`. |
| Deleting history whenever a preference changes | Ingest the updated preference via `add_memory` so Graphiti marks the old edge `invalid_at` while preserving history. Delete only wrong, hallucinated, or sensitive facts. |
| Dumping incident narratives into `human` or `project` core blocks | Core blocks are injected on every turn (~5,000-char soft cap). Keep core blocks terse and move narratives or reference facts to Graphiti. |
