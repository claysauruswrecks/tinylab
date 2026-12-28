---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 750e1bdbcac4a4d8cae583b063432572548db2cbc001dda8f5cfc217b8bcfd17
---
# Linear Mode Connectivity Knowledge Base
**Source thread:** Rohan Anil (`@_arohan_`) — 2026-09-28  
**Purpose:** Exhaustive ingest document for Hermes LLM-wiki skill / implementation notes  
**Generated:** 2026-09-28

---

## 1. Primary X sources

### 1.1 Current post (2026)
- **Author:** Rohan Anil — `@_arohan_`  
  Bio: co-founder, board @coreauto — continuing to aspire to understand deep learning  
- **Post ID:** `2104579118281179178`  
- **URL:** https://x.com/_arohan_/status/2104579118281179178  
- **Time:** Mon, 28 Sep 2026 14:28:57 GMT  
- **Engagement (at fetch):** 84 likes, 3 reposts, 1 quote, 6 replies, 89 bookmarks, ~12.3k views  
- **Text:**
  > Linear mode connectivity is one of the most underrated feature of training neural networks. I remembered this 4 year old post, and how it appears.

Quotes his own 2022 post.

### 1.2 Quoted 2022 post
- **Post ID:** `1571907012333801472`  
- **URL:** https://x.com/_arohan_/status/1571907012333801472  
- **Time:** Mon, 19 Sep 2022 17:00:11 GMT  
- **Text:**
  > Incredible! Found linear mode connectivity on test loss (right) not on train !  
  > My mind is blown -- this is huge !?  
  > Updates (@stanislavfort's colab)  
  > + With DistributedShampoo(~0 train loss 🚀)  
  > train/test loss=0.0002/0.314 vs (0.350/0.333)  
  > train/test accuracy=0.999/0.982

**Media (Git Re-Basin MLP-on-MNIST interpolations):**

Train plot  
https://pbs.twimg.com/media/FdCH_r_aUAEqaFJ.png  
Title: `Train: Git Re-Basin (MLP on MNIST)`  
`The permuted model 2 is no linearly connected.`  
Three panels of loss vs interpolation coefficient α ∈ [0,1]:
- `(Model 2 + perm) → Model 1` — nearly flat, tiny bump ~0.02
- `Model 2 → (Model 2 + perm)` — large mid-path hill ~0.6
- `Model 1 → Model 2` — large mid-path hill ~0.6

Test plot  
https://pbs.twimg.com/media/FdCIBxlaAAEU0Ly.png  
Title: `Test: Git Re-Basin (MLP on MNIST)`  
`The permuted model 2 is linearly connected.`  
Same three panels on **test** loss:
- `(Model 2 + perm) → Model 1` — U-shaped but low (~0.20–0.30), no sharp barrier
- Other two paths still show mid-path hills, but the aligned pair is the striking result

**Numerical update in the 2022 post:** Distributed Shampoo run reaches train/test loss `0.0002 / 0.314` and acc `0.999 / 0.982`, versus a baseline `0.350 / 0.333`.

### 1.3 Follow-up by Rohan in the same 2026 thread
https://x.com/_arohan_/status/2104590066870083706  
> Manfred talked about how this even more crazy if you think. We both speak different languages and both need to learn a single language to communicate, its wild the language gets fixed after some steps of sgd. you can do lot of things after (branch train merge etc)

“Manfred” = Manfred K. Warmuth (`@manfred_warmuth`), classic online-learning / multiplicative-weights researcher; Rohan has referenced him in other posts.

---

## 2. All comments / replies (conversation_id `2104579118281179178`)

| Author | ID / URL | Insight |
|---|---|---|
| Saksham Jain `@sakshjn` | 2104584183708577957 | Re-basin plot still shocking: one permutation drops a 0.6 loss hill to ~0.02 |
| Dimitris Papailiopoulos `@DimitrisPapail` | 2104589663998484978 | Points to Frankle et al. using LMC to argue quality of lottery-ticket sparse nets: https://arxiv.org/abs/1912.05671 |
| Dan Roy `@roydanroy` | 2104603539465011240 | First LMC observation (before the name) by `@_vaishnavh` (Vaishnavh Nagarajan) **on test loss when swapping training data**. Frankle/Dziugaite et al. 2019 defined LMC on train, but they also observed it on test. “Lots of cool work since then.” |
| Max Zimmer `@maxzimmerberlin` | 2104643182554415543 | Benzing et al. showed applying the *post-hoc* permutation **to the initialization** already boosts performance a lot. Also used mode connectivity for pruning/sparsity: https://arxiv.org/abs/2306.16788. Attached figure from Benzing et al. |
| Johannes Oswald `@oswaldjoh` | 2104677181968499100 | Links Benzing paper for completeness: https://arxiv.org/pdf/2209.07509 — “when he showed the lab these results, we were indeed pretty much blown away :)” |
| Superior `@andreysuperior` | 2104581299155411129 | “Four years later and it still holds up as a quiet win for linear mode connectivity.” |

Zimmer image (Benzing Fig. 1):  
https://pbs.twimg.com/media/HTUxcNOXkAAaBDS.jpg  
Shows two procedures:
1. Train two nets independently → match activations → get permutation π* → average trained weights (barrier vanishes after perm).
2. Apply the **same** π* to the *untrained* initializations and average → already above-chance test accuracy on Fashion-MNIST fully-connected nets. Heatmaps of the 2-D plane spanned by θ₁, θ₂, π(θ).

---

## 3. Concept definition (for wiki page)

**Mode connectivity:** two independently trained solutions (modes) can be joined by a continuous path in parameter space along which loss / error stays low.

**Linear mode connectivity (LMC):** that path can be the straight line
\[
\theta(\alpha) = (1-\alpha)\,\theta_A + \alpha\,\theta_B, \quad \alpha\in[0,1]
\]
with no substantial barrier (train or test loss/error).

**LMC modulo permutation / re-basin:** independently trained nets are *not* linearly connected in the raw parameter basis, but become connected after a neuron-wise permutation that aligns hidden units (permutation symmetry of MLPs/CNNs). This is the Git Re-Basin / Entezari hypothesis.

**Why the 2022 Anil observation was surprising:** LMC appeared on **test** loss after permutation, *not* on train loss. Most later formalizations measured train loss. Roy notes the earliest observation was already on test.

**Stability-to-SGD-noise interpretation (Frankle et al.):** after a short shared prefix of training, two runs that differ only in data order / augmentation land in the *same linearly connected basin*. From that point the outcome of optimization is essentially determined.

**Language metaphor (Warmuth via Anil):** two random initializations speak different “coordinate languages.” After a few SGD steps the hidden-unit basis gets fixed; later you can branch, continue training, and merge.

---

## 4. Historical timeline (compact)

| Year | Who | What |
|---|---|---|
| 2015 | Goodfellow et al. | Linear interpolation *init → trained* is often monotonic on MNIST |
| 2018 | Garipov / Draxler / Fort | Nonlinear (piecewise-linear) mode connectivity between independently trained nets |
| 2019 | Nagarajan & Kolter (`@_vaishnavh`) | First linear connecting paths; Roy says specifically test-loss LMC after swapping training data, MNIST, same init |
| 2019–2020 | Frankle, Dziugaite, Roy, Carbin | Name “linear mode connectivity”; tie to lottery tickets / IMP; stability to SGD noise appears early in training. ICML 2020. arXiv:1912.05671 |
| 2021 | Entezari, Sedghi, Saukh, Neyshabur | Conjecture: accounting for permutation invariance, SGD solutions lie in one basin |
| 2022-09 | Ainsworth, Hayase, Srinivasa | Git Re-Basin: algorithms to find the aligning permutation; zero-barrier LMC for ResNets on CIFAR-10. arXiv:2209.04836 |
| 2022-09 | Stanislav Fort | Colab replications; effect highly sensitive to optimizer and learning rate. Anil’s plots come from this line of work. https://github.com/stanislavfort/dissect-git-re-basin |
| 2022-09 | Benzing, Schug, Meier, von Oswald, et al. | Permutation found *after training* already works at init; averaged aligned random inits beat chance. arXiv:2209.07509 |
| 2022-09-19 | Rohan Anil | LMC on **test** not train for MLP-MNIST + Git Re-Basin; Distributed Shampoo almost zeros train loss |
| 2023 | Zimmer, Spiegel, Pokutta | Sparse Model Soups — pruning + averaging using connectivity ideas. arXiv:2306.16788 |
| 2023–2026 | Many | Theory via optimal transport (Ferbach et al. arXiv:2310.19103), layerwise feature connectivity, strong vs weak LMC-mod-P, NLP clusters that correspond to different generalization strategies, etc. |

---

## 5. Key papers (abstracts + why they matter + links)

### 5.1 Linear Mode Connectivity and the Lottery Ticket Hypothesis
- Frankle, Dziugaite, Roy, Carbin  
- arXiv: https://arxiv.org/abs/1912.05671  
- HTML: https://ar5iv.labs.arxiv.org/html/1912.05671  
- ICML 2020  
- **Claim:** Vision models become stable to SGD noise early. IMP lottery tickets only match dense accuracy once the sparse mask is itself stable (LMC across SGD seeds). Stability at init only on small problems (MNIST); on ImageNet it appears after a short rewind point.
- **Wiki use:** Canonical definition of LMC; operational test = linear interpolation barrier after two independent SGD noise samples.

### 5.2 Git Re-Basin: Merging Models modulo Permutation Symmetries
- Ainsworth, Hayase, Srinivasa  
- arXiv: https://arxiv.org/abs/2209.04836  
- **Claim:** After aligning hidden units (weight matching / activation matching / STE), independently trained models often share one approximately convex basin. First zero-barrier LMC between independently trained ResNets on CIFAR-10. Algorithms enable weight-space merging (federated / disjoint-data positive-sum merge).
- **Caveat (Fort + later work):** success depends on LR, optimizer, width, architecture. Not universal.

### 5.3 Random initialisations performing above chance and how to find them
- Benzing, Schug, Meier, von Oswald, Akram, Zucchet, Aitchison, Steger  
- arXiv: https://arxiv.org/abs/2209.07509  
- PDF: https://arxiv.org/pdf/2209.07509  
- **Claim:** The permutation that aligns two *trained* nets, applied to their *random initializations*, yields an average that already performs above chance (FC nets, Fashion-MNIST). Evidence that the “same valley” exists extremely early. Weaker / fails for CNNs especially at large LR.
- **Wiki use:** Strongest “language is fixed early” empirical result cited in the 2026 thread.

### 5.4 Sparse Model Soups: A Recipe for Improved Pruning via Model Averaging
- Zimmer, Spiegel, Pokutta  
- arXiv: https://arxiv.org/abs/2306.16788  
- ICLR 2024  
- **Claim:** Average sparse models that sit in a connected region; better Pareto frontier than single pruned models.

### 5.5 The role of permutation invariance in LMC
- Entezari, Sedghi, Saukh, Neyshabur  
- ICLR 2022 — https://openreview.net/forum?id=dNigytemkL  
- The conjecture Git Re-Basin operationalizes.

### 5.6 Proving LMC via Optimal Transport
- Ferbach, Goujaud, Gidel, Dieuleveut  
- arXiv: https://arxiv.org/abs/2310.19103  
- AISTATS 2024  
- Theory: wide two-layer nets trained with SGD are linearly connected w.h.p.; width bounds for deeper nets via Wasserstein convergence of neuron measures.

### 5.7 Linear Connectivity Reveals Generalization Strategies
- Juneja, Bansal, Cho, Sedoc, Saphra  
- arXiv: https://arxiv.org/abs/2205.12411  
- ICLR 2023  
- **Important caveat for wiki:** In NLP finetuning, LMC is *not* universal. Distinct linearly-connected clusters correspond to different generalization strategies (bag-of-words vs syntactic heuristics on MNLI). Connectivity can index *which basin / which algorithm* the model found.

### 5.8 Nagarajan & Kolter (priority claim)
Roy’s attribution: first LMC-style observation on **test loss + data swap**.  
Standard citation in later papers: Nagarajan & Kolter 2019, often via
- “Uniform convergence may be unable to explain generalization in deep learning,” NeurIPS 2019  
  https://papers.nips.cc/paper/2019/hash/ — search title  
Related interpolation work also traces to Goodfellow 2015.

Treat Roy’s first-person recollection as primary for “test-loss + data-swap” priority; published trail is slightly fuzzier.

### 5.9 Distributed Shampoo (optimizer used in Anil 2022 update)
- Anil, Gupta, Koren, Regan, Singer  
- arXiv: https://arxiv.org/abs/2002.09018  
- Code lineage: https://github.com/google-research/google-research/tree/master/scalable_shampoo  
- Second-order / full-matrix Adagrad-style preconditioner. In the 2022 tweet it drives train loss to ~0.0002 while test loss stays ~0.314 — i.e. interpolation experiments are in the interpolating / overfit-train regime.

### 5.10 Fort replication / sensitivity
- Repo: https://github.com/stanislavfort/dissect-git-re-basin  
- MNIST MLP Colab + ResNet-CIFAR Colab  
- Fort could **not** always reproduce zero-barrier LMC from the authors’ own code. SGD needs sufficiently *high* LR on MLP-MNIST; Adam needs sufficiently *low* LR. Anil’s 2022 plots are updates on these Colabs.

---

## 6. What the comments add (synthesis for wiki “Reception” section)

1. **Priority correction.** Test-loss LMC is older than the 2022 tweet and older than the Frankle naming paper.
2. **Lottery-ticket mechanism.** LMC is not just a landscape curiosity; it is the stability condition under which a sparse mask is a “winning ticket.”
3. **Permutation is doing almost all the work.** Raw interpolation has a ~0.6 barrier; one matching permutation collapses it. That is the re-basin claim in one picture.
4. **The alignment exists before training finishes — possibly at init** (Benzing). Averaging two *permuted random* FC nets already beats chance. This is the sharpest version of Warmuth/Anil’s “language gets fixed early” story.
5. **Downstream uses already exist:** model soups, sparse soups, federated merging, branch-train-merge, pruning.
6. **It still feels underrated in 2026.** Multiple senior researchers (Roy, Papailiopoulos, Oswald, Zimmer) treat the phenomenon as live, not settled.

---

## 7. Implementation notes (for an agent that will code or wiki-expand)

### 7.1 Minimal LMC probe
1. Train two models A, B (same arch, different seed / data order).
2. Optionally compute permutation π aligning B to A:
   - activation matching (Hungarian on pairwise activation correlations)
   - weight matching (layer-wise linear assignment on incoming/outgoing weights) — Git Re-Basin
3. Evaluate
   \[
   L(\alpha)=\mathcal{L}\big((1-\alpha)\theta_A + \alpha\,\pi(\theta_B)\big)
   \]
   on train **and** test for α = 0, 0.1, …, 1.
4. Barrier height ≈ max_α L(α) − max(L(0), L(1)). LMC ≈ barrier ≈ 0.

### 7.2 Gotchas the thread + literature insist on
- Report **train and test** separately (Anil’s whole point).
- Optimizer and LR change the answer (Fort).
- Width helps; CNNs/ResNets harder than MLPs; NLP finetunes can form multiple basins.
- Permutation must be applied consistently across layers (incoming + outgoing).
- Batch-norm / activation scale shifts need REPAIR-style renormalization after interpolation or merge.
- “Strong” vs “weak” LMC-mod-P: one global permutation that simultaneously aligns a whole set of models vs a pairwise permutation. Most empirics are weak/pairwise.

### 7.3 Suggested wiki page outline
```
Linear mode connectivity
├── Definition (linear path, barrier)
├── Mode connectivity (nonlinear) vs LMC vs LMC-mod-P
├── History
├── Empirical picture
│   ├── MLP / MNIST (Anil 2022 plots)
│   ├── ResNet / CIFAR (Git Re-Basin)
│   ├── Init already aligned (Benzing)
│   └── Failures (NLP clusters, low-LR, CNNs)
├── Theory (OT / permutation symmetry / NTK)
├── Applications
│   ├── Lottery tickets / IMP rewind
│   ├── Model merging / soups / federated
│   └── Pruning (sparse soups)
└── Open problems
```

---

## 8. Exhaustive reflink list

### X
- https://x.com/_arohan_/status/2104579118281179178
- https://x.com/_arohan_/status/1571907012333801472
- https://x.com/_arohan_/status/2104590066870083706
- https://x.com/DimitrisPapail/status/2104589663998484978
- https://x.com/roydanroy/status/2104603539465011240
- https://x.com/sakshjn/status/2104584183708577957
- https://x.com/maxzimmerberlin/status/2104643182554415543
- https://x.com/oswaldjoh/status/2104677181968499100
- https://x.com/andreysuperior/status/2104581299155411129
- Fort 2022 Git Re-Basin thread: https://x.com/stanislavfort/status/1570771158106275841

### Media
- Train interpolation: https://pbs.twimg.com/media/FdCH_r_aUAEqaFJ.png
- Test interpolation: https://pbs.twimg.com/media/FdCIBxlaAAEU0Ly.png
- Benzing figure (Zimmer reply): https://pbs.twimg.com/media/HTUxcNOXkAAaBDS.jpg

### Papers
- https://arxiv.org/abs/1912.05671 — LMC + Lottery Ticket
- https://ar5iv.labs.arxiv.org/html/1912.05671
- https://arxiv.org/abs/2209.04836 — Git Re-Basin
- https://arxiv.org/abs/2209.07509 — Benzing et al. random inits above chance
- https://arxiv.org/pdf/2209.07509
- https://arxiv.org/abs/2306.16788 — Sparse Model Soups
- https://arxiv.org/abs/2310.19103 — LMC via optimal transport
- https://arxiv.org/abs/2205.12411 — Linear connectivity reveals generalization strategies
- https://arxiv.org/abs/2002.09018 — Scalable / Distributed Shampoo
- https://openreview.net/forum?id=dNigytemkL — Entezari et al. permutation invariance
- https://arxiv.org/abs/2402.05966 — Rethinking model re-basin and LMC
- https://arxiv.org/abs/2307.08286 — Layerwise Linear Feature Connectivity
- https://arxiv.org/abs/2402.04051 — Analysis of LMC via permutation-based weight matching
- https://arxiv.org/abs/2404.06498 — Simultaneous linear connectivity modulo permutation (Sharma, Kwok, Denton, Roy, Rolnick, Dziugaite)

### Code / replication
- https://github.com/stanislavfort/dissect-git-re-basin
- https://github.com/samuela/git-re-basin (original Git Re-Basin code)
- https://colab.research.google.com/github/stanislavfort/dissect-git-re-basin/blob/master/git_rebasin_Stan_ResNet_CIFAR10.ipynb
- https://github.com/google-research/google-research/tree/master/scalable_shampoo

### People (for entity linking)
- Rohan Anil — `@_arohan_` — Distributed Shampoo co-author, CoreAuto
- Jonathan Frankle — `@jefrankle`
- Gintare Karolina Dziugaite
- Daniel M. Roy — `@roydanroy`
- Vaishnavh Nagarajan — `@_vaishnavh`
- Stanislav Fort — `@stanislavfort`
- Frederik Benzing
- Johannes von Oswald — `@oswaldjoh`
- Max Zimmer — `@maxzimmerberlin`
- Dimitris Papailiopoulos — `@DimitrisPapail`
- Manfred K. Warmuth — `@manfred_warmuth`
- Samuel Ainsworth, Jonathan Hayase, Siddhartha Srinivasa — Git Re-Basin

---

## 9. One-paragraph canonical summary (for wiki lead)

Linear mode connectivity is the empirical fact that two neural nets trained with different SGD noise often can be joined by a straight line in weight space with little or no rise in loss—especially after a permutation that aligns hidden units. Rohan Anil’s 2022 MLP-MNIST Git Re-Basin plots made the phenomenon vivid by showing connectivity on **test** loss (not train) and near-zero train loss under Distributed Shampoo. Comments on his 2026 reminder place the observation in a longer arc: Nagarajan’s earlier test-loss result, Frankle et al.’s use of LMC as the stability condition for lottery tickets, Entezari/Ainsworth re-basin algorithms, and Benzing et al.’s finding that the same permutation already helps at initialization. The practical upshot is that after a short period of SGD the network’s hidden-unit “language” is largely fixed, which is why branch-train-merge, model soups, and sparse averaging work at all—and why the phenomenon is still described as underrated in 2026.
## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
