# MarsMV4: mechanisms, evidence, and a laptop reproduction guide

*Report date: Fri Dec 25, 2026 (PT). All post times are in Pacific Time (PT, UTC-8). Repo commit studied: [`420e29b`](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md), the only commit (author "evaccorp", 2026-12-25 13:23 PT).*

**How to read this report.** It is written in short, plain sentences so that a small local model can follow it. Every fact has a link. Each claim carries one evidence label:

| Label | Meaning |
| :--- | :--- |
| **shown in code** | The mechanism exists in the released source code (link to file and line). |
| **demonstrated with logs or benchmarks** | A table, log or screenshot shows a measured result. Some of these I re-ran myself (marked **[re-run here]**). |
| **author assertion only** | Stated in a post or doc, with no code, data or logs to check it. |
| **contradicted** | The code, the data, or the author's own numbers disagree with the claim. |
| **could not access** | The source could not be fetched or read. |

The brief asked me to assume the claims are true and to research them in that spirit. I did that. I still label every claim honestly. Where something is hype, role-play or cannot be tested, I say so plainly.

**What I ran myself on this box (no GPU, x86-64 CPU with AVX2/BMI2):**
- Built the pure-CPU reference from source: `g++ -O3 -std=c++20 -march=native -fopenmp -Isrc src/marsv4_cpu.cpp`. Logs are in `/workspace/reports/marsmv4/cpu_build/`.
- `marsv4_cpu test --full` passes all 5 gates. Probe-400: Leg 100.0%, Top1 43.2%, Near 63.5%, ValS 93.9%, MAE 0.350 (FP32) / 0.350 (Q1.15) / 0.349 (INT8). This matches the [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L136) exactly.
- `marsv4_cpu bench`: 0.954 ms per board on 1 AVX2 core (1,048 boards/s).
- `marsv4_cpu eval` on the start position: best move f5, value +0.513 (winrate 75.6%), margin +6.0 discs. Note: [Othello is weakly solved as a draw](https://arxiv.org/abs/2310.19387), so a +6 disc opening estimate is off (small issue).
- Dataset SHA-256 check passes ([SHA256SUMS.txt](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/data/SHA256SUMS.txt)).
- **Leak check** ([script](analysis/leak_check.py), [output](analysis/leak_check.txt)). I put every board in a canonical form under the 8 board symmetries (D4). Then I checked whether each validation board appears in the training part of `eg_master_v4_clean_v4.egd4`:
  - Val-4K tail: 0 / 4,000 found in train (clean).
  - `val_l22_clean.egd4`: 0 / 1,000 (clean).
  - `val_l22_dagger_1k.egd4`: **971 / 1,000 (97.1%) found in train**. The README calls this file ["held-out"](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L199). That is **contradicted**.
  - `othello8_val_probe_400.bin` ("OOD"): 15 / 400 (3.75%) found in train.
- **Confidence intervals** for the match results ([script](analysis/score_ci.py), [output](analysis/score_ci.txt)). The headline 120-32-104 over 256 games vs Egaroucid L20 gives a score of 0.531, 95% CI [0.474, 0.588], or **-18 to +62 Elo**. This **does not separate from an even match**. No match in the README has a lower CI bound above 50%.

---

## 1. TL;DR

**What it claims to be.** "MarsMV4" is presented as "the world's best cybernetic Othello player" ([announcement](https://x.com/cirnosad/status/2136609816579912117)). It is described as a "native-S² spinor" network driven by a physics equation, the Landau–Lifshitz–Gilbert (LLG) equation. It is said to have been found by "analytical reduction through SVD", to beat Egaroucid Level 20, and to have an "Elo above 2800" ([post](https://x.com/cirnosad/status/2135400430343762151)). The surrounding posts claim the same "physics" approach shrinks LLMs 100-1000x ([post](https://x.com/cirnosad/status/2133524059229130990)).

**What it is mechanically (shown in code).** MarsMV4 is a real, carefully engineered, small Othello engine:
1. **A 32,666-parameter policy/value network** ([param table](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L91)). Each square holds 24 unit 3-vectors ("spinors" on the sphere S²). The layers are:
   - softmax attention over the 64 squares;
   - a learned relative-position bias built from 11 fixed, hand-chosen 64×64 lattice operators;
   - a small per-square MLP.
   Each update is applied with a norm-preserving "rotate, then pull toward the field" step (the "Cayley–Möbius LLG" step). The two layer sets are re-used (looped) 3 + 6 times, then pooled into 15 board regions.
2. **Supervised distillation.** The net is trained to copy Egaroucid's move scores on 676,608 boards ([data format](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L7981-L7990), [target code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9062-L9099)). It is not trained by self-play.
3. **A strong classical search stack around the net:**
   - a GPU Monte-Carlo tree search (PUCT, virtual loss, one shared tree);
   - a multi-threaded CPU exact endgame solver, on by default at ≤16 empties (exact) and ≤23 empties (win/draw/loss) ([defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L6963)).

**How strong is the evidence?**
- **Solid:** the code exists and builds. The math invariants are real: unit norm, D4 symmetry, and Q1.15/INT8 parity **[re-run here]**.
- **Weak, in three ways:**
  - The playing-strength claim rests on tables with no game records. Its CIs overlap 50% (see above).
  - It was measured with a 450 W GPU plus a 16-thread solver against a CPU-only opponent ([the author's own analysis](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L195)).
  - Without the solver, the engine scores only 42.19% vs L18 and 38.28% vs L22 ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L118)).
- **Not shown in the repo:**
  - the "zero-parameter equation" and the "4K params beat SotA 90%" story ([lab note](https://x.com/cirnosad/status/2133913027875635691));
  - the "SVD analytical reduction" pipeline;
  - all LLM, chess, Go and Hex results.
  These are author assertions. Several are LLM chat screenshots.
- **Contradicted:**
  - the self-play story (the author later says ["self-play doesn't work as well"](https://x.com/cirnosad/status/2136707609818448239));
  - "no additional parameters" in upper layers;
  - "zero magic numbers";
  - the "held-out" DAgger file.

**Mechanically, in one line:** MarsMV4 is a tiny, D4-equivariant, weight-tied attention network. Its hidden states are constrained to unit vectors, it is distilled from a strong engine, and it is wrapped in fast GPU MCTS plus an exact endgame solver. Every piece has well-known prior art, listed in `3.

---

## 2. Source map

### 2.1 Repository and web sources

| Source | Author / owner | Date | One-line summary | Evidence | Link |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MarsMV4 repo (1 commit, 27,134 lines of C++/CUDA/Metal) | evaccorp ("EVAC Corporation", account created 2025-03-12, 1 public repo) | 2026-12-25 | Othello engine: net, GPU MCTS, CPU solver, trainer, 58 MB data, weights | shown in code | [repo](https://github.com/evaccorp/MarsMV4) |
| README.md | evaccorp | 2026-12-25 | Headline claims, benchmark tables, training commands | benchmarks (no raw logs) | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md) |
| ARCHITECTURE.md | evaccorp | 2026-12-25 | Equations, param budget, RTX 4090 vs M4 Max, "teacher ceiling" analysis | shown in code + benchmarks | [ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md) |
| LICENSE "MITNC-1.0" | evaccorp | 2026-12-25 | MIT plus a clause excluding Anthropic and its tools | n/a | [LICENSE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/LICENSE) |
| GitHub forks (11) | various | 2026-12-25/26 | All forks have the same push time as upstream; no new commits seen | n/a | [forks API](https://api.github.com/repos/evaccorp/MarsMV4/forks) |
| GitHub issues | — | — | None at time of check | n/a | [issues](https://github.com/evaccorp/MarsMV4/issues) |
| "Relativistic Soliton Mechanics" (cirnosad's "paper") | Korobochka (cirnosad) | 2025-12-31 | Physics paper linked by the author as the foundation ([post](https://x.com/cirnosad/status/2006394514479730765), [post](https://x.com/cirnosad/status/2136634451933474830)) | read in full later from the PDF (the first fetches got a 403); see §3.15 | [zenodo](https://zenodo.org/records/18109461), [DOI](https://doi.org/10.5281/zenodo.18109461), [local PDF](sources/zenodo_18109461_draft.pdf) |
| Egaroucid docs | Takuto Yamana | — | The opponent engine. "Level" sets midgame depth, when exact endgame search starts, and the pruning confidence | reference | [usage](https://www.egaroucid.nyanyan.dev/en/usage/), [GitHub](https://github.com/Nyanyan/Egaroucid) |

### 2.2 The 45 listed X posts (sorted by time)

Summaries describe post text and the attached images, which I viewed. "Neon" in these posts refers to a Google Gemini model the authors used ([example](https://x.com/cirnosad/status/2136723266647494875)).

| Post | Time | Summary | Evidence |
| :--- | :--- | :--- | :--- |
| [@cirnosad 2131887819220246641](https://x.com/cirnosad/status/2131887819220246641) | 2026-12-12 15:03 PT | 'AI101' essay opener (history of cybernetics/AI). Opinion and political rhetoric; no technical claim. | n/a (opinion) |
| [@cirnosad 2133523369685619191](https://x.com/cirnosad/status/2133523369685619191) | 2026-12-17 03:23 PT | 'It's too late to stop me now', quoting a 2025 post 'The plasma is alive'. The image is an LLM chat calling plasma a 'looped-attention solver'. | author assertion only (unfalsifiable) |
| [@cirnosad 2133524059229130990](https://x.com/cirnosad/status/2133524059229130990) | 2026-12-17 03:25 PT | Claims models that are '1000x smaller, 100x faster, 10x better' than SotA, produced in 1/100th the time. | author assertion only |
| [@cirnosad 2133913027875635691](https://x.com/cirnosad/status/2133913027875635691) | 2026-12-18 05:11 PT | 'Lab note' story: a 32K-param Othello model trained by self-play; looping one layer; a realization that the loop is a discretized physics ODE; 16K then 4K params beating SotA 90%; a zero-parameter equation winning 60-75%. Attached video (600 s) not reviewed. | contradicted (the release is 32,666 params, trained by distillation, 53% vs L20; zero-param model not released) |
| [@Revedelune9 2134545045051121888](https://x.com/Revedelune9/status/2134545045051121888) | 2026-12-19 23:02 PT | Says they derived equations from converging weights, can run them on CPU and 'find better model'. | author assertion only |
| [@Revedelune9 2134548263890247728](https://x.com/Revedelune9/status/2134548263890247728) | 2026-12-19 23:15 PT | Image of an LLM reply: 'ALREADY sped up our training by ~40x-80x in compute cost'. | author assertion only (LLM output) |
| [@tactical_nook 2135240810555654309](https://x.com/tactical_nook/status/2135240810555654309) | 2026-12-21 21:07 PT | Image: 'Qwen2.5-1.5B merged with zero extra params' scores 32/32 on planning and prompt-injection tests, beating a 27B model. | author assertion only (unrelated to MarsMV4) |
| [@cirnosad 2135345427608469577](https://x.com/cirnosad/status/2135345427608469577) | 2026-12-22 04:03 PT | 'The secret key': remove three 'poisons'. The image names them: (i) single-compartment neuron, (ii) strict spatial locality, (iii) 'Copenhagen collapse / overdamped real vectors'. The post also contains antisemitic conspiracy language. | author assertion only |
| [@cirnosad 2135355355391778831](https://x.com/cirnosad/status/2135355355391778831) | 2026-12-22 04:42 PT | 'Singularity' hype. The image title reads 'Synergy 4: The Closed Neurogenesis ↔ Discovery Compiler Loop'. | author assertion only (hype) |
| [@novipyro 2135360333107843446](https://x.com/novipyro/status/2135360333107843446) | 2026-12-22 05:02 PT | 'Landau–Lifshitz–Gilbert to orbit saddle points is a small change that I missed.' cirnosad calls this the 'first unlocking principle'. | shown in code (LLG step exists in repo) |
| [@cirnosad 2135361028473200770](https://x.com/cirnosad/status/2135361028473200770) | 2026-12-22 05:05 PT | Advice: do theory before experiments. The image shows an LLM saying 'AdamW is almost certainly not optimal… forget Muon'. This matches the repo's MP-2S optimizer. | shown in code (optimizer exists); superiority is author assertion only |
| [@Revedelune9 2135370862220190141](https://x.com/Revedelune9/status/2135370862220190141) | 2026-12-22 05:44 PT | Image of an LLM reply: 'an exact, fundamental geometric term missing from SGD, AdamW, Muon'. | author assertion only (LLM output) |
| [@cirnosad 2135372945803686039](https://x.com/cirnosad/status/2135372945803686039) | 2026-12-22 05:52 PT | 'Continuum equation and the actual physics behind the brain… including sleeping and waking.' | author assertion only (unfalsifiable) |
| [@cirnosad 2135394494866714765](https://x.com/cirnosad/status/2135394494866714765) | 2026-12-22 07:18 PT | 'After creating the world's strongest Othello player (per play time)… LLMs were easier.' | contradicted in part (repo: loses to Egaroucid L22-L26 at equal clock) |
| [@ranvncvlvs_ 2135396987449352583](https://x.com/ranvncvlvs_/status/2135396987449352583) | 2026-12-22 07:28 PT | Gemini replaced a 6-layer Transformer (9.2 MB) with a 401 KB 'Non-Local LLG spin-field core' that beat it on logic and math tasks (75.25% → 96.85% after SVD pruning). | author assertion only (LLM output) |
| [@cirnosad 2135398459943563335](https://x.com/cirnosad/status/2135398459943563335) | 2026-12-22 07:34 PT | Hint: turn transformer training into a 'gain boosted decision tree style training schedule' and 'save on the forward inference (SSD space or RAM needed)'. | author assertion only (vague) |
| [@cirnosad 2135400430343762151](https://x.com/cirnosad/status/2135400430343762151) | 2026-12-22 07:41 PT | Claims a win over Egaroucid Level 20, 'Elo above 2800', a 64 KB model, and training in under 20 min on an RTX 4090. The image is a 'Figure 6' equal-clock ladder (2,176 games). | demonstrated with benchmarks (tables only, no game logs); the Elo 2800 figure is author assertion only |
| [@cirnosad 2135518752976556227](https://x.com/cirnosad/status/2135518752976556227) | 2026-12-22 15:32 PT | 'Neon says I need to sleep.' The image is an LLM praising the 'human-AI workflow' (abductive hunch → physics lift → hostile referee → silicon falsification). | n/a (process) |
| [@cirnosad 2135614657029144992](https://x.com/cirnosad/status/2135614657029144992) | 2026-12-22 21:53 PT | 'Consciousness might be an unstable soliton'; '90% of experiments succeeded'. | author assertion only (unfalsifiable) |
| [@Revedelune9 2135675912389845331](https://x.com/Revedelune9/status/2135675912389845331) | 2026-12-23 01:56 PT | Own model with endgame solver vs Egaroucid: 3W-3D-10L (28.1%, -163 Elo) at 61.7% of Egaroucid's clock. | demonstrated with a benchmark screenshot (a loss) |
| [@cirnosad 2135681809388376316](https://x.com/cirnosad/status/2135681809388376316) | 2026-12-23 02:19 PT | Image 'Empirical propagator discovery': principal modes of learned attention kernels (star, cross, Helmholtz core, four-leaf clover), replaced by analytical Green's functions, plus an audit showing how much of each generation's parameters sat in readout MLPs. Claims the layers on top 'add no additional parameter'. | shown in code (analytical operators); the 'no additional parameter' claim is contradicted (6,808 params per micro stage) |
| [@NameIsSpartacus 2135739223525425320](https://x.com/NameIsSpartacus/status/2135739223525425320) | 2026-12-23 06:08 PT | Physics analogy: the Aharonov-Bohm effect and Wilson loops around a gauge soliton. | n/a (analogy) |
| [@cirnosad 2135885087631946186](https://x.com/cirnosad/status/2135885087631946186) | 2026-12-23 15:47 PT | 'Think in terms of a lattice… a crossbar over that lattice.' | n/a (vague) |
| [@cirnosad 2135892198537458102](https://x.com/cirnosad/status/2135892198537458102) | 2026-12-23 16:15 PT | 'If what I'm working on works', claims to have eliminated hyperparameter search, pre-training, byte encoding and long-range context degradation. | author assertion only (conditional) |
| [@cirnosad 2135893565335306356](https://x.com/cirnosad/status/2135893565335306356) | 2026-12-23 16:21 PT | A 1.51M-param model '+ 8MB side thing' trained in 220 s on an M4 Max. The attached LLM 'Honest Conclusion' says it cannot hold semantics. | author assertion only |
| [@cirnosad 2135896226998727062](https://x.com/cirnosad/status/2135896226998727062) | 2026-12-23 16:31 PT | 'Spectroscopy' finds a 'physics-based analytical layer in the English language'. The image shows an LLM saying SVD 'exposed structure in the learned layers'. | author assertion only |
| [@joaopissad 2135900249998991537](https://x.com/joaopissad/status/2135900249998991537) | 2026-12-23 16:47 PT | War and Peace byte-level run. A 6M RoPE GPT vs a 0.66M 'CarbonBrain': bpb 1.97→1.85 vs GPT 2.45→3.92 from 1x to 8x context; recurrence sweep K=2..5. | demonstrated with logs (screenshot); the baseline looks weak |
| [@cirnosad 2135925914651521208](https://x.com/cirnosad/status/2135925914651521208) | 2026-12-23 18:29 PT | '1.55MB LLM trained on <200MB of data.' The screenshot shows 'CarbonBrain 1.55M neural + 32 MiB hash', and its output is incoherent. | demonstrated with a screenshot (output incoherent; the 32 MiB hash is extra memory) |
| [@joaopissad 2136040635387802013](https://x.com/joaopissad/status/2136040635387802013) | 2026-12-24 02:05 PT | A 280K-param model reaches 1.9686 bits per byte at 16x context and 'beats a 7.46M GPT'; 'ZERO attention'. | author assertion only |
| [@cirnosad 2136043598499971239](https://x.com/cirnosad/status/2136043598499971239) | 2026-12-24 02:17 PT | '128KB chess player, Elo 2380 after 17 minutes of training', reusing the same 'embryo'. | author assertion only |
| [@cirnosad 2136068132074819967](https://x.com/cirnosad/status/2136068132074819967) | 2026-12-24 03:55 PT | Announces 'SpinorFlow' for MCTS board-game models. The image table shows chess_256k 2557 Elo ('CCRL-Blitz-SF19' scale) and a hex9 model at 1761. | author assertion only (not released) |
| [@designerofevery 2136069686114517266](https://x.com/designerofevery/status/2136069686114517266) | 2026-12-24 04:01 PT | Got a 'positive' in under an hour with Neon. The screenshot shows a 6x6 Othello 'Phase 1': a 1,282-param D4-S2-LLG model vs a 108K-param ConvResNet. Its own γ=0 (no damping) ablation matches the full model (61.8% vs 62.2%). | author assertion only |
| [@joaopissad 2136088157460521154](https://x.com/joaopissad/status/2136088157460521154) | 2026-12-24 05:14 PT | 'CarbonVision v3' reaches 86.84% on CIFAR-10 with 472K params (0.47 MiB INT8). | author assertion only |
| [@cirnosad 2136102149012758977](https://x.com/cirnosad/status/2136102149012758977) | 2026-12-24 06:10 PT | Image: Σ_j /v_j⟩⟨k_j/q_i⟩ = (Σ_j /v_j⟩⟨k_j/)/q_i⟩. This is the associativity identity behind linear attention. | established math (Katharopoulos et al. 2020) |
| [@Revedelune9 2136104727155028461](https://x.com/Revedelune9/status/2136104727155028461) | 2026-12-24 06:20 PT | Image is only a header: 'How It Connects Directly to Our Architecture'. | could not access (no content in image) |
| [@designerofevery 2136212326214758595](https://x.com/designerofevery/status/2136212326214758595) | 2026-12-24 13:28 PT | Pasted cirnosad's bra-ket image into Neon. The screenshot compares a 'Pairwise llg' model (3.59M) with an 'Associative Householder-WY' model (3.13M) on TinyStories (val bpb 0.823 vs 0.816). | author assertion only |
| [@Revedelune9 2136260409766388009](https://x.com/Revedelune9/status/2136260409766388009) | 2026-12-24 16:39 PT | '429 KiB lol'. The image is LLM text claiming a chess model at ~3,089-3,132 Elo that beats Stockfish 19 'sf-3000' 62.5%. | author assertion only (LLM output) |
| [@cirnosad 2136274366329708606](https://x.com/cirnosad/status/2136274366329708606) | 2026-12-24 17:34 PT | Compares the work to LeCun's JEPA ('Lagrangians rather than cost functions'). The image is a paper excerpt on the 'Platonic Representation Theorem'. | n/a (opinion) |
| [@WalkureAlice 2136275441686348227](https://x.com/WalkureAlice/status/2136275441686348227) | 2026-12-24 17:38 PT | Chinese-language table: 288 models of 192 params each trained on an i9-13900K; a 'spectral phase direct solve' is ~17x faster than Adam. | author assertion only (task unclear) |
| [@designerofevery 2136424172926456108](https://x.com/designerofevery/status/2136424172926456108) | 2026-12-25 03:29 PT | Explains 'lossless INT8': unit 3-vectors have max/RMS ≤ √3 = 1.732, and W8A8 costs +0.0004/+0.0006 bpb. The √3 bound is correct math. The bpb numbers are screenshots only. | author assertion only |
| [@cirnosad 2136479348039516297](https://x.com/cirnosad/status/2136479348039516297) | 2026-12-25 07:09 PT | 'Largely falsified it just for you', replying to a user whose run found SwiGLU/GELU beat LLG on three benchmarks. The image table claims the spinor beats ViT on Go, Hex and chess. | author assertion only (a critic notes per-metric cherry-picking of variants) |
| [@thebasedcapital 2136499121523724758](https://x.com/thebasedcapital/status/2136499121523724758) | 2026-12-25 08:27 PT | Question about an inference-speed bug in cirnosad's 48.5M 'naive spinor' LLM. | n/a (question) |
| [@Entity__4 2136529061228982459](https://x.com/Entity__4/status/2136529061228982459) | 2026-12-25 10:26 PT | Screenshots of a Grok chat. Grok first calls it sycophancy and names the bra-ket identity as linear attention, then 'eats crow' after seeing the repo ('real engineering underneath the hype'). | n/a (commentary) |
| [@cirnosad 2136609816579912117](https://x.com/cirnosad/status/2136609816579912117) | 2026-12-25 15:47 PT | Announces MarsV4: 'analytical reduction through SVD on top of a clean spinor looped ODE solver followed by MLP'. MIT-NC license; 'paper soon'. | shown in code (repo released; the SVD reduction step is not in the repo) |
| [@designerofevery 2136625538793943307](https://x.com/designerofevery/status/2136625538793943307) | 2026-12-25 16:49 PT | Says they fed screenshots to 'Neon' (a Gemini model) and trained a 3.12 MB TinyStories model on an RTX 4060. Screenshots show a 3.2M-param '2 looped physics blocks' model with val 0.69-0.72 bpb, plus a self-graded scorecard written by an LLM. | author assertion only |

### 2.3 Extra posts found while following threads, quotes and author searches

| Post | Why it matters |
| :--- | :--- |
| [@cirnosad 2136707609818448239](https://x.com/cirnosad/status/2136707609818448239) | "I spent many hours on GCP generating those plays… in Othello, self-play doesn't work as well as it does in games like Go." This confirms distillation and **contradicts** the Dec 18 self-play story. |
| [@cirnosad 2136615250413981978](https://x.com/cirnosad/status/2136615250413981978) | "Beats Egaroucid L20 and is around L22's level… Elo well above 2800, difficult to calibrate." The repo shows -46.4 Elo vs L22 ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L111)). |
| [@cirnosad 2136729651821302106](https://x.com/cirnosad/status/2136729651821302106) | "Who wants to tell them that it's just a broken ODE solution? Paper coming soon!" It quotes a post about [arXiv 2612.25599](https://arxiv.org/abs/2612.25599), which finds that loops in looped LMs mostly refine an existing prediction. |
| [@cirnosad 2135959654081655033](https://x.com/cirnosad/status/2135959654081655033) | "I'll write up a formal proof of LLG <=> Transformer* soon." Not published as of this report. |
| [@cirnosad 2136484150794387708](https://x.com/cirnosad/status/2136484150794387708) | "If you don't use Neon you cannot reproduce my results." |
| [@cirnosad 2136655096406745560](https://x.com/cirnosad/status/2136655096406745560) | "Neon will simply reflect your attitude." This is a useful warning about LLM sycophancy in the replication reports. |
| [@Revedelune9 2136698833069592931](https://x.com/Revedelune9/status/2136698833069592931) | A community "v3" model vs MarsMV4 with the same solver thresholds: 51.56% (n=32), 56.25% (n=24), 50.00% (n=16). Wide CIs ([CI output](analysis/score_ci.txt)). |
| [@Revedelune9 2135010838926999868](https://x.com/Revedelune9/status/2135010838926999868), [2134784500337168618](https://x.com/Revedelune9/status/2134784500337168618), [2134438505896177710](https://x.com/Revedelune9/status/2134438505896177710) | Earlier replications: a 4K-param net beats "othello-zero" 18/20, wins 50%, and beats Edax 4.7 Level 3. Screenshots only. |
| [@KaliYugaEscaper 2136448121420804322](https://x.com/KaliYugaEscaper/status/2136448121420804322) | Critique of the TinyStories table: no plain-transformer column; "K-extrapolation" PPL got worse (9.4→17.0); an AUROC of 0.59 is near chance. |
| [@AUser0P 2135807993556144335](https://x.com/AUser0P/status/2135807993556144335), [2136556276696158444](https://x.com/AUser0P/status/2136556276696158444) | Critique: no γ=0 control and no plain looped-transformer control; the Go/Hex/Chess table picks the best variant per metric. |
| [@Shwetankumar 2135736598092460415](https://x.com/Shwetankumar/status/2135736598092460415) | A ~400 KB "spin core" beat a 9.2 MB transformer on puzzles, but as a Qwen-8B layer swap an iso-parameter adapter beat it, and world trivia collapsed. |
| [@Rolnicek 2135870561230463071](https://x.com/Rolnicek/status/2135870561230463071) | Compared against looped normal layers: "seemed equivalent. Not conclusive." |
| [post 2136127157709791706](https://x.com/i/status/2136127157709791706) | A user's run: "SwiGLU / GELU + proper symmetry beat LLG faster and cleaner" on Tic-Tac-Toe, TinyShakespeare and 6x6→8x8 Othello. cirnosad replied "Largely falsified it just for you". |
| [@mashrafi30 2136481515441881520](https://x.com/mashrafi30/status/2136481515441881520) | Spent 10+ hours trying to reproduce the Othello result and could not. |
| [@arrtificer 2136616655396692014](https://x.com/arrtificer/status/2136616655396692014) | War and Peace: "GPT beat it at 128 bytes", but at 8x context the spinor model held 2.25→2.24 bits/byte while GPT went 2.07→4.13. |
| [@cirnosad 2136489359826411860](https://x.com/cirnosad/status/2136489359826411860) | A 48.5M-param "naive spinor" LLM (10^18 FLOP, 3 h on an RTX 5090). The screenshots show simple arithmetic and key recall; "a bug in inference speed". |
| [@gurtej__gill_ 2136717807723413596](https://x.com/gurtej__gill_/status/2136717807723413596) | Summary of the looped-LM paper [arXiv 2612.25599](https://arxiv.org/abs/2612.25599) (quoted by cirnosad). |

### 2.4 Sources I could not access or only partly covered

- **Zenodo record 18109461** ("Relativistic Soliton Mechanics"): the first WebFetch and curl API fetches got a 403. The PDF was later saved from a browser and read in full; see §3.15 and [tinylab_llm_mechanisms.md §4](tinylab_llm_mechanisms.md).
- **Video in [post 2133913027875635691](https://x.com/cirnosad/status/2133913027875635691)** (600 s): downloaded URL known, but not watched (no video tool here). The text was read in full.
- **Thread coverage:** X search returns at most 25 posts per call. I read one page (up to 25 posts) for each of the 38 conversations. 11 conversations hit that cap, so their threads may have more replies I did not see. I read 626 unique thread posts in total (raw JSON in `sources/x_threads.json`).
- **Quoted post 2136643366041608567** (quoted inside Revedelune9's fork result): not fetched.
- **GitHub API via the HTTP tool** returned 403. I got the same data with curl (`sources/gh_repo.json`, `sources/gh_forks.json`).

---

## 3. Mechanisms of action

The engine has three layers: **data → network → search**. I describe each component. For each, I give what it does, how it works step by step, the code location, and the closest established technique (prior art).

### 3.1 Training data and targets (supervised distillation from Egaroucid)

**What it does.** It turns Egaroucid's move scores into training targets for the policy, value and margin heads.

**How it works, step by step** ([record struct](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L7981-L7990), [target code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9040-L9099)):
1. Each record is 88 bytes: `my`, `opp` bitboards (uint64), `move_score[64]` (int8, "-128 = illegal; else exact Egaroucid disc diff"), `best_score`, `best_sq`, `empty_cnt`, `src_tag`. The file has a 16-byte header with magic `0x34444745` ("EGD4"), a count and the record size 88. I checked: 16 + 680,608 × 88 = 59,893,520 bytes, which matches the file size.
2. Every step applies a random board symmetry (one of 8, D4) to the board and the targets.
3. **Policy target.** Take a softmax over legal moves of `(move_score − max)/T`. T follows a cosine from `temp_start = 1.30` to `temp_end = 0.90` over the epochs ([defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L8822-L8850)). If there is no legal move, the target is "pass" (index 64).
4. **Value target** = `tanh(best_score / 8.5)`. **Margin target** = `clamp(best_score / 64, −1, 1)` ([line 9088](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9088)).
5. **Sample weights.** `close_boost = 1.5` up-weights near-equal positions. `precliff_wt = 1.15` up-weights positions with 17-30 empties.
6. **Loss** = KL(policy target ‖ softmax logits) + λ_leg·BCE(legality) + λ_val·MSE(value) + λ_mar·MSE(margin) ([reference loss](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1790-L1799)). The training loop passes `0.10f, 1.5f, 1.5f` ([line 9102](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9102)).

**My stats on the bundled data** ([output](analysis/egd4_stats.txt)):
- 680,608 boards;
- empties spread over 0-59 (most in 10-39);
- `src_tag` counts 270,380 / 93,030 / 317,198;
- mean |best_score| = 19.7 discs;
- only 63.6% of legal moves carry a score (checked on the first 2,000 boards). Unlabeled legal moves (`-128`) get target probability 0, so the policy target is a soft top-k over Egaroucid's scored moves ([smoke test](analysis/smoke_test_report_code.py)).

**Evidence.**
- Shown in code.
- The author confirms the data were generated with heavy compute: ["many hours on GCP generating those plays"](https://x.com/cirnosad/status/2136707609818448239). That compute is not counted in "trained in under 20 minutes".
- The ARCHITECTURE doc itself calls this ["supervised distillation"](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L214) with a "teacher ceiling".

**Prior art.**
- Knowledge distillation / policy distillation from a stronger engine.
- Egaroucid's own evaluation is also trained from engine-labeled positions ([Egaroucid technical explanation](https://www.egaroucid.nyanyan.dev/ja/technology/explanation/)).
- AlphaZero-style policy/value heads ([AlphaZero](https://arxiv.org/abs/1712.01815)).

### 3.2 Layer 0: hand-made board features ("zero-parameter Hopf PDE")

**What it does.** It computes per-square Othello features with bitboard (SWAR) code, before any learning.

**How it works** ([ARCHITECTURE list](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L35)):
- **18 features per square:** legality, flips, rays, 2D stability, parity and log-size of the empty region, 1-ply opponent mobility/corner/max-flip, stability gain, frontier and potential-mobility deltas, exclusive moves, edge wedges.
- **3 "ray-gauge links":** 64-bit masks per square for opponent-screened, my-screened and bichrome rays. They add a learned per-head scalar to the attention logit ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1016)).
- **A 13-dim "phase" vector:** [1, u, u²] of the empty count plus 10 discrete parity/region/corner signals ([constants](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L27-L50)).

**Evidence.**
- Shown in code.
- The label "zero-parameter" is fair only in the sense that these are fixed, hand-engineered features. They encode a lot of Othello expert knowledge (mobility, stability, parity). That is what classical engines do too.

**Prior art.**
- Classical Othello evaluation features (mobility, stability, parity) and pattern tables ([Egaroucid explanation](https://www.egaroucid.nyanyan.dev/ja/technology/explanation/)).
- ProbCut / Multi-ProbCut selective search by Buro ([MPC paper](https://skatgame.net/mburo/ps/mpc.pdf)).

### 3.3 Spinor state on the sphere S² (the "embedding")

**What it does.** It stores the hidden state of each square as H = 24 unit 3-vectors (D = 72 floats).

**How it works** ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1265-L1283)):
1. For each square and head h: e = tile[t] + orbit[o] + Σ_f hopf[f]·feature_f (a linear map from 18 features to 3 numbers).
2. Normalize: s = e / ‖e‖ (with +1e-8). Now ‖s‖ = 1.
3. Parameters: `tile[3×72]`, `hopf[18×72]`, `orbit[10×72]` = 2,232 ([budget](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L91)).

**Why it matters.** Every hidden number is bounded in [−1, 1]. For a unit 3-vector, max|x| / RMS(x) ≤ √3 ≈ 1.732. This is why quantization works well (see 3.10).

**Prior art.**
- Hidden states on the unit hypersphere: [nGPT (Loshchilov et al. 2024)](https://arxiv.org/abs/2410.01131).
- Units as unit vectors updated by coupled rotation dynamics: [Artificial Kuramoto Oscillatory Neurons (Miyato et al.)](https://arxiv.org/abs/2410.13821). AKOrN is the closest published relative: oscillator vectors on spheres, coupled via attention-like terms.

### 3.4 The Cayley–Möbius "LLG" update step (core mechanism #1)

**What it does.** It moves a unit vector s toward/around a field B and keeps ‖s‖ = 1 exactly. Every layer uses this instead of "x + f(x) then LayerNorm".

**The code** ([S2Llg64, lines 1049-1074](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1049-L1074); constant `kUMaxS2 = 1.25` at [line 27](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L27)):

~~~cpp
// Rot3_64: Cayley rotation of s by vector v
d = 1/(1+|v|^2); a = v x s; b = v x a; y = s + 2 d (a + b)
// S2Llg64(s_in, B, c_om, gam)
alpha = c_om / sqrt(1 + c_om^2 |B|^2 / 1.25^2);  r = alpha * B
sr = Rot3(r, s_in)                        // step 1: precession (rotation about B)
sig = 0.5*gam / sqrt(1+|B|^2);  p = sig * B
p0 = 1 + 0.25|p|^2;  ps = p . sr
s_out = ((p0^2 - |p|^2) sr + 2 (ps + p0) p) / ((p0^2 + |p|^2) + 2 p0 ps)   // step 2: damping toward B
~~~

**Plain-English meaning:**
1. **Precession.** Rotate s around the axis B by a bounded angle. The Cayley transform gives an exact rotation with no sin/cos. The max angle is 2·atan(1.25) ≈ 1.79 rad ([ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L80)).
2. **Damping.** Apply a Möbius (conformal) map of the sphere that slides s toward the direction of B. The strength is set by γ. The result stays a unit vector.
3. **Gates.** Per-head learned gates: c_ω = ½·softplus(ω), γ = 0.8·sigmoid(γ̃) ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1323-L1326)).

The physics link: the Landau–Lifshitz–Gilbert equation ds/dt = −s×B + α s×(s×B)-type dynamics (precession plus damping toward the field). Cayley-transform integrators for micromagnetics are known ([Cayley transforms in micromagnetics](https://www.sciencedirect.com/science/article/abs/pii/S0921452601010031); [Canonical structure of the LLG equation for exponential updates](https://pubs.aip.org/aip/jap/article/140/3/033901/3398717/Canonical-structure-of-the-LLG-equation-for)).

**Evidence.**
- Shown in code.
- Unit norm after 128 composed steps: |‖s‖−1| = 2.22e-16 **[re-run here]**.
- "Dyadic halving" (two half steps equal one full step) to 1.67e-16 **[re-run here]** ([dyadic code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L43-L50)).

**Is the LLG step the reason it works? Unknown.** No controlled ablation in the repo isolates it. A community run found γ=0 (no damping) gives the same single-move accuracy, 61.8% vs 62.2% ([screenshot](https://x.com/designerofevery/status/2136069686114517266)). Another found SwiGLU/GELU beat LLG ([post](https://x.com/i/status/2136127157709791706)). The closest standard technique is a residual update followed by normalization to the sphere, as in [nGPT](https://arxiv.org/abs/2410.01131).

### 3.5 Spinor attention with a fixed-operator relative bias (core mechanism #2)

**What it does.** It is softmax attention across the 64 squares, per head. Queries, keys and values are the unit spinors themselves.

**How it works** ([code lines 1285-1352](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1285-L1352)):
1. **Per head, a 3×3 bilinear form** M = a·I + b·n nᵀ + [w]× (isotropic + uniaxial + an antisymmetric "Dzyaloshinskii–Moriya" part). That is 7 params per head ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1309)).
2. **Logits:** z_ij = β·(M s_i)·s_j + E_rel[h][i,j] + E_orb[h][orbit(i), orbit(j)] + gauge(i,j). β = 0.1 + 9.9·sigmoid(β̃) ([line 1341](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1341)).
3. **E_rel** = Σ_r u[h][r]·Op_r. There are 11 fixed 64×64 operators ([list, lines 338-353](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L338-L353); [built at lines 444-465](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L444-L465)):
   - I (identity);
   - orthogonal and diagonal adjacency;
   - 2-hop orthogonal and diagonal stencils;
   - the knight stencil;
   - Neumann and Dirichlet lattice Green's functions (0.5I + L_orth + 0.25 L_diag)⁻¹;
   - a "mixed" Green's function Re[((0.25+0.0625i)I + L_orth − 0.5 L_diag)⁻¹];
   - two "antiferromagnetic" resolvents (I + 0.25A)⁻¹.
4. **Whitening.** Each operator is row-centered (softmax is invariant to adding a constant per row), scaled to unit RMS, then Löwdin-orthonormalized via a Jacobi eigendecomposition ([lines 467-545](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L467-L545)). That is why the docs say "Jacobi-whitened analytical Green's operators".
5. **Output.** out_i = Σ_j softmax(z_ij)·s_j. Rotate it by a learned Cayley rotation R(r_V), scale by v_scale, and use it as the field B in the LLG step.

**Plain-English meaning.** This is standard attention plus a learned relative-position bias. The bias is not a free 64×64 table. It is a weighted sum of 11 physics-style "propagators" on the 8×8 grid. The author's image shows how they were chosen: learned attention maps were decomposed into principal modes ("J1-J2 star", "orthogonal cross", "Helmholtz core", "four-leaf clover"), then matched to analytic Green's functions ([image](https://x.com/cirnosad/status/2135681809388376316)).

**Evidence.**
- Shown in code. Exact D4 equivariance passes **[re-run here]**: max|dV| = 0, max|dLogit| = 2.29e-5.
- **"Zero magic numbers" is contradicted:** the operators use constants 0.5, 0.25, 0.0625, 4.0. The code comment itself says "ONLY exact powers of 2: 1, 1/2, 1/4, 1/16".

**Prior art.**
- Relative position bias in attention (T5/Shaw-style).
- Linear attention identity, which is the cirnosad bra-ket image ([Katharopoulos et al. 2020](https://arxiv.org/abs/2006.16236)).
- Group-equivariant networks ([Cohen & Welling 2016](https://arxiv.org/abs/1602.07576)).
- Lattice Green's functions / discrete Laplacians (standard numerical PDE).

### 3.6 Axial "reaction" MLP

**What it does.** It is a per-square feed-forward block that produces a second field B_mix for a second LLG step.

**How it works** ([code lines 1354-1386](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1354-L1386)):
- ax = P_in·[s_mid ; s_0] (144 → 16);
- dn = ax + W_dn·SiLU(W_up·ax + b_up) + b_dn (16 → 48 → 16);
- B_mix = Q_out·dn + b_out (16 → 72);
- then a per-head LLG step with its own ω_mix, γ_mix.

This is a bottleneck residual MLP; 5,128 params per stage ([budget](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L96)).

**Note.** The CUDA file header says `72 -> 16 -> 56 -> 16 -> 72` ([marsv4.cu line 7](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L7)). The docs say 48. This is a small documentation inconsistency.

### 3.7 Weight-tied looping and the Kadanoff V-cycle (core mechanism #3)

**What it does.** It re-uses two layer sets many times ("ticks") and mixes information through a coarse grid.

**How it works:**
1. Stage 0 runs K1 = 3 ticks with weights A. Then a 2-level "Kadanoff V-cycle" runs: restrict the 64 squares to 15 regions (4 inner quadrants, 4 outer quadrants, 4 edges, 2 diagonals, 1 center) plus 2 global nodes, then prolong back to 64 ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1388)).
2. Stage 1 runs K2 = 6 ticks with weights B.
3. Restrict to 15 regions → M_raw. Then a 15-region "macro" attention+MLP with LLG runs for Km = 4 ticks, over 44 D4-symmetric region-pair orbits.
4. Parameters: 6,808 per micro stage, 5,432 for the macro stage ([budget](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L91)).

**Claim checks:**
- **"Each layer on top adds no additional parameter"** ([post](https://x.com/cirnosad/status/2135681809388376316)) is **contradicted**. Looping does not add params, but each stage has its own 6,808 weights.
- **"Trained for 3 loops, a 4th loop at inference did better"** ([lab note](https://x.com/cirnosad/status/2133913027875635691)) is author assertion only. A community table shows perplexity getting worse as K grows beyond training (9.4 → 17.0) ([screenshot](https://x.com/designerofevery/status/2136212326214758595)).

**Prior art.**
- [Universal Transformers](https://arxiv.org/abs/1807.03819).
- [Deep Equilibrium Models](https://arxiv.org/abs/1909.01377).
- [Recurrent-depth latent reasoning (Geiping et al. 2025)](https://arxiv.org/abs/2502.05171).
- [Do loops count as reasoning steps? (2026)](https://arxiv.org/abs/2612.25599).
- Multigrid V-cycles (standard numerical PDE). The "Kadanoff" name refers to block-spin renormalization in physics.

### 3.8 Readout heads and the legality barrier

**What it does.** It turns the final state into value, disc margin, and a policy over 64 squares plus pass.

**How it works** ([value code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1657-L1680), [legality](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1727)):
- **Value and margin:** linear maps from a 664-dim summary (means, stds and norms of region spinors), with a phase-conditioned FiLM-SiLU residual, then tanh.
- **Policy:** a shared low-rank basis `B_pol[32×72]` with per-region-type gates and value→policy feedback.
- **Legality:** a learned barrier, logit −= α·softplus(−z_leg), trained with BCE on the legal-move mask. It is "unmasked", and the probe shows 100% legal moves **[re-run here]**.

**Evidence.** Shown in code.

**Prior art.** AlphaZero/KataGo policy+value heads ([KataGo](https://arxiv.org/abs/1902.10565)); FiLM conditioning.

### 3.9 D4 symmetry (equivariance by construction)

**What it does.** Rotating or flipping the board rotates or flips the outputs the same way.

**How:**
- the fixed operators are D4-invariant, which is checked at startup ([lines 520-545](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L520-L545));
- parameters are tied across square "orbits" (10 orbits) and region types;
- training also uses random D4 augmentation.

**Evidence.** Shown in code, and the test passes **[re-run here]**.

**Prior art.** [G-CNNs](https://arxiv.org/abs/1602.07576). Using the 8 board symmetries as data augmentation is a common trick in board-game nets; here it is done in [the training loop](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9062-L9070).

### 3.10 Q1.15 / INT8 quantization

**What it does.** It stores weights as 16-bit (Q1.15) or 8-bit integers with a power-of-two scale per tensor. States are rounded to Q1.15 and re-normalized with one Newton step (`ns = 0.5·(3 − |s|²)`) ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1232-L1260)).

**Evidence.** Probe-400 MAE: FP32 0.350, Q1.15 0.350, INT8 0.349 **[re-run here]**. The model size is 32,666 × 2 B = 63.8 KB or × 1 B = 31.9 KB; the file is 130,680 bytes as FP32.

**Why it works.** Bounded unit vectors (3.3). The "√3 outlier ceiling" explanation in [this screenshot](https://x.com/designerofevery/status/2136424172926456108) is correct math for 3-vectors.

### 3.11 Search: GPU MCTS plus CPU exact endgame solver

**What it does.** It plays moves by tree search using the net as a prior and value.

**How it works:**
1. **PUCT selection:** score = Q + c_puct · P · √N / (1 + n), with c_puct = 1.25, first-play-urgency reduction 0.15 and virtual loss ([kernel](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L3207-L3285), [defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L3872-L3877)).
2. **One shared tree:**
   - a 4,194,304-node VRAM arena ([line 2947](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L2947));
   - a 2,097,152-entry eval cache ([line 2952](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L2952));
   - selection spread across "128 SMs" (default `sel_sms = 128`, settable with `--sel-sms` ([line 7018](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L7018)));
   - leaves batched (B=256) into fused tensor-core kernels and CUDA Graphs.
3. **Exact endgame solver on CPU** (AVX2, BMI2, OpenMP YBWC, lock-free TT) ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L4252-L4260)):
   - defaults `solver_empties = 16` (exact score) and `wdl_empties = 23` (win/draw/loss), plus an MPC option ([line 6963](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L6963));
   - in `gtp` mode the solver is off unless you pass the flags ([line 7041](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L7041)).
4. **A Gumbel self-play mode exists** (`--gumbel-selfplay`, sequential halving, TD(λ)=0.85, 64 sims, top-8) ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L6299), [defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L6965-L6966)). The docs say the champion was *not* trained this way; it is proposed as the next step ([ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L222)).

**Evidence on strength:**
- Demonstrated with benchmark tables only; no PGN/GGF game files or match logs are in the repo.
- The solver carries much of the result. Pure MCTS scores 42.19% vs L18 and 38.28% vs L22 ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L118)).
- The author explains the result as GPU-vs-CPU hardware balance ([ARCHITECTURE 5.1](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L195)).
- On the M4 Max laptop, the engine loses to L20 at equal clock (43.75%, n=32) ([table](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L175)).

**Prior art.**
- PUCT and self-play search ([AlphaZero](https://arxiv.org/abs/1712.01815)); many refinements for efficient self-play search ([KataGo](https://arxiv.org/abs/1902.10565)).
- [Gumbel MuZero](https://openreview.net/forum?id=bERaNdoegnO) with a reference library ([mctx](https://github.com/google-deepmind/mctx)).
- Endgame solving, ProbCut and MPC ([Buro](https://skatgame.net/mburo/ps/mpc.pdf)).
- Egaroucid's own search ([docs](https://www.egaroucid.nyanyan.dev/en/technology/explanation/)).

### 3.12 Optimizer: "MP-2S" + WSD "1 − √q" schedule + SWA

**What it does.** It is a matrix-aware optimizer for the 34 weight matrices, with AdamW for the rest.

**How it works** ([code lines 396-495](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L396-L495)):
1. Nesterov momentum M on the gradient G.
2. Kronecker covariance EMAs: L = EMA(G Gᵀ), R = EMA(Gᵀ G), trace-normalized. They are shrunk toward the identity by λ = clip(√(d/N_eff), λ_min, 0.5) ([line 449](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L449)).
3. Compute P_L ≈ L^(−1/4), P_R ≈ R^(−1/4) by Newton–Schulz iterations, refreshed every 10 steps.
4. Whiten: M̃ = P_Lᵀ M P_R. Orthogonalize with a 5-step quintic Newton–Schulz polar iteration ([line 480](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L480)). Un-whiten, then graft the step size to AdamW's RMS (`rms_mult`).
5. **LR schedule** ([WSD code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h#L21-L41)): 5% warmup, flat until 80%, then lr = lr_min + (lr_max − lr_min)(1 − √q). lr_max = 3e-3, batch 1024, 150 epochs ([defaults](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L8822-L8850)).

**Evidence.**
- Shown in code.
- The claimed improvement over AdamW (Val-4K MAE 3.96 vs 4.18 discs) is from the README with no logs ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L222)). Author assertion.

**Prior art.**
- This is a blend of [Shampoo](https://arxiv.org/abs/1802.09568) (L^(−1/4) G R^(−1/4)), [SOAP](https://arxiv.org/abs/2409.11321) and [Muon](https://github.com/KellerJordan/Muon/blob/master/muon.py) (Newton–Schulz orthogonalization), with learning-rate grafting.
- The 1−√ cooldown is from [Hägele et al. 2024](https://arxiv.org/abs/2405.18392).
- SWA is [Izmailov et al. 2018](https://arxiv.org/abs/1803.05407).

### 3.13 "Analytical reduction through SVD" / "spectroscopy"

**What is claimed.** Train a net, take SVD/PCA of learned weights ("spectroscopy"), recognize analytic forms, replace learned parts with fixed operators, repeat ("generations") ([announcement](https://x.com/cirnosad/status/2136609816579912117), [image](https://x.com/cirnosad/status/2135681809388376316), [LLM screenshot](https://x.com/cirnosad/status/2135896226998727062)).

**Evidence.**
- Author assertion only. No scripts for this loop are in the repo; the only "SVD" string is in a comment in the optimizer file.
- The *result* of such a loop (the 11 fixed operators) is in the code.
- The image shows 9+ model generations and an "agent MLP mistake" in generations 3-7. That implies an iterative, LLM-assisted design process.

**Closest real techniques:**
- PCA/SVD of attention maps and weights;
- symbolic regression ([AI Feynman](https://arxiv.org/abs/1905.11481), [PySR](https://arxiv.org/abs/2305.01582));
- replacing learned biases with fixed structured priors.

### 3.14 LLM, chess, Go, Hex and vision claims (not in the repo)

None of these have code or weights. What the screenshots reveal:
- **"CarbonBrain"** is a byte-level model: "8x32x768 K4 | 1.55M neural + 32 MiB hash" ([screenshot](https://x.com/cirnosad/status/2135925914651521208)). So a large **hashed lookup table** (32 MiB) sits beside the 1.55M-param net. Size claims like "1.55MB LLM" leave this out. The closest published idea is hashed n-gram memory: [Engram / "Conditional Memory via Scalable Lookup"](https://arxiv.org/html/2601.07372v1).
- **"Runtime arena flat from T=256 to 4,096 (no KV cache)" and a "fixed-size state M ∈ R^(Dk×Dk)"** ([screenshot](https://x.com/designerofevery/status/2136625538793943307)). This is a recurrent / linear-attention memory, matching the bra-ket identity cirnosad posted. It is likely a delta-rule / Householder variant ("Associative Householder-WY", [screenshot](https://x.com/designerofevery/status/2136212326214758595)). Closest prior art: [linear attention](https://arxiv.org/abs/2006.16236) and [DeltaNet with WY representation](https://arxiv.org/abs/2406.06484).
- **The 48.5M "naive spinor" LLM** shows simple arithmetic and key-recall demos ([post](https://x.com/cirnosad/status/2136489359826411860)). No benchmark numbers.
- **Chess "2557 Elo (CCRL-Blitz-SF19 scale)" and Go/Hex tables** ([post](https://x.com/cirnosad/status/2136068132074819967), [post](https://x.com/cirnosad/status/2136479348039516297)): screenshots only.
- **Community LLM results** (TinyStories, War and Peace, CIFAR-10) are LLM-agent reports. The outputs in the 1.5M-param screenshots are not coherent English ([example](https://x.com/cirnosad/status/2135925914651521208)). For context, 86.84% on CIFAR-10 is well below what small, fast CNNs reach ([94% in 3.29 s](https://arxiv.org/abs/2404.00498)), though at a different parameter count.

**Evidence:** author assertion only. Where tables exist, the baselines are weak or missing ([critique](https://x.com/KaliYugaEscaper/status/2136448121420804322)).

### 3.15 The source paper ("Relativistic Soliton Mechanics"): cross-reference

The full breakdown is in [tinylab_llm_mechanisms.md §4](tinylab_llm_mechanisms.md). It covers structure, equations with page references, the ML mapping and the assessment, with checks in [analysis/rsm_paper_checks.py](analysis/rsm_paper_checks.py) → [output](analysis/rsm_paper_checks_output.txt). The short version for the Othello engine:

- **What it is.** Korobochka (= @cirnosad, title-page footnote), *Relativistic Soliton Mechanics* [DRAFT], Zenodo working paper v1, 2025-12-31, [DOI 10.5281/zenodo.18109461](https://doi.org/10.5281/zenodo.18109461), 104 pages, not peer reviewed ([local PDF](sources/zenodo_18109461_draft.pdf)). It argues that the electron is a single-frequency electromagnetic soliton. From that it re-derives E = χω and p = χk, the Klein–Gordon equation with D_µ = ∂_µ − i(q/χ)A_µ, the Schrödinger equation, the London equation and the Compton formula. χ = ℏ is fitted afterwards.
- **What it does not contain.**
  - No LLG equation, Gilbert damping or precession of a vector field: "damp" appears only in a reference title ([p. 103](sources/zenodo_18109461_draft.pdf#page=103)).
  - No S² dynamics. S² appears once, as the E–B polarization sphere, with S³/SU(2)/spinors and the Hopf map mentioned and then "put aside" ([p. 30](sources/zenodo_18109461_draft.pdf#page=30)).
  - No board, game, network, training, brain or consciousness content.
- **Where MarsMV4's math really comes from.** The S² state, the Cayley rotate-and-damp step (§3.4) and the antisymmetric "Dzyaloshinskii–Moriya" part of the attention bilinear (§3.5) are micromagnetics: the [LLG equation](https://en.wikipedia.org/wiki/Landau%E2%80%93Lifshitz%E2%80%93Gilbert_equation) and [magnetic skyrmions](https://doi.org/10.1038/nnano.2013.243). The nearest field theory with a unit-3-vector field is the [Faddeev–Niemi hopfion model](https://arxiv.org/abs/hep-th/9610193). The paper names hopfions but never writes that model.
- **The touch points that do exist** (my inference):
  - the Cayley step is the Crank–Nicolson integrator of the paper's Schrödinger equation (eq. 62), so it preserves norm for any step size (**verified here**);
  - the paper's fixed-kernel bilinear action Σᵢⱼ Jᵢ K_ij Jⱼ (eq. 81, [p. 40](sources/zenodo_18109461_draft.pdf#page=40)) has the same form as the fixed-operator relative bias (§3.5);
  - its "field decomposition" (eqs. 75–76, [p. 39](sources/zenodo_18109461_draft.pdf#page=39)) followed by symmetry-allowed term enumeration and pruning is the effective-field-theory recipe. That is the spirit of the "spectroscopy" loop (§3.13), but the paper never applies it to data.
- **Assessment.**
  - Most algebra checks out: the Compton table gives f₀ = 123.7 EHz against CODATA 123.559; eq. 198 gives R∞; the London depth formula is consistent.
  - It is standard scalar QED with ℏ renamed χ. The claim of "no postulates" is overstated: one rest frequency, a linear coarse-grained ψ, U(1) and gauge invariance, and a dimension-4 cutoff are all assumed.
  - It gives no soliton solution and has no spin. The flux-quantization section is unfinished ([pp. 66–67](sources/zenodo_18109461_draft.pdf#page=66)).
  - The author concedes "no new results have been derived" ([pp. 89–90](sources/zenodo_18109461_draft.pdf#page=89)).
  - **It adds no evidence for or against any Othello result in this report.**
- **Author's Substack** ([cirno.substack.com](https://cirno.substack.com), the record's "conference website"): two 2022 geopolitics posts, nothing technical.

---

## 4. Claims ledger

| # | Claim (short) | Where claimed | Evidence found | Status |
| :--- | :--- | :--- | :--- | :--- |
| 1 | The net has 32,666 params (63.80 KB Q1.15 / 31.90 KB INT8) | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L7) | The checkpoint loads with 32,666 params; the file is 130,680 B (FP32) **[re-run here]** | **shown in code** |
| 2 | Hidden states stay exactly on S² (‖s‖=1) over 128 ticks | [ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L80) | Test gate: 2.22e-16 **[re-run here]**; [code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1049-L1074) | **shown in code** + **demonstrated** |
| 3 | Exact D4 equivariance | [ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L22) | max\|dV\| = 0, max\|dLogit\| = 2.29e-5 **[re-run here]** | **shown in code** + **demonstrated** |
| 4 | INT8 ≈ FP32 accuracy | [ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L24) | Probe-400 MAE 0.350 / 0.350 / 0.349 **[re-run here]** | **demonstrated** |
| 5 | "Zero magic numbers" in the analytical operators | [code comment](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L338-L353) | Uses 0.5, 0.25, 0.0625 and 4.0 constants | **contradicted** (they are fixed constants, not learned) |
| 6 | Upper layers "add no additional parameter" | [post](https://x.com/cirnosad/status/2135681809388376316) | 6,808 params per micro stage, 5,432 macro ([budget](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L91)) | **contradicted** |
| 7 | Beats Egaroucid L20 at equal clock (53.12%, +21.7 Elo, 256 games) | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L111) | Table only, no game records. 95% CI [-18, +62] Elo ([CI](analysis/score_ci.txt)). Uses a 16-thread exact solver ≤16 empties + WDL ≤23 | **demonstrated with benchmarks (not significant)** |
| 8 | "Elo above 2800, cannot be measured" | [post](https://x.com/cirnosad/status/2135400430343762151) | No calibration anywhere | **author assertion only** |
| 9 | "World's strongest Othello player (per play time)" / "beats perfect algorithm" | [post](https://x.com/cirnosad/status/2135394494866714765), [post](https://x.com/cirnosad/status/2135400430343762151) | Loses to L22-L26 (40.6-45.3%); on M4 Max loses to L20 (43.75%); Egaroucid is not a perfect player | **contradicted** |
| 10 | Pure GPU-MCTS (no solver) strength | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L118) | 42.19% vs L18, 38.28% vs L22 (64 games each) | **demonstrated (author's table)** |
| 11 | Trained "in under 20 minutes on an RTX 4090" | [post](https://x.com/cirnosad/status/2135400430343762151) | README: ~23 min for 150 epochs of MP-2S; teacher labels came from "many hours on GCP" | **author assertion only** (net training only; excludes labeling) |
| 12 | Trained by self-play | [lab note](https://x.com/cirnosad/status/2133913027875635691) | Code and docs: distillation from Egaroucid labels; author: "self-play doesn't work as well" ([post](https://x.com/cirnosad/status/2136707609818448239)) | **contradicted** |
| 13 | 16K → 4K params, beats SotA 90% | [lab note](https://x.com/cirnosad/status/2133913027875635691) | No such model released | **author assertion only** |
| 14 | A zero-parameter equation wins 60-75% | [lab note](https://x.com/cirnosad/status/2133913027875635691) | Not released; Layer 0 is fixed features feeding a trained net | **author assertion only** |
| 15 | Found via "analytical reduction through SVD" | [post](https://x.com/cirnosad/status/2136609816579912117) | Only the resulting fixed operators are in code; the SVD loop is not | **author assertion only** (result shown in code) |
| 16 | MP-2S improves MAE 4.18 → 3.96 vs AdamW | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L222) | Optimizer in code; no training logs | **shown in code** (method) / **author assertion only** (gain) |
| 17 | Val-4K Top1 60.8%, MAE 4.18 | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L134) | Not re-run here (needs the CUDA build). Val-4K has 0% overlap with train **[re-run here]** | **author assertion only** (no logs) |
| 18 | `val_l22_dagger_1k` is "held-out" | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L199) | 971 / 1,000 boards appear in train (up to D4) **[re-run here]** | **contradicted** |
| 19 | `othello8_val_probe_400` is "out-of-distribution" | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L136) | 15 / 400 (3.75%) appear in train **[re-run here]** | mostly true, small overlap |
| 20 | 948K boards/s forward, 872-918K sims/s on RTX 4090 | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L7) | Kernels exist; not re-run (no GPU here) | **shown in code** / **author assertion only** (speed) |
| 21 | Single tree beats split trees (-8.6%) | [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L124) | Table only | **demonstrated (author's table)** |
| 22 | 1000x smaller, 100x faster, 10x better models | [post](https://x.com/cirnosad/status/2133524059229130990) | None | **author assertion only** |
| 23 | 1.55 MB LLM on <200 MB data | [post](https://x.com/cirnosad/status/2135925914651521208) | The screenshot shows +32 MiB hash and incoherent text | **author assertion only** (size claim misleading) |
| 24 | 128 KB chess player, Elo 2380 after 17 min | [post](https://x.com/cirnosad/status/2136043598499971239) | None released | **author assertion only** |
| 25 | Chess ~3,089-3,132 Elo beating Stockfish | [post](https://x.com/Revedelune9/status/2136260409766388009) | LLM text screenshot | **author assertion only** |
| 26 | 401 KB LLG core beats a 9.2 MB transformer teacher | [post](https://x.com/ranvncvlvs_/status/2135396987449352583) | LLM screenshot; another user found an iso-param adapter beats it ([post](https://x.com/Shwetankumar/status/2135736598092460415)) | **author assertion only** |
| 27 | 1,282-param S²-LLG beats a 108K ConvResNet on 6x6/8x8 Othello | [post](https://x.com/designerofevery/status/2136069686114517266) | LLM-written table; its γ=0 ablation is equal | **author assertion only** |
| 28 | Byte-level spinor LM extrapolates context (bpb flat 1x→8x) | [post](https://x.com/joaopissad/status/2135900249998991537), [post](https://x.com/arrtificer/status/2136616655396692014) | Screenshots; the GPT baseline is weaker even at 1x; a second user saw GPT win at 1x | **demonstrated (screenshots, weak baselines)** |
| 29 | "Lossless" W8A8 for LLM | [post](https://x.com/designerofevery/status/2136424172926456108) | The √3 bound is valid; the bpb numbers are screenshots; only the readout activations are quantized | **author assertion only** |
| 30 | LLG ⇔ Transformer formal proof | [post](https://x.com/cirnosad/status/2135959654081655033) | Not published | **author assertion only** |
| 31 | "~200 people independently derived the architecture" | [post](https://x.com/cirnosad/status/2136605492256673935) | No list; the replications are by feeding screenshots to the same LLM family | **author assertion only** |
| 32 | Consciousness is a soliton, the binding problem is solved, plasma is "alive" | [post](https://x.com/cirnosad/status/2135614657029144992), [post](https://x.com/cirnosad/status/2136067230232449124) | No test defined | **author assertion only (unfalsifiable)** |
| 33 | The physics paper "Relativistic Soliton Mechanics" underlies the engine | [post](https://x.com/cirnosad/status/2136634451933474830), [paper](https://doi.org/10.5281/zenodo.18109461) | The paper has no LLG, S² dynamics or ML content (§3.15) | **author assertion only** |

---

## 5. Reproduction guide for a GPU laptop (8-16 GB VRAM)

There are three paths. Do them in order.
- **Path A** runs the released engine.
- **Path B** re-implements the network in PyTorch so you can run ablations.
- **Path C** tests the claims with fair statistics.

### 5.0 Prerequisites

- **Hardware:** an NVIDIA laptop GPU (RTX 30/40/50 series, 8-16 GB VRAM); an x86-64 CPU with AVX2 and BMI2 (the CPU code uses `immintrin.h` and `_pext_u64`); 16+ GB RAM; ~2 GB disk.
- **Software:**
  - Linux (or WSL2);
  - `git`;
  - `g++` with C++20 and OpenMP;
  - the CUDA toolkit with `nvcc` (the Makefile uses `-arch=$(CUDA_ARCH)` and links `-lcublas` ([Makefile](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/Makefile)));
  - Python 3.10+ with `numpy` and `torch`.
- **Local helper LLMs** (optional, for code help and reading the source). Download a GGUF file and run it with [llama.cpp](https://github.com/ggml-org/llama.cpp) or [Ollama](https://github.com/ollama/ollama):
  - [Qwen2.5-Coder-7B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF) (fits 8 GB at 4-bit);
  - [Qwen3-8B-GGUF](https://huggingface.co/Qwen/Qwen3-8B-GGUF);
  - a 14B coder GGUF for 16 GB cards ([example](https://huggingface.co/WorkOffline/Qwen2.5-Coder-14B-Instruct-GGUF/tree/main)).

  Check the file size on each page: VRAM needed ≈ file size + 1-2 GB for context.
- **Warning from the sources:** the replication posts were mostly produced by asking an LLM to "reproduce" from screenshots. The author says the model ["will simply reflect your attitude"](https://x.com/cirnosad/status/2136655096406745560). Treat any LLM-written result table as unverified until you re-run it with fixed seeds and a fair baseline.

### 5.1 Path A: build and run MarsMV4

~~~bash
git clone https://github.com/evaccorp/MarsMV4 && cd MarsMV4
(cd data && sha256sum -c SHA256SUMS.txt)          # all 4 files must say OK

# CPU reference (worked on this box):
g++ -O3 -std=c++20 -march=native -fopenmp -Isrc src/marsv4_cpu.cpp -o marsv4_cpu_local
./marsv4_cpu_local test --full     # expect: OVERALL: ALL PASS; Probe-400 MAE 0.350/0.350/0.349
./marsv4_cpu_local bench --iters 50
./marsv4_cpu_local eval --turn B

# GPU build (not tested here, no GPU). Pick your arch: sm_86 = RTX 30, sm_89 = RTX 40.
make CUDA_ARCH=sm_89
./marsv4 test                       # GPU-vs-CPU parity
./marsv4 bench --movetime 50 --sel-sms <your GPU SM count>
~~~

Notes for laptops:
- `sel_sms` defaults to 128, tuned for an RTX 4090 ([line 3872](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L3872)). Set `--sel-sms` to your GPU's SM count.
- The tree arena is 4,194,304 nodes and the cache is 2,097,152 entries ([lines 2947-2952](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L2947-L2952)). I did not measure VRAM use. If you run out of memory, lower `kMaxNodes` / `kCacheBits` and rebuild.
- For fair tests, pass the solver flags explicitly: `--solver-empties 16 --wdl-empties 23`, or `--no-solver` for pure MCTS. In `gtp` mode the solver is off unless you set the flags ([line 7041](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L7041)).
- Retrain (CUDA): `./marsv4 train --data data/eg_master_v4_clean_v4.egd4 --extra-val data/val_l22_clean.egd4 --probe data/othello8_val_probe_400.bin --opt mp2s --epochs 150 --out weights/retrained.mars` ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L222)). Do not use `val_l22_dagger_1k` as a held-out set (claim 18).

### 5.2 Path B: minimal PyTorch re-implementation

This is a simplified but faithful version of the core. The full model adds 18 hand features, gauge links, a V-cycle, a macro stage and richer heads (see `3).

**Step 1: load the data.**

~~~python
import numpy as np
REC = np.dtype([('my','<u8'),('opp','<u8'),('ms','i1',64),('best','i1'),
                ('bsq','u1'),('emp','u1'),('tag','u1'),('pad','u1',4)])
assert REC.itemsize == 88                        # matches static_assert in marsv4_train.cu
def load_egd4(path):
    hdr = np.fromfile(path, '<u4', 4)
    assert hdr[0] == 0x34444745 and hdr[3] == 88  # "EGD4"
    return np.fromfile(path, REC, count=int(hdr[2]), offset=16)
data = load_egd4('data/eg_master_v4_clean_v4.egd4')
train, val4k = data[:-4000], data[-4000:]        # README: last 4,000 = Val-4K
# square index sq = bit position; row = sq >> 3, col = sq & 7
~~~

**Step 2: bitboard helpers and D4 maps.**

~~~python
U = np.uint64
NOT_C0, NOT_C7 = U(~0x0101010101010101 & (2**64-1)), U(~0x8080808080808080 & (2**64-1))
def sh(b, d):
    if d == 1:  return (b << U(1)) & NOT_C0
    if d == -1: return (b >> U(1)) & NOT_C7
    if d == 8:  return b << U(8)
    if d == -8: return b >> U(8)
    if d == 9:  return (b << U(9)) & NOT_C0
    if d == 7:  return (b << U(7)) & NOT_C7
    if d == -7: return (b >> U(7)) & NOT_C0
    if d == -9: return (b >> U(9)) & NOT_C7
def legal(my, opp):
    empty, moves = ~(my | opp), np.zeros_like(my)
    for d in (1, -1, 8, -8, 9, 7, -7, -9):
        x = sh(my, d) & opp
        for _ in range(5): x |= sh(x, d) & opp
        moves |= sh(x, d) & empty
    return moves
def bits(b):                      # uint64 array [N] -> float array [N,64]
    return ((b[:, None] >> np.arange(64, dtype=np.uint64)) & U(1)).astype(np.float32)
def d4_perm(sym):                 # same convention as d4_map in marsv4_cpu_ref.h
    p = np.empty(64, int)
    for sq in range(64):
        r, c = sq >> 3, sq & 7
        if sym & 4: r, c = c, r
        if sym & 1: r = 7 - r
        if sym & 2: c = 7 - c
        p[sq] = (r << 3) | c
    return p
ORBIT = np.array([min(d4_perm(s)[sq] for s in range(8)) for sq in range(64)])
_, ORBIT = np.unique(ORBIT, return_inverse=True)   # 10 orbits on 8x8
~~~

**Step 3: the 11 fixed operators** (copied from [marsv4_cpu_ref.h lines 355-545](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L355-L545)).

~~~python
def analytic_ops():
    I = np.eye(64); Ao, Ad, D02, D22, Akn = (np.zeros((64,64)) for _ in range(5))
    for i in range(64):
        for j in range(64):
            dr, dc = abs((i>>3)-(j>>3)), abs((i&7)-(j&7))
            if dr+dc == 1: Ao[i,j] = 1
            elif dr == 1 and dc == 1: Ad[i,j] = 1
            elif (dr, dc) in ((2,0),(0,2)): D02[i,j] = 1
            elif dr == 2 and dc == 2: D22[i,j] = 1
            elif (dr, dc) in ((2,1),(1,2)): Akn[i,j] = 1
    LoN, LdN = np.diag(Ao.sum(1)) - Ao, np.diag(Ad.sum(1)) - Ad
    LoD, LdD = 4*I - Ao, 4*I - Ad
    inv = np.linalg.inv
    Mmix = 0.25*I + LoN - 0.5*LdN; w = 0.0625
    ops = [I, Ao, Ad, D02, D22, Akn,
           inv(0.5*I + LoN + 0.25*LdN), inv(0.5*I + LoD + 0.25*LdD),
           inv(Mmix @ Mmix + w*w*I) @ Mmix,          # Re[(Mmix + i w I)^-1]
           inv(I + 0.25*Ao), inv(I + 0.25*Ad)]
    ops = [o - o.mean(1, keepdims=True) for o in ops]          # row-center (softmax-invariant)
    ops = np.stack([o / np.sqrt((o**2).mean()) for o in ops])  # unit RMS
    F = ops.reshape(11, -1); S = F @ F.T / 4096
    ev, V = np.linalg.eigh(S); Sinv_half = V @ np.diag(ev**-0.5) @ V.T
    return (Sinv_half @ F).reshape(11, 64, 64)                  # Lowdin-orthonormal
~~~

**Step 4: the S² LLG step and a spinor block** (formula from [S2Llg64](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h#L1049-L1074)).

~~~python
import torch, torch.nn as nn, torch.nn.functional as F
def cayley_rot(v, s):                 # rotate unit s by Cayley vector v (both [...,3])
    d = 1.0 / (1.0 + (v*v).sum(-1, keepdim=True))
    a = torch.cross(v.expand_as(s), s, dim=-1); b = torch.cross(v.expand_as(s), a, dim=-1)
    return s + 2*d*(a + b)
def s2_llg(s, B, omega, gamma, umax=1.25):
    c_om = 0.5*F.softplus(omega)[..., None]; gam = 0.8*torch.sigmoid(gamma)[..., None]
    b2 = (B*B).sum(-1, keepdim=True)
    r = c_om / torch.sqrt(1 + c_om**2 * b2 / umax**2) * B
    sr = cayley_rot(r, s)                                   # precession
    p = 0.5*gam / torch.sqrt(1 + b2) * B                    # damping (Mobius)
    p2 = (p*p).sum(-1, keepdim=True); p0 = 1 + 0.25*p2; ps = (p*sr).sum(-1, keepdim=True)
    return ((p0*p0 - p2)*sr + 2*(ps + p0)*p) / ((p0*p0 + p2) + 2*p0*ps)

class SpinorStage(nn.Module):
    def __init__(s, ops, orbit, H=24, R=16, hid=48, mode='llg'):
        super().__init__(); s.H, s.mode = H, mode
        s.register_buffer('ops', torch.tensor(ops, dtype=torch.float32))      # [11,64,64]
        s.register_buffer('orb', torch.tensor(orbit))
        s.abw = nn.Parameter(torch.randn(H, 5)*0.1)      # a, b, w_x, w_y, w_z
        s.ang = nn.Parameter(torch.rand(H, 2))           # theta, phi of axis n
        s.beta = nn.Parameter(torch.zeros(H)); s.vsc = nn.Parameter(torch.ones(H))
        s.rv = nn.Parameter(torch.zeros(H, 3)); s.ue = nn.Parameter(torch.zeros(H, 11))
        s.eorb = nn.Parameter(torch.zeros(H, 10, 10))
        s.om, s.ga = nn.Parameter(torch.zeros(H)), nn.Parameter(torch.zeros(H))
        s.om2, s.ga2 = nn.Parameter(torch.zeros(H)), nn.Parameter(torch.zeros(H))
        s.pin = nn.Linear(6*H, R, bias=False); s.up = nn.Linear(R, hid); s.dn = nn.Linear(hid, R)
        s.out = nn.Linear(R, 3*H)
    def M(s):
        a, b, wx, wy, wz = s.abw.unbind(-1); th, ph = s.ang.unbind(-1)
        n = torch.stack([th.sin()*ph.cos(), th.sin()*ph.sin(), th.cos()], -1)
        W = torch.zeros(s.H, 3, 3, device=n.device)
        W[:,0,1], W[:,0,2], W[:,1,2] = -wz, wy, -wx; W = W - W.transpose(1, 2)
        return a[:,None,None]*torch.eye(3, device=n.device) + b[:,None,None]*n[:,:,None]*n[:,None,:] + W
    def forward(s, S, S0):                               # S, S0: [B,64,H,3]
        Q = torch.einsum('hac,bnhc->bnha', s.M(), S)
        beta = 0.1 + 9.9*torch.sigmoid(s.beta)
        z = beta[None,:,None,None]*torch.einsum('biha,bjha->bhij', Q, S)
        z = z + torch.einsum('hr,rij->hij', s.ue, s.ops)[None] + s.eorb[:, s.orb][:, :, s.orb][None]
        u = torch.einsum('bhij,bjha->biha', z.softmax(-1), S)
        Bf = s.vsc[None,None,:,None]*cayley_rot(s.rv[None,None], u)
        Smid = s2_llg(S, Bf, s.om, s.ga) if s.mode == 'llg' else F.normalize(S + Bf, dim=-1)
        ax = s.pin(torch.cat([Smid.flatten(2), S0.flatten(2)], -1))
        dn = ax + s.dn(F.silu(s.up(ax)))
        Bm = s.out(dn).view_as(S)
        return s2_llg(Smid, Bm, s.om2, s.ga2) if s.mode == 'llg' else F.normalize(Smid + Bm, dim=-1)
~~~

**Step 5: embed, loop, read out, loss** (targets as in [train.cu lines 9062-9099](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu#L9062-L9099)).

~~~python
class MiniMars(nn.Module):
    def __init__(s, ops, orbit, H=24, nfeat=8, K1=3, K2=6, mode='llg'):
        super().__init__(); s.H, s.K1, s.K2 = H, K1, K2
        s.emb = nn.Linear(nfeat, 3*H); s.orbemb = nn.Parameter(torch.randn(10, 3*H)*0.1)
        s.register_buffer('orb', torch.tensor(orbit))
        s.st0, s.st1 = SpinorStage(ops, orbit, H, mode=mode), SpinorStage(ops, orbit, H, mode=mode)
        s.pol = nn.Linear(3*H, 1); s.leg = nn.Linear(3*H, 1); s.pas = nn.Linear(6*H, 1)
        s.val = nn.Linear(6*H, 2)                       # value, margin
    def forward(s, x, K1=None, K2=None):             # x: [B,64,nfeat]
        e = (s.emb(x) + s.orbemb[s.orb]).view(x.shape[0], 64, s.H, 3)
        S0 = S = F.normalize(e, dim=-1)
        for _ in range(K1 or s.K1): S = s.st0(S, S0)
        for _ in range(K2 or s.K2): S = s.st1(S, S0)
        f = S.flatten(2); g = torch.cat([f.mean(1), f.std(1)], -1)
        logits = torch.cat([s.pol(f).squeeze(-1), s.pas(g)], -1)  # 64 squares + pass
        v, m = torch.tanh(s.val(g)).unbind(-1)
        return logits, s.leg(f).squeeze(-1), v, m

def targets(rec, legal_mask, T):                 # one record -> (pi[65], lm[65], tv, tm)
    ms = rec['ms'].astype(np.float32); ok = (legal_mask > 0) & (ms > -120)
    pi = np.zeros(65, np.float32); lm = np.zeros(65, np.float32); lm[:64] = legal_mask
    if legal_mask.sum() == 0: pi[64] = lm[64] = 1
    elif ok.any():
        e = np.where(ok, np.exp((ms - ms[ok].max()) / T), 0); pi[:64] = e / e.sum()
    return pi, lm, np.tanh(rec['best']/8.5), np.clip(rec['best']/64, -1, 1)

def loss_fn(logits, zleg, v, m, pi, lm, tv, tm):
    kl = (pi * (torch.log(pi.clamp_min(1e-12)) - logits.log_softmax(-1))).sum(-1)
    bce = F.binary_cross_entropy_with_logits(zleg, lm[:, :64], reduction='none').mean(-1)
    return (kl + 0.10*bce + 1.5*(v - tv)**2 + 1.5*(m - tm)**2).mean()
# Features (nfeat=8, a reduced Layer 0): my, opp, empty, legal, flips/10, and [1,u,u^2] of empties
# broadcast to all squares. Apply a random d4_perm to board and targets each step.
# Optimizer: AdamW lr 3e-3, wd 1e-2, batch 1024, 5% warmup, flat to 80%, then 1-sqrt cooldown to 1.5e-5.
# Policy temperature T: cosine from 1.30 to 0.90 over epochs.
~~~

Memory note: the attention tensor is B × 24 × 64 × 64 floats. At batch 1024 that is ~400 MB per tick in FP32, and autograd keeps it for each of the 9 ticks. If you run out of VRAM, use batch 256 or `torch.utils.checkpoint` per tick.

**Smoke test (done here, CPU only).** All code blocks above were run together ([script](analysis/smoke_test_report_code.py)):
- the operators are orthonormal (error 2e-13) and D4-invariant (7e-13), with 10 square orbits;
- 128 `s2_llg` steps drift from unit norm by only 2.5e-12 (FP64);
- the model (18,301 params) is D4-equivariant to 1e-7;
- 150 AdamW steps at batch 64 lower the loss from 4.10 to 1.83 ([log](analysis/train_smoke.txt)).

This only shows the code runs. 150 steps cannot compare `llg` vs `norm` (1.875 vs 1.966 val loss, one seed).

**Step 6: a minimal PUCT search** (same formula as [the GPU kernel](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L3263-L3285)). Score each child as Q + 1.25 · P · √N / (1+n). Use Q = parent_Q − 0.15 for unvisited children (FPU). Evaluate the leaf with the net. Back up negated values. Add an exact minimax solver for ≤12-16 empties. Python is slow there, so use C or copy MarsMV4's solver.

### 5.3 Path C: evaluation plan (pass/fail)

Use at least 3 seeds for every training claim. Report mean ± std. For every match claim, report W-D-L, the score, and the 95% CI ([my script](analysis/score_ci.py)).

| Claim to test | Experiment | PASS if | FAIL if |
| :--- | :--- | :--- | :--- |
| S² invariant | 128 composed `s2_llg` steps in FP32 with random B | max \|‖s‖−1\| < 1e-5 | larger drift |
| D4 equivariance | Evaluate all 8 symmetric copies of 1,000 boards | max \|Δvalue\| < 1e-4 and the policy permutes correctly | otherwise |
| Quantization | INT8 weights + Q1.15 states vs FP32 on Val-4K | Top1 drop < 1 point, MAE drop < 0.05 discs | larger loss |
| **LLG is better than plain normalization** | Train `mode='llg'` vs `mode='norm'` (x+B, then normalize) vs γ=0 vs a plain pre-norm transformer with the same params, same data, same steps | LLG beats every control on Val-4K Top1 by > 2 std across seeds | within noise (the γ=0 community result suggests this outcome) |
| Analytical operators help | Compare ops (11 weights/head) vs no bias vs a free learned 64×64 bias per head | ops ≥ free bias with far fewer params | free bias clearly better |
| Loop extrapolation | Train at K2=6, test at K2=4..12 | accuracy rises or stays flat above the training K | accuracy drops |
| Distillation quality | Val-4K Top1, ≤2-disc rate, MAE | within 1 point of the README (60.8% / 75.8% / 4.18) | worse by > 2 points |
| No leakage | D4-canonical dedupe of val vs train ([script](analysis/leak_check.py)) | 0% overlap | any overlap (already fails for `val_l22_dagger_1k`) |
| Playing strength | ≥ 400 games vs Egaroucid at a fixed level, color-swapped, opening set (Egaroucid can generate XOT positions ([usage](https://www.egaroucid.nyanyan.dev/en/usage/))), same machine, equal wall clock, solver on and off | lower 95% CI bound > 50% | CI includes 50% |
| Solver share | Same match with `--no-solver` | report both; the net+MCTS claim needs the no-solver result | — |
| LLM claims | Byte-level bpb on a held-out split vs a standard GPT, [linear attention](https://arxiv.org/abs/2006.16236) and [DeltaNet](https://arxiv.org/abs/2406.06484) at equal params and tokens; count any hash-table memory in the size | spinor better by > 0.02 bpb across seeds | not better |

### 5.4 Pitfalls

1. **The endgame solver hides the net's weakness.** Always report solver-on and solver-off results ([README ablation](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L118)).
2. **Equal wall-clock is hardware-dependent.** The result flips between an RTX 4090 and an M4 Max ([ARCHITECTURE 5.1](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L195)). Report your CPU and GPU.
3. **Small match counts.** 64-128 games give ±50-80 Elo CIs ([CI output](analysis/score_ci.txt)).
4. **Leaky "held-out" files.** Dedupe under D4 before trusting any validation number.
5. **LLM-written result tables.** Several replications are screenshots of an agent's own summary. Re-run the numbers yourself.
6. **Hidden memory.** The "1.55 MB LLM" uses a 32 MiB hash ([screenshot](https://x.com/cirnosad/status/2135925914651521208)). Count all bytes used at inference.
7. **GPU tuning.** `sel_sms=128` and batch 256 are desktop settings. Tune them for laptop SM counts, or throughput will be poor.
8. **Teacher cost.** Distillation labels are expensive to make. Budget for this, or use exact endgame labels and self-play.

---

## 6. Doing it better

1. **Proper statistics and open game records.** Publish every game in a standard format. Use ≥400-1,000 games per setting and a fixed opening suite. Report CIs or a sequential test. This is the single biggest gap in the current evidence ([tables only](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L111)).
2. **Fix the data split.** Remove the 971 overlapping boards from `val_l22_dagger_1k` or re-label it as training data. Dedupe the probe set (15 overlaps) ([leak output](analysis/leak_check.txt)).
3. **Isolate what matters.** Run the ablation grid in 5.3. If plain normalization ([nGPT](https://arxiv.org/abs/2410.01131)) matches LLG, drop the complexity. If LLG wins, that is a real, publishable result. The closest published baseline to compare against is [AKOrN](https://arxiv.org/abs/2410.13821).
4. **Go past the teacher ceiling.** The repo already has Gumbel self-play with TD(λ) ([code](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu#L6299)), which the docs suggest ([ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L222)). Use exact solver scores as labels for late positions (Othello endgames can be solved; [Othello is Solved](https://arxiv.org/abs/2310.19387)). Use [Gumbel MuZero](https://openreview.net/forum?id=bERaNdoegnO) policy targets ([mctx reference](https://github.com/google-deepmind/mctx)).
5. **Use the net inside alpha-beta too.** The solver already uses GPU move ordering ([ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md)). A hybrid search (alpha-beta with net evaluation at shallow depth, MCTS higher up) may close the gap at short time controls, where batch fill hurts.
6. **Laptop-first tuning.** Auto-detect the SM count instead of defaulting to 128. Use a smaller node arena. Measure the batch-fill curve at 10-50 ms per move, which the docs show is the weak regime ([ARCHITECTURE 5.1](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md?plain=1#L195)).
7. **End-to-end INT8 kernels.** The bounded S² states make this plausible. Today the LLM "lossless INT8" check only quantizes the readout input ([screenshot](https://x.com/designerofevery/status/2136424172926456108)).
8. **Make the "analytical reduction" a real, reproducible tool.** Release the SVD/PCA scripts. Fit candidate operators with [PySR](https://arxiv.org/abs/2305.01582) or [AI Feynman](https://arxiv.org/abs/1905.11481)-style searches. Report how much accuracy each replacement costs.
9. **For language models, compare fairly.** Compare to linear-attention and delta-rule models ([1](https://arxiv.org/abs/2006.16236), [2](https://arxiv.org/abs/2406.06484)) and to TinyStories baselines ([TinyStories](https://arxiv.org/abs/2305.07759)) at equal parameters, equal tokens and equal total memory, including hash tables ([Engram-style lookup](https://arxiv.org/html/2601.07372v1)).
10. **Optimizer sanity check.** Compare MP-2S with [Muon](https://github.com/KellerJordan/Muon/blob/master/muon.py), [SOAP](https://arxiv.org/abs/2409.11321) and AdamW with the same [WSD 1−√ schedule](https://arxiv.org/abs/2405.18392), over 3 seeds, before crediting the optimizer.

---

## 7. Open questions and unknowns

- ~~What is in the author's "paper" (Zenodo 18109461)?~~ Answered in §3.15: it is a physics paper with no ML content and no LLG/S² dynamics.
- Are there raw game logs for the Egaroucid matches? Exact Egaroucid command lines, thread pinning and opening lists are not in the repo.
- How much does each part add: LLG vs normalization, the 11 operators, the V-cycle, the macro stage? No ablation tables for these are released.
- Does a 4th+ loop at inference help, as claimed? No test in the repo.
- Was the champion checkpoint trained with AdamW (the README calls it "the original AdamW champion") or with MP-2S? The README suggests AdamW ([README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md?plain=1#L222)).
- Why is `val_l22_dagger_1k` almost fully inside the training file? Was it merged after being labeled?
- The LLM, chess, Go, Hex and vision results: no code, weights or logs.
- The CUDA path (948K boards/s, 872-918K sims/s) was not measured here (no GPU on this box).
- The 10-minute video attached to the Dec 18 lab note was not reviewed.
- Threads with more than 25 replies were only partly read (X search page limit).

---

## 8. References

**Primary sources**
- MarsMV4 repo, commit 420e29b: [README](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/README.md), [ARCHITECTURE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/ARCHITECTURE.md), [marsv4_cpu_ref.h](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_cpu_ref.h), [marsv4.cu](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4.cu), [marsv4_train.cu](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/marsv4_train.cu), [mp2s_optimizer.h](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/mp2s_optimizer.h), [othello8.h](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/src/othello8.h), [Makefile](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/Makefile), [LICENSE](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/LICENSE), [data checksums](https://github.com/evaccorp/MarsMV4/blob/420e29b58196f2a6270bd178c97a2411ea9bc08f/data/SHA256SUMS.txt)
- All 45 X posts in `2.2 and the extra posts in `2.3 (links inline). Raw JSON: `sources/x_posts_primary.json`, `sources/x_threads.json`, `sources/x_extra.json`; images in `sources/media/`.
- My analysis files: [score_ci.py](analysis/score_ci.py) / [.txt](analysis/score_ci.txt), [leak_check.py](analysis/leak_check.py) / [.txt](analysis/leak_check.txt), [egd4_stats.py](analysis/egd4_stats.py) / [.txt](analysis/egd4_stats.txt), CPU test logs in `cpu_build/`.

**Othello and engines**
- Egaroucid: [usage and levels](https://www.egaroucid.nyanyan.dev/en/usage/), [technical explanation](https://www.egaroucid.nyanyan.dev/ja/technology/explanation/), [GitHub](https://github.com/Nyanyan/Egaroucid), [benchmarks 7.8.0](https://www.egaroucid.nyanyan.dev/ja/technology/benchmarks/7_8_0/)
- Takizawa, [Othello is Solved (arXiv 2310.19387)](https://arxiv.org/abs/2310.19387)
- Buro, [Multi-ProbCut](https://skatgame.net/mburo/ps/mpc.pdf); [ProbCut (CPW)](https://www.chessprogramming.org/ProbCut)

**Search and RL**
- Silver et al., [AlphaZero (arXiv 1712.01815)](https://arxiv.org/abs/1712.01815)
- Wu, [KataGo (arXiv 1902.10565)](https://arxiv.org/abs/1902.10565)
- Danihelka et al., [Policy improvement by planning with Gumbel](https://openreview.net/forum?id=bERaNdoegnO); [mctx](https://github.com/google-deepmind/mctx)

**Architecture prior art**
- Loshchilov et al., [nGPT (arXiv 2410.01131)](https://arxiv.org/abs/2410.01131)
- Miyato et al., [Artificial Kuramoto Oscillatory Neurons (arXiv 2410.13821)](https://arxiv.org/abs/2410.13821)
- Katharopoulos et al., [Transformers are RNNs (arXiv 2006.16236)](https://arxiv.org/abs/2006.16236)
- Yang et al., [DeltaNet / WY parallelization (arXiv 2406.06484)](https://arxiv.org/abs/2406.06484)
- Dehghani et al., [Universal Transformers (arXiv 1807.03819)](https://arxiv.org/abs/1807.03819)
- Bai, Kolter, Koltun, [Deep Equilibrium Models (arXiv 1909.01377)](https://arxiv.org/abs/1909.01377)
- Geiping et al., [Recurrent-depth latent reasoning (arXiv 2502.05171)](https://arxiv.org/abs/2502.05171)
- Zhu et al., [Do Loops Count as Reasoning Steps? (arXiv 2612.25599)](https://arxiv.org/abs/2612.25599)
- Cohen & Welling, [Group Equivariant CNNs (arXiv 1602.07576)](https://arxiv.org/abs/1602.07576)
- [Conditional Memory via Scalable Lookup / Engram (arXiv 2601.07372)](https://arxiv.org/html/2601.07372v1)
- Hazy Research, [Plato's Key](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) (linked in a thread; a rotation + scale maps one LLM's representations to another's)

**LLG and geometric integration**
- [Cayley transforms in micromagnetics (Physica B)](https://www.sciencedirect.com/science/article/abs/pii/S0921452601010031)
- [Canonical structure of the LLG equation for exponential updates (J. Appl. Phys.)](https://pubs.aip.org/aip/jap/article/140/3/033901/3398717/Canonical-structure-of-the-LLG-equation-for)
- [Adaptive geometric integration for a 3D micromagnetic solver](https://www.sciencedirect.com/science/article/abs/pii/S0304885320323763)

**Optimization**
- Gupta et al., [Shampoo (arXiv 1802.09568)](https://arxiv.org/abs/1802.09568)
- Vyas et al., [SOAP (arXiv 2409.11321)](https://arxiv.org/abs/2409.11321)
- Jordan, [Muon reference code](https://github.com/KellerJordan/Muon/blob/master/muon.py), [Muon blog (archived)](https://web.archive.org/web/20250122060345/https://kellerjordan.github.io/posts/muon/)
- Hägele et al., [Scaling laws beyond fixed training durations / 1−√ cooldown (arXiv 2405.18392)](https://arxiv.org/abs/2405.18392)
- Izmailov et al., [SWA (arXiv 1803.05407)](https://arxiv.org/abs/1803.05407)

**Symbolic regression / interpretability**
- Udrescu & Tegmark, [AI Feynman (arXiv 1905.11481)](https://arxiv.org/abs/1905.11481)
- Cranmer, [PySR (arXiv 2305.01582)](https://arxiv.org/abs/2305.01582)

**Small models and baselines**
- Eldan & Li, [TinyStories (arXiv 2305.07759)](https://arxiv.org/abs/2305.07759)
- Jordan, [94% on CIFAR-10 in 3.29 s (arXiv 2404.00498)](https://arxiv.org/abs/2404.00498)

**Local tooling**
- [llama.cpp](https://github.com/ggml-org/llama.cpp), [Ollama](https://github.com/ollama/ollama), [Qwen2.5-Coder-7B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF), [Qwen3-8B-GGUF](https://huggingface.co/Qwen/Qwen3-8B-GGUF)

*Note on content:* some source posts contain antisemitic and conspiratorial language ([example](https://x.com/cirnosad/status/2135345427608469577)). This report quotes only their technical content.
