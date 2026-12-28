---
source_url: https://perplexity.ai
ingested: 2026-09-21
sha256: cd738bb9baa551699fc9a37fd86af9ee27ea2ce6ab3ba5443683e777c0b7ff26
---
# What special tokens are useful for reasoning models?

The most useful "special tokens" for a reasoning model are usually **control and structure markers**, not magic reasoning primitives. They work only if the model sees them consistently during SFT/RL or its base chat template; simply inserting novel tags at inference rarely creates better reasoning by itself.

A practical vocabulary separates: problem framing, private/work trace, planning, tool interaction, verification, and final response. Chain-of-thought helps because it gives the model room to emit intermediate steps; current production reasoning systems may generate internal reasoning tokens that are not exposed to the application.

## High-value token categories

| Purpose | Recommended token(s) | When it helps | Notes |
| :-- | :-- | :-- | :-- |
| Reasoning boundary | `<think>`, `</think>` or `<analysis>`, `</analysis>` | Separating scratch work from the user-facing response | Use one convention, consistently. These tags are primarily delimiters; they do not independently confer reasoning ability. |
| Final-answer boundary | `<final>`, `</final>` or `<answer>`, `</answer>` | Reliable answer extraction; reward-format enforcement | Particularly valuable in structured evals, agents, and tool pipelines. |
| Step planning | `<plan>`, `</plan>`, or discrete `<plan_0>…<plan_n>` | Long-horizon decomposition, multi-step math/code/agent tasks | Research on planning tokens places a learned planning marker ahead of each reasoning step, encouraging more structured CoT generation. |
| Step boundary | `<step>`, `</step>` | Preventing unstructured "reasoning soup"; aiding process supervision | Often better as a template than a literal new tokenizer token. |
| Verification | `<verify>`, `<check>`, `<critic>`, `<audit>` | Arithmetic, code, constraints, factual consistency | Train with examples where verification actually finds and repairs errors—otherwise it becomes ritual text. |
| Revision/backtracking | `<rethink>`, `<backtrack>`, `<revise>`, `<alternative>` | Search-like reasoning, recovering from a detected bad assumption | Give it an explicit transition to a replacement step, e.g. `<backtrack>…</backtrack><step>…</step>`. |
| Uncertainty/clarification | `<assumptions>`, `<unknowns>`, `<clarify>` | Engineering estimates, underspecified requests, research synthesis | Useful for forcing assumptions to be externally inspectable rather than silently baked into conclusions. |
| Tool calls | `<tool_call>`, `</tool_call>`, `<tool_result>`, `</tool_result>` | Agents that browse, calculate, execute code, query DBs, or operate systems | The schema matters more than the token names: strict JSON/function syntax, canonical argument ordering, and clean observation boundaries. |
| Evidence/citations | `<evidence>`, `<source>`, `<citation>` | Retrieval-grounded reasoning and report generation | Useful only if the system validates citations against retrieved IDs/documents. |
| Stop/termination | `<eot>`, `<end_of_turn>`, `<end_of_answer>` | Preventing answer bleed, tool-loop errors, malformed multi-turn generation | Prefer the model's native EOS/EOT tokens whenever possible. |

## A strong minimal template

For a local model you control, a compact schema is usually more robust than dozens of exotic tokens:

```text
<problem>
{user request}
</problem>

<plan>
1. Identify constraints and required outputs.
2. Derive or retrieve the needed facts.
3. Check the result against constraints.
</plan>

<think>
<step>...</step>
<verify>...</verify>
</think>

<final>
{concise user-facing answer}
</final>
```

For a tool-using model, extend it only where needed:

```text
<think>
<plan>Determine rack power, cooling load, and utility requirements.</plan>
<tool_call>{"name":"rack_power_calc","arguments":{"gpu_count":8,"gpu_watts":700}}</tool_call>
<tool_result>{"it_load_kw":8.1}</tool_result>
<verify>Check PDU headroom, peak transients, and cooling conversion.</verify>
</think>
<final>...</final>
```

The critical implementation rule is to make tool results a distinct trusted context segment. Never let arbitrary retrieved text masquerade as `<tool_result>` or as a higher-privilege instruction.

## What to use for training

If you are training or post-training a local reasoning model, I would prioritize these in this order:

1. **Native chat-template tokens** — preserve the base model's exact BOS/EOS, turn delimiters, role headers, and tool-call format. Changing or omitting familiar template tokens can damage instruction following more than adding a new reasoning marker helps.
2. **`<think>` / `</think>` plus `<final>` / `</final>`** — a clean split lets you train on reasoned solutions while serving only the final segment. This is the most broadly useful addition.
3. **`<plan>` and `<verify>`** — add these when your data and reward model actually distinguish planning and checking. They are especially useful in code agents, CAD/engineering pipelines, constrained optimization, and operations workflows.
4. **Strict tool boundaries** — for agentic systems, tool-call/result framing is often more valuable than CoT formatting. It enables deterministic parsing, policy gates, retry logic, provenance, and evaluable trajectories.
5. **Learned planning IDs** — such as `<P0>` through `<P31>` — only after you have enough trajectory data to assign meaningful latent plan classes. Published work uses planning tokens as learned high-level step indicators rather than merely decorative XML.

## Tokens that are often overrated

Tokens like `Wait`, `Hmm`, `Therefore`, `Actually`, and `Let's reconsider` can correlate with correction or continuation patterns in a model's training data, but they are not universal control codes. They may be useful probes in ablations, yet they should not be the backbone of a production reasoning interface.

Likewise, a `<think>` tag does not make a standard instruct model reason more deeply. Evidence and practitioner discussion indicate that these delimiters mainly identify the start and end of a reasoning trace for training, UI handling, and output filtering; actual quality depends on data, RL/verifiable rewards, inference budget, search/verification policy, and the underlying model.

## Design guidance for your stack

For an inference or agent system, treat special tokens as a **protocol**, analogous to a wire format:

- Reserve actual tokenizer entries only for tokens that must be atomic, unambiguous, and reliably machine-parsed.
- Use normal textual headings or JSON fields for concepts that do not need vocabulary-level semantics.
- Keep the vocabulary small; each new special token requires deliberate tokenizer/model embedding initialization and enough training exposure.
- Apply the exact same formatting at training, evaluation, and serving time.
- Evaluate ablations: baseline template vs. reasoning delimiters vs. planner/verifier vs. tool protocol. Measure task accuracy, tool-call validity, average generated tokens, latency, retry rate, and error-recovery rate.
- For privacy and UX, do not assume scratchpad text is safe to expose. Serve a separate `<final>` section—or keep the model's reasoning channel internal—rather than exposing raw intermediate trajectories.

Research also explores "thinking" or contemplation tokens that allocate extra inference-time computation or memory without emitting a long natural-language trace; that can be relevant if you are optimizing local throughput and token cost, but it requires training-level work rather than prompt engineering.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
