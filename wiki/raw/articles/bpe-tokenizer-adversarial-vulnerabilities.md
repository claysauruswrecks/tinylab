---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 04ac566b5e4a218c19978fe70e6d943ffe7b69295ee8ccfd988709f3f3ef5e93
---
I'll run a broad literature sweep across arXiv and related venues for linear mode connectivity, re-basin/permutation alignment, and adjacent mode-connectivity work, then compile an exhaustive second report.# Linear Mode Connectivity — Academic Literature Report
**Companion ingest for Hermes LLM-wiki skill**  
**Scope:** arXiv + major ML venues, 2015–2026  
**Relation to previous report:** that document covered the Anil 2022/2026 X thread. This one is the full paper graph.

---

## 0. Taxonomy (use these terms consistently)

| Term | Meaning |
|---|---|
| **Mode connectivity (MC)** | A *curve* (usually piecewise-linear or Bézier) of low train/test loss between two trained solutions. Garipov et al. 2018; Draxler et al. 2018. |
| **Linear mode connectivity (LMC)** | The curve can be the *straight line* \(\theta(\alpha)=(1-\alpha)\theta_A+\alpha\theta_B\). Barrier \(\approx 0\). Frankle et al. 2020. |
| **LMC modulo permutation / re-basin** | LMC after a function-preserving neuron permutation \(\pi\). Entezari et al. 2021; Ainsworth et al. 2022. |
| **Spawning LMC** | Two runs share an early training prefix, then fork. Often linear *without* permutation. |
| **Weak vs strong LMC-mod-P** | Weak: a *pairwise* permutation exists for every pair. Strong: *one* permutation per network simultaneously aligns it to the whole set. Sharma et al. 2024. |
| **Layerwise LMC / LLFC** | Barriers vanish layer-by-layer, or features interpolate linearly when weights do. Adilova et al. 2023; Zhou et al. 2023. |
| **Barrier** | \(B(\theta_A,\theta_B)=\sup_{\alpha\in[0,1]}\big[L(\theta(\alpha))-((1-\alpha)L(\theta_A)+\alpha L(\theta_B))\big]\). LMC \(\iff B\approx 0\). |

Two methods produce LMC in practice:
1. **Spawn** from a shared checkpoint.
2. **Permute / match** independently trained nets (weight matching, activation matching, Sinkhorn, STE).

---

## 1. Foundational lineage

### 1.1 Interpolation before “mode connectivity”
- **Goodfellow, Vinyals, Saxe 2015** — *Qualitatively characterizing neural network optimization problems*  
  https://arxiv.org/abs/1412.6544  
  Linear path *initialization → trained* is often monotonic on MNIST. Not LMC (not mode-to-mode), but the interpolation probe starts here.

### 1.2 Nonlinear mode connectivity (2018)
- **Garipov, Izmailov, Podoprikhin, Vetrov, Wilson — NeurIPS 2018**  
  *Loss Surfaces, Mode Connectivity, and Fast Ensembling of DNNs*  
  https://arxiv.org/abs/1802.10026  
  Code: https://github.com/timgaripov/dnn-mode-connectivity  
  Optima connected by simple curves (polygonal chain with one bend). Introduces Fast Geometric Ensembling (FGE).

- **Draxler, Veschgini, Salmhofer, Hamprecht — ICML 2018**  
  *Essentially No Barriers in Neural Network Energy Landscape*  
  https://arxiv.org/abs/1803.00885  
  Independent discovery: auto-NEB finds almost barrier-free paths. “Energy landscape is not a collection of isolated wells.”

- **Gotmare, Keskar, Xiong, Socher 2018**  
  *Using Mode Connectivity for Loss Landscape Analysis*  
  https://arxiv.org/abs/1806.06977  
  Stress-tests curve finding across different training recipes.

### 1.3 Linear mode connectivity named (2019–2020)
- **Nagarajan & Kolter 2019** — commonly cited as first *linear* connecting paths on MNIST from the same init.  
  Roy’s first-person note (Anil thread): observation was on **test loss after swapping training data**.  
  Related paper often cited alongside: *Uniform convergence may be unable to explain generalization*, NeurIPS 2019.

- **Frankle, Dziugaite, Roy, Carbin — ICML 2020**  
  *Linear Mode Connectivity and the Lottery Ticket Hypothesis*  
  https://arxiv.org/abs/1912.05671  
  **Canonical LMC paper.** Vision models become stable to SGD noise (data order, aug) *early*. From then on, two noise samples land in one linearly connected region. IMP lottery tickets only match dense accuracy once the sparse mask itself is LMC-stable. Stability-at-init only on small problems; ImageNet needs a rewind point.

- **Neyshabur, Sedghi, Zhang — NeurIPS 2020**  
  *What is being transferred in transfer learning?*  
  https://arxiv.org/abs/2008.11687  
  Finetunes from the *same pretrained checkpoint* stay in one basin and are linearly connected; from-scratch runs are not. LMC as a signature of transfer.

- **Fort, Dziugaite, Paul, Kharaghani, Roy, Ganguli 2020**  
  *Deep learning versus kernel learning: loss landscape geometry and NTK evolution*  
  https://arxiv.org/abs/2012.04115  
  Ties LMC onset to departure from NTK / linearized regime.

### 1.4 Theoretical ancestors of connectivity
- Freeman & Bruna 2016 — topology of half-rectified nets  
- Venturi, Bandeira, Bruna; Nguyen 2019/2021 — connectedness of sublevel sets in overparametrized nets  
- Kuditipudi et al. 2019 — dropout stability \(\Rightarrow\) mode connectivity  
- Shevchenko & Mondelli 2020 — mean-field / width \(\Rightarrow\) dropout stability \(\Rightarrow\) MC  

These prove *some path* exists; they do not prove the path is linear.

---

## 2. The permutation / single-basin era (2021–2023)

### 2.1 The conjecture
- **Entezari, Sedghi, Saukh, Neyshabur — ICLR 2022**  
  *The Role of Permutation Invariance in Linear Mode Connectivity of Neural Networks*  
  https://arxiv.org/abs/2110.06296  
  OpenReview: https://openreview.net/forum?id=dNigytemkL  
  Code: https://github.com/rahimentezari/PermutationInvariance  
  **Conjecture:** once hidden-unit permutations are allowed, SGD solutions have no linear barrier. Extensive failed refutations + a preliminary theory result. Implications stated for LTH, distributed training, ensembles.

### 2.2 Algorithms that find the permutation
- **Ainsworth, Hayase, Srinivasa 2022/23**  
  *Git Re-Basin: Merging Models modulo Permutation Symmetries*  
  https://arxiv.org/abs/2209.04836  
  Code: https://github.com/samuela/git-re-basin  
  Three matchers: **activation matching**, **weight matching** (layerwise linear assignment), **STE** (optimize midpoint loss). First zero-barrier LMC between independently trained ResNets on CIFAR-10. Merge models trained on disjoint data with positive-sum test loss. Width and training time modulate connectivity. Paper itself notes a counterexample to a naive “single basin” reading.

- **Fort 2022 replication**  
  https://github.com/stanislavfort/dissect-git-re-basin  
  Key effect is **optimizer/LR-dependent**. This is the Colab lineage behind Anil’s Sep 2022 plots.

- **Benzing, Schug, Meier, von Oswald, et al. 2022**  
  *Random initialisations performing above chance and how to find them*  
  https://arxiv.org/abs/2209.07509  
  Permutation computed *after training*, applied to *inits*: averaged aligned random FC nets already beat chance (Fashion-MNIST). Weaker for CNNs / large LR. Direct support for “the language is fixed early.”

- **Peña / Guerrero Peña et al. — CVPR 2023**  
  *Re-basin via implicit Sinkhorn differentiation*  
  https://arxiv.org/abs/2212.12042  
  Differentiable soft permutations via Sinkhorn + implicit gradients. Costs: L2, midpoint, random. Continual-learning use of LMC. Code: https://github.com/fagp/sinkhorn-rebasin

- **Jordan, Sedghi, Saukh, Entezari, Neyshabur 2022/23**  
  *REPAIR: REnormalizing Permuted Activations for Interpolation Repair*  
  https://arxiv.org/abs/2211.08403  
  Code: https://github.com/KellerJordan/REPAIR  
  Alignment alone is not enough in deep nets: **variance collapse** of activations along the interpolated path. REPAIR rescales pre-activations. 74% barrier cut on ResNet-50/ImageNet, 90% on ResNet-18/CIFAR-10. Mandatory companion to Git Re-Basin for deep residual models.

- **Singh & Jaggi 2020** — OT fusion of models (pre-Git-Re-Basin alignment toolkit)  
  https://arxiv.org/abs/2006.07782  

### 2.3 Why matching works (mechanistic)
- **Ito, Yamada, Kumagai 2024**  
  *Analysis of Linear Mode Connectivity via Permutation-Based Weight Matching*  
  https://arxiv.org/abs/2402.04051  
  Weight matching does **not** mainly shrink L2 distance. It aligns **singular vectors of large singular values** of each layer’s weight matrix — i.e., the functionally important directions. Same principle likely underlies activation matching. WM can beat STE when aligning *three or more* models.

- **Zhou, Yang, Yang, Yan, Hu 2023**  
  *Going Beyond LMC: Layerwise Linear Feature Connectivity (LLFC)*  
  https://arxiv.org/abs/2307.08286  
  When LMC holds (spawn or permute), layer features themselves interpolate:  
  \(f^{(\ell)}(\alpha\theta_A+(1-\alpha)\theta_B)\;\propto\;\alpha f^{(\ell)}(\theta_A)+(1-\alpha)f^{(\ell)}(\theta_B)\).  
  Explains matching objectives as enforcing a commutativity property. Averaging weights \(\approx\) averaging features.

- **Adilova, Fischer, Jaggi 2023/24**  
  *Layerwise Linear Mode Connectivity*  
  https://arxiv.org/abs/2307.06966  
  Full-net interpolation can have a barrier while **per-layer** interpolation does not. Deep linear nets are layerwise convex on a linear cut. Motivated by federated averaging.

- **Qu & Horvath 2024**  
  *Rethinking Model Re-Basin and Linear Mode Connectivity*  
  https://arxiv.org/abs/2402.05966  
  REPAIR-style rescaling is crucial; activation-shift sensitivity; LR / weight-decay / init matter; unification of re-basin and pruning.

---

## 3. Theory after the empirics

- **Ferbach, Goujaud, Gidel, Dieuleveut — AISTATS 2024**  
  *Proving LMC of Neural Networks via Optimal Transport*  
  https://arxiv.org/abs/2310.19103  
  Wide two-layer SGD nets are linearly connected w.h.p. via Wasserstein rates of empirical neuron measures. Width lower/upper bounds for deeper nets with independent neuron weights. Empirically, support dimension of neuron-weight measure tracks LMC.

- **Zhan, Li, Wu — AISTATS 2025**  
  *Analyzing the Role of Permutation Invariance in LMC*  
  https://arxiv.org/abs/2503.06001  
  Two-layer ReLU teacher–student. Barrier vs width \(m\) shows **double descent**; for large \(m\), barrier \(\sim O(m^{-1/2})\) after permutation (no curse of dimensionality). LR-driven sparsity transition changes the barrier.

- **Sharma, Kwok, Denton, Roy, Rolnick, Dziugaite 2024**  
  *Simultaneous linear connectivity of neural networks modulo permutation*  
  https://arxiv.org/abs/2404.06498  
  Formalizes **weak / simultaneous-weak / strong** LMC-mod-P. Existing evidence is mostly weak (pairwise). One permutation can align *entire SGD trajectories* pairwise (simultaneous weak). Barriers among *triplets* fall with width — first hint of strong connectivity.

- **Zhao, Dehmamy, Walters, Yu — ICML 2025**  
  *Understanding Mode Connectivity via Parameter Space Symmetry*  
  https://arxiv.org/abs/2505.23681  
  Topology of symmetry groups \(\to\) number of connected components of minima (linear nets ± skip connections). Explicit connecting curves from symmetry; curvature conditions under which LMC approximately holds.

- **Bürgin, Herbst, Lin, Jegelka — ICML 2026**  
  *Beyond Structural Symmetries: LMC via Neuron Identifiability*  
  https://arxiv.org/abs/2606.04754  
  Effective function classes + identifiability across runs. Approx-equivalent solutions exist even without exact architectural symmetry. Identifiability \(\Rightarrow\) merge without prior alignment + when the merge path is linear and low-loss.

- **Altintas, Bachmann, Noci, Hofmann 2023**  
  *Disentangling Linear Mode-Connectivity*  
  https://arxiv.org/abs/2312.09832  
  Systematic ablation: architecture (sparsity, weight-sharing), optimizer, dataset. Locality preserves LMC; weight-sharing breaks it. Adam breaks LMC more than SGD; warmup/LR can restore it.

---

## 4. Where LMC holds, fails, or splits into clusters

| Setting | Typical result |
|---|---|
| MLP / MNIST, same init or after perm | Strong LMC; Anil 2022: **test** LMC after perm even when train still has a hill |
| Spawned vision models after a short shared prefix | LMC without perm (Frankle) |
| Independent ResNets + WM/AM + enough width + REPAIR | Near-zero barrier on CIFAR; large barrier reduction on ImageNet |
| Finetunes from same pretrained vision checkpoint | LMC (Neyshabur 2020) |
| NLP classifiers (MNLI, QQP, CoLA) | **Multiple linearly connected clusters** = different generalization strategies. Juneja et al. ICLR 2023, https://arxiv.org/abs/2205.12411 |
| CNNs at large LR (Benzing) | Conjecture weaker; diverse modes |
| Weight-sharing / some NAS cells (Altintas) | Breaks LMC |
| Very wide models + softmax-temp calibration | LMC **without** permutation (Ito et al. 2025, https://arxiv.org/abs/2510.08023) |

**Juneja, Bansal, Cho, Sedoc, Saphra — ICLR 2023**  
*Linear Connectivity Reveals Generalization Strategies*  
https://arxiv.org/abs/2205.12411  
The important negative: LMC is not a universal SGD inductive bias. On text, linearly connected clusters correspond to bag-of-words vs syntactic heuristics. Geometry of the test-loss surface *indexes the algorithm the model found*.

**Hepburn, Zielke, Raulf 2025**  
*LMC under Data Shifts for Deep Ensembles*  
https://arxiv.org/abs/2511.04514  
Treat distribution shift as extra SGD noise. Small LR + large batch restore LMC. LMC ensembles err more similarly than cross-basin ensembles — diversity vs cheap averaging tradeoff.

---

## 5. Architecture generalizations (2024–2026)

- **Kanoh & Sugiyama — ICLR 2025**  
  *LMC in Differentiable Tree Ensembles*  
  https://arxiv.org/abs/2405.14596  
  Soft trees need extra invariances: **subtree flip** + **splitting order**, plus tree permutation. Decision-list trees remove those extras by construction and still get LMC. Moral: architecture-specific symmetries, not just neuron perm.

- **Tran, Trinh, Bui, Nguyen 2025**  
  *On LMC of Mixture-of-Experts Architectures*  
  https://arxiv.org/abs/2509.11348  
  MoE symmetries = permute experts **and** the gate. Matching algorithm for dense / sparse / shared-expert MoEs. LMC across scales and modalities.

- **Arefin et al. 2025 — NeurIPS 2025 Oral**  
  *Generalized Linear Mode Connectivity for Transformers*  
  https://arxiv.org/abs/2506.22712  
  Four symmetry classes: permutations, semi-permutations, orthogonal maps, general invertibles. First low/zero-barrier linear paths between independently trained **ViTs and GPT-2**. Multi-model and width-heterogeneous alignment.

- **Li & Shen 2026**  
  *Scaling LMC and Merging to Billion-Parameter Pretrained Transformers*  
  https://arxiv.org/abs/2606.23607  
  Bidirectional symmetry resolution (both endpoints move). Near-zero WikiText barriers at ~160M; ViT-L stays >69% ImageNet along the path; billion-param LLMs show only small barriers (architecture-dependent: Pythia vs OLMo).

- **Tian, Al-Ars, Kitsak, Hofstee — ICML 2026**  
  *Connecting Independently Trained Modes via Layer-Wise Connectivity*  
  https://arxiv.org/abs/2505.02604  
  Nonlinear / layerwise connector that works on MobileNet, ShuffleNet, EfficientNet, RegNet, DLA, CCT — past the VGG/ResNet-only regime. Different hyperparameters OK.

- **Vrabel, Shem-Ur, Oz, Krueger**  
  *Input Space Mode Connectivity*  
  ICLR 2025 slides lineage. Connectivity of *inputs* of the same class; adversarial detection use.

- **IBM / ICLR 2025**  
  *Revisiting Mode Connectivity with Bézier Surfaces*  
  Extends curves to surfaces connecting *many* nets; averaging/ensembling on the surface.

---

## 6. Applications that *use* LMC as a primitive

### 6.1 Sparsity / lottery tickets
- Frankle et al. 2020 — LMC = stability condition for winning tickets  
- McDermott & Cummings 2023 — *LMC in Sparse Neural Networks*  
  https://arxiv.org/abs/2310.18769  
  IMP on **distilled** data yields sparse nets that are LMC-stable on real data, with up to 150× fewer real points to find the mask  
- Zimmer, Spiegel, Pokutta — *Sparse Model Soups*, ICLR 2024  
  https://arxiv.org/abs/2306.16788  
- Li et al. 2024 — *Training-time Neuron Alignment through Permutation Subspace*  
  https://arxiv.org/abs/2402.01342  
  Align *during* training (partial gradient mask / pruning-at-init) instead of combinatorial post-hoc matching

### 6.2 Merging, soups, federated, continual
- Wortsman et al. 2022 — *Model soups* (average finetunes; works because they already sit in one basin)  
  https://arxiv.org/abs/2203.05482  
- Izmailov et al. 2018 — SWA (related geometric averaging)  
  https://arxiv.org/abs/1803.05407  
- Git Re-Basin merging of disjoint-data models  
- Sinkhorn re-basin continual learning (Peña et al.)  
- Adilova et al. — federated averaging explained layerwise  
- Mirzadeh, Farajtabar, Gorur et al. — *LMC in Multitask and Continual Learning*, ICLR 2021  
  https://arxiv.org/abs/2006.15085  

### 6.3 Analysis / science of DL
- Juneja et al. — cluster models by generalization strategy via test-loss LMC  
- Anil 2022 observation — **test-not-train** LMC after re-basin (the X-thread seed)  
- Deep ensembling vs LMC-averaging diversity tradeoff (Hepburn 2025)

---

## 7. What is actually settled vs open (for wiki “status” box)

**Settled enough to state:**
- Nonlinear MC is generic for standard vision SGD solutions (2018).
- Spawned LMC after a short shared prefix is generic in vision (2020).
- Independent solutions are usually *not* raw-LMC; a permutation + (for deep nets) activation renormalization removes most of the barrier when width is large.
- LMC is the right stability notion for lottery tickets.
- Matching works less because it shrinks Euclidean distance and more because it aligns functionally dominant singular directions / features (LLFC).
- LMC is **not** universal: NLP finetunes, some MoE/CNN/LR regimes, weight-sharing, and “which heuristic did this run learn?” all split the landscape into several linear basins.

**Open:**
- Strong (single global permutation) vs weak (pairwise) LMC-mod-P at realistic width.
- Clean theory for deep residual / attention architectures (OT theory is two-layer / independent-neuron).
- Why Anil-style **test-LMC without train-LMC** happens — still under-theorized; most papers measure train or error interchangeably.
- When widening alone replaces permutation (Ito 2025) vs when permutation is essential.
- Billion-param LLM merging: barriers small but architecture-dependent; not a solved systems problem.
- Whether “one basin after symmetry” is a theorem or an overparametrized coincidence.

---

## 8. Minimal reading path (wiki “start here”)

1. Garipov et al. 2018 — MC exists  
2. Frankle et al. 2020 — LMC named + LTH  
3. Entezari et al. 2021/22 — permutation conjecture  
4. Ainsworth et al. 2022 — Git Re-Basin algorithms  
5. Jordan et al. 2022 — REPAIR (variance collapse)  
6. Juneja et al. 2023 — LMC can *fail* and that failure is meaningful  
7. Ferbach et al. 2024 + Sharma et al. 2024 — theory + weak/strong distinction  
8. Arefin et al. 2025 + Li & Shen 2026 — transformers / scale  

---

## 9. Exhaustive arXiv / venue reflist (grouped)

### Core LMC / MC
- https://arxiv.org/abs/1412.6544 — Goodfellow interpolation  
- https://arxiv.org/abs/1802.10026 — Garipov MC + FGE  
- https://arxiv.org/abs/1803.00885 — Draxler no barriers  
- https://arxiv.org/abs/1806.06977 — Gotmare using MC  
- https://arxiv.org/abs/1912.05671 — Frankle LMC + LTH  
- https://arxiv.org/abs/2008.11687 — Neyshabur transfer basins  
- https://arxiv.org/abs/2012.04115 — Fort NTK vs LMC  
- https://arxiv.org/abs/2110.06296 — Entezari permutation conjecture  
- https://arxiv.org/abs/2205.12411 — Juneja generalization clusters  
- https://arxiv.org/abs/2312.09832 — Altintas disentangling LMC  
- https://arxiv.org/abs/2505.23681 — Zhao symmetry topology  

### Re-basin / matching / repair
- https://arxiv.org/abs/2006.07782 — Singh & Jaggi OT fusion  
- https://arxiv.org/abs/2209.04836 — Git Re-Basin  
- https://arxiv.org/abs/2209.07509 — Benzing inits above chance  
- https://arxiv.org/abs/2211.08403 — REPAIR  
- https://arxiv.org/abs/2212.12042 — Sinkhorn re-basin  
- https://arxiv.org/abs/2402.04051 — Ito WM singular-vector analysis  
- https://arxiv.org/abs/2402.05966 — Qu & Horvath rethink re-basin  
- https://arxiv.org/abs/2402.01342 — training-time neuron alignment  
- https://arxiv.org/abs/2404.06498 — Sharma et al. simultaneous / strong vs weak  
- https://arxiv.org/abs/2510.08023 — Ito et al. width without permutations  

### Layerwise / features
- https://arxiv.org/abs/2307.06966 — Adilova layerwise LMC  
- https://arxiv.org/abs/2307.08286 — Zhou LLFC  
- https://arxiv.org/abs/2505.02604 — Tian layer-wise connector, modern archs  

### Theory
- https://arxiv.org/abs/2310.19103 — Ferbach OT proof  
- https://arxiv.org/abs/2503.06001 — Zhan permutation + double descent  
- https://arxiv.org/abs/2606.04754 — Bürgin neuron identifiability  

### Applications
- https://arxiv.org/abs/1803.05407 — SWA  
- https://arxiv.org/abs/2006.15085 — Mirzadeh multitask/CL LMC  
- https://arxiv.org/abs/2203.05482 — Model soups  
- https://arxiv.org/abs/2306.16788 — Sparse model soups  
- https://arxiv.org/abs/2310.18769 — LMC in sparse nets + distilled data  
- https://arxiv.org/abs/2511.04514 — LMC under data shift / ensembles  

### Other architectures + scale
- https://arxiv.org/abs/2405.14596 — differentiable trees  
- https://arxiv.org/abs/2506.22712 — generalized LMC for transformers (NeurIPS 2025 oral)  
- https://arxiv.org/abs/2509.11348 — MoE LMC  
- https://arxiv.org/abs/2606.23607 — billion-param transformer merging  

### Code
- https://github.com/timgaripov/dnn-mode-connectivity  
- https://github.com/samuela/git-re-basin  
- https://github.com/stanislavfort/dissect-git-re-basin  
- https://github.com/rahimentezari/PermutationInvariance  
- https://github.com/KellerJordan/REPAIR  
- https://github.com/fagp/sinkhorn-rebasin  

---

## 10. One-paragraph lead for a wiki page

Linear mode connectivity is the observation that two trained neural nets can often be joined by a straight line in parameter space with little rise in loss or error. It is stronger than classical mode connectivity (which only promises some curve) and weaker than convexity. Independently trained nets usually fail raw LMC because of permutation symmetries of hidden units; after alignment (Git Re-Basin and descendants) and activation repair (REPAIR), wide vision models typically sit in one basin. Frankle et al. showed the same geometry is the stability condition for lottery tickets. The phenomenon is not universal: language-model finetunes form multiple linear clusters that correspond to different heuristics, and theory still mostly covers shallow or highly overparametrized nets. Since 2024 the same ideas have been pushed to trees, MoEs, ViTs, GPT-2, and billion-parameter transformers, turning a 2018 landscape curiosity into a standard primitive for merging, sparsifying, and explaining SGD.
## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
