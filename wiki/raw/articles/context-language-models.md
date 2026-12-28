---
source_url: https://arxiv.org/abs/2609.37725
ingested: 2026-10-06
sha256: placeholder
sha256: 1f57113281710d1254ced73b4e4d04deea016cbdb4d4ce02e7f0ae45773f607a
---
# Context Language Models (CLMs)

**Primary paper:** Shao et al. "Context Language Models." arXiv:2609.37725 (29 Sep 2026).  
HTML: https://arxiv.org/html/2609.37725  
PDF: https://arxiv.org/pdf/2609.37725  
Code: https://github.com/facebookresearch/context-language-models  
Announcement: https://x.com/RulinShao/status/2105282444270448647  
Secondary: https://www.valyu.ai/blogs/context-language-models, https://www.maximem.ai/blog/context-language-models  

## Core claim

Context Language Models (CLMs) treat an agent's live context as an editable file that the model can rewrite arbitrarily (via Bash or equivalent), with edits synchronized into the next model call. This shifts context management from fixed external harnesses into an intrinsic model capability. Zero-shot CLMs built on existing models outperform specialized summarization and compaction baselines on long-horizon research, coding, and optimization tasks while using fewer prefix-reuse FLOPs; in-context steering and online RL further improve the policy, and Suffix Cache Reuse mitigates serving cost from non-prefix edits.

## Core mechanism

A standard LM updates context by pure append: c_{t+1} = c_t ⊕ f_θ^{LM}(c_t). A CLM replaces this with an arbitrary model-controlled function c_{t+1} = f_θ^{CLM}(c_t).

**Implementation (paper §4 and GitHub README):**

1. Mirror the current conversation into a file whose path is given in the system prompt.
2. Allow the model unrestricted Bash (or equivalent shell) edits: string replace, loops that prune turns, definition of reusable compaction functions, creation of internal notes/roles/scoreboards, deletion, or reorganization.
3. Synchronize every edit back into the live context sent to the next generation call. If no edit occurs, new tokens are appended by default.
4. Multi-agent / swarm case: multiple context files coexist; each is synchronized to its own model session. Models can create, read, or update peer files.

**Emergent zero-shot behaviors:** Writing loops to drop irrelevant search results, maintaining compact orchestrator state ledgers, defining and reusing compact_turns-style functions, and tracking sub-agent status inside the context file itself.

## Empirical claims (v1, Sep 2026)

| Task | Result | Notes |
|---|---|---|
| BrowseComp-Plus | 59.4% (Qwen3.6-27B, ~32k peak) | vs strongest Codex-style summary baseline, +11.4% relative, 21.5% fewer prefix-reuse FLOPs |
| 12-hour EdgeBench | ~5% higher scores | 59% fewer prefix-reuse FLOPs |
| 24-hour multi-repo Software World swarm | 65% greater held-out speedup | at matched compute |
| Math optimization | Better scores | circle packing, Heilbronn, min-max/min-dist, Erdős overlap (Claude 4.6 Sonnet vs OpenEvolve) |
| TerminalBench 2.1 / TBLite | Matched or better accuracy | at substantially lower prefix-reuse FLOPs |
| BrowseComp-Plus (online RL) | 28.8% → 42.5% | +47.6% relative, 12% fewer FLOPs (Qwen3.5-9B, stepwise GRPO + success-gated efficiency advantage, w_eff=0.25) |
| In-context skill evolution | Up to +35.9 points | held-out context-management accuracy; cutting compute (single-sentence steering or textual evolution of management instructions) |
| Suffix Cache Reuse | ~35% lower server-side compute | vs standard SGLang at matched quality |

**Prefix-Reuse FLOPs (PF):** The paper's efficiency metric that accounts for cache invalidation caused by non-prefix edits.

## ContextBench (diagnostic, forthcoming in repo)

Isolates context-management skill from general reasoning under a fixed context budget. Tasks include:
- Selective verbatim needle retention
- In-place surgical board updates (Sudoku sketchpad)
- Offload-and-retrieve (KV store and log triage)

Existing summary / self-compact / RLM / ACM baselines lose information or regenerate excessively; CLMs adapt across pressure levels.

## Related and prior work

**Harness-scheduled compaction (fixed thresholds + summarizer):**
- Production systems: Codex-style summary, Cursor-style compaction
- Learned variants: CompactionRL, MEM1, Composer, AgeMem

**Action-constrained tools (model decides when/how within narrow API):**
- AutoCompact, Self-Compact, Context-as-a-Tool, ACM (offload/retrieve), Sculptor (fragment edits), AgentFold / Context Folding (branching)
- Recursive Language Models (RLMs): treat long inputs as REPL variables for on-demand access but do not rewrite the live context transcript

**External / persistent memory (complementary, not substitute for live-context editing):**
- MemGPT (Packer et al. 2023), Memory-R1, various RAG and hierarchical memory systems

**Structured versioned context:**
- Git Context Controller (GCC, arXiv:2508.00031): COMMIT / BRANCH / MERGE / CONTEXT operations over a versioned file system; strong on SWE-Bench and BrowseComp but uses explicit tool API rather than unrestricted file edits

**Other recent compaction lines (2025–2026):**
- ACON (context compression guideline optimization)
- Continuous Context Management (per-turn memory rewrite)
- ReCAP (persistent context graphs from attention scores)
- ARC (addressable recall / citation compaction)
- ContextWeaver (dependency-structured selective memory)

**Cache and serving:**
- Prompt Cache, CacheBlend, EPIC, PIE, Memento address KV reuse
- SCR specifically targets the suffix that survives an arbitrary mid-context edit
- Base serving referenced: SGLang

**Training signals:**
- GRPO-style group relative policy optimization (DeepSeekMath lineage) adapted with success-gated efficiency advantage so only successful trajectories are rewarded for lower prefix-reuse FLOPs

**Safety note:** Unrestricted self-edits can implant instructions; keep system instructions outside the editable file and log every mutation.

## Implementation notes for frontier agents

**Official repository (CC BY-NC 4.0, initial release ~30 Sep 2026):**
- `pip install -e .`
- Harbor integration: `clm-harbor run -p <task> -a clm-minimal -m openai/<model> --agent-kwarg api_base=...`
- Modules: `clm/clm_harness` (core mirror + sync), `clm/clm_icl` (instruction steering / skill loop), `clm/clm_rl` (online GRPO variant), `suffix_cache_reuse`
- Day-1 Pi agent support: `pi install npm:@lolipopshock/pi-clm`
- ContextBench listed as forthcoming

**Minimal loop an agent runtime must provide:**

1. Serialize current messages to a file and expose the path.
2. Let the model emit shell commands (or a restricted but still general edit language) against that file.
3. On each edit, re-parse the file into the message list and continue generation with the updated prefix (plus SCR if the serving stack supports suffix KV reuse).
4. For swarms, give each agent its own file and a shared workspace; allow cross-file reads/writes under policy.
5. Log edits for audit; separate immutable system prompt from the editable context file.

**For research extensions:** Replace Bash with a sandboxed edit DSL if needed, add the success-gated efficiency term to any GRPO/RLVR loop, evolve the steering paragraph with a skill-optimization outer loop, and measure both task reward and prefix-reuse FLOPs. Persistent memory systems (MemGPT-style, GCC-style) can sit beside the live CLM file rather than inside it.

## Key references

- Shao et al., Context Language Models, arXiv:2609.37725 (2026)
- Sutton, The Bitter Lesson (2019): http://www.incompleteideas.net/IncIdeas/BitterLesson.html
- Wu et al., Git Context Controller, arXiv:2508.00031
- Packer et al., MemGPT (2023)

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
