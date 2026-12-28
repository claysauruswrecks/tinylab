---
type: concept
name: doorkeeper-admission
created: 2026-12-26
source: tinylab_section13_deep_jungle.md §13.1 (J2)
title: Doorkeeper Admission Policy
updated: 2026-12-26
tags: [memory, token]
---

# Doorkeeper Admission Policy

## Summary
A cache admission policy for counting memory that uses a Bloom-filter-like bitmap to track first vs. second sightings of a slot's tag. A slot that holds another context's data is skipped on first sighting and admitted (reset to current tag) on second sighting.

## How It Works
1. Slot holds data from tag T₁, new token has tag T₂
2. Check a bitmap bit for this slot's hash
3. If bit is 0: first sighting — remember it (set bit) and skip
4. If bit is 1: second sighting — admit the slot (reset to T₂)

## Results
- −0.032 bpb at 5 MiB, −0.015 at 42 MiB at equal memory
- **Rating**: grounded

## Kill Rule
< 0.005 bpb gain at every size

## Mapping to Known Mechanisms
- TinyLFU admission policy (1512.00727)
- Bloom filter for membership testing
- Linear hashing for slot management
