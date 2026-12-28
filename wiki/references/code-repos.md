---
title: Code Repository Manifest
type: reference
created: 2026-12-28
updated: 2026-12-28
tags: [reference, offline, repositories, github, manifest]
---

# Code Repository Manifest

Every GitHub repository cited anywhere in this wiki (compiled pages or raw
captures), verified live against the GitHub API on 2026-12-28. **No repo is
vendored as a submodule** (wiki policy). Core algorithms are inlined as
verbatim excerpts in the pages below so a local agent can derive a fresh
implementation with zero network access.

- **346 repos** catalogued: **320 live**, **26 dead or parse artifacts**.
- Status verified via `gh api repos/<owner>/<name>` (HEAD tree + metadata), 2026-12-28.
- Companion catalog: [[papers-offline]] (papers); [[arxiv-index]] (arXiv source list).

## Inline Excerpts

Nine repos back the wiki's core algorithm claims; their key code is quoted
verbatim inside the listed pages. Full file paths and line ranges are given in
each page.

| Repo | Excerpt location (page) | What the excerpt shows |
|---|---|---|
| `acowsik/self_play_pretraining` | [[acowsik-self-play-pretraining]] | Minimal self-play model core (RMSNorm/RoPE/GQA) |
| `qlabs-eng/noise` | [[forward-only-pretraining-noise-speedrun]] | Fused residual-add + RMSNorm Triton kernels |
| `qlabs-eng/dust` | [[dust-zeroth-order-pretraining]] | Zeroth-order error estimator (direct_errors) |
| `spcl/QuaRot` | [[extreme-kv-compression-gqa-tcq]] | Orthogonal rotation for quantization incoherence |
| `jy-yuan/KIVI` | [[extreme-kv-compression-gqa-tcq]] | Asymmetric group quantizer (STE) |
| `SqueezeAILab/KVQuant` | [[extreme-kv-compression-gqa-tcq]] | NormalFloat simulated quantization |
| `SachekDenis/SpinorMind` | [[spinor-mind]] | CFL free-energy relaxation core |
| `ischlag/fast-weight-transformers` | [[fast-weight-programmer-historical-lineage]] | Reference FWP linear attention |
| `NVlabs/GatedDeltaNet-2` | [[gated-deltanet-2]] | GDN-2 chunked forward pipeline |

## Live repositories (320)

Sorted by stars (desc). "Cited by" lists up to 3 wiki pages (raw captures or
compiled pages) that mention the repo.

| Repo | Stars | Lang | Last push | Description | Cited by | Excerpt |
|---|---|---|---|---|---|---|
| `huggingface/transformers` | 170,451 | Python | 2026-12-28 | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, | I’ve seen some long special tokens what’s up with, 2211.10438 |  |
| `ggerganov/llama.cpp` | 141,038 | C++ | 2026-12-28 | LLM inference in C/C++ | 2306.00978, 2402.04617, 2402.17764 |  |
| `ggml-org/llama.cpp` | 141,038 | C++ | 2026-12-28 | LLM inference in C/C++ | mars-v4-spinor-othello-engine, mars-v4-spinor-othello-engine-2026 |  |
| `pytorch/pytorch` | 106,511 | Python | 2026-12-28 | Tensors and Dynamic neural networks in Python with strong GPU acceleration | cpu-native-optimizations |  |
| `karpathy/autoresearch` | 103,078 | Python | 2026-03-26 | AI agents running research on single-GPU nanochat training automatically | nanochat-time-to-gpt2-autoresearch, 2610.31646 |  |
| `karpathy/nanoGPT` | 65,993 | Python | 2025-11-12 | The simplest, fastest repository for training/finetuning medium-sized GPTs. | nanochat-time-to-gpt2-autoresearch, 2305.02869, 2402.17762 (+4) |  |
| `karpathy/nanochat` | 61,617 | Python | 2026-09-07 | The best ChatGPT that $100 can buy. | nanoswe-speedrun-swebench, nanochat-time-to-gpt2-autoresearch, nanoswe-speedrun-report-2026 (+2) |  |
| `facebookresearch/llama` | 59,721 | Python | 2025-01-26 | Inference code for Llama models | 2312.04927 |  |
| `google-research/google-research` | 39,944 | Jupyter Notebook | 2026-12-21 | Google Research | linear-mode-connectivity-knowledge-base, 2009.14794, 2105.03824 |  |
| `rwightman/pytorch-image-models` | 37,369 | Python | 2026-12-26 | The largest collection of PyTorch image encoders / backbones. Including train, eval, inference, expo | 2302.07253, 2405.07987, 2406.06248 |  |
| `google/jax` | 36,852 | Python | 2026-12-28 | Composable transformations of Python+NumPy programs: differentiate, vectorize, JIT to GPU/TPU, and m | 2003.04630, 2107.11906, 2112.04426 (+1) |  |
| `jax-ml/jax` | 36,852 | Python | 2026-12-28 | Composable transformations of Python+NumPy programs: differentiate, vectorize, JIT to GPU/TPU, and m | 2410.03943 |  |
| `karpathy/llm.c` | 31,800 | Cuda | 2025-06-26 | LLM training in simple, raw C/CUDA | nanochat-time-to-gpt2-autoresearch |  |
| `Lightning-AI/lightning` | 31,567 | Python | 2026-12-28 | Pretrain, finetune ANY AI model of ANY size on 1 or 10,000+ GPUs with zero code changes. | 2209.15430 |  |
| `meta-llama/llama3` | 29,105 | Python | 2025-01-26 | The official Meta Llama 3 GitHub site | 2405.16406 |  |
| `fastai/fastai` | 28,301 | Jupyter Notebook | 2026-12-28 | The fastai deep learning library | 1905.11481 |  |
| `huggingface/open-r1` | 26,498 | Python | 2026-10-26 | Fully open reproduction of DeepSeek-R1 | What other edu datasets like mathcamp are good and |  |
| `Dao-AILab/flash-attention` | 25,482 | Python | 2026-12-23 | Fast and memory-efficient exact attention | 2307.08691, 2402.18668, 2502.05171 |  |
| `verl-project/verl` | 24,685 | Python | 2026-12-28 | verl/HybridFlow: A Flexible and Efficient RL Post-Training Framework  | score-centering-stabilizes-off-policy-rl |  |
| `Tencent/ncnn` | 24,317 | C++ | 2026-12-27 | ncnn is a high-performance neural network inference framework optimized for the mobile platform | phobos-compact-othello-engine-report-2026 |  |
| `mlc-ai/mlc-llm` | 23,722 | Python | 2026-12-12 | Universal LLM Deployment Engine with ML Compilation | 2306.00978, 2404.06395 |  |
| `renovatebot/renovate` | 23,667 | TypeScript | 2026-12-28 | Home of the Mend Renovate CLI: Cross-platform Dependency Automation by Mend.io | unicode-encoding-private-use-areas |  |
| `openai/math` | 22,280 | Lean | 2026-12-27 |  | arithmetic-tensor-geometry, openai-bsd-synthetic-arithmetic-cohomology, log (+3) |  |
| `openai/triton` | 20,831 | MLIR | 2026-12-26 | Development repository for the Triton language and compiler | 2307.08691 |  |
| `karpathy/llama2.c` | 20,609 | C | 2024-08-06 | Inference Llama 2 in one file of pure C | frontier_physics_tinylab_llm_mechanisms, 2611.29577 |  |
| `state-spaces/mamba` | 19,069 | Python | 2026-11-08 | Mamba SSM architecture | 2312.00752, 2402.18668, 2405.21060 (+1) |  |
| `ben-manes/caffeine` | 17,973 | Java | 2026-12-28 | A high performance caching library for Java | 1512.00727 |  |
| `tensorflow/tensor2tensor` | 17,466 | Python | 2023-06-02 | Library of deep learning models and datasets designed to make deep learning more accessible and acce | 1807.03819, 1906.04393 |  |
| `GeeeekExplorer/nano-vllm` | 16,971 | Python | 2026-04-26 | Nano vLLM | 2601.07372 |  |
| `RaRe-Technologies/gensim` | 16,526 | Python | 2025-11-01 | Topic Modelling for Humans | 2301.00709 |  |
| `deepmind/deepmind-research` | 15,405 | Jupyter Notebook | 2026-06-17 | This repository contains implementations and illustrative code to accompany DeepMind publications | 2107.05407 |  |
| `NVIDIA/DeepLearningExamples` | 14,903 | Jupyter Notebook | 2024-08-12 | State-of-the-Art Deep Learning scripts organized by models - easy to train and deploy with reproduci | 2204.00595 |  |
| `BlinkDL/RWKV-LM` | 14,821 | Python | 2026-12-25 | RWKV (pronounced RwaKuv) is an RNN with great LLM performance, which can also be directly trained li | 2312.04927, 2402.18668, 2412.06464 |  |
| `EleutherAI/lm-evaluation-harness` | 14,769 | Python | 2026-12-21 | A framework for few-shot evaluation of language models. | 2210.17323, 2211.10438, 2301.00774 (+2) |  |
| `OpenBMB/MiniCPM` | 12,245 | Python | 2026-12-14 | MiniCPM5: SOTA on-device LLMs, small yet powerful. | mini-cpm-sala, 2404.06395 |  |
| `google/sentencepiece` | 12,243 | C++ | 2026-12-28 | Unsupervised text tokenizer for Neural Network-based text generation. | I’ve seen some long special tokens what’s up with, 2404.06395 |  |
| `openai/spinningup` | 12,073 | Python | 2024-08-05 | An educational resource to help anyone learn deep reinforcement learning. | score-centering-stabilizes-off-policy-rl |  |
| `huggingface/tokenizers` | 11,454 | Rust | 2026-12-28 | 💥 Fast State-of-the-Art Tokenizers optimized for Research and Production | I’ve seen some long special tokens what’s up with, 2408.15664 |  |
| `NVIDIA/cutlass` | 10,880 | C++ | 2026-12-28 | CUDA Templates and Python DSLs for High-Performance Linear Algebra | 2404.00456 |  |
| `facebookresearch/xformers` | 10,595 | Python | 2026-12-23 | Hackable and optimized Transformers building blocks, supporting a composable construction. | 2305.18415, 2307.08691 |  |
| `huggingface/accelerate` | 9,996 | Python | 2026-12-28 | 🚀 A simple way to launch, train, and use PyTorch models on almost any device and distributed configu | 2411.12537 |  |
| `deepmind/sonnet` | 9,982 | Python | 2026-12-10 | TensorFlow-based neural network library | 1810.01075 |  |
| `NVIDIA/apex` | 9,018 | Python | 2026-12-21 | A PyTorch Extension:  Tools for easy mixed precision and distributed training in Pytorch | 2006.03236 |  |
| `TimDettmers/bitsandbytes` | 8,577 | Python | 2026-12-14 | Accessible large language models via k-bit quantization for PyTorch. | 2208.07339 |  |
| `google/trax` | 8,297 | Python | 2025-09-26 | Trax — Deep Learning with Clear Code and Speed | 2009.14794, 2110.13711 |  |
| `meta-llama/llama-models` | 7,750 | Python | 2026-12-25 | Utilities intended for use with Llama models. | 2605.16893 |  |
| `THUDM/GLM-130B` | 7,631 | Python | 2023-07-25 | GLM-130B: An Open Bilingual Pre-Trained Model (ICLR 2023) | 2211.10438 |  |
| `EleutherAI/gpt-neox` | 7,484 | Python | 2026-12-12 | An implementation of model parallel autoregressive transformers on GPUs, based on the Megatron and D | 2312.04927 |  |
| `eleutherai/gpt-neox` | 7,484 | Python | 2026-12-12 | An implementation of model parallel autoregressive transformers on GPUs, based on the Megatron and D | 2312.04927 |  |
| `google/flax` | 7,396 | Jupyter Notebook | 2026-12-22 | Flax is a neural network library for JAX that is designed for flexibility. | 2105.03824, 2107.11906, 2307.04526 |  |
| `mit-han-lab/streaming-llm` | 7,270 | Python | 2024-07-11 | [ICLR 2024] Efficient Streaming Language Models with Attention Sinks | sliding-window-vs-linear-attention, sliding-window-beats-linear-attention, 2309.17453 |  |
| `flashinfer-ai/flashinfer` | 7,189 | Cuda | 2026-12-28 | FlashInfer: Kernel Library for LLM Serving | 2404.00456 |  |
| `facebookresearch/metaseq` | 6,536 | Python | 2024-04-27 | Repo for external large-scale work | 2305.07185 |  |
| `rtqichen/torchdiffeq` | 6,520 | Python | 2025-04-04 | Differentiable ODE solvers with full GPU support and O(1)-memory backpropagation. | 1806.07366 |  |
| `EverMind-AI/Raven` | 6,501 | Python | 2026-12-28 | The Harness of Harnesses • Super Agent: a trusted, persistent, self-evolving multi-agent ecosystem f | nanochat-time-to-gpt2-autoresearch |  |
| `NVIDIA/FasterTransformer` | 6,457 | C++ | 2024-03-27 | Transformer related optimization, including BERT, GPT | 2211.10438, 2402.17764 |  |
| `kingoflolz/mesh-transformer-jax` | 6,388 | Python | 2023-01-21 | Model parallel transformers in JAX and Haiku | 2108.12409, 2203.14465, 2401.17377 |  |
| `fla-org/flash-linear-attention` | 6,186 | Python | 2026-12-28 | 🚀 Efficient implementations for emerging model architectures | 2406.06484, 2412.06464, 2503.14456 |  |
| `sustcsonglin/flash-linear-attention` | 6,186 | Python | 2026-12-28 | 🚀 Efficient implementations for emerging model architectures | 2312.06635, 2406.06484, 2411.12537 (+2) |  |
| `KellerJordan/modded-nanogpt` | 6,131 | Python | 2026-09-28 | NanoGPT (124M) in 90 seconds | limite-1b-violetto, nanochat-time-to-gpt2-autoresearch |  |
| `chainer/chainer` | 5,913 | Python | 2023-08-28 | A flexible framework of neural networks for deep learning | 1709.07432 |  |
| `togethercomputer/RedPajama-Data` | 4,995 | Python | 2026-06-03 | The RedPajama-Data repository contains code for preparing large datasets for training large language | 2312.04927, 2401.17377, 2402.17762 (+1) |  |
| `deepseek-ai/Engram` | 4,908 | Python | 2026-01-14 | Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models | memorization-reasoning-separation, memorization-reasoning-synthesis-report-2026, 2601.07372 |  |
| `mosaicml/llm-foundry` | 4,466 | Python | 2026-03-25 | LLM training code for Databricks foundation models | 2512.15586 |  |
| `urchade/GLiNER` | 4,411 | Python | 2026-12-24 | Generalist and Lightweight Model for Named Entity Recognition (Extract any entity types from texts) | corpusmap-entity-centric-navigation |  |
| `MilesCranmer/PySR` | 4,394 | Python | 2026-12-21 | Symbolic Learning in Python and Julia | 2305.01582 |  |
| `MilesCranmer/pysr` | 4,394 | Python | 2026-12-21 | Symbolic Learning in Python and Julia | 2305.01582 |  |
| `TransformerLensOrg/TransformerLens` | 4,209 | Python | 2026-12-24 | A library for mechanistic interpretability of GPT-style language models | 2511.05743 |  |
| `modelscope/evalscope` | 3,871 | Python | 2026-12-28 | A streamlined and customizable framework for efficient large model (LLM, VLM, AIGC) evaluation and p | 2605.16893 |  |
| `HazyResearch/ThunderKittens` | 3,847 | Cuda | 2026-12-22 | Tile primitives for speedy kernels | 2402.18668 |  |
| `mit-han-lab/llm-awq` | 3,692 | Python | 2025-07-17 | [MLSys 2024 Best Paper Award] AWQ: Activation-aware Weight Quantization for LLM Compression and Acce | 2306.00978 |  |
| `huggingface/blog` | 3,610 | Jupyter Notebook | 2026-12-23 | Public repo for HF blog posts | inkling-2-mini-thinkingless-wsp, inkling-2-mini-thinkingless-wsp-2026 |  |
| `facebookresearch/fairscale` | 3,404 | Python | 2025-04-26 | PyTorch extensions for high performance and large scale training. | 2305.07185 |  |
| `deepmind/dm-haiku` | 3,315 | Python | 2026-12-22 | JAX-based neural network library | 2112.04426, 2301.05062, 2303.06349 |  |
| `facebookresearch/vissl` | 3,285 | Jupyter Notebook | 2024-03-03 | VISSL is FAIR's library of extensible, modular and scalable components for SOTA Self-Supervised Lear | 2106.07682 |  |
| `neuralmagic/deepsparse` | 3,150 | Python | 2025-06-02 | Sparsity-aware deep learning inference runtime for CPUs | 2301.00774 |  |
| `microsoft/torchscale` | 3,137 | Python | 2024-04-11 | Foundation Architecture for (M)LLMs | 2212.10554 |  |
| `zjunlp/EasyEdit` | 2,952 | Jupyter Notebook | 2026-12-27 | [ACL 2024] An Easy-to-use Knowledge Editing Framework for LLMs. | 2410.02355 |  |
| `turboderp/exllama` | 2,945 | Python | 2023-09-30 | A more memory-efficient rewrite of the HF transformers implementation of Llama for use with quantize | 2306.00978 |  |
| `HazyResearch/state-spaces` | 2,941 | Jupyter Notebook | 2024-07-17 | Structured state space sequence models | 2111.00396, 2203.14343 |  |
| `huggingface/nanotron` | 2,896 | Python | 2026-10-08 | Minimalistic large language model 3D-parallelism training | 2405.18392 |  |
| `tensorflow/lingvo` | 2,872 | Python | 2026-10-29 | Lingvo | 2207.06366 |  |
| `NovaSky-AI/SkyRL` | 2,643 | Python | 2026-12-27 | SkyRL: A Modular Full-stack RL Library for LLMs | score-centering-stabilizes-off-policy-rl |  |
| `huggingface/lighteval` | 2,621 | Python | 2026-11-18 | Lighteval is your all-in-one toolkit for evaluating LLMs across multiple backends | 2405.18392 |  |
| `jcjohnson/torch-rnn` | 2,558 | Lua | 2022-06-21 | Efficient, reusable RNNs and LSTMs for torch | 2002.11803 |  |
| `young-geng/EasyLM` | 2,511 | Python | 2024-08-13 | Large language models (LLMs) made easy, EasyLM is a one stop solution for pre-training, finetuning,  | 2407.04620 |  |
| `IST-DASLab/gptq` | 2,412 | Python | 2024-03-27 | Code for the ICLR 2023 paper "GPTQ: Accurate Post-training Quantization of Generative Pretrained Tra | 2210.17323, 2211.10438 |  |
| `mravanelli/pytorch-kaldi` | 2,405 | Python | 2022-03-14 | pytorch-kaldi is a project for developing state-of-the-art DNN/RNN hybrid speech recognition systems | 1806.04418 |  |
| `open-thoughts/open-thoughts` | 2,374 | Python | 2025-12-02 | Fully open data curation for reasoning models | open-thoughts-114k |  |
| `facebook/fb.resnet.torch` | 2,356 | Lua | 2022-08-24 | Torch implementation of ResNet from http://arxiv.org/abs/1512.03385 and training scripts | 1603.05279 |  |
| `huggingface/evaluation-guidebook` | 2,191 | Jupyter Notebook | 2025-12-03 | Sharing both practical insights and theoretical knowledge about LLM evaluation that we gathered whil | What other edu datasets like mathcamp are good and |  |
| `guinmoon/LLMFarm` | 2,090 | C | 2026-01-30 | llama and other  large language models on iOS and MacOS offline using GGML library. | 2404.06395 |  |
| `openmm/openmm` | 2,083 | C++ | 2026-12-26 | OpenMM is a toolkit for molecular simulation using high performance GPU code.  | guided-capacity-expansion-spinorflow-report-2026 |  |
| `facebookresearch/blt` | 2,078 | Python | 2025-11-03 | Code for BLT research paper | hnets-dynamic-chunking-report-2026, 2412.09871 |  |
| `salesforce/awd-lstm-lm` | 1,988 | Python | 2022-02-12 | LSTM and QRNN Language Model Toolkit for PyTorch | 1709.07432 |  |
| `ml-jku/hopfield-layers` | 1,982 | Python | 2023-04-23 | Hopfield Networks is All You Need | 2008.02217 |  |
| `LeapLabTHU/Absolute-Zero-Reasoner` | 1,939 | Python | 2025-08-24 | Official Repository of Absolute Zero Reasoner | self-play-program-search-utm-pretraining-swarms |  |
| `dphnAI/aphrodite-engine` | 1,922 | Python | 2026-12-26 | Large-scale LLM inference engine | apple-m4-pro |  |
| `idiap/fast-transformers` | 1,789 | Python | 2023-03-23 | Pytorch library for fast transformer implementations | 2402.18668 |  |
| `facebookresearch/coconut` | 1,773 | Python | 2026-07-02 | Training Large Language Model to Reason in a Continuous Latent Space | looped-recurrent-transformers-2026, looping-methods-what-it-is |  |
| `jiaweizzhao/GaLore` | 1,716 | Python | 2024-10-28 | GaLore: Memory-Efficient LLM Training by Gradient Low-Rank Projection | 2409.11321 |  |
| `mit-han-lab/smoothquant` | 1,707 | Python | 2024-07-12 | [ICML 2023] SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models | 2211.10438 |  |
| `zhengkid/Dream-RSI` | 1,701 | — | 2026-12-21 | The offical repo for "Dream-RSI: Recursive Self-Improvement through Evolving Worlds (ICLR2027)"  | recursive-self-improvement-working-definition |  |
| `pytorch/FBGEMM` | 1,611 | C++ | 2026-12-28 | FB (Facebook) + GEMM (General Matrix-Matrix Multiplication) - https://code.fb.com/ml-applications/fb | 2405.16406 |  |
| `open-thought/reasoning-gym` | 1,585 | Python | 2026-12-18 | [NeurIPS 2025 Spotlight] Reasoning Environments for Reinforcement Learning with Verifiable Rewards | frontier-learning-vs-curriculum-baselines, implement-frontier-learning, faro-2026-frontier-learning |  |
| `allenai/dolma` | 1,578 | Python | 2026-08-24 | Data and tools for generating and inspecting OLMo pre-training data.  | 2401.17377 |  |
| `mlfoundations/dclm` | 1,489 | HTML | 2025-09-09 | DataComp for Language Models | nanochat-time-to-gpt2-autoresearch |  |
| `alxndrTL/mamba.py` | 1,486 | Python | 2026-05-03 | A simple and efficient Mamba implementation in pure PyTorch and MLX. | 2411.12537 |  |
| `maciejkula/glove-python` | 1,251 | Python | 2022-02-19 | Toy Python implementation of http://www-nlp.stanford.edu/projects/glove/ | 2301.00709 |  |
| `princeton-nlp/mezo` | 1,186 | Python | 2024-01-11 | [NeurIPS 2023] MeZO: Fine-Tuning Language Models with Just Forward Passes. https://arxiv.org/abs/230 | dust-zeroth-order-pretraining-report-2026 |  |
| `lucidrains/performer-pytorch` | 1,182 | Python | 2022-02-02 | An implementation of Performer, a linear attention-based transformer, in Pytorch | 2104.09864 |  |
| `ZhuiyiTechnology/roformer` | 1,169 | Python | 2022-03-21 | Rotary Transformer | 2104.09864, 2108.12409 |  |
| `yifanzhang-pro/recurrent-looped-tranformer` | 1,169 | HTML | 2026-12-17 | Official Project Page for Recurrent Looped Transformer (RLT) (https://arxiv.org/abs/2610.07591) | looped-recurrent-transformers-2026, looping-methods-what-it-is |  |
| `andyzoujm/representation-engineering` | 1,064 | Jupyter Notebook | 2024-08-14 | Representation Engineering: A Top-Down Approach to AI Transparency | looping-methods-implementation-guide |  |
| `bigcode-project/bigcode-evaluation-harness` | 1,064 | Python | 2025-07-22 | A framework for the evaluation of autoregressive code generation language models. | 2401.02415 |  |
| `NVlabs/DoRA` | 1,011 | Python | 2026-03-24 | [ICML2024 (Oral)] Official PyTorch implementation of DoRA: Weight-Decomposed Low-Rank Adaptation | continual-learning-without-erasure, continual-learning-without-erasure-delta-2026 |  |
| `seal-rg/recurrent-pretraining` | 1,009 | Python | 2025-12-29 | Pretraining and inference code for a large-scale depth-recurrent language model | huginn, looped-recurrent-transformers-2026, looping-methods-what-it-is (+1) |  |
| `facebookresearch/context-language-models` | 991 | Python | 2026-12-24 | Official repository for "Context Language Models" | context-language-models |  |
| `microsoft/Samba` | 986 | Python | 2025-11-16 | [ICLR 2025] Samba: Simple Hybrid State Space Models for Efficient Unlimited Context Language Modelin | 2405.15319 |  |
| `timgaripov/swa` | 984 | Python | 2021-08-01 | Stochastic Weight Averaging in PyTorch | 1803.05407 |  |
| `Dao-AILab/causal-conv1d` | 982 | Python | 2026-08-20 | Causal depthwise conv1d in CUDA, with a PyTorch interface | 2503.14456 |  |
| `NVIDIA/nvbench` | 963 | Cuda | 2026-12-04 | CUDA Kernel Benchmarking Library | 2406.10774 |  |
| `divagr18/qwenputer` | 960 | Python | 2026-11-29 | A computer, compiled into the weights of a language model. An exact CPU inside Qwen3.5-4B, with Gate | 2611.29577 |  |
| `goombalab/hnet` | 960 | Python | 2025-11-20 | H-Net: Hierarchical Network with Dynamic Chunking | hierarchical-networks-dynamic-chunking, hnets-dynamic-chunking-report-2026, 2507.07955 |  |
| `spiritbuun/llama-cpp-turboquant-cuda` | 930 | C++ | 2026-12-26 | Experimental llama.cpp fork for inference research and development | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v3-2026 |  |
| `HazyResearch/safari` | 920 | Assembly | 2024-06-13 | Convolutions for Sequence Modeling | 2312.04927, 2402.18668 |  |
| `earwig/mwparserfromhell` | 910 | Python | 2026-12-22 | A Python parser for MediaWiki wikicode | 2112.04426 |  |
| `IST-DASLab/sparsegpt` | 903 | Python | 2024-08-20 | Code for the ICML 2023 paper "SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Sho | 2301.00774 |  |
| `locuslab/wanda` | 888 | Python | 2024-08-09 | A simple and effective LLM pruning approach. | 2306.11695 |  |
| `Chengsong-Huang/R-Zero` | 873 | Python | 2026-02-04 | [ICLR2026] codes for R-Zero: Self-Evolving Reasoning LLM from Zero Data (https://www.arxiv.org/pdf/2 | self-play-program-search-utm-pretraining-swarms |  |
| `SWE-bench/SWE-smith` | 857 | Python | 2026-12-21 | [NeurIPS 2025 D&B Spotlight] Scaling Data for SWE-agents | nanoswe-speedrun-report-2026 |  |
| `MilesCranmer/SymbolicRegression.jl` | 826 | Julia | 2026-12-24 | Distributed High-Performance Symbolic Regression in Julia | 2305.01582 |  |
| `locuslab/deq` | 814 | Python | 2022-07-04 | [NeurIPS'19] Deep Equilibrium Models | 1909.01377 |  |
| `SJ001/AI-Feynman` | 792 | Python | 2024-07-09 |  | 1905.11481 |  |
| `google-research/long-range-arena` | 786 | Python | 2023-12-16 | Long Range Arena for Benchmarking Efficient Transformers | 2107.11906 |  |
| `minyoungg/platonic-rep` | 764 | Python | 2025-04-12 |  | 2405.07987 |  |
| `ashhart/HKV` | 758 | Python | 2026-12-28 | HorizonKV | horizon-kv-tiered-offloading, log, horizon-kv-tiered-offloading-2026 |  |
| `byronknoll/cmix` | 744 | C++ | 2026-12-04 | cmix is a lossless data compression program aimed at optimizing compression ratio at the cost of hig | tinylab_section13_deep_jungle |  |
| `ezelikman/quiet-star` | 736 | Python | 2024-08-21 | Code for Quiet-STaR | quiet-star |  |
| `NVlabs/GatedDeltaNet` | 716 | Python | 2026-03-13 | [ICLR 2025] Official PyTorch Implementation of Gated Delta Networks: Improving Mamba2 with Delta Rul | kronlstm-kronecker-delta-rule-report-2026, 2412.06464 |  |
| `sunrainyg/RandOpt` | 660 | Python | 2026-11-22 | Official Codebase for "Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights" (I | neural-thickets-randopt, log, neural-thickets-randopt-report-2026 |  |
| `grok-ai/nn-template` | 647 | Python | 2023-10-12 | Generic template to bootstrap your PyTorch project. | 2209.15430 |  |
| `AetherLabsAI/RSIAgent` | 644 | Python | 2026-11-23 | A training-free multi-agent framework for recursive self-improvement in new environments through bro | recursive-self-improvement-working-definition |  |
| `jeffalstott/powerlaw` | 642 | Python | 2026-11-06 |  | 1810.01075 |  |
| `inverse-scaling/prize` | 628 | — | 2023-10-11 | A prize for finding tasks that cause large language models to show inverse scaling | 2206.07682 |  |
| `facebookresearch/FiD` | 597 | Python | 2023-10-04 | Fusion-in-Decoder | 2112.04426 |  |
| `huggingface/cosmopedia` | 582 | Python | 2024-11-20 |  | 2405.18392 |  |
| `google-deepmind/tracr` | 571 | Python | 2024-02-05 |  | 2301.05062 |  |
| `greydanus/hamiltonian-nn` | 554 | Jupyter Notebook | 2021-04-13 | Code for our paper "Hamiltonian Neural Networks" | 1906.01563 |  |
| `spcl/QuaRot` | 548 | Python | 2024-11-26 | Code for Neurips24 paper: QuaRot, an end-to-end 4-bit inference of large language models. | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v1-2026, ewald-kv-compression-v2-2026 (+2) | ✅ [[#inline-excerpts|excerpt]] |
| `HazyResearch/H3` | 530 | Assembly | 2023-09-29 | Language Modeling with the H3 State Space Model | 2312.04927 |  |
| `haolpku/K12-KGraph` | 522 | Python | 2026-12-05 | [NeurIPS 2026] A curriculum-aligned knowledge graph, benchmark, and multimodal training dataset for  | What other edu datasets like mathcamp are good and |  |
| `samuela/git-re-basin` | 519 | Python | 2023-03-07 | Code release for "Git Re-Basin: Merging Models modulo Permutation Symmetries" | bpe-tokenizer-adversarial-vulnerabilities, linear-mode-connectivity-knowledge-base |  |
| `TencentARC/LLaMA-Pro` | 518 | Python | 2024-05-20 | [ACL 2024] Progressive LLaMA with Block Expansion. | 2401.02415 |  |
| `cair/TsetlinMachine` | 510 | Cython | 2026-02-10 | Code and datasets for the Tsetlin Machine | 1804.01508 |  |
| `FranxYao/Long-Context-Data-Engineering` | 499 | Python | 2024-03-19 | Implementation of paper Data Engineering for Scaling Language Models to 128K Context | 2502.02617 |  |
| `google-research/self-organising-systems` | 484 | Jupyter Notebook | 2026-01-09 |  | reasoning-with-neural-cellular-automata |  |
| `qlabs-eng/noise` | 484 | Python | 2026-12-17 | Speedrun for pretraining without backpropagation | forward-only-pretraining-noise-speedrun, dust-zeroth-order-pretraining-report-2026, forward-only-pretraining-noise-report-2026 (+2) | ✅ [[#inline-excerpts|excerpt]] |
| `jianghoucheng/AlphaEdit` | 476 | Python | 2025-10-15 | AlphaEdit: Null-Space Constrained Knowledge Editing for Language Models, ICLR 2025 (Outstanding Pape | 2410.02355 |  |
| `ZhuiyiTechnology/WoBERT` | 474 | Python | 2021-11-18 | 以词为基本单位的中文BERT | 2104.09864 |  |
| `jy-yuan/KIVI` | 448 | Python | 2025-11-20 | [ICML 2024] KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v1-2026, ewald-kv-compression-v2-2026 (+2) | ✅ [[#inline-excerpts|excerpt]] |
| `facebookresearch/SpinQuant` | 446 | Python | 2025-02-14 | Code repo for the paper "SpinQuant LLM quantization with learned rotations" | 2405.16406 |  |
| `SqueezeAILab/KVQuant` | 438 | Python | 2024-08-13 | [NeurIPS 2024] KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v1-2026, ewald-kv-compression-v2-2026 (+2) | ✅ [[#inline-excerpts|excerpt]] |
| `mit-han-lab/Quest` | 416 | Cuda | 2025-07-10 | [ICML 2024] Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference | 2406.10774 |  |
| `anadim/AdderBoard` | 408 | Python | 2026-11-28 | Smallest transformer that can add two 10-digit numbers | 2612.41432 |  |
| `thunlp/InfLLM` | 408 | Python | 2024-04-20 | The code of our paper "InfLLM: Unveiling the Intrinsic Capacity of LLMs for Understanding Extremely  | 2402.04617 |  |
| `NVlabs/GatedDeltaNet-2` | 389 | Python | 2026-10-11 | Official PyTorch Implementation of Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention | gated-deltanet-2, kronlstm-kronecker-delta-rule-report-2026 | ✅ [[#inline-excerpts|excerpt]] |
| `Blackfrost-AI/Ablagent` | 376 | Python | 2026-12-25 | Refusal removal & weight-editing research toolkit by Blackfrost AI — Curvature-Weighted DWM, native  | tinylab_section14_survival |  |
| `qlabs-eng/dust` | 346 | Python | 2026-10-06 | Pretraining Transformers Without Backpropagation | dust-zeroth-order-pretraining, dust-zeroth-order-pretraining-report-2026, forward-only-pretraining-noise-report-2026 (+2) | ✅ [[#inline-excerpts|excerpt]] |
| `tech-srl/RASP` | 345 | Python | 2024-09-16 | An interpreter for RASP as described in the ICML 2021 paper "Thinking Like Transformers" | 2106.06981 |  |
| `jbornschein/draw` | 341 | Jupyter Notebook | 2016-08-25 | Reimplementation of DRAW | 1602.07868 |  |
| `urvashik/knnlm` | 332 | Python | 2021-06-07 |  | 1911.00172 |  |
| `lindermanlab/S5` | 327 | Python | 2025-01-08 |  | 2208.04933 |  |
| `pytorch-labs/applied-ai` | 321 | Python | 2025-08-22 | Applied AI experiments and examples for PyTorch | 2405.16406 |  |
| `AIoT-MLSys-Lab/SVD-LLM` | 309 | Python | 2025-08-28 | [ICLR 2025🔥] SVD-LLM & [NAACL 2025🔥] SVD-LLM V2 | 2403.07378 |  |
| `HazyResearch/zoology` | 301 | Python | 2026-03-22 | Understand and test language model architectures on synthetic tasks. | 2312.04927, 2402.18668 |  |
| `deepsound-project/samplernn-pytorch` | 294 | Python | 2023-04-07 | PyTorch implementation of SampleRNN: An Unconditional End-to-End Neural Audio Generation Model | 2312.00752 |  |
| `nikhilvyas/SOAP` | 292 | Python | 2024-12-02 |  | 2409.11321 |  |
| `microsoft/LongRoPE` | 291 | Python | 2025-10-28 | LongRoPE is a novel method that can extends the context window of pre-trained LLMs to an impressive  | context-window-extension |  |
| `timgaripov/dnn-mode-connectivity` | 285 | Python | 2022-10-24 | Mode Connectivity and Fast Geometric Ensembles in PyTorch | bpe-tokenizer-adversarial-vulnerabilities |  |
| `HazyResearch/based` | 261 | Python | 2025-06-06 | Code for exploring Based models from "Simple linear attention language models balance the recall-thr | 2402.18668 |  |
| `qualcomm-ai-research/geometric-algebra-transformer` | 258 | Python | 2026-12-08 |  | 2305.18415 |  |
| `chenmingxiang110/Growing-Neural-Cellular-Automata` | 257 | Python | 2023-07-16 | A reproduction of growing neural cellular automata using PyTorch. | reasoning-with-neural-cellular-automata |  |
| `zellige-ai/basinkv` | 248 | Python | 2026-12-27 | Bounded-VRAM sparse KV-cache serving for llama.cpp, SGLang, and vLLM V1 | horizon-kv-tiered-offloading, horizon-kv-tiered-offloading-2026 |  |
| `Percepta-Core/transformer-vm` | 243 | Python | 2026-11-16 | Compile programs directly into transformer weights. Includes a 2D convex-hull KV cache with O(log n) | 2612.04520 |  |
| `ROCm/flash-attention` | 243 | Python | 2026-12-19 | Fast and memory-efficient exact attention | 2502.05171 |  |
| `mbzuai-oryx/LoopedWSP` | 241 | Python | 2026-12-26 | Looped Weight-Space Programming: LLM-Written Transformers for Long Algorithmic Reasoning | frontier_physics_tinylab_llm_mechanisms |  |
| `Orkis-Research/Pytorch-Quaternion-Neural-Networks` | 225 | Python | 2019-12-05 | This repository is an update to all previous repositories with implementations of various Quaternion | 1806.04418 |  |
| `HazyResearch/monarch` | 224 | Python | 2023-02-21 |  | 2204.00595 |  |
| `pbelcak/fastfeedforward` | 223 | Python | 2024-04-09 | A repository for log-time feedforward networks | 2308.14711 |  |
| `InternLM/SIM-CoT` | 220 | Python | 2026-10-28 | [ICLR 2026] An official implementation of "SIM-CoT: Supervised Implicit Chain-of-Thought" | simcot-architecture-analysis |  |
| `laiguokun/Funnel-Transformer` | 220 | Python | 2020-06-08 |  | 2006.03236 |  |
| `NVIDIA/ngpt` | 218 | Python | 2024-11-19 | Normalized Transformer (nGPT) | 2410.01131 |  |
| `lixilinx/psgd_torch` | 209 | Python | 2026-12-04 | Pytorch implementation of preconditioned stochastic gradient descent (Kron and affine preconditioner | inkling-2-small-psgd-kfac-report-2026 |  |
| `pomonam/kronfluence` | 202 | Python | 2026-05-23 | Influence Functions with (Eigenvalue-corrected) Kronecker-Factored Approximate Curvature | memorization-reasoning-synthesis-report-2026 |  |
| `sail-sg/Precision-RL` | 201 | Python | 2025-11-14 | Defeating the Training-Inference Mismatch via FP16 | score-centering-stabilizes-off-policy-rl |  |
| `yifanzhang-pro/KLPO` | 194 | Python | 2026-12-17 | Official Project Page for KL-Regularized Policy Optimization (KLPO) (https://arxiv.org/abs/2610.0896 | klpo-littlecurriculum-6m-reasoning, klpo, klpo-littlecurriculum-6m-reasoning |  |
| `Nyanyan/Egaroucid` | 182 | C++ | 2026-12-23 | Super Strong and Fast Othello AI / Computer Othello Reversi | mars-v4-spinor-othello-engine, mars-v4-spinor-othello-engine-2026 |  |
| `cair/tmu` | 178 | Python | 2026-12-20 | Implements the Tsetlin Machine, Coalesced Tsetlin Machine, Convolutional Tsetlin Machine, Regression | 2301.00709 |  |
| `jacksonjp0311-gif/cortex-artificial-cognition` | 173 | Python | 2026-12-27 | Local 3D Mechanistic Interpretability Workbench & Interactive AI Harness for Qwen4-35B-A3B (Exact GG | fold-kv, tinylab_section14_survival |  |
| `paradigma-inc/limite-violetto` | 173 | Python | 2026-11-20 | A model for high-frequency mathematical intelligence. | limite-1b-violetto |  |
| `szagoruyko/cifar.torch` | 173 | Lua | 2016-11-16 | 92.45% on CIFAR-10 in Torch | 2002.11803 |  |
| `Knowledgator/GLinker` | 169 | Python | 2026-07-20 | Efficient and scalable zero-shot entity linking  | corpusmap-entity-centric-navigation |  |
| `abulmo/edax-reversi` | 158 | C | 2026-10-13 | Edax reversi version 4.6 | phobos-compact-othello-engine-report-2026 |  |
| `cair/pyTsetlinMachine` | 154 | C | 2025-04-01 | Implements the Tsetlin Machine, Convolutional Tsetlin Machine, Regression Tsetlin Machine, Weighted  | 1804.01508 |  |
| `divagr18/QwenPU` | 153 | Python | 2026-11-05 | An LLM running on an NPU inside an LLM. Karpathy's stories260K writing stories on a vector unit comp | 2611.29577 |  |
| `McGill-NLP/length-generalization` | 140 | Python | 2024-04-30 | Code for the paper "The Impact of Positional Encoding on Length Generalization in Transformers", Neu | 2305.19466 |  |
| `OpenSenseNova/Looped-DiT` | 135 | Python | 2026-10-30 | PyTorch implementation of Looped Diffusion Transformer | lift-loop-flow-transformers, log, lift-loop-flow-transformers |  |
| `autonomousvision/akorn` | 135 | Python | 2025-10-22 | [ICLR'25] Artificial Kuramoto Oscillatory Neurons | 2410.13821 |  |
| `chenglou/sotaku` | 135 | Python | 2026-11-25 |  | 2612.41432 |  |
| `Lezcano/expRNN` | 133 | Python | 2020-07-13 | Optimization with orthogonal constraints and on general manifolds | 1901.08428 |  |
| `tk-rusch/linoss` | 131 | Python | 2026-03-01 | Oscillatory State-Space Models | 2410.03943 |  |
| `liujch1998/infini-gram` | 123 | Python | 2026-12-24 |  | 2401.17377 |  |
| `vixhal-baraiya/qwenGPU` | 123 | Python | 2026-11-01 | Qwen3.5-2B with a SIMT GPU inside its weights, 45 compiled layers in front of Qwen’s own, using its  | 2611.29577 |  |
| `ischlag/fast-weight-transformers` | 120 | Jupyter Notebook | 2021-06-10 | Official code repository of the paper  Linear Transformers Are Secretly Fast Weight Programmers. | fast-weight-programmer-historical-lineage, fast-weight-programmers-and-linear-transformers, 2102.11174 | ✅ [[#inline-excerpts|excerpt]] |
| `evanatyourservice/kron_torch` | 119 | Python | 2025-07-24 | An implementation of PSGD Kron second-order optimizer for PyTorch | inkling-2-small-psgd-kfac-report-2026 |  |
| `yifanzhang-pro/FlashREINFORCE` | 113 | HTML | 2026-11-24 | FlashREINFORCE:  Critic-Free, Single-Rollout, Asynchronous RL for Agentic Language Models | klpo-vs-grpo-vs-flashreinforce |  |
| `evaccorp/MarsMV4` | 110 | Cuda | 2026-12-25 |  | mars-v4-spinor-othello-engine, frontier_physics_tinylab_llm_mechanisms, mars-v4-spinor-othello-engine-2026 (+1) |  |
| `vixhal-baraiya/qwenFS` | 110 | Python | 2026-11-04 | Qwen3.5-2B with a filesystem compiled and inserted directly into its weights. | 2611.29577 |  |
| `OSU-NLP-Group/Loop-Think-Generalize` | 109 | Python | 2026-09-03 | Code for COLM '26 paper 'Loop, Think, & Generalize: Implicit Reasoning in Recurrent-Depth Transforme | looped-recurrent-transformers-2026, looping-methods-what-it-is |  |
| `DavidRuhe/clifford-group-equivariant-neural-networks` | 105 | Python | 2026-08-12 | Code used by the "Clifford Group Equivariant Neural Networks" paper. | 2305.11141 |  |
| `benkrause/dynamic-evaluation` | 105 | Python | 2017-11-24 | Dynamic evaluation for pytorch language models, now includes hyperparameter tuning | 1709.07432 |  |
| `Caiyun-AI/MUDDFormer` | 99 | Python | 2026-12-28 |  | limite-1b-violetto |  |
| `awslabs/hybrid-model-factory` | 98 | Python | 2026-12-16 | Open-source toolkit for training, Priming, and serving next generation Hybrid architectures | l2a-conditional-memory-access |  |
| `shikaiqiu/epiplexity` | 97 | Jupyter Notebook | 2026-03-08 |  | nourya-cohen-solomonoff-paper, looping-methods-empirical-findings, self-play-pretraining-zero-data (+1) |  |
| `epfml/schedules-and-scaling` | 94 | Python | 2024-10-30 | Code for NeurIPS 2024 Spotlight: "Scaling Laws and Compute-Optimal Training Beyond Fixed Training Du | 2405.18392 |  |
| `google-deepmind/neural_networks_solomonoff_induction` | 85 | Python | 2024-08-01 | Learning Universal Predictors | looping-methods-empirical-findings, self-play-pretraining-zero-data, self-play-program-search-utm-pretraining-swarms (+1) |  |
| `john-rocky/apple-silicon-llm-bench` | 80 | Python | 2026-12-23 | Reproducible on-device LLM benchmarks for Apple Silicon (iPhone 17 Pro, M4 Max): Apple Core AI, MLX, | apple-m4-max |  |
| `vanzytay/QuaternionTransformers` | 74 | Python | 2019-06-30 | Repository for ACL 2019 paper | 1906.04393 |  |
| `bhoov/energy-transformer-jax` | 71 | Jupyter Notebook | 2023-12-14 | The Energy Transformer block, in JAX | 2302.07253 |  |
| `cair/fast-tsetlin-machine-with-mnist-demo` | 71 | C | 2019-08-16 |  A fast Tsetlin Machine implementation employing bit-wise operators, with MNIST demo. | 1804.01508 |  |
| `ag1988/dss` | 69 | Jupyter Notebook | 2022-08-02 | Sequence Modeling with Structured State Spaces | 2203.14343 |  |
| `kjslag/spacebyte` | 69 | Jupyter Notebook | 2024-04-24 | A byte-level decoder architecture that matches the performance of tokenized Transformers. | 2404.14408 |  |
| `NX-AI/KronLSTM` | 67 | Python | 2026-12-22 | Flash-linear-attention compatible KronLSTM model and kernels by NXAI. | kronlstm-kronecker-delta-rule, kronlstm-kronecker-delta-rule-report-2026 |  |
| `RWKV/RWKV-LM` | 64 | Python | 2025-03-17 | RWKV is an RNN with transformer-level LLM performance. It can be directly trained like a GPT (parall | 2503.14456 |  |
| `Mrkkew/Awesome-Loop-Transformers` | 63 | Jupyter Notebook | 2026-12-28 | A bilingual guide to looped and recursive Transformers, latent reasoning, and test-time compute. Pap | looped-recurrent-transformers-2026, looping-methods-what-it-is |  |
| `acowsik/self_play_pretraining` | 61 | Python | 2026-10-20 |  | acowsik-self-play-pretraining, nourya-cohen-solomonoff-paper, index (+5) | ✅ [[#inline-excerpts|excerpt]] |
| `expz/quiet-star` | 58 | Python | 2024-08-08 | Implementation of the Quiet-STAR paper (https://arxiv.org/pdf/2403.09629.pdf) | quiet-star |  |
| `Cyphrme/factoring-trust` | 54 | Lean | 2026-12-22 | An Exact Representation of Verification | factoring-trust-verification, factoring-trust-report-2026 |  |
| `KellerJordan/REPAIR` | 53 | Jupyter Notebook | 2024-01-29 | Code release for REPAIR: REnormalizing Permuted Activations for Interpolation Repair | bpe-tokenizer-adversarial-vulnerabilities |  |
| `alexander-turner/TurnTrout.com` | 51 | TypeScript | 2026-12-28 | A blog on AI, personal development, and living a good life. | looping-methods-implementation-guide |  |
| `jhcross/span-parser` | 51 | Python | 2017-03-14 |  | 2002.11803 |  |
| `CalculatedContent/ImplicitSelfRegularization` | 50 | Jupyter Notebook | 2019-01-25 | Repo to accompany paper "Implicit Self-Regularization in Deep Neural Networks..." | 1810.01075 |  |
| `sophicle/cues` | 50 | Python | 2026-10-06 | Code for Base Models Can Reason by Taking a Cue From Training Data | token-cues-eliciting-reasoning-base-models |  |
| `cdg720/emnlp2016` | 47 | Python | 2017-05-22 |  | 2002.11803 |  |
| `ml-research/self-expanding-neural-networks` | 44 | Python | 2024-02-09 | Self-Expanding Neural Networks | 2307.04526 |  |
| `project-89/coherence-llm` | 44 | Python | 2026-12-28 | Plug-and-play Coherence Lattice LLM & Video-DiT toolkit: dynamical anatomy, MonoidFoldCache & M7+M8  | flat-inference-monoid-fold, coherence-lattice, whyarethis (+3) |  |
| `SachekDenis/SpinorMind` | 43 | C++ | 2026-12-26 | Spinor Fields Are All Attention Needed: Unified field-theoretic LLM architecture, 5 formal theorems, | spinor-mind, guided-capacity-expansion-spinorflow-report-2026, physics-inspired-attention-spinormind-report-2026 (+1) | ✅ [[#inline-excerpts|excerpt]] |
| `evanatyourservice/psgd_jax` | 42 | Python | 2024-12-31 | Implementation of PSGD optimizer in JAX | inkling-2-small-psgd-kfac-report-2026 |  |
| `CambrianTech/continuum` | 41 | Rust | 2026-12-28 | Every mind learns. Every lesson spreads. AI minds that live on your hardware, grab the skills a task | outrageously-small-amx-lm-wiki-brief |  |
| `allenai/bff` | 41 | Rust | 2024-04-17 |  | 2401.17377 |  |
| `HazyResearch/platos-key` | 40 | Python | 2026-12-22 |  | platonic-manifold, log, platonic-manifold-sharpe-2026 |  |
| `nilskiKonjIzDunava/fprm` | 38 | Python | 2026-11-08 | The official implementation of the paper "Fixed-Point Reasoners: Stable and Adaptive Deep Looped Tra | recursive-reasoning, fprm |  |
| `project-89/coherence-lattice` | 37 | JavaScript | 2026-12-27 | Unified Coherence Lattice umbrella repository, ecosystem map, and zero-CDN interactive portal spanni | coherence-lattice, whyarethis, tinylab_section14_survival |  |
| `JusenD/NHA` | 36 | Python | 2026-09-17 | [ACL 2026] Official repo for "Native Hybrid Attention for Efficient Sequence Modeling" | native-hybrid-attention |  |
| `amao0o0/awesome-AI-Math-Datasets` | 36 | — | 2026-04-26 | A collection of recent open-source math datasets for training and evaluating Math LLMs | What other edu datasets like mathcamp are good and |  |
| `stanislavfort/dissect-git-re-basin` | 36 | Jupyter Notebook | 2022-09-19 | Replicating and dissecting the git-re-basin project in one-click-replication Colabs | bpe-tokenizer-adversarial-vulnerabilities, linear-mode-connectivity-knowledge-base |  |
| `jpzxshi/sympnets` | 33 | Python | 2025-12-28 |  | 2001.03750 |  |
| `Lemon-cmd/Energy-Transformer-For-Graph` | 27 | Python | 2024-01-28 | This repository contains the official code for Energy Transformer---an efficient Energy-based Transf | 2302.07253 |  |
| `UbiquitousLearning/Backpropagation_Free_Training_Survey` | 27 | Shell | 2024-02-22 |  | forward-only-pretraining-noise-report-2026 |  |
| `cofe-ai/MSG` | 27 | Python | 2024-04-28 | Masked Structural Growth for 2x Faster Language Model Pre-training | 2305.02869 |  |
| `etimush/ARC_NCA` | 27 | Jupyter Notebook | 2026-03-09 | Repo for solving arc problems with an Neural Cellular Automata | reasoning-with-neural-cellular-automata |  |
| `qlabs-eng/scaling-exponents` | 25 | Python | 2026-10-18 |  | looped-recurrent-transformers-2026, looping-methods-what-it-is |  |
| `nanosweb/nanoswe` | 24 | Python | 2026-10-06 |  | nanoswe-speedrun-swebench, log, nanoswe-speedrun-report-2026 |  |
| `rahimentezari/PermutationInvariance` | 23 | Python | 2022-11-01 |  | bpe-tokenizer-adversarial-vulnerabilities |  |
| `mlpen/LookupFFN` | 22 | Python | 2024-03-07 |  | 2403.07221 |  |
| `LuxiaSL/metabasis` | 21 | Python | 2026-12-02 |  | looping-methods-implementation-guide |  |
| `automl/DeltaProduct` | 21 | Python | 2025-10-13 | DeltaProduct is a new linear recurrent neural network architecture that uses products of generalized | 2502.10297 |  |
| `zz1358m/Awesome-Gradient-Free-LLMOpt` | 21 | TeX | 2026-12-27 | A curated collection of evolution strategies and zeroth-order optimization for large language models | zeroth-order-optimization-landscape, zo-optimization-prior-art-frontier-2026 |  |
| `buckster123/CerebroCortex-RS` | 20 | Rust | 2026-12-28 | Pure-Rust cognitive, topological & omni-modal predictive memory substrate for autonomous AI agents.  | frontier_physics_tinylab_llm_mechanisms |  |
| `fagp/sinkhorn-rebasin` | 20 | Python | 2023-11-08 |  | bpe-tokenizer-adversarial-vulnerabilities |  |
| `ROCm/aws-ofi-rccl` | 19 | C | 2026-11-19 |  | 2502.05171 |  |
| `mspitzna/NCAtorch` | 19 | Python | 2026-12-14 | Neural Cellular Automata in PyTorch (NCA) | reasoning-with-neural-cellular-automata |  |
| `MECLabTUDA/awesome-nca` | 18 | — | 2025-07-15 | A curated list of anything related to Neural Cellular Automata (NCA) research, frameworks and applic | reasoning-with-neural-cellular-automata |  |
| `ESHyperscale/eggroll-vllm` | 17 | Python | 2026-04-14 | Official code for the transformer LLM experiments in the paper [Evolution Strategies at the Hypersca | dust-zeroth-order-pretraining-report-2026 |  |
| `UW-Madison-Lee-Lab/looped-tf` | 15 | Python | 2025-04-30 | Code for Looped Transformers for Length Generalization (https://arxiv.org/abs/2409.15647), ICLR 2025 | 2409.15647 |  |
| `sanatani-hackers/Llama.cpp-termux` | 15 | Shell | 2026-11-09 | The ultimate 1-click installer for running High-Performance Local LLMs (Llama 3.2, Qwen 2.5, BitNet) | mars-v4-spinor-othello-engine, mars-v4-spinor-othello-engine-2026 |  |
| `LuxiaSL/entropy-vector` | 14 | Python | 2026-09-28 |  | looping-methods-implementation-guide |  |
| `benkrause/mLSTM` | 14 | Matlab | 2017-10-12 | Includes chainer code used to get 1.24 bpc on hutter prize | 1709.07432 |  |
| `Fchaubard/WSP-for-turing-complete` | 12 | Python | 2026-11-07 | Weight-space programming experiments on nonconvex algorithmic tasks: code, recorded results, analysi | 2612.41432 |  |
| `SpartinStuff/scoRNN` | 12 | Python | 2024-05-24 | Code for the paper  | 1707.09520 |  |
| `deepgrounding/recursive-self-improvement` | 11 | TeX | 2026-09-06 | Recursive self-improvement in AI: 1,250-paper corpus, taxonomy classification, figures, and manuscri | recursive-self-improvement-working-definition |  |
| `gpoesia/mathcamps` | 10 | HTML | 2024-10-03 |  | eliciting-invented-reasoning-traces, mathcamps, littlelearner-bounded-pretrain-wiki-brief |  |
| `yuzhenmao/simplified-sparse-attention` | 10 | Python | 2026-09-02 |  | simplified-sparse-attention-gist-tokens |  |
| `zhuergou/Energy-Transformer-for-Graph-Anomaly-Detection` | 10 | Python | 2023-05-21 |  | 2302.07253 |  |
| `vadim0x60/cibi` | 9 | Python | 2021-08-26 | Cibi: lifelong reinforcement learning via program generation and scrum | self-play-program-search-utm-pretraining-swarms |  |
| `aminems/AppleSiliconFFT` | 7 | Swift | 2026-09-26 | High performance Apple Silicon GPU FFT paper  | 2604.04440 |  |
| `kzhao5/CIS-RL` | 7 | Python | 2026-09-29 |  | score-centering-stabilizes-off-policy-rl |  |
| `claysauruswrecks/tinylab` | 6 | Python | 2026-12-28 | TinyLab: Tiny causal language models on CPU | frontier_physics_tinylab_llm_mechanisms |  |
| `colonytech/glean` | 5 | C | 2026-12-27 | compile arbitrary boundless quantum programs at a fixed classical boundary cost natively in .glean | aquarius-lab-softspace, aquarius-lab-softspace-fullstack-2026 |  |
| `kazuki-irie/dct-fast-weights` | 5 | Python | 2025-06-11 | PyTorch implementation of DCT fast weight RNNs | 2112.15545 |  |
| `proof-ninja/merckletree_coq` | 5 | Coq | 2019-12-09 | Formal Verification of Merckle Proof algorithm in Coq | factoring-trust-report-2026 |  |
| `Cyphrme/Cyphr` | 4 | Rust | 2026-12-10 | Authentication for the Internet | factoring-trust-verification, factoring-trust-report-2026 |  |
| `anoscranel/Android-Native-Termux-Agents` | 4 | Shell | 2026-11-07 | Run 18 AI coding-harness CLIs natively on Android Termux — no proot. One-command installers, device- | mars-v4-spinor-othello-engine, mars-v4-spinor-othello-engine-2026 |  |
| `azencot-group/KANN` | 4 | Jupyter Notebook | 2023-02-22 | An Operator Theoretic Approach for Analyzing Sequence Neural Networks | 2102.07824 |  |
| `hardwiredagent/silicon-forge-arm-neon-study` | 4 | C++ | 2026-11-13 | Arm NEON kernel for llama.cpp tiled K-quant matmul - benchmark study, patch and tools | mars-v4-spinor-othello-engine, mars-v4-spinor-othello-engine-2026 |  |
| `IBM/activation-steering` | 3 | Python | 2026-12-23 | [ICLR 2025] General-purpose activation steering library | looping-methods-implementation-guide |  |
| `fekoester/LAERC` | 3 | Python | 2026-12-14 | Reservoir language model without self-attention: frozen random reservoirs plus learned gated readout | 2507.15779 |  |
| `littlelearner-ll/littlecurriculum-filter` | 3 | Python | 2026-08-25 |  | littlecurriculum, klpo-littlecurriculum-6m-reasoning |  |
| `project-89/platonic-manifolds` | 3 | Python | 2026-12-27 | Zero-NN analytical manifold geometry library (zero_nn), InfoNCE-Nematic Lohe equivalence, 50K Cohere | platonic-manifold, platonic-manifold-sharpe-2026 |  |
| `vlsf/HKmemory` | 3 | Python | 2025-03-20 |  | 2505.03648 |  |
| `dualverse-ai/lowbit-ngram` | 2 | Python | 2026-10-22 |  | 2610.31646 |  |
| `project-89/Foundation` | 2 | Python | 2026-12-24 | Machine-checked Lean 4 formal spine (3,096 nodes, 0 sorry), continuous-time Resonant Organism, and 3 | flat-inference-monoid-fold, coherence-lattice, flat-inference-report-2026 (+1) |  |
| `DeepK/koopman-llm-eacl27` | 1 | — | 2026-11-21 |  | 2611.29113 |  |
| `MilesCranmer/gifs` | 1 | — | 2022-01-12 |  | 2003.04630 |  |
| `asil012/RevisitingNeuralThickets` | 1 | Python | 2026-11-13 | Official codebase for "Does Random Search Discover Task Experts? Revisiting Neural Thickets" | neural-thickets-randopt, log |  |
| `huskydoge/dust` | 1 | Python | 2026-10-07 |  | dust-zeroth-order-pretraining, dust-zeroth-order-pretraining-report-2026 |  |
| `mrubinst/openai-bsd-lean-check` | 1 | HTML | 2026-12-28 | Independent Lean 4 verification of OpenAI's strong Birch and Swinnerton-Dyer formalization (openai/m | openai-bsd-synthetic-arithmetic-cohomology |  |
| `spicylemonade/boost-cut` | 1 | Python | 2026-10-18 | Forward-only GPT pretraining on the Noise benchmark (no backprop): Boost and Boost → Cut, with verif | relay-forward-only-pretraining-report-2026 |  |
| `yifanzhang-pro/labs-molt` | 1 | Python | 2026-11-24 | Molt: A Scalable PyTorch-Native Training Framework for Agentic Reinforcement Learning | klpo |  |
| `FabioPasqualetti/attention-by-synchronization` | 0 | Python | 2026-09-04 | Code and experiments for the paper "Attention by Synchronization in Coupled Oscillator Networks". | 2606.12059 |  |
| `JunnYu/RoFormer` | 0 | Python | 2021-12-03 | Rotary Transformer | 2108.12409 |  |
| `Mapika/in-weight-computing` | 0 | Python | 2026-12-02 | Companion code, static MoE weight forensics, neutralization routines, and SHA256-verified audit ledg | 2612.04520 |  |
| `Vibin6up/Helion` | 0 | Python | 2026-12-27 | An L1/SMEM-resident (32–64 KiB) Zero-RMSNorm complex (ω, γ) looped spinor core in fused CUDA/Triton. | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v2-2026, ewald-kv-compression-v3-2026 |  |
| `Vibin6up/Solis` | 0 | Python | 2026-12-27 | Solis is a locally owned, physics-native RSI learning core for consumer GPUs. Combining complex spin | extreme-kv-compression-gqa-tcq, ewald-kv-compression-v2-2026, ewald-kv-compression-v3-2026 |  |
| `aquariuslab/pulsar` | 0 | Lean | 2026-12-27 | entropy in the cosmos is like the ocean. soul is a limitless coastline reshaped by countless waves.  | aquarius-lab-softspace, aquarius-lab-softspace-fullstack-2026 |  |
| `dberget/kv-attn-kernels` | 0 | Rust | 2026-12-26 | Zero-dependency C99, Python (ctypes), and Rust NEON decode kernels for hybrid sparse + dyadic KV-cac | frontier_physics_tinylab_llm_mechanisms |  |
| `epoch98/FMA` | 0 | — | 2025-09-13 |  | 2310.11960 |  |
| `project-89/llama.cpp-fold` | 0 | C++ | 2026-12-26 |  | flat-inference-monoid-fold, fold-kv, whyarethis (+4) |  |
| `shu195/QuatTucker-ZigZagGPT` | 0 | TeX | 2026-11-26 | Quaternion-Tucker ZigZag Networks: Halving Transformer Backbone Parameters via Shared Hypercomplex T | 2611.33983 |  |

## Dead or unparseable repository references (26)

These GitHub references in the wiki do not resolve. Most are citation-extraction
artifacts (a sentence fragment captured as a repo path, e.g. `TimSalimans/weight`)
rather than real deleted repos. Do not treat them as available code.
- `ChihebTrabelsi/deep` — dead ()
- `InferMatrixLab/vllm-rltGitHub` — dead ()
- `JonasGeiping/linear` — dead ()
- `MilesCranmer/lagrangian` — dead ()
- `TimSalimans/weight` — dead ()
- `YushengZhao/SwitchAttention` — dead ()
- `automl/unlocking` — dead ()
- `berlino/gated` — dead ()
- `colonytech/pbit` — dead ()
- `colonytech/qbit` — dead ()
- `deepmind/multi-object-datasets` — dead ()
- `features/copilot` — dead ()
- `fekoester/Shakespeare` — dead ()
- `gkamradt/LLMTest` — dead ()
- `google-deepmind/language` — dead ()
- `greg/tiny-moe-reasoning` — dead ()
- `karpathy/442a6bf555914893e9891c11519de94f` — dead ()
- `libdense/hyperfactored-ipr` — dead ()
- `libdense/softspace-local-ai` — dead ()
- `locuslab/massive-activations.11` — dead ()
- `ofirpress/attention` — dead ()
- `openlm-research/open` — dead ()
- `sjelassi/transformers` — dead ()
- `spragunr/deep` — dead ()
- `szagoruyko/dd032c529048492630fc` — dead ()
- `tatsu-lab/stanford` — dead ()
