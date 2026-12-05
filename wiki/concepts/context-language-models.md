---
title: Context Language Models (CLMs)
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [context-management, agent-architecture, self-editing, prefix-reuse-flops, suffix-cache-reuse, online-rl, compaction, swarm-agents]
sources: [raw/articles/context-language-models.md]
related: [memgpt, git-context-controller, grpo-gradient-starvation, critic-free-single-rollout-rl, recursive-self-improvement, banded-swa, test-time-compute, kv-cache-reuse]
state: current
---
---
# Context Language Models (CLMs)

CLMs let language models treat their context as an editable file they can freely manipulate with code-like operations (pruning, function definitions, state tracking, subagent orchestration), learning management policies directly in model weights without external harnesses. This approach echoes the Bitter Lesson: unrestricted LM control over context outperforms human-designed strategies like summarization. CLMs share the same philosophy as [[recursive-self-improvement]] (models improving themselves) and the [[critic-free-single-rollout-rl]] family (minimalist training signals).

## Core mechanism

A standard LM updates context by pure append: c_{t+1} = c_t ⊕ f_θ^{LM}(c_t). A CLM replaces this with an arbitrary model-controlled function c_{t+1} = f_θ^{CLM}(c_t).

**Implementation:** Mirror current conversation into a file (path in system prompt). Allow unrestricted Bash edits: string replace, loops that prune turns, reusable compaction functions, internal notes/roles/scoreboards, deletion, reorganization. Synchronize every edit back into live context for the next generation call. Multi-agent: multiple context files coexist, each synced to its own session; models can create, read, or update peer files.

**Emergent zero-shot behaviors:** Writing loops to drop irrelevant search results, maintaining compact orchestrator state ledgers, defining and reusing compact_turns-style functions, tracking sub-agent status inside the context file.

## Empirical results

| Task | Result | Notes |
|---|---|---|
| BrowseComp-Plus (zero-shot) | 59.4% (Qwen3.6-27B) | +11.4% vs summary baseline, 21.5% fewer prefix-reuse FLOPs |
| 12-hour EdgeBench | ~5% higher scores | 59% fewer prefix-reuse FLOPs |
| 24-hour Software World swarm | 65% greater speedup | at matched compute |
| BrowseComp-Plus (online RL) | 28.8% → 42.5% | +47.6% relative, 12% fewer FLOPs (Qwen3.5-9B, [[grpo-gradient-starvation]] + success-gated efficiency) |
| In-context skill evolution | Up to +35.9 points | held-out context-management accuracy |
| Suffix Cache Reuse | ~35% lower server-side compute | vs SGLang at matched quality |

**Prefix-Reuse FLOPs (PF):** Efficiency metric accounting for cache invalidation from non-prefix edits.

## ContextBench

Isolates context-management skill from general reasoning. Tasks: selective verbatim needle retention, in-place surgical board updates (Sudoku sketchpad), offload-and-retrieve (KV store and log triage). CLMs adapt across pressure levels where summary/RLM/ACM baselines lose information.

## Prior work comparison

| Category | Examples | Key difference vs CLM |
|---|---|---|
| Harness-scheduled compaction | Codex summary, Cursor compaction, CompactionRL, MEM1, Composer | Fixed thresholds + summarizer; model can't rewrite |
| Action-constrained tools | AutoCompact, Self-Compact, ACM, Sculptor, AgentFold | Narrow API; model decides when/how |
| Recursive Language Models | RLMs | REPL variables for on-demand access; no live context rewrite |
| Persistent memory | MemGPT, Memory-R1, RAG | External; not live-context editing |
| Versioned context | GCC (arXiv:2508.00031) | Explicit tool API (COMMIT/BRANCH/MERGE); not unrestricted file edits |

## Serving optimization: Suffix Cache Reuse (SCR)

When the model makes non-prefix edits, most of the context is invalidated. SCR reuses KV cache on surviving suffixes after arbitrary edits, achieving ~35% lower server-side compute vs standard SGLang at matched quality.

## Safety considerations

Unrestricted self-edits can implant instructions. Mitigations:
- Keep system instructions outside the editable file
- Log every mutation for audit
- Consider sandboxed edit DSL instead of raw Bash

## Implementation loop

1. Serialize current messages to a file; expose the path
2. Let model emit shell commands against that file
3. On each edit, re-parse file into message list; continue with updated prefix (+ SCR if serving supports it)
4. For swarms: each agent gets its own file and shared workspace; allow cross-file reads/writes under policy
5. Log edits for audit; separate immutable system prompt from editable context file
