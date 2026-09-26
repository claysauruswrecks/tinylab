---
title: nourya-cohen/solomonoff-paper (Hugging Face)
created: 2026-09-25
updated: 2026-09-25
type: entity
tags: [open-source, checkpoints, tiny-models, evaluation]
sources: [raw/articles/self-play-pretraining-zero-data.md]
confidence: high
---

# nourya-cohen/solomonoff-paper (Hugging Face)

Released learner checkpoints from the [[self-play-pretraining]] paper.

## Checkpoint Structure

- **Architectures**: 6 rungs (99k → 24M parameters)
- **Coverage**: 100k–24M params, saved every 256 training rounds
- **Seeds**: 4-seed ensembles (e.g., 40354564–40354567 for 24M)
- **Training rounds**: Includes ablation arms (uniform prior, reward ablation) alongside self-play
- **Key checkpoint**: round 2816 (ICL evaluation point)

## Checkpoint Usage

Checkpoints loaded via `ProgramLanguageModel` class from the `icl-pcfg-webtables` branch of the acowsik repo. Loading pattern:

```python
cfg = json.load(open("config.json"))
m = ProgramLanguageModel(**cfg)
blob = torch.load("learner_2816.pth", map_location="cpu", weights_only=False)
m.load_state_dict(blob.get("learner_state_dict", blob), strict=False)
```

Each seed has its own directory (e.g., `24M/seed-40354564/learner_2816.pth` + `config.json`).

## Ensemble Evaluation

4-seed probability ensemble used for ICL results:
- softmax probabilities averaged across 4 seeds
- Inference on CPU (no GPU required for evaluation)
- Used in `make_sum_behavior.py` and ICL harness runners

## See Also

- [[self-play-pretraining]] — the paper
- [[acowsik-self-play-pretraining]] — reproduction code with scoring utilities
- [[kaplan-hoffmann-scaling]] — scaling law comparison
- [[in-context-learning]] — ICL evaluation harness
