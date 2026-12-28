---
title: Fast Weight Programmer Historical Lineage
created: 2026-10-06
updated: 2026-12-28
type: concept
tags: [fast-weight, delta-rule, outer-product, associative-memory, linear-attention, schmidhuber, history]
sources: [raw/articles/fast-weight-programmers-and-linear-transformers.md]
confidence: high
state: draft
---

# Fast Weight Programmer Historical Lineage

Fast weight controllers have a continuous lineage from 1981 to the present. The 2020–2024 linear attention papers are not a new invention; they are a re-expression of Schmidhuber's 1991 ULTRA mechanism in modern deep-learning notation.

## Timeline

| Year | Work | Contribution |
|---|---|---|
| 1981 | von der Malsburg, **dynamic links** | Fast synapses for temporary binding; no learned controller |
| 1982 | Hopfield | Outer-product associative memory; same write algebra |
| 1982 | Feldman | Dynamic binding via fast weights |
| 1987 | Hinton & Plaut, "Using Fast Weights to Deblur Old Memories" | Slow plastic + fast elastic weights; temporary storage, no programmer |
| 1991-03-26 | Schmidhuber, tech report **FKI-147-91** | Slow net programs fast weights by outer products of self-generated FROM/TO patterns. This is **ULTRA**. |
| 1992 | Schmidhuber, *Neural Computation* 4(1):131–139 | Journal version of the 1991 report. Formalizes the delta-rule update. |
| 1993 | Schmidhuber | Recurrent extension: "Internal spotlights of attention"; interference discussion |
| 2020 | Katharopoulos et al., ICML | Linear attention as an RNN; kernel feature map; \(O(N)\) recurrence |
| 2020–21 | Choromanski et al., **Performers** | Random-feature approximation of softmax; different goal |
| 2021 | Schlag, Irie, Schmidhuber, ICML | Formal equivalence to 1991 FWP; delta-rule update; DPFP kernel |
| 2021 | Irie et al. | Recurrence in both slow and fast nets |
| 2023 | Sun et al., **RetNet** | Retention (gated linear) as a parallelizable recurrence |
| 2023–24 | Yang et al., **GLA** | Data-dependent gate + hardware-aware chunk scan |
| 2024 | Yang et al., **DeltaNet** | Parallel training of the delta rule via Householder products |
| 2024–25 | Gated DeltaNet and hybrids | Decay plus delta rule; often 3:1 or 6:1 with a softmax layer |
| 2025 | Irie & Gershman, TMLR | **Primer** on fast weight programmers and linear transformers |

## Schmidhuber's ULTRA (1991)

The 1991 technical report FKI-147-91 ("Unnormalized Linear Transformer") is the origin point. Schmidhuber's slow network emits FROM and TO vectors (key and value). The fast weight matrix is updated by the outer product:

\[
W_t = W_{t-1} + \mathrm{TO}_t \cdot \mathrm{FROM}_t^\top
\]

This is the same algebra as Hopfield's outer-product memory, but with a *learned controller* (the slow net) that generates the FROM/TO pairs conditionally on the current input. The 1992 journal paper adds the delta-rule form:

\[
W_t = W_{t-1} + \beta_t (\mathrm{target}_t - W_{t-1} \mathrm{FROM}_t) \mathrm{FROM}_t^\top
\]

where \(\beta_t\) is a step-size parameter. This is Widrow–Hoff with an outer-product write, applied to a fast associative memory.

### "Schmidhubered"

"Schmidhubered" is AI community slang for when Schmidhuber's foundational 1990s work is highlighted as preceding popular concepts. The term refers to moments when:

- Schmidhuber's 1991 ULTRA is shown to be equivalent to the 2020 linear attention mechanism
- His fast weight controllers (FWPs) using FROM/TO (key/value) pairs predate the 2017 Transformer by 24 years
- His early attention mechanisms scale linearly while standard Transformers scale quadratically

The term captures the ongoing debate on AI historical precedence and the pattern of ideas being independently rediscovered across decades.

## Key Papers and Links

- **Schmidhuber 1992, Neural Computation:** https://direct.mit.edu/neco/article/4/1/131/5620/Learning-to-Control-Fast-Weight-Memories-An
- **Schmidhuber ULTRA summary:** https://people.idsia.ch/~juergen/1991-unnormalized-linear-transformer.html
- **Hinton & Plaut 1987:** https://ni.cmu.edu/~plaut/papers/abstracts/HintonPlaut87CogSciConf.fastWeights.html
- **Katharopoulos et al. 2020, arXiv:2006.16236:** https://arxiv.org/abs/2006.16236
- **Schlag, Irie, Schmidhuber 2021, arXiv:2102.11174:** https://arxiv.org/abs/2102.11174
- **Reference code (Schlag et al.):** https://github.com/ischlag/fast-weight-transformers
- **Irie et al. 2021, recurrent FWP, arXiv:2106.06295:** https://arxiv.org/abs/2106.06295
- **Yang et al., GLA, arXiv:2312.06635:** https://arxiv.org/abs/2312.06635
- **Yang et al., DeltaNet, arXiv:2406.06484:** https://arxiv.org/abs/2406.06484
- **Irie & Gershman 2025 primer, arXiv:2508.08435:** https://arxiv.org/abs/2508.08435
- **Widrow & Hoff 1960 delta rule:** the error-correcting instruction cited by Schlag et al. 2021

## The Equivalence

Causal linear attention with kernel \(\kappa(a,b)=\phi(a)^\top\phi(b)\) is exactly the FWP recurrence:

- **Parallel training** computes the same sum by associativity (one big matrix multiply over the sequence axis).
- **Inference** keeps only \(W\) (constant memory, \(O(d^2)\) state).
- **The feature map** \(\phi\) (elu+1, ReLU, DPFP) is the bridge between the two formalisms.

This is not an analogy. It is the same recurrence expressed in two notations. The 2020 linear attention papers are a re-expression of Schmidhuber's 1991 mechanism.

## Offline Code Excerpt — Reference FWP Implementation (verbatim)

Verbatim excerpt from [`ischlag/fast-weight-transformers`](https://github.com/ischlag/fast-weight-transformers) — `synthetic/linearAttention.py` @ `main`, fetched 2026-12-28.
Schlag et al.'s own reference code: the prefix-sum linear-attention forward with elu+1 / tanh / FAVOR / DPFP feature-map variants — the concrete `phi` bridge described in The Equivalence above.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
    def forward(self, x, q):
        key_indecies = x[:, 0, :]
        value_indecies = x[:, 1, :]
        bs, sl = value_indecies.shape
        d, e = self.d, self.e
        check(value_indecies, [bs, sl])
        check(key_indecies, [bs, sl])
        check(q, [bs, 1])

        # embed words and keys and concatenate them
        with torch.no_grad():
            v_emb = self.embeddingV(value_indecies - self.n_values)
            check(v_emb, [bs, sl, self.n_values])

        k_emb = self.embeddingK(key_indecies)
        check(k_emb, [bs, sl, e])

        x = torch.cat([v_emb, k_emb], dim=-1)
        check(x, [bs, sl, e + self.n_values])

        # embed the query
        q = self.embeddingK(q)
        check(q, [bs, 1, e])

        # compute k,v for each pos in parallel
        K = self.W_k(x)
        V = v_emb
        check(K, [bs, sl, d])
        check(V, [bs, sl, self.n_values])

        # compute optional variables
        betas = self.W_b(x)
        F = self.W_f(x)
        check(betas, [bs, sl, 1])
        check(F, [bs, sl, d])

        # compute Q from q
        Q = self.W_q(q)
        check(Q, [bs, 1, d])
        
        # ===== Linear Attentions =====
        if self.attention_type == 'linear':
            K = elu(K, alpha=1.) + 1.
            Q = elu(Q, alpha=1.) + 1.
            check(K, [bs, sl, d])
            check(Q, [bs, 1, d])

        elif self.attention_type == 'tanh':
            K = tanh(K)
            Q = tanh(Q)
            check(K, [bs, sl, d])
            check(Q, [bs, 1, d])

        elif self.attention_type == 'favor':
            m = self.arg
            # Omega: generate random projection matrix
            Omega = orthogonal_random_matrix_(d, m, x.device)
            check(Omega, [d, m])

            K = prime(K, Omega)
            Q = prime(Q, Omega)
            check(K, [bs, sl, m*2])
            check(Q, [bs, 1, m*2])

        elif self.attention_type == 'dpfp':
            check(K, [bs, sl, d])
            check(Q, [bs, 1, d])
            nu = self.arg
            r = lambda x: relu(x)  # relu or exp

            def dpfp(x, nu):
```

## Related Pages

- [[fast-weight-programmers-and-linear-transformers]] — implementation guide and update rules
- [[linear-attention]] — the broader linear attention family in this wiki
- [[linear-attention-block]] — V2Model's gated linear attention block
- [[vectorized-linear-attention]] — V1's vectorized version
- [[sliding-window-attention]] — SWA as a complementary pattern
- [[kronlstm-kronecker-delta-rule]] — KronLSTM: scalar-association delta rule with bounded memory (added 2026-12-28)
