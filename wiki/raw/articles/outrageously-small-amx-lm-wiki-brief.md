---
source_url: local ingest (no URL recorded)
ingested: 2026-09-17
sha256: e1464151799bae4edad14836ac562eca4b9662f7cd81de684fc23bad2a3077f4
---
# Outrageously Small Neural Networks — Agent Wiki

A working brief for agents continuing Greg Diamos's 2026-09-07 experiment: **hardware-roofline-first tiny LMs**, trained end-to-end on **one Intel AMX core**, showing **early emergence of basic reasoning** and usable passage-grounded QA after ~5.4B tokens.

Primary artifacts
- Paper: [Outrageously Small Neural Networks: Emergent Basic Reasoning at 6,616 tok/sec on One Intel AMX Core](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf) (Gregory Diamos + Claude Opus 5 / Anthropic `claude-opus-5`, 7 Sep 2026)
- Weights + code: [`gdiamos/amx-reasoning-v1-instruct`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) (Apache-2.0, 15 MB `model.safetensors`)
- Launch post: [@GregoryDiamos 2096873745420075020](https://x.com/GregoryDiamos/status/2096873745420075020)
- HN note by the author: [item 49595152](https://news.ycombinator.com/item?id=49595152)
- Config dump: [`config.json`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/config.json)
- Last-stage trainer YAML: [`training_config.yaml`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/training_config.yaml)
- Referenced source path in config: `https://github.com/greg/tiny-moe-reasoning` (`tinylab.model.torch_model`) — treat as possibly private; the training code that *does* ship is the `tinylab/` tree inside the HF repo

---

## 1. Why this frontier exists

Diamos's motivation is operational, not aesthetic. He needed a **≥10k tok/s single-core CPU model** to chew a large private corpus without renting a GPU cluster. AMX on current Xeons is the unlock: a matrix unit on every core, so a *many-core CPU* is a farm of independent trainers/inferencers rather than a weak GPU.

Three claims he wants the field to re-open:

1. One Emerald Rapids AMX core can **train** a ~3M-active-param model at **6,616 tok/s** through **4.91B Nemotron tokens** in a few days.
2. **In-context copying, positional analogies, and two-digit addition appear by ~250M tokens** — far earlier than 2017–2020 "small LM" folklore assumed.
3. Loss **does not saturate** through 4.91B tokens; foundation pretrain **transfers** into SFT. A multi-trillion-token run on the same shape is the obvious next step (~6k tok/s/core × 32 cores ≈ a couple of months).

The title is a deliberate inversion of Shazeer et al.'s *Outrageously Large Neural Networks* / Switch Transformer line ([arXiv:1701.06538](https://arxiv.org/abs/1701.06538), [arXiv:2101.03961](https://arxiv.org/abs/2101.03961)). Same sparsity idea, opposite scale target: **fit the active working set in L2 and issue a few large GEMMs**, not a trillion stored params on a TPU mesh.

Author caveat (read this before treating the PDF as gospel): Claude Code co-wrote architecture, experiments, and the paper. Diamos says Claude is "not as good as a great MLE at debugging MoE," made "bone headed mistakes," and the prose is "a bit LLMy," **but the main points and numbers are correct**. The paper is "a summary of the transcripts." Title is his; clickbait is "a tradition in ML."

---

## 2. Who is running this

Greg Diamos (`@GregoryDiamos`, bio: "I build AI supercomputers")
- CUDA / SM architect at NVIDIA (incl. SIMT independent thread scheduling on Volta).
- Founding engineer, Baidu SVAIL: Deep Speech, Deep Voice, early large-scale GPU training; often credited with an early scaling-laws writeup pre-Kaplan.
- Co-founder of [MLPerf / MLCommons](https://mlcommons.org/). Landing AI, Lamini (enterprise fine-tuning), advisor Celestial AI, AMD Fellow, ScalarLM / Relational AI / TensorWave orbit.
- PhD Georgia Tech (GPU-Ocelot dynamic compiler).

This matters: the design is a **compiler/roofline paper wearing an LM costume**. Architecture choices are justified in microseconds of GEMM dispatch and L2 residency, not in "we tried GQA because Llama did."

---

## 3. Artifact map (what actually shipped)

| Artifact | Role |
|---|---|
| [`paper.pdf`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf) (288 kB) | Narrative + eval table. Co-authored by Claude Opus 5. |
| [`model.safetensors`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) | bf16 weights, ~15 MB |
| [`tinylab/`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/tree/main) | Custom model code. **Not** Hugging Face Transformers-native. |
| [`example.py`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/example.py) | Canonical inference. Prompt template + vocab mask. |
| [`generation.json`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) | Decode settings + **800 banned token IDs** |
| [`tokenizer.json`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) | 16,384 BPE (`tokenizers.Tokenizer.from_file`) |
| [`training_config.yaml`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/training_config.yaml) | Last-stage (QA SFT) trainer |
| Sibling export name | `gdiamos/m2-reasoning` / `sft-qa-v2-stacked-20260906T163025` (HF 401 when fetched; may be private) |

`AutoModelForCausalLM.from_pretrained` **will not work**.

---

## 4. Critical discrepancy: tweets say MoE, shipped instruct ckpt is dense-hybrid

**Do not collapse these two objects.**

### 4.1 Shipped instruct checkpoint (`amx-reasoning-v1-instruct`)

From [`config.json`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/config.json):

```
d_model=256, n_layers=6
layer_types = [lin, swa, swa, lin, swa, lin]
q_heads=2, d_head=32, kv_heads=1
window=256          # sliding-window attention
d_state=32          # log-decay linear attention
d_ff=640
vocab_size=16384
n_experts=0, moe_layers=[], d_ff_e=0, n_shared=0
k_experts=4, route_block=1024   # leftover MoE knobs, unused
act=relu2, readout=tied
sequence_length=4096, doc_isolation=true
model_type=m2r, architectures=["M2RForCausalLM"]
```

Counts on the model card:
- **7,492,448 stored params**
- **3,315,552 active params / token**
- Attention mix: **chunked sliding-window + log-decay linear attention** (Mamba/RetNet-adjacent state, not full softmax over 4k)

So the public QA model is a **tiny hybrid linear/SWA transformer**, not an MoE.

### 4.2 Pretrain / emergence experiments (thread + HN + paper abstract)

Diamos and the paper abstract describe a **block-routed MoE**:
- ~**3.65M active** params (paper abstract) / "3M active parameter MoE" (HN)
- **E = 128 experts**, block-routed
- Behaviors "begin learning" at **259M tokens (~9 hours on one core)**
- In-context induction **93% vs 7% chance**
- Positional shift **90%**
- Two-digit addition **47% vs 23% chance**
- Throughput cited: **6,616 tok/s train** on one AMX core; later tweet **14,572 tok/s** when active params fit L2 (basic bf16; "possible to make active param count higher through better weight compression")
- Pretrain corpus: **4.91B NVIDIA Nemotron tokens**
- Tokens per active param at 4.91B: **~1,481** (overtrained vs Chinchilla on purpose — optimize inference $, not train $)

**Agent implication:** reproduce *emergence* on the MoE shape; reproduce *QA numbers* on the dense-hybrid instruct ckpt. The leftover `n_experts` / `route_block` / `grow_by` fields in config are the breadcrumb that the trainer still speaks MoE.

---

## 5. Hardware roofline (the actual design spec)

Quoted design constraint from the model card:

> One AMX core sustains roughly **2,231 GF/s** of bf16 matrix multiply at these dimensions but pays a **1.4–1.5 µs floor per GEMM dispatch**, so every design choice is about issuing **few large matrix multiplies rather than many small ones**.

Consequences baked into the net:
- Fat-enough GEMMs (`d_model=256`, `d_ff=640`, SWA window 256) so AMX tiles are utilized.
- Few layers (6), interleaved `lin`/`swa` so you don't pay full quadratic attention.
- GQA-ish 2 query heads / 1 KV head, `d_head=32`.
- Tied embedding/readout.
- `OMP_NUM_THREADS=1` — one physical core, AMX owned by that thread. This is a **strong-scaling / per-core** experiment, not a "use all 64 Xeon cores as one trainer."
- Later claim: **fit active params in L2** → 14.5k tok/s. Cache geometry is a first-class hyperparameter.

AMX background (for kernel work):
- Introduced Sapphire Rapids (4th Xeon), present on Emerald Rapids (5th Xeon). TMUL unit, 8 tile registers, `tdpbf16ps` for bf16→fp32 accumulate. Peak AMX-bf16 is on the order of **thousands of GFLOP/s per core**, ~16× AVX-512 on paper; delivered depends on tile config + dispatch. Good intros: [Fixstars AMX explainer](https://blog.us.fixstars.com/intel-amx-advanced-matrix-extension-explained-introduction/), [ISA/GEMM survey arXiv:2506.11728](https://arxiv.org/pdf/2506.11728), [Emerald Rapids review](https://www.tomshardware.com/pc-components/cpus/intel-emerald-rapids-5th-gen-xeon-platinum-8592-review-64-cores-320mb-of-l3-and-350w-tdp).
- Software paths already in the wild: ggml/llama.cpp AMX backend ([whisper.cpp commit notes](https://huggingface.co/spaces/natasa365/whisper.cpp/commit/3732429591d91c7fcdc3cdd305edd23bc14ef8c8)), oneDNN, Intel Extension for PyTorch. Diamos's stack is **PyTorch + `torch.compile` + bf16 + sampled softmax**, not ggml.

Diamos's systems aside (thread): "I can buy CPUs with hundreds of cores today. AMX is the unlock. Back in Knights Landing we didn't know about tensor cores." Treat **per-core AMX as a new accelerator class**, not "CPU inference of GPU models."

---

## 6. Architecture details worth stealing

Hybrid mixer stack (`lin, swa, swa, lin, swa, lin`):
- **`swa`**: sliding-window attention, window **256**. Cheap local token mixing. With packed multi-doc sequences this *will leak across documents* unless isolated.
- **`lin`**: **log-decay linear attention**, state size **`d_state=32`**. Recurrent-style compression of history; cheap long-range.
- **`doc_isolation: true`**: mandatory. Training window packs many docs; SWA otherwise attends into neighbors and linear attention carries state across the whole window.
- RoPE `base=10000`, RMSNorm `eps=1e-6`.
- Activation **`relu2`** (squared ReLU / ReLU²), not SwiGLU — cheaper, AMX-friendly, no gate projection.
- Context **4096** at train; packed docs, not one long document.

Why linear + SWA at this size: full softmax attention at 4k with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H, MiniMax-01, Qwen linear hybrids — but here the constraint is **one TMUL**, not an H100.

MoE variant (from thread, not this ckpt):
- Block-routed, **E=128**, route block size in config leftover **`route_block: 1024`**.
- `gate: softmax`, `balance_coef: 0.01`, `route_stat: prefix`, `grow_by: 0.6`, `e_start: 0`.
- Prefix routing + block routing = **amortize router over 1024 tokens**, i.e. one routing decision per block so you don't issue 128 tiny expert GEMMs per token. That is the AMX-dispatch move. Compare to token-wise top-k MoE (Mixtral, DeepSeek) which is GPU-batch friendly and CPU-dispatch hostile.
- Related small-MoE lit to read before reinventing routing: [CoSMoEs (Meta, on-device MoE, 200M / 1.4B active)](https://arxiv.org/pdf/2503.00245), DeepSeek-style expert grouping, [MoX routing on direct-connect](https://arxiv.org/pdf/2607.20220).

---

## 7. Training recipe (copyable)

### 7.1 Three-stage lineage (instruct ckpt)

| Stage | Tokens | What it bought |
|---|---:|---|
| Pretrain | 4,910,000,000 | Teacher-forced top-1 **43.4%**. **Cannot generate** — repetition basin within ~5 free-run tokens |
| Instruction SFT | 250,000,000 | Stop-on-EOT **0% → 52.5%**, Dolly F1 **0.3% → 12.8%** |
| QA SFT (this ckpt) | 250,000,000 | Passage-grounded QA + abstention |

Total ≈ **5.41B tokens**, ≈ **1,481 tokens / active param**.

Stacking order matters: QA on top of instruct, not on base, was worth **+1.3 EM, +2.2 F1, −8.7 over-abstention**.

### 7.2 Last-stage optimizer ([`training_config.yaml`](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/training_config.yaml))

```
lr: 1.5e-4, min_lr_ratio: 0.1, warmup: 2000
Adam β=(0.9, 0.95), wd=0.1, grad_clip=1.0
tokens_per_step: 4096   # = sequence_length; one packed sequence / step / core
total_tokens: 250e6
dtype: bf16, compile: true, seed: 0
loss: sampled softmax
  full_positions: 4096, full_chunk: 512
  n_negatives: 128, negatives: unigram
  recluster_every: 500, pool_every: 50
  pool_clusters: 32, pool_size: 2048
cache_limit_gb: 0.5
```

**Sampled softmax + unigram proposal** is load-bearing. Vocab is 16k but a huge tail never appears in the tiny curated mix. Untrained rows are never drawn as negatives, so they win argmax when the model is uncertain (`' ballo'`, `'Frequently'` in 29% of DROP answers without the mask). This is why `generation.json` ships **800 banned token IDs**. Mask lifts EM **15.3 → 18.2** and F1 **19.6 → 23.2**.

If you continue pretrain or change the mix, **rebuild the ban list from empirical token frequency**, or switch to full softmax / adaptive softmax / a closed output vocab.

### 7.3 Data philosophy (the real lever)

Diamos, thread: "Data is doing more of the work than it used to. Every source in our mixture is a curated artifact built with large models. Training a model this small on them is distillation. When models of this size were last studied seriously such corpora did not exist."

"Curation is the main lever, now feasible with Claude." "Claude can write scripts to emphasize the reasoning parts of the data. This wouldn't be feasible in the early days of LLM datasets like Common Crawl."

Methodological stance he fought Claude on:
> Claude: it's too small to learn X!  
> Greg: Does X appear in the dataset?  
> Claude: Yes.  
> Greg: What if we isolate X, does it learn?  
> Claude: I can't believe it did.

**Working hypothesis for agents:** at 3M active params, capability ≈ **whether the behavior is dense in the mix**, not whether the architecture "has enough capacity" in the 2020 sense. Isolate the skill in the data, measure emergence vs token budget, then mix.

QA-stage mix (250M tokens):

| Source | Tokens | Share |
|---|---:|---|
| `instruction.qa` | 220M | 88.0% |
| `instruction.task_add` | 4.75M | 1.9% |
| `instruction.code_reasoning` | 4.50M | 1.8% |
| `instruction.task_induct` | 4.50M | 1.8% |
| `instruction.task_shift` | 4.50M | 1.8% |
| `instruction.github_code` | 3.75M | 1.5% |
| `instruction.tulu_sft` | 2.50M | 1.0% |
| `instruction.instruct_sft` | 2.50M | 1.0% |
| `instruction.web` | 2.00M | 0.8% |
| `instruction.math` | 1.00M | 0.4% |

Skill probes (`task_induct`, `task_shift`, `task_add`) are first-class mixture components, not eval-only. That is how they got 93/90/47% on those behaviors at 259M tokens.

Pretrain tokens cited as **NVIDIA Nemotron**. Public family:
- [Nemotron-CC](https://developer.nvidia.com/blog/announcing-nemotron-cc-a-trillion-token-english-language-dataset-for-llm-pretraining/) (~6.3T, incl. 1.9T synthetic)
- [Nemotron-Pretraining-Dataset-v1 / Nano 2 post](https://research.nvidia.com/labs/adlr/NVIDIA-Nemotron-Nano-2/) (~6.6T: CC + synthetic CC + diverse QA + math + code SFT)
- [nvidia/Nemotron-Pretraining-SFT-v1](https://huggingface.co/datasets/nvidia/Nemotron-Pretraining-SFT-v1)

You will not replay his exact 4.91B slice; you *can* replay the idea: **high-quality, LLM-rephrased, skill-tagged mix**, not raw C4.

---

## 8. Measured capabilities and named failures

### 8.1 Synthetic skill probes (paper abstract / thread)

At 259M tokens, block-routed MoE E=128:
- In-context induction / copying: **93%** (chance 7%)
- Positional shift: **90%**
- Two-digit addition: **47%** (chance 23%)

These are the "behaviours appear early" result. Old small-model papers did not have (a) synthetic skill slices or (b) distilled corpora. Do not compare to GPT-2-small trained on WebText and call it a contradiction.

### 8.2 Held-out extractive QA (shipped instruct ckpt, greedy + mask)

| Source | n | EM | F1 | Over-abstain | Missed abstain |
|---|---:|---:|---:|---:|---|
| DROP | 200 | **25.0%** | 27.3% | 0.0% | — |
| SQuAD v2 | 200 | 18.1% | 24.2% | 31.2% | **62.9%** |
| Dolly | 79 | 1.3% | 11.1% | 30.4% | — |
| All | 479 | **18.2%** | **23.2%** | 16.1% | 62.9% |

DROP majority baseline cited at **7.5%** EM. Model **retrieves and compares; it cannot calculate**. Canonical miss: "How many years did Manipur raid the Upper Chindwin region?" → `4` vs reference `46` — dates are in the passage, subtraction does not happen.

SQuAD v2: span extraction works; **adversarial unanswerables mostly do not** (62.9% missed abstain).

Author framing: "weak by contemporary standards and surprising for its size… remaining failures are specific and nameable rather than general incompetence."

### 8.3 Generation pathology of the base model

Base after 4.91B: well-calibrated teacher-forced (top-1 43.4%), **unusable open-loop** (repeats after ~5 tokens). Stopping is an SFT skill, not a pretrain skill, at this scale. Any agent building a "foundation" checkpoint must plan an explicit stop/EOT stage before chatting.

Prompt contract for the instruct ckpt (`tinylab.data.templates.render_prompt`):
```
{question}

{passage}
```
Model already emits BOS — **do not prepend BOS**. Stop on `EOT`. Greedy only. `thinking=False` in the shipped template.

---

## 9. Throughput and cost model (plan the next run here)

Published numbers:
- Train: **6,616 tok/s** on one Emerald Rapids core (AMX bf16, `OMP_NUM_THREADS=1`)
- 259M tokens ≈ **9 hours** on one core
- 4.91B tokens ≈ **~8.6 days** on one core at 6,616 tok/s
- Infer / cache-resident variant: **14,572 tok/s**
- Diamos planning number: **~6k tok/s/core**, multi-trillion foundation on a **32-core CPU ≈ a couple of months**
- Weights: **15 MB bf16**. This is email-sized. Distill, ship, page, or embed in a data-processing binary.

Scaling geometry to attack:
- Weak scaling: N independent cores = N independent runs (data-parallel over cores with no interconnect if you don't need sync). Perfect for mixture ablations.
- Strong scaling: probably not the point; GEMM is already single-core AMX.
- Expert-parallel MoE across cores is possible but fights the "L2-resident active set" thesis unless routing is sticky (block route + expert affinity).

Compression note from Diamos: numbers are **plain bf16**. Higher active-param count is available if you compress weights and keep the AMX working set in L2 (quant, packing, shared experts). Natural next kernels: AMX-int8 tiles, nv/mx fp formats if the CPU exposes them, or packed expert paging as in [Cambrian continuum / llama.cpp MoE paging](https://github.com/CambrianTech/continuum).

---

## 10. Intellectual neighborhood (what to read before you fork)

### Hardware-shaped tiny models
- This work's thesis: **derive the net from a single-core roofline, train on that same core**.
- Parallel 2026 CPU-native line: [reaperdoesntknow/Structure-Over-Scale](https://huggingface.co/reaperdoesntknow/Structure-Over-Scale) — 15 models, four families (MoA, Qemma, SAGI, DiscoverLM), $24 on one EPYC 9454P, sparse activation 0.02–7%/token. Different ideology (FP32 purity, geometric constraints) but same "CPU is the cluster" bet.
- Liquid AI / liquid neural nets: device-native foundation models, inductive bias stronger at small scale ([Hasani talk](https://www.youtube.com/watch?v=Vvad9lpEy8Q)).
- Gemma 4 on-device MoE sizes (E2B / E4B / 26B-A4B): [google/gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it). Useful as an upper envelope, not a recipe.

### Classic small-model + emergence
- Kaplan / Hoffmann scaling laws — this run **intentionally overtrains** (1.5k tokens/param) because the objective is **decode cost**, not train-optimal loss.
- Chinchilla vs inference-optimal (Llama 3, Qwen, Nemotron practice of 15T+ on 8B). Diamos is running that play at 3M.
- Induction heads / ICL circuits (Olsson et al., Anthropic): the 93% induction number is the thing to instrument with probes.
- Tiny arithmetic: Papailiopoulos-style "how many params to add n-digit numbers" ([talk](https://www.youtube.com/watch?v=COJg_hKqMTs) — they drove 10-digit addition down to a **6-parameter** transformer). Separates "arithmetic is in the data + architecture" from "you need scale." Diamos's 47% two-digit add at 259M tokens is the LM-shaped version of that question.
- Specialized tiny reasoners beating frontier models on narrow formal games (Sudoku-Extreme 800K params vs GPT-5.4/Opus 0%) — transfer is the open problem, not in-domain score.

### MoE, inverted
- Shazeer 2017 *Outrageously Large Neural Networks* and Fedus/Zoph/Shazeer Switch Transformer ([arXiv:2101.03961](https://arxiv.org/abs/2101.03961)): sparsity to grow **stored** params at constant FLOP. Diamos uses sparsity (when he uses it) to keep **active** params inside L2.
- Block / prefix routing vs token-wise top-k: your default should be **block route** on CPU.
- CoSMoEs: expert specialization + block-wise selection to cut offload traffic.

### Data as distillation
- Tiny models trained on LLM-curated mixes *are* distillations even with no logit-matching teacher. Nemotron-CC synthetic rephrase (Qwen3-30B-A3B), Tulu SFT, Diverse QA — all teacher artifacts.
- Implication: **the teacher is in the data pipeline**, so ablations must hold the mix fixed when you change architecture, and hold architecture fixed when you change the mix. Otherwise you will attribute Claude's curation to AMX.

### Linear / hybrid attention
- RetNet, RWKV, Mamba-2, Griffin, Hymba, Nemotron-H (Mamba-2 + sparse GQA + MoE — see [Raschka LLM Architecture Gallery](https://sebastianraschka.com/llm-architecture-gallery/)). Diamos's `lin` layer is a log-decay linear attention with d_state=32; compare kernels and stability before rewriting it.

---

## 11. How to run, fork, and not fool yourself

### Run the shipped model
```bash
hf download gdiamos/amx-reasoning-v1-instruct --local-dir amx-reasoning-v1-instruct
cd amx-reasoning-v1-instruct
pip install -r requirements.txt
python example.py
```
Non-optional: `render_prompt` from `tinylab.data.templates`, ban-list from `generation.json`, greedy, stop on EOT.

### Minimum honest eval suite (so new runs are comparable)
1. **Skill probes** at 50M / 100M / 259M / 1B / 4.91B tokens: induction, positional shift, n-digit add, copy. Report vs chance.
2. **Teacher-forced top-1 / loss** on a frozen held-out Nemotron slice.
3. **Open-loop repetition time** (tokens until repeat) — base-model health.
4. **Stop-on-EOT rate** after SFT.
5. DROP / SQuAD v2 / Dolly with **and without** the vocab mask.
6. Name the failure: retrieval vs comparison vs arithmetic vs abstention.
7. Tok/s on one core with `OMP_NUM_THREADS=1`, plus L2 miss rate if you can perf-counter it.

### High-value next experiments (the actual research program)

1. **Trillion-token tiny foundation on 32 cores.** Same shape, Nemotron-class mix, 2–3 months. Ask: does arithmetic finally click, or is it an architectural ceiling?
2. **Publish the MoE pretrain ckpt**, not just the dense instruct head. Without it the 93/90/47 numbers are not reproducible from weights.
3. **Skill isolation ablations.** Remove `task_add` from the mix; does two-digit add still emerge from Nemotron math? Diamos already knows the answer is "usually no at this size." Quantify.
4. **Vocab surgery.** 16k BPE + sampled softmax + ban list is a pile of hacks. Try a closed 4k–8k vocab built from the mix, or a character/byte fallback for OOVs.
5. **Calculator / toolhead.** The named DROP failure is subtraction. A 3M LM that *calls* a 20-line ALU is more useful than a 30M LM that kinda adds.
6. **Compression + L2.** INT8 AMX tiles, expert paging, shared+routed split. Goal: raise active params without leaving L2, keep ≥10k tok/s.
7. **Doc-isolated linear state.** Linear attention carrying state across packed docs is a silent eval contaminant if `doc_isolation` flips off. Fuzz this.
8. **Multi-core data-parallel with no allreduce** for mixture search: 64 cores = 64 mixes overnight. This is the comparative advantage vs GPU queues.
9. **Teacher-free vs teacher-in-the-data.** Train the same net on raw CC vs Nemotron-rephrased vs skill-synth. Plot emergence curves. This is the paper the field actually needs.
10. **Don't ship the base as a chatbot.** Plan SFT for stopping before you announce "a model."

### Engineering tripwires Claude already hit
- MoE debugging is where the LLM co-author failed. Load-balance, expert collapse, router noise, block-size vs sequence packing — keep a human in that loop or write invariant tests (`balance_coef` actually moving expert histograms, no dead experts after 50M tokens).
- Sampled-softmax ghost tokens.
- Packed-doc attention leakage.
- Reporting train tok/s and decode tok/s as if they were the same.
- Treating 18% EM as a product metric. It is a **capacity-existence** metric.

---

## 12. Prompt / wiki block you can drop into Hermes

```text
Project: outrageously-small-amx-lm
North star: derive LM architecture from one Intel AMX core roofline
  (~2.2 TFLOP/s bf16, 1.4–1.5 µs GEMM dispatch, L2-resident active set),
  train on that same core, push emergence-vs-tokens not leaderboard score.

Canonical numbers:
- shipped instruct: 7.49M stored / 3.32M active, d=256, 6 layers
  lin/swa hybrid, vocab 16384, 15MB bf16
- train 6616 tok/s/core; L2-fit decode 14572 tok/s
- 4.91B Nemotron pretrain + 250M instruct + 250M QA
- probes @259M tok (MoE E=128): induction 93%, shift 90%, add2 47%
- QA ckpt: DROP 25.0 EM, overall 18.2 EM / 23.2 F1
- failure: retrieves, compares, does not calculate; SQuAD unanswerables fail

Do not confuse the dense-hybrid instruct ckpt (n_experts=0) with the
block-routed MoE pretrain experiment.

Data rule: isolate skill X in the mix before concluding the model
"cannot learn X". Curation is the lever.

Code: HF gdiamos/amx-reasoning-v1-instruct (tinylab/, example.py).
Paper: same repo paper.pdf. Thread: x.com/GregoryDiamos/status/2096873745420075020
```

---

## 13. Link dump (ingest these)

**Primary**
- https://huggingface.co/gdiamos/amx-reasoning-v1-instruct
- https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf
- https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/config.json
- https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/training_config.yaml
- https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/README.md
- https://x.com/GregoryDiamos/status/2096873745420075020
- https://news.ycombinator.com/item?id=49595152

**Person / systems context**
- https://goaiiq.com/member/gregory-diamos/
- https://www.mwcbarcelona.com/agenda/speakers/18103-greg-diamos
- https://www.hpcwire.com/2016/06/20/interview-greg-diamos-senior-researcher-silicon-valley-ai-lab-baidu/
- https://www.linkedin.com/in/gregory-diamos-1a8b9083

**Hardware**
- https://blog.us.fixstars.com/intel-amx-advanced-matrix-extension-explained-introduction/
- https://arxiv.org/pdf/2506.11728
- https://www.tomshardware.com/pc-components/cpus/intel-emerald-rapids-5th-gen-xeon-platinum-8592-review-64-cores-320mb-of-l3-and-350w-tdp

**Data**
- https://research.nvidia.com/labs/adlr/NVIDIA-Nemotron-Nano-2/
- https://developer.nvidia.com/blog/announcing-nemotron-cc-a-trillion-token-english-language-dataset-for-llm-pretraining/
- https://huggingface.co/datasets/nvidia/Nemotron-Pretraining-SFT-v1
- https://huggingface.co/blog/nvidia/nvidia-math-multi-lingual-pretraining

**MoE / architecture**
- https://arxiv.org/abs/2101.03961
- https://arxiv.org/pdf/2503.00245
- https://sebastianraschka.com/llm-architecture-gallery/
- https://github.com/CambrianTech/continuum

**Adjacent tiny-on-CPU / tiny-reasoner**
- https://huggingface.co/reaperdoesntknow/Structure-Over-Scale
- https://huggingface.co/google/gemma-4-26B-A4B-it

---

## 14. One-paragraph verdict for the agent

This is not a claim that a 3M model is GPT-class. It is a claim that **2026 data + AMX roofline + skill-isolated mixes** make 2018-era "tiny LMs are toys" obsolete, that **basic ICL/position/arithmetic show up by a few hundred million tokens**, that **loss is still falling at 5B**, and that a **32-core CPU is a legitimate foundation-model instrument** if you design the net for one TMUL and L2. The public instruct checkpoint is a dense hybrid QA head with named failures (arithmetic, unanswerables, ghost tokens). The more interesting object — the 128-expert block-routed pretrain — is only partially published. The correct next move is to **open-source that pretrain, freeze a skill-probe suite, and spend a month of core-time on mix-vs-architecture ablations**, not to argue about 18% EM.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
