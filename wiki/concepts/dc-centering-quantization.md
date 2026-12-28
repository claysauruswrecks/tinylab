---
type: concept
name: dc-centering-quantization
created: 2026-12-26
source: tinylab_section14_survival.md §14.2 (V5)
title: DC Centering for Quantization
updated: 2026-12-26
tags: [memory]
---

# DC Centering for Quantization

## Summary
Subtract a running mean from keys, states, and memory logits before quantizing, then add it back (or drop it where softmax ignores it). This removes the DC offset that causes asymmetric quantization error.

## Results
- Centering cuts attention-output error 2.75× at 4 bits with a 30-unit bias in 4 of 64 dimensions
- **Rating**: grounded

## Kill Rule
< 10% of int4 loss recovered on CPU test

## Mapping to Known Mechanisms
- LLM.int8() (2208.07339)
- AWQ (2306.00978)
- GPTQ (2210.17323)
- PolarQuant: KV cache polar transformation (2502.02617)
- QuaRot: Hadamard rotation for quantization (2404.00456)
