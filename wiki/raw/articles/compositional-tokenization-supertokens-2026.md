---
source_url: https://research.obscurelocal.chatgpt.site/
ingested: 2026-12-27
sha256: 4cd3db4cf6a3f5ac5204f36f980a7e7f05acf7c9abc4ec257fc194dec298f462
note: Factorized compositional tokenization + supertokens survey; Sensible 1.2/1.3 experimental line (ObscureLocal)
---

# Factorized Compositional Tokenization, Supertokens, and Structured Multi-Output Prediction for Efficient Local Language Models

**Report purpose.** This document surveys the design space of sequence-length reduction and structured prediction in autoregressive transformers, with emphasis on compositional/factorized tokenization. It is written for local research agents that must independently retrieve, implement, and ablate the cited methods inside frontier-scale open-source training loops. All claims are grounded in published work or the author’s public experimental notes; implementation details that are not yet released must be reconstructed from the cited sources.

## 1. Core Problem and Opportunity

Standard byte-pair encoding (BPE) and related subword tokenizers map a fixed vocabulary of atomic symbols onto successive model positions. Every prediction step therefore advances the sequence by one token, and both attention and feed-forward cost scale linearly (or quadratically) with the number of positions. A substantial fraction of those positions is occupied by high-frequency, low-entropy surface material—function words, punctuation, leading whitespace, capitalization markers, and common multi-word collocations.  

Two complementary strategies reduce the number of positions that must be predicted:

1. **Compositional / factorized tokenization.** Represent a surface span as a lexical base plus a small set of reusable modifiers (or “side-channel” factors). The base and modifiers are summed in embedding space on input and predicted in a structured order on output. A few hundred side-channel tokens can eliminate 20–30 % of positions.
2. **Superword / multi-word tokens.** Learn atomic vocabulary entries that cross whitespace boundaries (SuperBPE-style curriculum). These capture frequent phrases that function as single semantic units.

When the two ideas are combined, the model still emits a single position per “compound,” but that position is factorized into an ordered set of predictions. Correct ordering of the output heads is critical; an incorrect schedule immediately degrades bits-per-byte (bpb). Once the order is recovered, residual throughput gains of approximately 10 % remain after the extra head complexity is paid.

## 2. Background: Tokenization and Prediction Positions

Classic BPE (Sennrich et al., 2016) and its relatives (WordPiece, Unigram LM) enforce a pretokenization boundary, usually whitespace. The resulting vocabulary size \(V\) trades off compression against embedding and softmax cost. Average bytes per token for English BPE at typical vocabularies (32k–128k) lies in the 3.5–4.7 range.  

Because the transformer trunk processes one hidden state per position, any reduction in the number of positions \(N\) yields a proportional reduction in FLOPs for both attention and the position-wise MLP, provided the quality of the remaining predictions does not collapse. The relevant efficiency metric is therefore not merely characters per token but the product of (positions saved) \(\times\) (acceptable bpb degradation).

## 3. Prior and Related Work

### 3.1 Superword Tokenization

**SuperBPE** (Liu et al., 2025; arXiv:2503.13423).  
A two-stage BPE curriculum first learns ordinary subwords under whitespace pretokenization, then disables the boundary constraint so that subsequent merges can form multi-word “superwords.” At a fixed 200 k vocabulary the method encodes text with up to 33 % fewer tokens than BPE. 8 B models trained under matched compute show +4.0 % absolute average downstream improvement (including +8.2 % on MMLU) and 27 % lower inference compute. Project page: https://superbpe.github.io/.

**SupraTok** (Tănase & Pelican, 2025; arXiv:2508.11857) and related entropy-guided superword methods extend the same idea with curriculum scheduling and PMI-guided candidate selection, reporting 17–31 % compression gains relative to standard BPE.

**Reasoning supertokens** (2026; arXiv:2604.26355) apply cross-word BPE only to model-generated reasoning traces, then fine-tune the embedding layer. The resulting vocabulary compresses structural scaffolding while preserving readability.

### 3.2 Compositional / Factorized Tokenization

**CoBPE** (“More Than Words: Compositional Tokenization for Efficient Language Models,” Reif, Kaplan & Schwartz, COLM 2026; arXiv:2610.05597).  
A lexical base token is attached to a closed inventory of surface modifiers (determiners, prepositions, prefix/suffix punctuation, leading-space flag, capitalization flags). On input the compound is realized by summing the base embedding with the active modifier embeddings. On output the model first predicts the base, then predicts each modifier conditioned on the base (via a base-dependent bias or small additional head). Sequence length drops by approximately 30 %. Controlled pretraining at 780 M and 1.3 B parameters yields +1.2 to +1.3 points on a 30-task suite under matched compute, together with measurable end-to-end speed-ups. Project: https://co-bpe.github.io/.

This is the explicit inspiration cited for the Sensible line of tokenizers.

**Factorizer** (Samuel & Øvrelid, 2023; arXiv:2306.07764).  
A VQ-VAE projects each subword onto a discrete triplet of 256-way codes. The approach reduces embedding parameter count dramatically and improves morphological robustness, but does not primarily target sequence-length reduction.

### 3.3 Multi-Token / Structured Output Prediction

**Multi-token prediction (MTP)** (Gloeckle et al., 2024; arXiv:2404.19737).  
\(n\) independent output heads attached to a shared trunk predict the next \(n\) tokens in parallel. The auxiliary loss improves sample efficiency, especially for code, and yields up to \(3\times\) inference speed-up via self-speculative decoding. The architectural motif—parallel or ordered heads that factorize a joint prediction—directly generalizes to the compositional setting in which a single position must emit a base plus several modifiers.

Subsequent work has refined MTP with soft self-distillation, tensor-decomposition factorizations of the joint distribution, and sequential MTP modules (DeepSeek-V3 and later frontier models).

### 3.4 Broader Sequence Compression

- Length-MAX tokenizer (Dong & Su, 2026; arXiv:2511.20849) optimizes \(\mathrm{freq}(t)\times|t|\) and reports 14–18 % fewer tokens than BPE.
- Byte Latent Transformer (BLT) and compute-optimal tokenization studies (Limisiewicz et al., 2026) show that the optimal compression rate decreases with scale when data is measured in raw bytes.
- Latent-space merging (K-Token Merging) and dynamic token pruning (LazyLLM, Probe-and-Skip) operate after embedding and are complementary rather than substitutive.

## 4. The Sensible Experimental Line (ObscureLocal)

Public notes (December 2025–2026) describe an incremental integration of the above ideas:

- Sensible 1.2 is a constrained BPE that already treats leading spaces and decimal-digit forms as positional attributes, inspired by CoBPE.
- Supertoken candidates are folded into the compositional vocabulary, producing a “vocabulary curve” that promises elimination of ~22 % of prediction positions with only a few hundred side-channel tokens.
- Initial joint prediction of the factorized outputs collapses perplexity. Reorganization of the output heads restores performance once a correct order of operations is discovered (base first, then modifiers conditioned on the base, or an empirically determined topological order of the factors).
- Final measured operating point (Sensible 1.3): 5.282 bytes per position (33 % above a matched BPE control), +11 % throughput relative to Sensible 1.2, at a cost of ~0.02 bpb. More aggressive compression increases both the perplexity penalty and the throughput gain; the precise Pareto frontier is not yet fully mapped.

Validation bpb figures reported for nearby runs lie in the 1.39–1.40 range, consistent with the small degradation claimed.

Because the full training code and exact head-ordering schedule have not been released at the time of writing, a local agent must reconstruct them from the CoBPE paper, the MTP literature, and the qualitative description above.

## 5. Technical Implementation Sketch for Local Agents

### 5.1 Tokenizer Construction

1. Train a base BPE (or SuperBPE) vocabulary.
2. Extract a closed modifier inventory (function words, punctuation classes, whitespace/capitalization flags) following the CoBPE inventory or an automatically induced set.
3. Optionally add a small number of high-frequency superword atoms that survive a leaf-pruning filter.
4. Implement a deterministic left-to-right composition pass that attaches eligible modifiers to lexical bases, producing a stream of compound tokens. Each compound is identified by a base id plus a sparse set of modifier ids.

### 5.2 Model Interface

- **Input.** Replace the ordinary embedding lookup with  
  \[
  e = E_{\text{base}}[b] + \sum_{g} E_{\text{mod}}^{(g)}[m^{(g)}]
  \]
  where the sum is over active modifier groups. Parameter overhead is negligible (<0.1 % for ~100 English modifiers).
- **Output.** Attach one or more lightweight heads after the final trunk hidden state \(h_t\).
  - Head 0 predicts the base token (standard unembedding).
  - Subsequent heads predict each modifier group, optionally conditioned on the already-sampled base via a bias or small MLP.  
  The correct conditioning order must be discovered by ablation; the author’s notes emphasize that an arbitrary order “immediately tanks perplexity.”

### 5.3 Training Objective

The primary next-position loss is applied to the base. Auxiliary cross-entropy terms on the modifiers (possibly weighted) are added. Multi-token-prediction style parallel heads can be used if several future compounds are to be predicted simultaneously. Bits-per-byte is computed on the reconstructed surface text, not on the factorized token stream, so that comparisons with BPE remain fair.

### 5.4 Evaluation Metrics

- Positions saved / relative sequence length versus BPE control.
- Validation bpb (bits or bytes per raw byte of text).
- Throughput (tokens or bytes per second) under realistic batch sizes.
- Downstream task suite under matched training FLOPs (the CoBPE and SuperBPE protocol).

## 6. Open Questions and Frontier Directions

- Optimal topological order of factorized heads as a function of modifier inventory size.
- Interaction with speculative decoding / MTP: can the side-channel predictions themselves serve as draft tokens?
- Multilingual generalization of the modifier inventory.
- Scaling behavior: does the relative gain in bytes-per-position remain constant or diminish at 7 B–70 B scale?
- Joint optimization of the SuperBPE curriculum and the CoBPE-style modifier attachment.

## 7. Exhaustive Reference List (with retrieval links)

1. Sennrich, R., Haddow, B., & Birch, A. (2016). Neural Machine Translation of Rare Words with Subword Units. ACL. https://aclanthology.org/P16-1162/
2. Liu, A., Hayase, J., Hofmann, V., Oh, S., Smith, N. A., & Choi, Y. (2025). SuperBPE: Space Travel for Language Models. arXiv:2503.13423. https://arxiv.org/abs/2503.13423 | https://superbpe.github.io/
3. Reif, Y., Kaplan, G., & Schwartz, R. (2026). More Than Words: Compositional Tokenization for Efficient Language Models. COLM 2026. arXiv:2610.05597. https://arxiv.org/abs/2610.05597 | https://co-bpe.github.io/
4. Samuel, D., & Øvrelid, L. (2023). Tokenization with Factorized Subword Encoding. arXiv:2306.07764. https://arxiv.org/abs/2306.07764
5. Gloeckle, F., Youbi Idrissi, B., Rozière, B., Lopez-Paz, D., & Synnaeve, G. (2024). Better & Faster Large Language Models via Multi-token Prediction. ICML. arXiv:2404.19737. https://arxiv.org/abs/2404.19737
6. Tănase, A.-V., & Pelican, E. (2025). SupraTok: Cross-Boundary Tokenization for Enhanced Language Model Performance. arXiv:2508.11857. https://arxiv.org/abs/2508.11857
7. Dong, D., & Su, W. (2026). Length-MAX Tokenizer for Language Models. arXiv:2511.20849. https://arxiv.org/abs/2511.20849
8. Limisiewicz, T., et al. (2026). Compute Optimal Tokenization. arXiv:2605.01188. https://arxiv.org/abs/2605.01188
9. Entropy-guided reasoning supertokens (2026). arXiv:2604.26355. https://arxiv.org/abs/2604.26355
10. ObscureLocal public experimental notes on Sensible 1.2 / 1.3 (December 2026). https://research.obscurelocal.chatgpt.site/ (and associated X posts describing the 22 % position reduction and subsequent head reorganization).

Local agents are expected to fetch the PDFs, reproduce the CoBPE composition pass and the SuperBPE curriculum, and systematically ablate head ordering and modifier inventories against a pure BPE baseline. The combination of compositional factorization with superword atoms constitutes a concrete, currently underexplored route to higher bytes-per-position and measurable throughput gains for fully local training runs.
