---
title: Gated DeltaNet-2
created: 2026-11-10
updated: 2026-12-28
type: concept
tags: [linear-attention, delta-rule, hybrid, swa, long-context, nvidia-2026, recurrent, sparse-access]
sources: [raw/articles/gated-deltanet-2.md]
confidence: medium
state: current
---
---
# Gated DeltaNet-2

A recurrent attention layer that decouples erase and write in the delta rule, using channel-wise erase and write gates instead of a single scalar gate.

## Architecture

**Core innovation:** Separates erase (key-side operation: which old associations to remove) from write (value-side operation: which new values to commit).

$$S_t = [I - k_t(b_t \odot k_t)^\top] D_t S_{t-1} + k_t(w_t \odot v_t)^\top$$

Where $b_t$ is the erase gate and $w_t$ is the write gate — channel-wise, not scalar.

## Hybrid with SWA

The paper explicitly evaluates a recurrent mixer combined with SWA:

```
Gated DeltaNet-2 → MLP → SWA → MLP
```

This is the closest match to M2R's existing SWA+Linear design. The recurrent mixer supplies compressed long-history information; SWA handles precise local interactions.

## Key Properties

- **Linear sequence-length scaling** with bounded local attention cache
- **Chunkwise WY algorithm** preserves efficient parallel training
- **1.3B model** at 100B FineWeb-Edu tokens — strongest long-context retrieval among Mamba-2, Gated DeltaNet, KDA, Mamba-3 variants
- Chunks of 64 carry recurrent state between chunks — 64 is computational chunk size, not context limit

## Caveats

- Memory capacity limited: global influence ≠ lossless recall
- Evidence at 4K context, 8K retrieval — not proven at 65K target
- Single-source page; confidence: medium

## Offline Code Excerpt — GDN-2 Forward Pipeline (verbatim)

Verbatim excerpt from [`NVlabs/GatedDeltaNet-2`](https://github.com/NVlabs/GatedDeltaNet-2) — `lit_gpt/gdn2_ops/chunk_gdn2.py` @ `main`, fetched 2026-12-28.
Top-level chunked forward: gate cumsum → beta-guard projection (certified-safe erase gate) → intra-chunk WY decomposition (`chunk_gdn2_fwd_intra` yields w, u, qg, kg, Aqk, Akk) → inter-chunk state recurrence (`chunk_gated_delta_rule_fwd_h`) → output assembly. The Triton kernels themselves are in the same file (2,441 lines); this orchestration is the derivable skeleton.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
    """Top-level GDN-2 forward pipeline.

    Returns (o, final_state, g_cumsum, Aqk, Akk, w, u, qg, kg, v_new, h,
    initial_state) -- same tuple shape as `chunk_kda_fwd` so downstream code
    can be wired up symmetrically.
    """
    if use_gate_in_kernel:
        g = kda_gate_chunk_cumsum(
            g=g,
            A_log=A_log,
            dt_bias=dt_bias,
            scale=RCP_LN2,
            chunk_size=chunk_size,
            cu_seqlens=cu_seqlens,
            chunk_indices=chunk_indices,
            lower_bound=lower_bound,
        )
    else:
        g = chunk_local_cumsum(
            g=g,
            scale=RCP_LN2,
            chunk_size=chunk_size,
            cu_seqlens=cu_seqlens,
            chunk_indices=chunk_indices,
        )

    # Beta guard: certified-safe erase gate used by every kernel below.
    b_effective = (
        _GDN2BetaGuard.project(
            k=k,
            b=b,
            g_cumsum=g,
            chunk_size=chunk_size,
            cu_seqlens=cu_seqlens,
        )
        if beta_guard
        else b
    )

    w, u, qg, kg, Aqk, Akk = chunk_gdn2_fwd_intra(
        q=q,
        k=k,
        v=v,
        gk=g,
        b=b_effective,
        wg=wg,
        scale=scale,
        cu_seqlens=cu_seqlens,
        chunk_size=chunk_size,
        chunk_indices=chunk_indices,
        safe_gate=safe_gate,
        disable_recompute=disable_recompute,
    )

    h, v_new, final_state = chunk_gated_delta_rule_fwd_h(
        k=kg,
        w=w,
        u=u,
        gk=g,
        initial_state=initial_state,
        output_final_state=output_final_state,
        cu_seqlens=cu_seqlens,
        cu_seqlens_cpu=cu_seqlens_cpu,
        chunk_indices=chunk_indices,
    )

    o = chunk_gla_fwd_o_gk(
        q=q,
        v=v_new,
        g=g,
        A=Aqk,
        h=h,
        scale=scale,
        cu_seqlens=cu_seqlens,
        chunk_size=chunk_size,
        chunk_indices=chunk_indices,
    )

    if disable_recompute is False:
        # Free memory we don't need to retain for the current path.
        w, u, qg, kg, v_new = None, None, None, None, None
        if not return_intermediate_states:
            h = None
        if use_gate_in_kernel:
            g = None
    return o, final_state, g, Aqk, Akk, w, u, qg, kg, v_new, h, initial_state
```

## Related

- [[linear-attention]] — the broader category
- [[fast-weight-programmers-and-linear-transformers]] — FWP/delta-rule family overview
- [[sliding-window-attention]] — the SWA component in the hybrid
- [[doc-isolation]] — recurrent state must reset at document boundaries
- [[mini-cpm-sala]] — sparse+linear hybrid at 9B scale
- [[simplified-sparse-attention-gist-tokens]] — gist-token sparse access without recurrent state
- [[kronlstm-kronecker-delta-rule]] — Kronecker Delta Rule: scalar-association correction on vec(k⊗v); reuses GDN-2's chunkwise WY/UT kernels (added 2026-12-28)
