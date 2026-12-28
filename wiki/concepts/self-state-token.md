---
type: concept
name: self-state-token
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §6.2, §8.7
title: Self-State Token ([感] Sensor)
updated: 2026-12-26
tags: [embedding, model, token]
---

# Self-State Token ([感] Sensor)

## Summary
A token whose embedding carries the model's own runtime state, such as the current depth. Posted by WalkureAlice as an unusual idea that can be tested on its own.

## Results
Under "live_sensor" the model answers "currently running 12 layers" correctly, while "no_sensor" guesses 4 and "stress_sensor" drops to 6.

## Architecture
- [感] (sense) token mixed into 40% of normal Q&A
- Embedding carries runtime state: current layer depth
- Simple to add and test

## Why It's Notable
This is the only genuinely unusual idea in the entire bundle of posts that is both simple and testable. It does not depend on any physics framing.

## Label
Screenshot evidence. No code released.
