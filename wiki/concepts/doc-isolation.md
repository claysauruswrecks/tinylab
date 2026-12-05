---
---
title: Doc Isolation
created: 2026-09-07
updated: 2026-11-19
type: concept
tags: [architecture, cpu-native, data, training]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, huggingface.co/gdiamos/amx-reasoning-v1-instruct]
confidence: high
state: draft
---

# Doc Isolation

## Overview
A training configuration (`doc_isolation: true`) that prevents attention state from leaking across documents in packed multi-doc sequences. Critical for [[m2r-architecture]] training and eval integrity.

## Why It Matters
- Training window packs many documents into a single sequence
- Without isolation, **sliding-window attention (SWA) reaches into neighboring documents** — tokens from doc A attend to tokens from doc B
- Without isolation, **linear attention carries state across the whole window** — hidden state from doc A propagates to doc B
- Both create **silent eval contamination**: the model appears to reason across documents but actually just leaked state

## How It Works (AMX v1 Source)

### BOS Token as Document Boundary
The AMX v1 source uses BOS (Begin-Of-Sequence, token ID 1) as a document boundary marker:

```python
# From m2r/data/templates.py
BOS = " "  # Token ID 1 in the tokenizer
EOT = "<SPECIAL_12>"  # End-of-turn marker

# Each document starts with BOS
def plain(row) -> str | None:
    """Continuous text -- web, math, source code. No roles, just a boundary."""
    t = _first(row, TEXT_FIELDS) or _first(row, RESPONSE_FIELDS)
    return f"{BOS}{t}{EOT}\n" if t else None

def _turn_segments(prompt: str, response: str, ...) -> list[Segment]:
    head = f"{SYSTEM}{system.strip()}\n" if system else SYSTEM
    return [Segment(f"{BOS}{head}", False),
            Segment(_user_turn(prompt, context), False),
            Segment(ASSISTANT, False),
            Segment(f"{response.strip()}\n{EOT}\n", True)]
```

### SWA Isolation Mechanism
In `swa.py`, when `doc_isolation=True`, the SWA layer:
1. Computes `doc_ids(idx)` — assigns a document ID to each token position based on BOS markers
2. Uses `doc_ids` to create a chunk mask that prevents cross-document attention
3. The chunk mask is `[W, 2W]` where W is the window size, and it zeros out attention entries that would cross document boundaries

### Linear Attention Isolation
Linear attention carries a recurrent state vector. When `doc_isolation=True`:
1. The state is reset at each BOS token
2. This prevents state from doc A propagating to doc B

### AMX v1 Config
```json
{
  "doc_isolation": true,
  "bos_token_id": 1
}
```

## Without Doc Isolation: Silent Failures

### SWA Leakage
- Tokens in a SWA window attend to tokens from neighboring documents
- The model can "retrieve" information from doc B when answering questions about doc A
- This is especially problematic for extractive QA: the model appears to reason correctly but actually just attended to the wrong document

### Linear State Leakage
- The linear attention state vector accumulates information from all documents in the window
- At inference, the state from the prompt leaks into the generated response
- This creates a form of "cross-document induction" that is not present in training

### Eval Contamination
- Held-out eval sets may contain documents similar to training documents
- Without isolation, the model can "cheat" by attending to leaked state from similar documents in the training set
- This inflates eval scores without genuine capability improvement

## Engineering Tripwires

### 1. Fuzz `doc_isolation` Flag
Diamos explicitly lists this as a tripwire: "Fuzz this." The model may appear to train and eval correctly with `doc_isolation: false`, but the eval scores are contaminated.

### 2. Verify BOS Token Presence
The AMX v1 model card states: "BOS (id 1) matters: the model was trained with attention confined to document boundaries, keyed on that token, so a prompt without it is unlike anything it saw in training."

**Critical**: When generating, always include BOS at the start of the prompt. The model was trained with this pattern and will not generalize to prompts without it.

### 3. Document Packing Strategy
Training windows pack many documents. The packing strategy affects:
- How often BOS appears (more BOS = more isolation overhead)
- Document length distribution (long documents = fewer BOS tokens = more state leakage risk)
- Cross-document attention probability (longer windows = more leakage)

## Related
- [[linear-attention]] — the layer that carries state across documents
- [[sliding-window-attention]] — the layer that leaks without isolation
- [[m2r-architecture]] — where this is configured
- [[vocab-surgery]] — document isolation affects token frequency distribution
- [[cpu-native-training]] — packed sequences are common in CPU-native training
