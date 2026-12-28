---
type: concept
name: reservoir-computing-mixer
created: 2026-12-26
source: tinylab_section13_deep_jungle.md §13.1 (J8)
title: Reservoir Computing Mixer
updated: 2026-12-26
tags: []
---

# Reservoir Computing Mixer

## Summary
A fixed oscillator bank (ω, γ) whose phase is quantized to Z_256 and used as a mixer input to the neural net. The reservoir is not trained — only the readout is learned.

## Mechanism
```python
h = lam * h + E[x_t]                          # (omega, gamma) bank, fixed
phi = (np.angle(h) * 128 / np.pi).astype(int) & 255  # Z_256 phase
feat = np.r_[COS[phi], SIN[phi]]              # 256-entry LUTs
```

## Results
- 3.521 → 3.308 bpb with phases added as mixer input
- **Rating**: plausible

## Kill Rule
< 0.003 bpb improvement as a mixer input

## Mapping to Known Mechanisms
- Reservoir computing (2106.07688, 1808.04962)
- Next-gen reservoir computing (2106.07688)
- (ω, γ) oscillator bank: fixed precession + damping
- Integer quantization: BitNet b1.58 (2402.17764)
