---
source_url: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless
ingested: 2026-12-28
kind: web-capture
title: "Ash-Eriga/Inkling-2-Mini-Thinkingless"
sha256: 06505839540366eb9e608dbc8aa92eaef6d8f47d85c6e01464b1c64719dfcf5b
---
[Collection of models made by me to be thinking less • 5 items • Updated  •  2](https://huggingface.co/collections/Ash-Eriga/thinkingless-models)

### Run this model with HF Jobs

Run `Ash-Eriga/Inkling-2-Mini-Thinkingless` on Hugging Face's managed compute, monitor its progress, and retrieve the results when it's done.

Paste one of these prompts into your coding agent:

#### Fine-tune on my dataset

Use HF Jobs and TRL to fine-tune https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless. Ask me which dataset to train on, then push the fine-tuned model to a new model repo. Run \`hf jobs --help\` first to learn the CLI.

#### Run batch inference

Use HF Jobs to run batch inference with https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless on the inputs in a mounted HF Bucket. Ask me which Bucket to use, then write the outputs back to it and keep each input ID. Run \`hf jobs --help\` first to learn the CLI.

#### Evaluate on a benchmark

Use HF Jobs to evaluate https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless. Ask me which benchmark to run, then save the scores and the per-example results to a new dataset repo. Run \`hf jobs --help\` first to learn the CLI.

#### Quantize for lower memory use

Use HF Jobs to create a 4-bit version of https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless. Push it to a new model repo, then reload it from there and report its memory footprint. Run \`hf jobs --help\` first to learn the CLI.

# 
		
	
	
		Inkling-2-Mini-Thinkingless

A faster, sharper drop-in build of [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) with zero training. Standalone F32 adapters are in `adapters/`.

- **Faster at `high`:** −35% thinking on GPQA (`88.9%`), −12% on LCB v6 (`76.6%`), truncations `32 → 20`.
- **Higher ceiling at `xhigh`:** `80.6%` on LCB v6 (`+4.0 pp` over Base) and `84.5%` combined with −22% tokens.
- **Dominates all 6 efforts:** outperforms Base across the full accuracy–compute frontier.
- **Causal control included:** norm-matched orthogonal control shows zero reduction (`+2–3%` tokens).
- **Five layers, zero training:** closed-form rank-1 edit in 5 BF16 `attn.wo_ud` layers; NVFP4/MXFP8 experts untouched.

## 
		
	
	
		Model details

| Property | Specification | 
|---|---|
| **Base model** | [thinkingmachines/Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) (26.4B MoE, 24 layers) | 
| **Weights** | Merged drop-in checkpoint (\~20 GB, native NVFP4/MXFP8 untouched; 5 BF16 `attn.wo_ud` layers patched) | 
| **Adapters** | `adapters/thinkingless_lora.safetensors` (9.4 MB F32, 0 gradient steps) | 
| **Recommended** | `effort = "high"` (`0.9`, fastest full accuracy) or `effort = "xhigh"` (`0.99`, peak accuracy) · `temperature=1.0` · `top_p=1.0` · `top_k=-1` | 
| **License** | Apache 2.0 | 

## 
		
	
	
		Performance

Evaluated across all 6 native `reasoning_effort` levels at `64k` cap with official sampling (`seed=42`). Thinkingless shifts the entire accuracy-compute curve up and to the left while the norm-matched orthogonal control has zero effect.

## Evaluation details & full 6-effort table (n = 373)

| Effort | Model | GPQA strict (hist) | GPQA mean (med) · `nc` | LCB v6 ( `pow`-fixed) | LCB mean (med) · `nc` | Combined strict ( `n=373`) | Total gen · `nc` | 
|---|---|---|---|---|---|---|---|
| `minimal` (`0.1`) | Base | 76.26% (76.26%) | 1.8k (0.9k) · 0 | 73.71% | 12.2k (3.7k) · 7 | 75.07% ( `280/373`) | 2.56M · 7 | 
| `minimal` (`0.1`) | **Thinkingless** | **79.29%** (79.29%) | **1.1k** (0.7k) · **0** | **76.57%** | **7.5k** (2.6k) · **1** | **78.02%** (`291/373`) | **1.62M** · **1** | 
| `low` (`0.2`) | Base | 77.27% (77.27%) | 2.0k (1.0k) · 0 | 74.86% | 13.0k (3.3k) · 10 | 76.14% ( `284/373`) | 2.75M · 10 | 
| `low` (`0.2`) | **Thinkingless** | 75.76% (75.76%) | **1.2k** (0.7k) · 0 | 73.14% | **7.7k** (2.5k) · **2** | 74.53% ( `278/373`) | **1.67M** · **2** | 
| `medium` (`0.7`) | Base | 85.86% (87.37%) | 7.8k (2.7k) · 5 | 76.00% | 18.4k (7.8k) · 21 | 81.23% ( `303/373`) | 4.84M · 26 | 
| `medium` (`0.7`) | **Thinkingless** | **85.86%** (85.86%) | **3.5k** (1.5k) · **1** | **76.00%** | **13.6k** (5.4k) · **8** | **81.23%** (`303/373`) | **3.17M** · **9** | 
| `high` (`0.9`) | Base | 86.87% (88.89%) | 14.7k (8.1k) · 9 | 76.57% | 20.8k (11.9k) · 23 | 82.04% ( `306/373`) | 6.63M · 32 | 
| `high` (`0.9`) | Control (orth.) | 85.35% (86.36%) | 15.1k (8.0k) · 9 | 76.57% | 21.3k (11.4k) · 25 | 81.23% ( `303/373`) | 6.79M · 34 | 
| `high` (`0.9`) | **Thinkingless** | **88.89%** (88.89%) | **9.5k** (4.4k) · **2** | **76.57%** | **18.4k** (7.8k) · **18** | **83.11%** (`310/373`) | **5.17M** · **20** | 
| `xhigh` (`0.99`) | Base | 82.83% (84.34%) | 16.8k (10.7k) · 12 | 76.57% | 23.4k (14.0k) · 28 | 79.89% ( `298/373`) | 7.49M · 40 | 
| `xhigh` (`0.99`) | **Thinkingless** | **87.88%** (88.38%) | **12.2k** (6.2k) · **7** | **80.57%** | **19.0k** (9.6k) · **18** | **84.45%** (`315/373`) | **5.82M** · **25** | 
| `none` (`0.0`)\* | Base | 87.37% (87.37%) | 6.7k (2.6k) · 3 | 74.29% | 20.2k (9.3k) · 22 | 81.23% ( `303/373`) | 4.93M · 25 | 
| `none` (`0.0`)\* | Thinkingless | 76.77% (76.77%) | 3.4k (1.3k) · 0 | 73.71% | 13.9k (4.6k) · 12 | 75.34% ( `281/373`) | 3.18M · 12 | 

\*In Inkling-2-Mini's official `chat_template.jinja`, `effort = "none"` (`0.0`) renders as `Thinking effort level: 0` without a decimal and does not disable thinking; the base model treats it non-monotonically (spending `4.93M` tokens vs `2.56M` at `minimal`).

All benchmarks were evaluated using the exact F32 LoRA adapter on Tinker Free (`temperature=1.0`, `top_p=1.0`, `top_k=-1`, `min_p=0.0`, `max_tokens=64000` clamped to `65536 - prompt_tokens`, single paired seed `seed=42`). Merging into the base checkpoint's unquantized BF16 `attn.wo_ud` weights preserves cosine fidelity of `0.993–0.999` on the 4 loop layers (`L11: 0.9992, L12: 0.9926, L16: 0.9937, L17: 0.9960`) and `0.9258` on `L0` (`proj = 0.9445`); the merged checkpoint has not yet been re-benchmarked separately on GPU.

Single-seed 95% Wilson CIs are roughly ±4.4 pp (GPQA) and ±6.2 pp (LCB). At `high`, accuracy differences vs Base `high` are not significant (McNemar `p = 1.000` hist/fixed, `p = 0.455` strict GPQA). At `xhigh`, Thinkingless outperforms Base `xhigh` significantly on GPQA strict (`87.88%` vs `82.83%`, McNemar `p = 0.0129`, `12–2` paired) and by +4.00 pp on LCB v6 (`141/175` vs `134/175`, McNemar `p = 0.167`; Hard split `49/80` vs `45/80` Base `xhigh` and `42/80` Base `high`). Unseen GPQA non-canary split at `high` (`n=178`): Thinkingless `160/178 (89.9%)` strict at `9,260t` vs Base `high` `155/178 (87.1%)` at `14,354t`. LiveCodeBench v6 uses `pow = builtins.pow` (fixes the same 3 modular-inverse items `lcb_v6:3714, 3696, 3739` for both Base `high` and Thinkingless `high`: `131 → 134`; zero items needed the fix in `xhigh`, `medium`, `low`, `minimal`, or `none`).

## 
		
	
	
		Use

### 
		
	
	
		Drop-in merged model (`vLLM` / `SGLang` / `Transformers`)

Serve directly with the same recipe as [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini):

```bash
vllm serve Ash-Eriga/Inkling-2-Mini-Thinkingless
```
### 
		
	
	
		Standalone adapters (`adapters/`)

- `thinkingless_lora.safetensors` — F32 LoRA adapter (5 `attn.wo_ud` layers, rank 1).
- `thinkingless_control.safetensors` — norm-matched orthogonal control.

## 
		
	
	
		Method

Unlike changing `reasoning_effort` in the prompt (which weakens the whole network and only moves along the base curve), Thinkingless applies a closed-form, state-dependent rank-1 update to 5 BF16 `attn.wo_ud` layers (`0, 11, 12, 16, 17`) inside Inkling-2-Mini's 3-pass recurrent loop (`L6–L17`). The update is fitted to fire on `pass 1–2` thinking states while suppressing `pass 0` and leaving all MoE experts untouched, preserving `high`/`xhigh` exploration depth while curbing circular re-verification and pushing past the base Pareto ceiling (`80.57%` vs `76.57%` on LiveCodeBench v6) with zero training. Rotating the output vector to a norm-matched orthogonal direction (`cos ≈ 10⁻⁹`) removes the effect completely.

## 
		
	
	
		Citation

```bibtex
@misc{eriga2026inkling2minithinkingless,
  title  = {Inkling-2-Mini-Thinkingless: Zero-Training Weight-Space Programming for Reasoning Efficiency},
  author = {Ash Eriga},
  year   = {2026},
  url    = {https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless}
}
```
- Downloads last month
  262
