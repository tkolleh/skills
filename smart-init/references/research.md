# Empirical Research & Institutional Guidance on `AGENTS.md`

This reference summarizes the verified academic studies (2025–2026) and official institutional engineering guidance behind the `smart-init` skill.

## 1. Academic Empirical Studies

### Gloaguen et al. (2026) — *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?*
- **Authors:** Thibaud Gloaguen, Niels Mündler-Sasahara, Mark Niklas Müller, Veselin Raychev, Martin Vechev (ETH Zurich SRI Lab & LogicStar.ai)
- **Venue & Link:** MemAgents @ ICLR 2026 (Oral & Runner-up Best Paper); [arXiv:2602.11988](https://arxiv.org/abs/2602.11988) (v3, Sep 2026)
- **Setup:** Evaluated 4 agent–model pairings (Sonnet-4.5, GPT-5.2, GPT-5.1 mini, Qwen3-30B-Coder) across SWE-bench Lite (300 tasks, 11 repos) and CTXbench (138 instances, 12 repos with developer-committed context files), comparing `None`, `LLM`-generated, and `Dev` (human-written) files.
- **Key Findings:**
  - Context files do **not** generally improve task resolution rates, while consistently increasing steps and inference cost by **>20% on average**.
  - **LLM-generated files** reduced average resolution rate by **0.5%** on SWE-bench ($p=0.87$) and **2.0%** on CTXbench ($p=0.37$), dropping performance in 5 of 8 settings while adding 2.45–3.92 steps and **20–23% cost** ($p < 0.001$).
  - **Developer-written files** significantly outperformed LLM-generated ones ($p=0.038$), with a **+2.4%** average resolution gain over `None` ($p=0.21$, not statistically significant), while still adding 3.34 steps and up to **19% cost**.
  - **Codebase overviews do not help localization:** 8/12 developer files and 95–100% of Sonnet-4.5, GPT-5.2, and Qwen3-30B-Coder auto-generated files contained codebase overviews, yet overviews did **not** reduce steps to first relevant file (and significantly increased steps for GPT-5.1 mini).
  - **Mechanism:** Agents reliably obey context-file instructions—so unnecessary requirements cause extra traversal and testing that make tasks slower and costlier.
- **Takeaway:** Write only minimal, non-standard requirements beyond what is already discoverable from the repository; avoid auto-generated repo summaries and directory trees.

### Lulla et al. (2026) — *On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents*
- **Authors:** Jai Lal Lulla, Seyedmoein Mohsenimofidi, Matthias Galster, Jie M. Zhang, Sebastian Baltes, Christoph Treude
- **Link:** [arXiv:2601.20404](https://arxiv.org/abs/2601.20404) (v2, Mar 2026)
- **Setup:** Paired within-task evaluation across 10 repositories and 124 small merged pull requests ($\le 100$ LoC, $\le 5$ modified files) from repos with a single root `AGENTS.md`.
- **Key Findings:**
  - Statistically significant ($p < 0.05$, Wilcoxon signed-rank) reductions in **wall-clock time** (median **−28.64%**, 98.57s → 70.34s; mean −20.27%) and **output tokens** (median **−16.58%**, 2,925 → 2,440; mean −20.08%).
  - Mean input tokens fell 9.73%, while median input tokens (+3.41%) and median total tokens (+1.29%) rose slightly (non-significant), indicating savings concentrate in expensive tail runs.
- **Caveats:** Explicitly did **not** evaluate functional correctness or test pass rates, and sampled only small, single-root PRs.
- **Reconciling Lulla et al. & Gloaguen et al.:** Concise, single-source root instructions can trim tail latency and output generation on straightforward changes, whereas verbose or auto-generated files inflate step counts and total inference cost without raising resolution rates on harder engineering bugs.

### Khatri (2026) — *Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories*
- **Author:** Prakhar Khatri
- **Venue & Link:** REALM 2026 Workshop (pp. 57–67); [arXiv:2607.27250](https://arxiv.org/abs/2607.27250) (Jul 2026)
- **Setup:** Controlled ablation of injection strategy (`none`, `always_on`, `selective`) across two frontier coding agents, 17 real tasks from 3 repositories, and 288 evaluated runs with gold-test grading.
- **Key Findings:**
  - No measurable correctness effect across injection strategies on either agent (omnibus $p = 1.00$ and $p = 0.66$).
  - Failure-mode triage shows agents fail on **implementation skill** (design, pattern selection, exact wiring), not missing repository knowledge.
  - **Two narrow efficiency signals survived:** (1) on a repository whose `AGENTS.md` carried an explicit runtime trap warning ("the full test suite takes > 20 minutes"), wall-clock time fell ~24% with context; (2) `selective` on-demand loading significantly reduced cache-creation tokens compared to `always_on` injection ($p_{\text{Holm}} = 0.012$).
- **Takeaway:** Prioritize concrete runtime/command traps and on-demand pointers to deeper docs over always-on prose dumps.

### Chatlatanagulchai et al. (2025/2026) — *Agent READMEs: An Empirical Study of Context Files for Agentic Coding*
- **Authors:** Worawalan Chatlatanagulchai, Hao Li, Yutaro Kashiwa, Brittany Reid, Kundjanasith Thonglek, Pattara Leelaprute, Arnon Rungsawang, Bundit Manaskasemsak, Bram Adams, Ahmed E. Hassan, Hajimu Iida
- **Link:** [arXiv:2511.12884](https://arxiv.org/abs/2511.12884) (v2, Aug 2026)
- **Setup:** Large-scale empirical study of 2,303 agent context files across 1,925 repositories.
- **Key Findings:**
  - Context files behave like configuration code—accumulating frequent small additions into complex, hard-to-read artifacts.
  - Developers emphasize functional details (test procedures 75.9%, implementation details 70.8%, architecture 68.1%) while rarely documenting non-functional guardrails such as **security (14.8%)** and **performance (14.5%)**.
- **Takeaway:** Treat `AGENTS.md` as maintained code that needs periodic pruning, and explicitly include repo-specific security, data-safety, and performance constraints when real.

### Shanto et al. (2026) — *Toward an Evidence-Based Template for Agent Instruction Files: An Empirical Study of Adoption, Consistency, and Maintenance*
- **Authors:** Mehedi Hasan Shanto, Md. Anaytul Islam, Muhammad Asaduzzaman, Alioune Ngom
- **Link:** [arXiv:2611.02383](https://arxiv.org/abs/2611.02383) (v2, Nov 2026)
- **Setup:** Empirical analysis of 3,387 instruction files across 1,000 GitHub repositories spanning four agent instruction formats.
- **Key Findings:**
  - **42.2%** of popular instruction-bearing repositories maintain multiple parallel formats.
  - Across 386 manually inspected pairs of corresponding sections in multi-format repos, **16.1% contained divergent guidance**.
  - **40.4%** of analyzed files had only a single recorded modification event, revealing pervasive write-once staleness.
- **Takeaway:** Standardize on one canonical `AGENTS.md` to prevent cross-file divergence, and keep it lean enough that maintainers actually update it.

### Tsuchida et al. (2026) — *Do Coding Agents Follow AGENTS.md? The Effect of Policy Wording on Instruction Compliance*
- **Authors:** Rikuto Tsuchida, Youmei Fan, Kazumasa Shimari, Raula Gaikovina Kula, Kenichi Matsumoto
- **Link:** [arXiv:2611.04367](https://arxiv.org/abs/2611.04367) (v1, Nov 2026)
- **Setup:** Inserted a policy phrased in four styles (Prescriptive, Explanatory, Conditional, Prohibitive) into 86 benchmark tasks across four harness–model combinations.
- **Key Findings:**
  - **Conditional phrasing** ("if X, do Y") was consistently followed significantly less often than direct **Prescriptive** or **Explanatory** rules (rank-biserial 0.29–0.97 across significant pairs; e.g., 64.2% vs. 78.0%/77.2% on one frontier pairing).
  - **Prohibitive phrasing** also underperformed Prescriptive and Explanatory phrasing on two of four combinations.
- **Takeaway:** Write direct, affirmative, prescriptive instructions. When a prohibition is necessary, state the concrete safe alternative alongside it.

### Voria et al. (2026) — *Do They Do as They Are Told? Investigating Coding Agents' Adherence to Explicit Instructions in Context Files*
- **Authors:** Gianmario Voria, Yutaro Kashiwa, Gemma Catolino, Fabio Palomba
- **Link:** [arXiv:2611.13709](https://arxiv.org/abs/2611.13709) (v1, Nov 2026)
- **Setup:** Operationalized explicit instructions from real-world context-file snapshots into executable compliance scripts evaluated against linked agent-generated commits.
- **Key Findings:**
  - Adherence splits sharply between instructions followed consistently and instructions never respected, varying by instruction category and agent.
- **Takeaway:** Treat `AGENTS.md` as probabilistic steering, not a security boundary. Move hard, deterministic checks into linters, typecheckers, tests, git hooks, and CI.

### Jaroslawicz et al. (2025) — *How Many Instructions Can LLMs Follow at Once?* (IFScale)
- **Authors:** Daniel Jaroslawicz, Brendan Whiting, Parth Shah, Karime Maamari (Distyl AI)
- **Link:** [arXiv:2507.11538](https://arxiv.org/abs/2507.11538) (v1, Jul 2025)
- **Setup:** Evaluated 20 models across 7 providers on 10–500 simultaneous constraints.
- **Key Findings:**
  - Even top frontier models reached at most **68% accuracy** at 500 instructions.
  - Degradation follows threshold, linear, or exponential curves; **primacy bias** (favoring earlier instructions) peaks around 150–200 instructions; failure modes shift overwhelmingly to **silent omissions** under load.
- **Takeaway:** Because a coding agent's system prompt, tool schemas, and active skills already consume a large share of the instruction budget, keep `AGENTS.md` to a small, high-priority rule set and place critical invariants near the top.

### Hong, Troynikov, & Huber (2025) — *Context Rot: How Increasing Input Tokens Impacts LLM Performance*
- **Authors:** Kelly Hong, Anton Troynikov, Jeff Huber (Chroma)
- **Link:** [Chroma Technical Report](https://research.trychroma.com/context-rot) (Jul 2025)
- **Setup:** Evaluated 18 LLMs across semantic NIAH, distractor injection, LongMemEval (~300-token focused vs. ~113k-token full context), and repeated-word replication.
- **Key Findings:**
  - Model reliability degrades non-uniformly as input length increases even when task complexity is held fixed.
  - Topically related distractors and irrelevant context amplify errors across all model families; focused prompts consistently outperform noisy long prompts.
- **Takeaway:** Every low-signal or stale line in `AGENTS.md` acts as a permanent distractor on every turn.

---

## 2. Official Specifications & Institutional Guidance

### AGENTS.md Open Specification & Agentic AI Foundation (AAIF)
- **Links:** [agents.md](https://agents.md) · [Linux Foundation AAIF Announcement](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation) (Dec 2025)
- **Key Points:**
  - Open Markdown standard stewarded under the Linux Foundation's Agentic AI Foundation (co-founded by OpenAI, Anthropic, and Block), adopted by 60,000+ open-source repositories.
  - No required schema, frontmatter, or reserved headings.
  - Precedence: the `AGENTS.md` closest to the edited file takes precedence; explicit user chat instructions override all files.

### Anthropic Engineering — *Effective Context Engineering for AI Agents*
- **Authors:** Prithvi Rajasekaran, Ethan Dixon, Carly Ryan, Jeremy Hadfield (Sep 2025)
- **Link:** [anthropic.com/engineering/effective-context-engineering-for-ai-agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- **Key Points:**
  - Models have a finite **attention budget**; good context engineering finds the **smallest possible set of high-signal tokens** that maximizes the likelihood of the desired outcome.
  - Target the **"right altitude"**: concrete enough to guide behavior, flexible enough to avoid brittle over-specification.
  - Favor **just-in-time retrieval and progressive disclosure** (lightweight file paths/pointers loaded on demand) over preloading exhaustive documentation.

### OpenAI Codex — *Custom Instructions with `AGENTS.md`* & *Custom Code Review Rules*
- **Links:** [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md) · [Custom Code Review rules for Codex](https://developers.openai.com/blog/custom-code-review-rules-for-codex) · [Rethinking skills and prompts](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
- **Key Points:**
  - Codex walks from repo root to current working directory and concatenates `AGENTS.md` files up to a **32 KiB** default cap (`project_doc_max_bytes`).
  - Scope rules to the subtree they govern so unrelated rules do not compete for attention.
  - Encode **consequential, non-obvious invariants** paired with an **explicit safe path**; keep mechanical formatting/linting in CI.
  - Never mandate reading a stack of docs before every edit; use **contextual pointers** ("Use `docs/database.md` for schema changes") and periodically prune rules newer models no longer need.

### OpenCode — *Rules / Instructions*
- **Link:** [opencode.ai/docs/rules](https://opencode.ai/docs/rules)
- **Key Points:**
  - Loads global `~/.config/opencode/AGENTS.md` and project `AGENTS.md` files, and lazily discovers nested `AGENTS.md` files below the workspace as the agent reads files or lists directories in those subtrees—providing built-in progressive disclosure for monorepos.

---

## 3. Evidence-to-Design Mapping

| Empirical / Institutional Finding | Concrete Rule in `smart-init` |
|---|---|
| Overviews/directory trees do not speed up file discovery and add cost (Gloaguen et al., 2026) | Never generate a "Repo Map" or directory tree listing |
| LLM-generated bloat lowers pass rates & adds 20%+ cost (Gloaguen et al., 2026; Chroma, 2025) | Target 30–80 lines (hard ceiling ~120); include only verified, non-discoverable facts |
| Instruction accuracy drops with count; primacy bias favors early rules (IFScale, 2025) | Limit to ~10–30 distinct actionable rules; put highest-stakes invariants first |
| Explicit runtime/command traps yield real speedups (Khatri, 2026; Lulla et al., 2026) | Document exact verified commands, narrow fast test commands, and slow-suite warnings |
| Multiple parallel formats diverge in 16.1% of sections (Shanto et al., 2026) | Maintain a single canonical `AGENTS.md`; consolidate legacy rule files into it |
| 40.4% of files are never updated after creation (Shanto et al., 2026) | Support an explicit **Audit & Prune** mode; never commit speculative placeholders |
| Conditional/prohibitive wording reduces compliance (Tsuchida et al., 2026) | Use direct prescriptive wording; pair prohibitions with a safe alternative |
| Prose compliance is probabilistic (Voria et al., 2026; OpenAI, 2026) | Rely on linters/CI/hooks for mechanical rules; document judgment & commands in `AGENTS.md` |
| On-demand pointers save cache/attention vs. always-on dumps (Khatri, 2026; Anthropic, 2025) | Use contextual doc pointers and lazy nested `AGENTS.md` only when a subtree truly diverges |
