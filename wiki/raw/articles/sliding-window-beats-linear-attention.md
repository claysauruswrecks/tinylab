---
source_url: https://arxiv.org/abs/2608.28444
ingested: 2026-10-06
sha256: placeholder
sha256: 837b9045afcfb982a0254e5b5a0c217e3643d7388f34b91f732c99ba5de9fdb1
---
# Sliding-Window Beats Linear Attention

**Primary paper:** Jolicoeur-Martineau et al. "Sliding-window beats linear attention." arXiv:2608.28444 (v1 28 Aug 2026, revised early Oct 2026).

## Core mechanism

Define SWA(w, s) where w is the sliding window (tested 64–512) and s=4 fixed sink tokens. For query position t, the attention mask includes indices {1,...,s} union {max(1, t-w+1), ..., t}. This is exactly the StreamingLLM cache policy (Xiao et al., 2023/2024) applied as a static mask rather than a streaming decoder. Softmax is unchanged; only the set of keys/values is restricted.

After L layers the theoretical receptive field is L × w, which is how local windows still support multi-hop reasoning. Memory and attention FLOPs become O(w) per token after the initial sinks, independent of total length. No weight updates, LoRA, or distillation are required.

## Primary empirical claims

Across 1.3B–70B models (Llama-2/3, Qwen2.5, Phi, etc.) on MMLU, ARC, HellaSwag, PIQA, Winogrande:

- SWA(64,4) recovers ~93.2% of teacher MMLU and ~99% of average short-context score with 0 training tokens
- Closest linear competitors (QRWKV6 after ~0.6B tokens, LoLCATs after 40M tokens) reach similar short-context numbers but lag on long context

On Llama-3.1-8B Single-Needle-in-a-Haystack at 4k with window 512:
- SWA reaches up to 23%
- LoLCATs(+SWA) stays ≤5.8%
- Liger-GLA ≤0.8%

On BABILong, SWA recovers ~25% of full-attention accuracy at 4k versus ~5% for the linear baselines.

Decoding throughput exceeds both full attention and the tested linear kernels once the window is filled; KV memory plateaus at the window size.

## Prior and related work

- **Schmidhuber 1991/1992 fast-weight programmers** and the 2021 formalization "Linear Transformers Are Secretly Fast Weight Programmers" (Schlag, Irie, Schmidhuber) supply the outer-product state that modern linear attention re-uses.
- **Sparse long-document attention:** Longformer (Beltagy et al., 2020, arXiv:2004.05150) and BigBird (Zaheer et al., 2020) introduced sliding + global tokens; Mistral 7B (Jiang et al., 2023, arXiv:2310.06825) popularized a pure causal rolling buffer of size 4096. These did not systematically retain the first few tokens as permanent sinks.
- **Attention sinks / StreamingLLM** (Xiao, Tian, Chen, Han, Lewis, arXiv:2309.17453, ICLR 2024): the direct ancestor. Keeping the first 4 KV pairs plus a sliding window restores near-full perplexity out to millions of tokens with no fine-tuning and yields up to 22× speedup versus recompute-window baselines.
- **Linear-attention foundations:** Katharopoulos et al. 2020 ("Transformers are RNNs"), Choromanski et al. Performers, and later gated variants. Retrofit methods benchmarked include LoLCATs (Zhang et al., arXiv:2410.10254; Hedgehog kernel + low-rank attention transfer, 40M tokens), Liger/GLA-style (Lan et al., ~2025), QRWKV6/7 and related RadLads-style distillations (Goldstein et al.), DiJiang, ARWKV, and several Mamba-in-Llama hybrids.
- **Concurrent KV-eviction and hybrid lines** (KVpop, Dynamic Memory Sparsification, LinearKV, etc.) remain orthogonal: they learn or compose eviction policies rather than using a static sink+window mask.

## Implementation notes

1. In any standard causal attention kernel (FlashAttention, FlexAttention, or a custom Triton/CUDA mask), set the allowed key indices to the union of the first s=4 positions and the trailing window of size w. Positional encodings (RoPE, ALiBi, etc.) stay unchanged.
2. KV-cache management: allocate a fixed buffer of size s+w; never evict the sink slots; ring-buffer the remainder. Identical to the StreamingLLM reference implementation (github.com/mit-han-lab/streaming-llm).
3. Recommended starting points from the paper: w=64 or 128 for short-context parity and lowest memory; w=256–512 when needle-retrieval or multi-hop reasoning matters.
4. Evaluation harness: report both standard LM-eval short-context suites and explicit long-context probes (S-NIAH variants, BABILong, RULER) at lengths beyond the window; always include the sink-free window as a negative control.
5. Hybridization path: some linear methods already mix a local window; replacing their learned linear state with (or initializing from) the SWA mask is a zero-cost ablation before any distillation budget is spent.

## Caveats

- A pure window without sinks collapses (known failure mode).
- The title may overstate the magnitude of gains: quantitative tables show clear long-context separation but only marginal or tied short-context differences versus the strongest retrofits (QRWKV6).
- No public code was linked in the announcement; agents must re-implement the mask from the description or from the StreamingLLM codebase.
- Results are for post-hoc application to already-trained softmax models; training from scratch with the SWA mask (or with an explicit sink token) is left open.

## Primary sources

- arXiv:2608.28444 (Sliding-window beats linear attention)
- arXiv:2309.17453 (StreamingLLM)
- arXiv:2410.10254 (LoLCATs)
- arXiv:2310.06825 (Mistral)
- arXiv:2004.05150 (Longformer)
- Schlag/Irie/Schmidhuber 2021 (Linear Transformers Are Secretly Fast Weight Programmers)

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
