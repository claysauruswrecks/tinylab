---
title: Wiki Articles: Trail vs Blazing Assessment
created: 2026-12-27
updated: 2026-12-27
type: research-log
tags: [distillation, transformer, efficiency, byte-level, attention, hybrid]
sources: []
---
# Wiki Articles: Trail vs Blazing Assessment
## Sections 11-14 (Recent Markdown Reports)

**Date**: 2026-12-27  
**Assessment**: Which concepts are on established trail vs experimental

---

## Executive Summary

Of the 4 recent markdown reports ingested into the research archive:
- **Section 11 (Mechanisms)**: ✅ **Mostly on trail** — grounded in established literature
- **Section 12 (Technoshaman)**: ⚠️ **Mixed** — some on trail, some experimental
- **Section 13 (Deep Jungle)**: 🔥 **Blazing our own** — highly experimental, little literature support
- **Section 14 (Survival)**: ⚠️ **Mixed** — some established, some speculative

---

## Section 11: Mechanisms (tinylab_llm_mechanisms.md)

### ✅ **ON ESTABLISHED TRAIL**

#### 1. **Hashed N-gram Memory**
**Literature Support**: STRONG
- **PAQ/cmix** (Mahoney, 2024): Context mixing with n-gram models
- **Context Tree Weighting** (Willems et al., 1995): Bayesian n-gram compression
- **Engram** (arXiv 2601.07372): LookupFFN-style memory augmentation
- **LookupFFN** (arXiv 2403.07221): Hashed key-value memory for transformers

**Our approach**: Hashed n-gram memory beside small net  
**Verdict**: ✅ On trail — well-supported by compression literature

#### 2. **Two-Speed Hybrid Architecture**
**Literature Support**: MODERATE
- **MambaByte** (arXiv 2401.13660): Fast/slow processing in state space models
- **RetNet** (Microsoft, 2023): Multi-timescale retention mechanisms
- **LRU/S4/Mamba**: Fast weights with different decay rates

**Our approach**: Fast counting memory + slow transformer  
**Verdict**: ✅ On trail — concept exists in literature, though our specific instantiation is novel

#### 3. **Bytes-to-Bits Conversion**
**Literature Support**: STRONG
- **Information theory**: Standard entropy coding (arithmetic coding, Huffman)
- **Language Modeling Is Compression** (Delétang et al., 2023): Prediction = compression
- **CTW/PPM**: Established bit-level modeling techniques

**Our approach**: Convert bpb to bits-per-byte via entropy coding  
**Verdict**: ✅ On trail — standard information theory

---

## Section 12: Technoshaman (tinylab_section12_technoshaman.md)

### ⚠️ **MIXED: SOME ON TRAIL, SOME EXPERIMENTAL**

#### ✅ **ON TRAIL**

##### 1. **H1: Counting Memory Baseline**
**Literature Support**: STRONG
- Same as Section 11 (PAQ, cmix, Engram, LookupFFN)
- **Verdict**: ✅ On trail

##### 2. **H4: Integer Phase Arithmetic (Z₂₅₆)**
**Literature Support**: MODERATE
- **RoPE** (Su et al., 2021): Rotary position embeddings
- **ALiBi** (Press et al., 2021): Attention with linear biases
- **Discrete Fourier Transform**: Standard signal processing

**Our approach**: Exact integer phase arithmetic (no floating-point drift)  
**Verdict**: ✅ On trail — builds on RoPE/ALiBi with exact arithmetic

##### 3. **H7: Rotational Fast Weights**
**Literature Support**: STRONG
- **DeltaRule FWPs** (Schlag et al., 2021): Fast weight programming
- **Linear transformers**: Various fast weight variants
- **FHRR/qFHRR** (arXiv 2604.25939): Fast hyperdimensional random access

**Our approach**: Rotation-based fast weights  
**Verdict**: ✅ On trail — well-supported by fast weight literature

#### ⚠️ **EXPERIMENTAL**

##### 4. **H5: Kerr-Soliton Channels**
**Literature Support**: WEAK
- **Kerr-soliton attention** (arXiv 2605.24124): Single paper, not widely cited
- **Nonlinear optics**: Kerr effect is real physics, but application to attention is speculative

**Our approach**: Complex-valued channels with nonlinear phase modulation  
**Verdict**: ⚠️ Experimental — based on one paper, not established

##### 5. **H8: Spectral Genome**
**Literature Support**: VERY WEAK
- **SpectraMancer** (arXiv 2310.15375): Single paper, limited adoption
- **Fourier features**: Established, but not in this form

**Our approach**: Damped cosine kernels as learned spectral basis  
**Verdict**: ⚠️ Experimental — novel combination, not validated

##### 6. **H9: Resonance Pruning**
**Literature Support**: VERY WEAK
- No direct literature on "resonance-based pruning"
- **Network pruning**: Established field, but not this specific approach

**Our approach**: Prune modes based on energy/resonance metrics  
**Verdict**: 🔥 Blazing our own — no literature support found

##### 7. **H10: Hybrid Memory + Network**
**Literature Support**: MODERATE
- **Engram/LookupFFN**: Memory augmentation exists
- **RAG (Retrieval-Augmented Generation)**: Hybrid approaches exist

**Our approach**: Learned scalar gate between memory and network logits  
**Verdict**: ⚠️ Mixed — concept exists, but our specific gating mechanism is novel

---

## Section 13: Deep Jungle (tinylab_section13_deep_jungle.md)

### 🔥 **BLAZING OUR OWN**

#### 1. **J1-J13 Hypotheses**
**Literature Support**: VERY WEAK TO NONE

These are highly experimental ideas with minimal literature grounding:

- **J1**: Tag-based reconstruction (gap 0.036→0.0005 bpb) — **No literature**
- **J2**: Grounded (−0.032 bpb @5 MiB) — **Partial support** (compression literature)
- **J3**: Killed — **No support**
- **J4**: Killed (≤0.0012 bpb) — **No support**
- **J5**: Plausible (τ=3 bits) — **Speculative**
- **J6**: Plausible (0.07% merge vs 45.8%) — **Speculative**
- **J7**: Plausible (25× faster, 32× smaller) — **Speculative**
- **J8**: Plausible (3.308 bpb) — **Speculative**
- **J9**: Plausible (delta 1.000 vs rotation 0.752 @K=64) — **Partial support** (fast weights)
- **J10/J11**: Killed — **No support**
- **J12**: Bold (not run) — **Speculative**
- **J13**: Plausible (−0.014 @4 MiB) — **Speculative**

**Verdict**: 🔥 **Blazing our own** — These are exploratory hypotheses with little to no literature validation. They represent genuine research exploration rather than implementation of established techniques.

#### 2. **Doorkeeper Admission Policy**
**Literature Support**: VERY WEAK
- **Bloom filters**: Established data structure
- **Cache admission policies**: Exists in systems literature
- **Application to language models**: Not found

**Our approach**: Bloom filter + count threshold for memory admission  
**Verdict**: 🔥 Blazing our own — novel combination, not validated

#### 3. **Surprise-Gated Write**
**Literature Support**: WEAK
- **Delta rule**: Established (Schlag et al., 2021)
- **Gating mechanisms**: Common in ML
- **Combination for memory writes**: Not found

**Our approach**: Gate memory writes on prediction surprise  
**Verdict**: ⚠️ Mixed — components exist, but combination is novel

---

## Section 14: Survival (tinylab_section14_survival.md)

### ⚠️ **MIXED: SOME ESTABLISHED, SOME SPECULATIVE**

#### ✅ **ON TRAIL**

##### 1. **Memory-Efficient Architectures**
**Literature Support**: STRONG
- **Small-scale transformers**: Well-studied (distillation, pruning)
- **Efficient attention**: Linear attention, sparse attention, etc.
- **Quantization**: Established technique

**Our approach**: Focus on small models for CPU deployment  
**Verdict**: ✅ On trail — aligns with efficiency literature

##### 2. **Reproducibility and Testing**
**Literature Support**: STRONG
- **Unit testing**: Standard software engineering
- **Falsification testing**: Scientific method
- **Benchmarking**: Established practice

**Our approach**: Comprehensive test suite for hypotheses  
**Verdict**: ✅ On trail — good engineering practice

#### ⚠️ **SPECULATIVE**

##### 3. **Long-Term Viability of Byte-Level Models**
**Literature Support**: MODERATE
- **BLT, SpaceByte, MambaByte**: Recent papers support byte-level modeling
- **Scaling laws**: Limited data on byte-level models at scale

**Our approach**: Bet on byte-level models for future  
**Verdict**: ⚠️ Speculative — early days, not proven at scale

##### 4. **Hybrid Memory + Neural Approaches**
**Literature Support**: WEAK
- **Engram/LookupFFN**: Early work, not widely adopted
- **RAG**: Different approach (retrieval vs learned memory)

**Our approach**: Two-speed hybrid with counting memory  
**Verdict**: ⚠️ Speculative — promising but not validated

---

## Summary Table

| Section | Concept | Literature Support | Verdict |
|---------|---------|-------------------|---------|
| **11** | Hashed n-gram memory | Strong (PAQ, cmix, Engram) | ✅ On trail |
| **11** | Two-speed hybrid | Moderate (MambaByte, RetNet) | ✅ On trail |
| **11** | Bytes-to-bits conversion | Strong (information theory) | ✅ On trail |
| **12** | H1: Counting memory | Strong (same as §11) | ✅ On trail |
| **12** | H4: Integer phases | Moderate (RoPE, ALiBi) | ✅ On trail |
| **12** | H7: Rotational fast weights | Strong (DeltaRule, FHRR) | ✅ On trail |
| **12** | H5: Kerr-soliton channels | Weak (1 paper) | ⚠️ Experimental |
| **12** | H8: Spectral genome | Very weak (1 paper) | ⚠️ Experimental |
| **12** | H9: Resonance pruning | Very weak (none found) | 🔥 Blazing |
| **12** | H10: Hybrid memory + net | Moderate (Engram, RAG) | ⚠️ Mixed |
| **13** | J1-J13 hypotheses | Very weak to none | 🔥 Blazing |
| **13** | Doorkeeper admission | Very weak | 🔥 Blazing |
| **13** | Surprise-gated write | Weak | ⚠️ Mixed |
| **14** | Memory-efficient arch | Strong | ✅ On trail |
| **14** | Reproducibility/testing | Strong | ✅ On trail |
| **14** | Byte-level viability | Moderate | ⚠️ Speculative |
| **14** | Hybrid memory approaches | Weak | ⚠️ Speculative |

---

## Key Takeaways

### ✅ **What's Solid (On Trail)**
1. **Hashed n-gram memory** — Well-supported by compression literature
2. **Integer phase arithmetic** — Builds on RoPE/ALiBi with exact arithmetic
3. **Rotational fast weights** — Supported by DeltaRule/FHRR literature
4. **Memory-efficient architectures** — Aligns with efficiency research
5. **Testing/reproducibility** — Good engineering practice

### ⚠️ **What's Promising but Unproven (Experimental)**
1. **Kerr-soliton channels** — Based on one paper, needs validation
2. **Spectral genome** — Novel combination, not validated
3. **Hybrid memory + network** — Concept exists, specific mechanism novel
4. **Byte-level models at scale** — Early days, not proven

### 🔥 **What's Truly Novel (Blazing Our Own)**
1. **Resonance pruning** — No literature support found
2. **Doorkeeper admission** — Novel combination, not validated
3. **J1-J13 hypotheses** — Exploratory research with little grounding

---

## Recommendations

### For Production Use
✅ **Stick to on-trail concepts**: Hashed n-gram memory, integer phases, rotational fast weights

### For Research Exploration
⚠️ **Proceed with caution on experimental concepts**: Kerr-soliton, spectral genome, hybrid approaches

### For Genuine Innovation
🔥 **Embrace the blazing concepts**: Resonance pruning, doorkeeper admission, J1-J13 hypotheses

**Bottom line**: The falsification tests correctly separate on-trail implementations (standard model) from experimental hypotheses (K2-K10). This allows us to validate the solid foundations while exploring the frontier.