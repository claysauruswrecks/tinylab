---
source_url: "user-provided attachment (Disentangling Memorization from Reasoning in Large Language Models: A Technical Synthesis)"
ingested: 2026-12-27
sha256: 1d3727604f306e8732178297b8fa45b7767742281abcfbbe12398f50f877107a
note: "Verification 2026-12-27: all 6 arXiv IDs verified via API (2411.12580 Ruis et al., 2410.19034 Jelassi et al., 2510.24256 Merullo et al., 2510.02375 Pouransari et al., 2601.07372 Cheng et al. v2, 2410.23123 Xie et al. v2); titles and author lists match except Engram - report and old index entry list 14 authors, actual v2 has 21 (Tian, Deng, Zhou, Wei, Xu, Zhang, Zhao missing); index entry corrected. Engram headline numbers (MMLU +3.4, CMMLU +4.0, BBH +5.0, ARC +3.7, HumanEval +3.0, MATH +2.4) match abstract VERBATIM. Engram repo verified (Apache-2.0, created 2026-01-12, demo script). 'Incorporated into DeepSeek-V4.1' NOT confirmed in repo README - flagged. P3 spectrum percentages and P4 160M/18M/4.6B numbers are from paper bodies/secondary summaries - report flags them as approximate; not independently verified. Venue claims (ICLR/ACL) not API-verifiable."
---

```markdown
# Disentangling Memorization from Reasoning in Large Language Models: A Technical Synthesis for Frontier Local Research

**Document purpose.** This report synthesizes six recent papers that attempt to separate parametric memorization (factual recall, recitation, instance-level storage) from procedural or algorithmic reasoning in transformer-based language models. It is written for ingestion by local agents (e.g., Hermes with an llm-wiki skill) so that subsequent agents can independently retrieve the source materials, re-implement key methods, and design experiments on open-weight models. All claims are grounded in the primary sources listed below; agents should treat the arXiv abstracts and papers as authoritative and verify quantitative details against the latest versions.

**Core research question.** How much of observed LLM performance on reasoning benchmarks is genuine procedural competence versus retrieval or interpolation of memorized training patterns? Can the two be architecturally or interventionally separated, and what does the residual performance after such separation reveal about the nature of mathematical and logical ability?

## 1. Procedural Knowledge in Pretraining Drives Reasoning in Large Language Models

**Citation.** Ruis, L., Mozes, M., Bae, J., Kamalakara, S. R., Talupuru, D., Locatelli, A., Kirk, R., Rocktäschel, T., Grefenstette, E., & Bartolo, M. (2024/2025). *Procedural Knowledge in Pretraining Drives Reasoning in Large Language Models*. arXiv:2411.12580. ICLR 2025.

**Links.**  
- Abstract: https://arxiv.org/abs/2411.12580  
- HTML: https://arxiv.org/html/2411.12580  
- PDF: https://arxiv.org/pdf/2411.12580  

**Method.** The authors apply influence-tracing techniques (building on Kronecker-factored approximate curvature / influence functions) over 2.5 B pretraining tokens of 7 B and 35 B models. For each test query they rank pretraining documents by their estimated influence on the model’s output distribution. They contrast three simple mathematical reasoning tasks against factual question answering.

**Key empirical findings.**  
- Factual questions typically draw on largely disjoint sets of documents; the answer string itself frequently appears among the highest-influence documents.  
- Reasoning questions of the same type (e.g., slope calculation, arithmetic) share high-influence documents across instances. Those documents characteristically contain procedural material: worked examples, formulae, code, or step-by-step derivations. Intermediate reasoning steps and final answers rarely appear as high-influence content.  
- The pattern is consistent across the two model scales examined.

**Interpretation.** The models appear to synthesize a generalisable procedural strategy from pretraining documents that demonstrate *how* to solve a class of problems, rather than retrieving the answer to the specific instance. This is the opposite of the retrieval-dominated pattern observed for factual recall.

**Related prior work.** Classic influence-function literature (Koh & Liang, 2017; later scalable approximations); studies of data contamination and memorization (Carlini et al.); earlier work on whether transformers learn algorithms versus surface patterns.

**Implementation notes for local agents.** Open implementations of Kronecker-factored influence estimators exist (e.g., kronfluence). Replicating the study requires access to a model’s pretraining corpus or a high-quality proxy. The qualitative characterisation of “procedural” documents can be automated with a secondary LLM judge.

## 2. Mixture of Parrots: Experts Improve Memorization More Than Reasoning

**Citation.** Jelassi, S., Mohri, C., Brandfonbrener, D., Gu, A., Vyas, N., Anand, N., Alvarez-Melis, D., Li, Y., Kakade, S. M., & Malach, E. (2024/2025). *Mixture of Parrots: Experts improve memorization more than reasoning*. arXiv:2410.19034. ICLR 2025.

**Links.**  
- Abstract: https://arxiv.org/abs/2410.19034  
- HTML: https://ar5iv.labs.arxiv.org/html/2410.19034  

**Theoretical results.** The authors prove that certain graph problems cannot be solved by any number of experts of a given width, whereas a dense model with modestly larger width can solve them. Conversely, pure memorization tasks (random input–label pairs) can be solved by an MoE with \(\tilde{O}(n)\) total parameters even when only a small constant number of experts are active.

**Empirical results.**  
- On synthetic graph and algorithmic tasks, increasing the expert count (active parameters fixed) yields diminishing or zero returns once a critical width is reached.  
- On memory-intensive closed-book retrieval, the same increase produces continued gains; an MoE with ~42 M active parameters can outperform a dense model with 10× more parameters.  
- Pretraining ablations on math and natural-language benchmarks confirm that extra experts preferentially help knowledge-intensive tasks while reasoning (MATH, etc.) saturates.

**Interpretation.** Conditional computation (MoE) is a more efficient way to store additional facts than to expand algorithmic capacity. Reasoning appears to require a minimum “width” of dense computation that cannot be substituted by more experts.

**Related prior work.** MoE scaling literature (Fedus et al., Lepikhin et al., Mixtral, DeepSeek-MoE); theoretical analyses of transformer expressivity on formal languages and graph algorithms.

**Implementation notes.** Open MoE training code (e.g., DeepSeek, Mixtral recipes) can be used to replicate the scaling curves. The theoretical constructions are synthetic and therefore fully reproducible on small models.

## 3. From Memorization to Reasoning in the Spectrum of Loss Curvature

**Citation.** Merullo, J., Vatsavaya, S., Bushnaq, L., & Lewis, O. (2025). *From Memorization to Reasoning in the Spectrum of Loss Curvature*. arXiv:2510.24256.

**Links.**  
- Abstract: https://arxiv.org/abs/2510.24256  
- HTML: https://arxiv.org/html/2510.24256  

**Method.** The authors compute a Kronecker-Factored Approximate Curvature (K-FAC) approximation of the Fisher Information Matrix on MLP weight matrices. The eigenbasis of this matrix orders weight components from high curvature (shared structure used by many examples) to low curvature (directions associated with individual memorized examples). They ablate the low-curvature components (typically retaining 60 % energy in selected later layers of LMs, or analogous settings in ViTs).

**Key quantitative results (approximate ranges reported by the authors and secondary summaries).**  
- Pure memorization / recitation: drops to 3–16 % of original accuracy.  
- Closed-book fact retrieval: retained at 74–86 %.  
- Arithmetic / calculation-heavy math (GSM8K-style, SimpleMath): retained at 66–74 %.  
- Open-book fact retrieval and general logical reasoning: retained at ≥95 %, sometimes slightly improved.  
- The edit removes far more untargeted memorized data than the supervised unlearning baseline BalancedSubnet while producing lower perplexity on held-out text.

**Interpretation.** There exists a spectrum: pure instance memorization occupies the sharpest (lowest shared-curvature) directions; general logical reasoning occupies the flattest (highest shared-curvature) directions; arithmetic and closed-book facts lie in between and rely on specialized, narrowly used directions. Math therefore looks more “memory-like” than pure logic under this intervention.

**Related prior work.** Theoretical and empirical links between loss curvature and memorization (earlier work showing memorized points have sharper local curvature); machine unlearning methods (BalancedSubnet, Sakarvadia et al.); Fisher/K-FAC literature (Martens & Grosse).

**Implementation notes.** K-FAC implementations are available in several second-order optimization libraries. The edit is a one-shot weight-space operation and does not require the original training data, making it attractive for open-weight models. Agents can reproduce the spectrum by applying the same ablation and measuring the same suite of tasks (TriviaQA closed vs open, GSM8K, pure logic benchmarks).

## 4. Pretraining with Hierarchical Memories: Separating Long-Tail and Common Knowledge

**Citation.** Pouransari, H., Grangier, D., Thomas, C., Kirchhof, M., & Tuzel, O. (2025/2026). *Pretraining with hierarchical memories: separating long-tail and common knowledge*. arXiv:2510.02375. ICLR 2026. Apple.

**Links.**  
- Abstract: https://arxiv.org/abs/2510.02375  
- Apple ML: https://machinelearning.apple.com/research/hierarchical-memories  

**Architecture.** A small “anchor” transformer (always resident) is paired with a large hierarchical parametric memory bank. At both training and inference time a small, context-dependent memory block is fetched and added to the model. Hierarchical clustering of the pretraining data organises the memory so that long-tail knowledge is stored in the memory parameters while common knowledge and general reasoning remain in the anchor.

**Headline result.** A 160 M-parameter anchor model plus an 18 M-parameter memory slice fetched from a 4.6 B memory bank matches the performance of a conventional model more than 2× larger. The approach scales to memory banks exceeding 21 B parameters and works both when the memory is present during pretraining and when it is added post-hoc.

**Interpretation.** Explicit architectural separation of long-tail factual storage from a compact reasoning core is feasible and yields substantial parameter efficiency.

**Related prior work.** External memory architectures (Memory Networks, Differentiable Neural Computers, more recent retrieval-augmented and parametric memory papers); hierarchical clustering for data organisation.

**Implementation notes.** The memory is parametric (learned embeddings or low-rank updates) rather than pure retrieval. Local agents can prototype smaller versions by clustering a corpus, training an anchor, and learning memory blocks associated with clusters.

## 5. Conditional Memory via Scalable Lookup (Engram)

**Citation.** Cheng, X., Zeng, W., Dai, D., Chen, Q., Wang, B., Xie, Z., Huang, K., Yu, X., Hao, Z., Li, Y., Zhang, H., Zhang, H., Zhao, D., & Liang, W. (2026). *Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models*. arXiv:2601.07372. Peking University & DeepSeek-AI.

**Links.**  
- Abstract: https://arxiv.org/abs/2601.07372  
- HTML: https://arxiv.org/html/2601.07372  
- Official code: https://github.com/deepseek-ai/Engram (Apache-2.0)  

**Architecture.** Engram modernises classic *n*-gram embeddings. Recent tokens are hashed into large tables; the retrieved vectors are gated by the current hidden state and added to the residual stream at selected layers. Addressing is deterministic and \(O(1)\), so the tables can reside in host memory or even slower storage.

**Key results (Engram-27B vs iso-parameter, iso-FLOP MoE baseline).**  
- Knowledge: MMLU +3.4, CMMLU +4.0.  
- Reasoning: BBH +5.0, ARC-Challenge +3.7.  
- Code/math: HumanEval +3.0, MATH +2.4.  
- Long-context retrieval (Multi-Query NIAH): 84.2 → 97.0.  
A U-shaped sparsity-allocation law governs the optimal split between MoE conditional computation and Engram conditional memory. The module has been incorporated into DeepSeek-V4.1.

**Interpretation.** Off-loading static pattern reconstruction to a lookup table frees early layers for higher-level computation, producing gains even on reasoning benchmarks. This is a practical demonstration that separating “memory” from “computation” can improve both.

**Related prior work.** Classic *n*-gram language models and embeddings; modern hashed embedding tables; MoE sparsity literature.

**Implementation notes.** The official repository provides a demonstration script. Because the lookup is hash-based and the tables are large but sparsely accessed, the design is attractive for local or edge deployment once the tables are built.

## 6. On Memorization of Large Language Models in Logical Reasoning (the “complication”)

**Citation.** Xie, C., Huang, Y., Zhang, C., Yu, D., Chen, X., Lin, B. Y., Li, B., Ghazi, B., & Kumar, R. (2024/2025). *On Memorization of Large Language Models in Logical Reasoning*. arXiv:2410.23123.

**Links.**  
- Abstract: https://arxiv.org/abs/2410.23123  
- HTML: https://arxiv.org/html/2410.23123  

**Method.** The authors construct a dynamically generated Knights-and-Knaves (K&K) logical-reasoning benchmark that supports automatic perturbation. They fine-tune Llama-3-8B and GPT-4o-mini on training puzzles and measure both memorization (accuracy on exact training items) and generalization (perturbed and harder items).

**Key findings.**  
- Fine-tuning produces near-perfect accuracy on the training puzzles (heavy memorization / interpolation).  
- Slight perturbations cause sharp drops, indicating limited robustness.  
- Nevertheless, generalization performance also improves with more fine-tuning; the models develop genuine reasoning skills *alongside* memorization.  
- A per-sample memorization score reveals that the model switches between reasoning and recall strategies depending on the instance. Fine-tuning even on question–answer pairs without explicit reasoning traces still yields reasoning gains.

**Interpretation.** The memorization–reasoning boundary is not clean. Interventions or training regimes that increase memorization of reasoning problems can simultaneously improve reasoning ability. This complicates any simple “ablate memory, keep reasoning” narrative.

**Related prior work.** Studies of data contamination on reasoning benchmarks; work on whether chain-of-thought is genuine or post-hoc; perturbation-based evaluation of robustness.

## Cross-Cutting Themes

1. **Spectrum rather than dichotomy.** Paper 3 provides the clearest ordering: pure memorization → arithmetic/facts → open-book and pure logic. Papers 1, 2 and 5 show that procedural knowledge and static-pattern lookup can be partially externalised or concentrated.
2. **Architectural separation is beneficial.** Hierarchical parametric memory (Paper 4) and hashed *n*-gram tables (Paper 5) both improve efficiency and, in the Engram case, even reasoning scores by off-loading memory.
3. **Width vs. expert count.** Paper 2 shows that algorithmic capacity is more sensitive to dense width than to the number of experts, while memory capacity scales well with experts.
4. **Training dynamics couple the two.** Paper 6 demonstrates that fine-tuning on logic problems increases both memorization *and* reasoning, so the split observed at inference time may be an emergent property of a mixed training process.
5. **Unlearning and editing.** Curvature-based ablation (Paper 3) offers a label-free way to suppress recitation while preserving logic; it outperforms at least one supervised unlearning baseline.

## Prior and Related Work (non-exhaustive but high-signal)

- Memorization extraction and quantification: Carlini et al. (multiple papers, 2021–2023).  
- Influence functions and scalable approximations: Koh & Liang (2017); later K-FAC and Eigenvalue-corrected variants.  
- Loss-curvature and memorization: earlier theoretical results linking sharper curvature to memorized examples.  
- Machine unlearning: BalancedSubnet and related gradient-ascent / subspace methods.  
- MoE foundations: Shazeer et al., Fedus et al., and the subsequent wave of open MoE models.  
- External and hierarchical memory: Memory Networks, DNCs, recent parametric memory and retrieval-augmented generation lines.  
- *n*-gram and hashed embeddings: classic statistical language models and modern large embedding tables.  
- Reasoning-benchmark contamination and perturbation studies: numerous concurrent works on GSM8K, MATH, and synthetic logic.

## Implementation Roadmap for Local Agents

1. **Reproduce the curvature spectrum (highest priority, Paper 3).** Load an open model (Llama-3, Qwen2.5, etc.), compute K-FAC on selected MLP layers, ablate low-curvature components, and measure the battery of tasks. Compare against random ablation and against open-book vs closed-book splits.
2. **Influence tracing on a small corpus (Paper 1).** Using an open influence-function library, rank documents for factual versus simple arithmetic queries.
3. **Mini-Engram prototype (Paper 5).** Implement a small hashed *n*-gram table on a 1–7 B model; measure whether early-layer compute can be reduced and whether reasoning scores rise.
4. **Hierarchical memory toy (Paper 4).** Cluster a modest corpus, train a small anchor, and learn cluster-associated memory blocks; evaluate long-tail fact recall versus reasoning.
5. **K&K fine-tuning study (Paper 6).** Generate a local Knights-and-Knaves set, fine-tune, and track the per-sample memorization score versus generalization under controlled perturbations.
6. **MoE width-vs-experts sweep (Paper 2).** On a synthetic algorithmic task, vary expert count and dense width independently.

**Evaluation protocol recommendations.** Always report both closed-book and open-book (or retrieval-augmented) numbers. Include perturbation robustness. Measure perplexity on a held-out corpus after any weight edit. For local research, prefer fully open models and fully synthetic or permissively licensed data so that experiments remain reproducible without proprietary corpora.

## Open Questions

- Can the curvature-based edit be made continuous or layer-adaptive so that arithmetic is less damaged while pure memorization is still suppressed?  
- Does Engram-style conditional memory primarily help by freeing depth, or does it also change the optimization trajectory of the remaining weights?  
- In the hierarchical-memory setting, can the anchor be made even smaller if the memory bank is allowed to store limited procedural patterns as well as facts?  
- How stable is the memorization–reasoning switch observed in Paper 6 under distribution shift or continued pretraining?  
- Can local agents discover new sparsity-allocation laws that optimally combine K-FAC editing, Engram tables, and hierarchical banks?

## Exhaustive Reference List (primary sources)

1. Ruis et al., arXiv:2411.12580 – https://arxiv.org/abs/2411.12580  
2. Jelassi et al., arXiv:2410.19034 – https://arxiv.org/abs/2410.19034  
3. Merullo et al., arXiv:2510.24256 – https://arxiv.org/abs/2510.24256  
4. Pouransari et al., arXiv:2510.02375 – https://arxiv.org/abs/2510.02375  
5. Cheng et al., arXiv:2601.07372 – https://arxiv.org/abs/2601.07372 (code: https://github.com/deepseek-ai/Engram)  
6. Xie et al., arXiv:2410.23123 – https://arxiv.org/abs/2410.23123  

**Secondary pointers useful for implementation.**  
- Kronecker-factored influence: https://github.com/pomonam/kronfluence (and related libraries)  
- DeepSeek Engram repository: https://github.com/deepseek-ai/Engram  
- Apple hierarchical memories page: https://machinelearning.apple.com/research/hierarchical-memories  

Agents should fetch the latest arXiv versions, as several papers have been updated post-submission. All quantitative ranges above are taken from the papers or their primary public summaries; exact tables should be read from the PDFs before experimental design.

---

*End of report. Designed for llm-wiki ingestion: each section is self-contained, every major claim is linked to a primary source, and implementation notes are written so that a local agent can begin experimentation without further human guidance.*
```