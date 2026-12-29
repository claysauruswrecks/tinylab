---
source_url: https://huggingface.co/nourya-cohen/solomonoff-paper
ingested: 2026-12-28
kind: web-capture
title: "nourya-cohen/solomonoff-paper"
sha256: ab12784d5b79a3cc9234763b1f6f4b0fc7162a737bad6f6722b258d927ff5264
---
[Paper • 2609.30063 • Published  •  1](https://huggingface.co/papers/2609.30063) 

# 
		
	
	
		Self-Play Pretraining with Zero Data: Checkpoints

Model checkpoints for the paper *Self-Play Pretraining with Zero Data*.

Two randomly initialized transformers are trained in tandem: a generator proposes programs for a minimal universal Turing machine, and a learner is trained by next-token prediction on the executed byte sequences. No natural data is used at any point during training. These checkpoints are the learners and generators from that process, released so that every result in the paper can be recomputed from the weights.

All models are byte-level (vocabulary 256) decoder-only Llama-style transformers with a 4096-token context.

## 
		
	
	
		Scaling ladder

The main self-play ladder, six model sizes. Learner and generator weights are saved every 256 self-play rounds. Folder names are the ladder's rung labels; the paper refers to the same models by their total parameter count.

| Folder | Paper | Parameters | Non-embedding | d\_model | Heads | Layers | 
|---|---|---|---|---|---|---|
| `100k/` | 99k | 98,496 | 65,728 | 64 | 1 | 1 | 
| `500k/` | 558k | 557,696 | 492,160 | 128 | 2 | 2 | 
| `1M/` | 1M | 1,049,728 | 984,192 | 128 | 2 | 4 | 
| `3M/` | 3.1M | 3,148,032 | 3,016,960 | 256 | 4 | 4 | 
| `6M/` | 6.2M | 6,164,736 | 6,033,664 | 256 | 4 | 8 | 
| `24M/` | 24.4M | 24,388,096 | 24,253,184 | 512 | 8 | 8 | 

Layout:

```
<size>/seed-<seed>/
    config.json               model architecture
    generator_<round>.pth     generator weights at a training round 
    learner_<round>.pth       learner weights at a training round
```
Each `learner_*.pth` file is a dictionary with the training round (`round`)
and the learner weights (`learner_state_dict`). Only ladder seeds that completed
at least 8192 self-play rounds are included, with their checkpoints up to
round 8191 (rounds are 0-based, so that is the full budget).

## 
		
	
	
		Baselines and ablations

| Folder | Contents | 
|---|---|
| `baselines/uniform-prior/<size>/` | Learners trained on programs sampled i.i.d. from the fixed uniform prior (the paper's non-adaptive control), five sizes | 
| `ablations/reward-arms/<arm>/` | Generator-reward ablations at the 1M size: `negate`, `shuffle`, `signed`, `last_step`, `loss_delta` | 
| `curriculum/<arm>_seed-<seed>/` | 1M learners trained from scratch on a fixed corpus sampled from generator checkpoints (Figure 3): `T256` ... `T4096` for generators trained for T self-play rounds, `G0` for the untrained generator | 

## 
		
	
	
		Usage

```python
import json, torch
from huggingface_hub import hf_hub_download
repo = "nourya-cohen/solomonoff-paper"
cfg = json.load(open(hf_hub_download(repo, "24M/seed-40354564/config.json")))
blob = torch.load(hf_hub_download(repo, "24M/seed-40354564/learner_8191.pth"),
                  map_location="cpu", weights_only=False)
state_dict = blob["learner_state_dict"]
```
The model class, evaluation code, and per-figure analysis scripts are in the
companion repository:
[nourya-aliz/self\_play\_pretraining](https://github.com/nourya-aliz/self_play_pretraining).
Its `scoring/` directory evaluates these checkpoints on the paper's byte-level
benchmark suite end to end.

## 
		
	
	
		Citation

```bibtex
@misc{cowsik2026selfplaypretrainingzerodata,
    title    = {Self-Play Pretraining with Zero Data},
    author   = {Aditya Cowsik and Kfir Dolev and Michael Y. Li and G. Bruno De Luca and Nourya Cohen and Noah D. Goodman and Yoav Levine},
    year     = {2026},
    eprint   = {2609.30063},
    archivePrefix = {arXiv},
    primaryClass = {cs.AI},
    url      = {https://arxiv.org/abs/2609.30063},
}
```
[NEW](https://huggingface.co/docs/inference-providers)

[🙋 Ask for provider support](<https://huggingface.co/spaces/huggingface/InferenceSupport/discussions/new?title=nourya-cohen/solomonoff-paper&description=React%20to%20this%20comment%20with%20an%20emoji%20to%20vote%20for%20%5Bnourya-cohen%2Fsolomonoff-paper%5D(%2Fnourya-cohen%2Fsolomonoff-paper)%20to%20be%20supported%20by%20Inference%20Providers.%0A%0A(optional)%20Which%20providers%20are%20you%20interested%20in%3F%20(Novita%2C%20Hyperbolic%2C%20Together%E2%80%A6)%0A>)
