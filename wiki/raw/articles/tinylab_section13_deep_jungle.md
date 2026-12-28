---
source_url: local ingest (no URL recorded)
ingested: 2026-12-26
sha256: 286318b08ba403b77aff5f47f2f0462db918ba9c2afba7f1c2fd7d9ee1e6b870
---
# §13. Deep jungle, CPU only: a baker's dozen of falsifiable bets

*Companion to [tinylab_llm_mechanisms.md](tinylab_llm_mechanisms.md) and [§12](tinylab_section12_technoshaman.md). §11 reconstructed the likely design. §12 made bolder bets that need a laptop GPU. §13 goes further off the map with **no GPU at all**: every hypothesis, check and ladder rung runs on a laptop CPU. Nothing here has run inside tinylab, and nothing has been pushed to the repo.*

## 13.0 Ground rules

**Evidence labels:** **verified here** (I ran it on this box; numbers come from the output files below), **established** (published work, linked), **my inference**, **speculative**.
**Ratings:** **grounded**, **plausible**, **bold**, **wild**, and **killed here** (a cheap CPU test already falsified the simple form).

**Box.** An 8-core Intel Xeon VM with 16 GB RAM and no GPU, a stand-in for a laptop CPU. Single-threaded C runs; up to 8 runs at once.

**Check code and outputs:**
- [analysis/s13_cm.c](analysis/s13_cm.c) extends §12's [s12_cm.c](analysis/s12_cm.c) with: growth rules, 8-bit check tags, doorkeeper admission, dual-rate counters, an extra context table (oscillator phase or controls), a second long match model, and a sphere-limited mixer. Memory is held equal: slots per table come from the byte budget using the real bytes per slot (3 bytes; +1 for a tag; +2 for a second rate; +0.25 for the doorkeeper share). The run lists are in [s13_runs1.txt](analysis/s13_runs1.txt), [s13_runs2.txt](analysis/s13_runs2.txt) and [s13_runs3.txt](analysis/s13_runs3.txt), and their outputs in [s13_runs1_out.txt](analysis/s13_runs1_out.txt), [s13_runs2_out.txt](analysis/s13_runs2_out.txt) and [s13_runs3_out.txt](analysis/s13_runs3_out.txt).
- [analysis/s13_checks.py](analysis/s13_checks.py) → [s13_checks_output.txt](analysis/s13_checks_output.txt) (numpy checks C5, C6, C9, C10).
- [analysis/s13_popcount.c](analysis/s13_popcount.c) → [s13_popcount_out.txt](analysis/s13_popcount_out.txt) (plain -O3) and [s13_popcount_fastmath_out.txt](analysis/s13_popcount_fastmath_out.txt) (-O3 -ffast-math, the fair float baseline).

**Data:** *War and Peace* ([analysis/pg2600.txt](analysis/pg2600.txt), 3.36 MB), streamed online, bpb on the last 10% unless stated.

**Memory-curve baseline (verified here).** Plain tables with 3 bytes per slot score 1.9620 bpb at 4 MiB, 1.7659 at 32 MiB and 1.7319 at 64 MiB. All "equal memory" comparisons below interpolate this curve in log₂(size) (**my inference**; the curve is smooth, about −0.065 bpb per doubling at 4–32 MiB and −0.034 at 32–64 MiB).

**What §12 left us (verified there):**
- integer phase is exact;
- the rotation learner works and stays orthogonal;
- Kerr channels decorrelate;
- easy bytes are common (39% cost under 0.5 bit);
- naive table growth costs 0.04–0.05 bpb;
- sleep-style pruning looked weak (0.3% of order-3 rows were redundant with order 2).

---

## 13.1 The baker's dozen

### J1. Growth that forgets its parents (the rescue of §12 H2)

**Plain English.** §12's growing tables copied a parent slot into each new child slot. That spread the parent's *collisions* into many children. The fix: either let children start empty, or copy only when an 8-bit check tag proves the parent really saw the same context.

**Math.** Slot = hash & mask, tag = 8 high hash bits. On a miss after growth, inherit from slot hash & (mask >> j) only if its tag matches. Otherwise start at p = ½, n = 0. The idea comes from [linear hashing](https://en.wikipedia.org/wiki/Linear_hashing); the tag trick is standard in PAQ-family compressors ([Data Compression Explained](https://mattmahoney.net/dc/dce.html)).

~~~c
if (n[full] == 0)                                      /* first touch after a growth step */
  for (m = mask >> 1; m >= mask0; m >>= 1)
    if (n[hv & m] && tag[hv & m] == tg) { copy(full, hv & m); break; }   /* else: start fresh */
~~~

**Check C1 (verified here).** Tables grow from 1 MiB by doubling. Gap to a fixed table of the final size, last 10%:

| Growth rule | Tables | bpb | Gap to fixed |
|---|---|---|---|
| fixed, no tags | 32 MiB | 1.7659 | 0 |
| naive copy (§12) | 32 MiB | 1.8015 | +0.0356 |
| soft inherit (copy p, set n = 1) | 32 MiB | 1.7783 | +0.0124 |
| no inheritance (start empty) | 32 MiB | 1.7697 | +0.0038 |
| fixed, tagged | 40 MiB | 1.7489 | 0 |
| tag-checked copy | 40 MiB | 1.7494 | +0.0005 |
| tag-checked copy + doorkeeper (J2) | 42 MiB | 1.7376 | −0.0113 |

The rescue works: growth is now nearly free. Inheritance itself was the bug, and copying is only safe when the tag proves identity. **my inference:** for growable *neural* parts (moe.py grow(), layer growth), the analogue is to zero-init new units rather than copy neighbours, which is what Net2Net-style function-preserving growth does anyway (§11).

**CPU test.** 100 MB stream, start at 1 MiB, grow to 64 MiB. *Prediction:* final gap ≤ 0.005 bpb, and about 40% less average RAM over the run. *Kill:* gap > 0.01 bpb.
**Rating:** grounded. **Rescued here.**

### J2. A doorkeeper: the memory learns what is worth remembering

**Plain English.** Most contexts are seen once and never again. Letting each one overwrite a useful slot wastes memory. A doorkeeper (a small Bloom-filter bit array) admits a context only on its *second* sighting. This is a form of pruning that happens before storage, not after.

**Math.** On a tag mismatch, test bit b = hash′(ctx) in the doorkeeper. If it is unset, set it and skip this context (its input to the mixer is 0). If it is set, replace the slot. Clear the bit array when a quarter of its bits are set. This is [TinyLFU](https://arxiv.org/abs/1512.00727) admission over a [Bloom filter](https://en.wikipedia.org/wiki/Bloom_filter).

**Check C2 (verified here), equal-memory comparisons against the plain curve (interpolated, my inference):**

| Variant | Tables | bpb | Plain tables, same size | Gain |
|---|---|---|---|---|
| tags only | 5.0 MiB | 1.9313 | 1.941 | 0.010 |
| tags + doorkeeper | 5.25 MiB | 1.9046 | 1.936 | 0.032 |
| tags + doorkeeper | 12.5 MiB | 1.8263 | 1.855 | 0.028 |
| tags only | 20 MiB | 1.7939 | 1.810 | 0.016 |
| tags only | 40 MiB | 1.7489 | 1.755 | 0.006 |
| tags + doorkeeper | 42 MiB | 1.7376 | 1.753 | 0.015 |

At 5.25 MiB the doorkeeper rejected 38.7M slot replacements and allowed 16.8M. The gain is biggest when memory is tight: about half a doubling of memory for free.

**CPU test.** 100 MB, tables at 8/32/128 MiB, two seeds of hash salt. *Prediction:* ≥ 0.02 bpb gain at 8 MiB and ≥ 0.01 at 32 MiB. *Kill:* < 0.005 bpb at every size.
**Rating:** grounded.

### J3. Two clocks inside every slot (dual-rate counters)

**Plain English.** Give each slot two probabilities: one adaptive (rate 1/(n+1.6)) and one fast (rate 1/16), as two (γ) timescales. The mixer picks per byte. This is the (ω, γ) "many timescales" idea applied to counts.

**Math.** p_slow += (bit − p_slow)/(n + 1.6); p_fast += (bit − p_fast)/16. Both go into the mixer as stretched inputs.

**Check C3 (verified here).** With equal slots (131,072 per table), dual rate scores 1.9440 against 1.9620 single. But it needs 6.0 MiB instead of 4.0, and plain tables at 6 MiB reach about 1.924. At 28 MiB it scores 1.7954, against about 1.779 for plain tables of that size. **Worse at equal memory, by about 0.02 bpb.**

**Rescue to try.** Store the second rate only in the low-order tables (orders 0–2), where slots are few and data is non-stationary.
**Kill (already met for the simple form):** no gain at equal memory.
**Rating:** killed here (simple form).

### J4. Oscillator-phase contexts: a physical hash of the long past

**Plain English.** Drive a bank of damped oscillators (ω, γ) with the byte stream. Quantise each oscillator's phase to 2 bits, and use the phase pattern, plus the last byte, as an extra context for the counting memory. The hope is a "topic" or "where in the sentence" context that n-grams cannot see. It is reservoir computing used as a hash function ([physical reservoir computing review, 1808.04962](https://arxiv.org/abs/1808.04962)).

**Math.** h_k ← γ_k e^{iω_k} h_k + e^{iθ(x_t, k)}; q = concatenation of ⌊4·(arg h_k + π)/2π⌋; ctx = hash(q, x_t).

**Check C4 (verified here).** Each extra table costs about 0.4 MiB at the small budget.

| Extra context | bpb at 4 MiB | bpb at 32 MiB |
|---|---|---|
| none | 1.9620 | 1.7659 |
| 12 oscillators × 2 bits + last byte | 1.9620 | 1.7661 |
| 6 fast oscillators × 2 bits + last byte | 1.9629 | not run |
| 4 slow oscillators × 2 bits + last 2 bytes | 1.9615 | 1.7647 |
| control: sparse skip context (bytes 2–4 back) | 1.9483 | 1.7636 |
| control: order-12 hash | 1.9618 | 1.7655 |

The oscillator phases add nothing measurable (≤ 0.0012 bpb), while a plain sparse context adds 0.014 at 4 MiB. **my inference:** quantised random-phase states are either too fine (never repeat) or too coarse (no information). A learned projection might do better; a random physical hash does not.

**Kill (met):** < 0.005 bpb gain at equal memory.
**Rating:** killed here.

### J5. Entropy patches: the net thinks once per patch, not once per byte

**Plain English.** On a CPU the neural core is the expensive part. Let the memory cut the stream into patches, starting a new patch at each surprising byte, and run the net once per patch. This is the Byte Latent Transformer idea ([2412.09871](https://arxiv.org/abs/2412.09871)), with the memory's own uncertainty as the patcher. Related: MEGABYTE ([2305.07185](https://arxiv.org/abs/2305.07185)), SpaceByte ([2404.14408](https://arxiv.org/abs/2404.14408)), H-Net dynamic chunking ([2507.07955](https://arxiv.org/abs/2507.07955)).

**Math.** A boundary is placed at t if cost_t > τ. The net sees one latent per patch; inside a patch, the memory and a tiny local decoder predict.

**Check C5 (verified here).** Per-byte costs from the 32 MiB memory over the whole book. These are *realized* costs, an optimistic stand-in for predicted entropy.

| Threshold τ | Boundary bytes | Mean patch | Share of bits at boundaries |
|---|---|---|---|
| 0.5 bit | 60.6% | 1.65 bytes | 96.4% |
| 1 bit | 48.6% | 2.06 bytes | 91.6% |
| 2 bits | 35.0% | 2.86 bytes | 80.8% |
| 3 bits | 24.9% | 4.02 bytes | 67.1% |

At τ = 3 bits the net runs at a quarter of positions, which see two thirds of all bits. That is the BLT operating point (about 4-byte patches) without a trained entropy model.

**CPU test.** 20 MB, a 1.5M-parameter net called per patch versus per byte, mixed with the memory. *Prediction:* ≥ 3× fewer net FLOPs at ≤ 0.02 bpb loss. *Kill:* loss > 0.05 bpb at 3× savings.
**Rating:** plausible.

### J6. Spinor core: SU(2) states in integers, order-aware for free

**Plain English.** A pure phase core (§12 H4) has a hidden flaw: phase addition commutes, so "dog" and "god" land in the same state unless position is added by hand. Unit quaternions (SU(2), the spinor group behind the "SU(2)+Glial" posts) do not commute. They keep word order natively, keep norm 1 exactly, and quantise well.

**Math.** s_t = s_{t−1} ⊗ q(x_t), with q(x) a unit quaternion per byte. Read-out: the 4 components, quantised to int8. Related: unitary RNNs ([1511.06464](https://arxiv.org/abs/1511.06464)), quaternion RNNs ([1806.04418](https://arxiv.org/abs/1806.04418)), the Geometric Algebra Transformer ([2305.18415](https://arxiv.org/abs/2305.18415)).

~~~python
def qmul(a, b):   # Hamilton product: non-commutative, norm-preserving
    w1,x1,y1,z1 = a; w2,x2,y2,z2 = b
    return (w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2)
~~~

**Check C6 (verified here), on the 60,985 distinct 4-grams of the book:**
- 64.1% share their multiset of bytes with another distinct 4-gram. Any commutative phase sum must merge those.
- A Z₂₅₆ commutative phase sum (4 channels, 32 bits) merges 45.8%.
- One SU(2) product quantised to 8 bits per component (32 bits) merges 0.069%; at 6 bits, 4.7%. Norm drift is 8e-16.
- Z₂₅₆ with an odd multiplier per step (affine, order-aware) merges 0.002%.

So order-awareness is the point, not the group: a cheap affine integer map also works. **my inference:** SU(2) is worth it only if its geometry (smooth rotations, composable, invertible) helps learning, not just hashing.

**CPU test.** Byte model: 64 parallel quaternion channels with learned per-byte quaternions and a linear readout, against 64 complex channels with positional phase, at equal parameters, on 10 MB. *Prediction:* the quaternion model is ≥ 0.03 bpb better. *Kill:* within 0.01 bpb, or worse.
**Rating:** plausible.

### J7. A bit-sliced core: XNOR and popcount instead of floats

**Plain English.** If the core's vectors are ±1 bits, a 1024-dim dot product is 16 XORs and 16 popcounts. On a CPU this is the native "different algebra": fast, cache-friendly and lossless. Use it for associative recall (which stored pattern is nearest?) and for the net's wide layers.

**Math.** dot(a, b) = D − 2·popcount(a XOR b) for a, b ∈ {±1}^D. Related: XNOR-Net ([1603.05279](https://arxiv.org/abs/1603.05279)), 1.58-bit LLMs ([2402.17764](https://arxiv.org/abs/2402.17764)), hyperdimensional computing ([2111.06077](https://arxiv.org/abs/2111.06077)).

**Check C7 (verified here).** One query against 16,384 stored 1024-dim vectors, single thread:
- binary XNOR-popcount: 6.5 ns per dot (153M dots/s, 2.1 MB table);
- float32 with -ffast-math (vectorised): 162.6 ns per dot (6M dots/s, 67 MB table);
- that is **25× faster** and **32× smaller**; without -ffast-math, float is 642 ns, an 86× gap.

The table fits in L2/L3 cache; the float one does not.

**CPU test.** Replace the net's MLP with a binary layer (sign activations, straight-through training) at 8× the width for the same bytes. *Prediction:* within 0.05 bpb of the float MLP at ≥ 5× higher CPU throughput. *Kill:* > 0.1 bpb worse.
**Rating:** plausible.

### J8. A phase reservoir with an online readout: no backprop through time

**Plain English.** Training recurrence with backprop through time is the CPU killer. Instead, keep the (ω, γ) oscillator bank fixed (random, or set from spectroscopy) and train only a linear readout, online, byte by byte. Storage is int8 Z₂₅₆ phases and cos/sin come from a lookup table. This turns the "analytical core" into a fixed physical system with a learned lens. Related: next-generation reservoir computing ([2106.07688](https://arxiv.org/abs/2106.07688)), alternatives to BPTT ([1901.09049](https://arxiv.org/abs/1901.09049)).

**Math.** h_k ← γ_k e^{iω_k} h_k + e^{iθ(x_t, k)}; φ_k = quantise₂₅₆(arg h_k); p(x_{t+1}) = softmax(W·[cos φ, sin φ, onehot(x_t)]); W is updated by online SGD.

**Check C9 (verified here).** First 300 KB, 128 oscillators, bpb on the last 30%:
- adaptive counts: order-0 4.627, order-1 3.463, order-2 3.011;
- readout on the last byte only: 3.521;
- readout on the reservoir phases only: 3.626;
- readout on last byte + reservoir phases: **3.308**.

So the phases add 0.21 bpb over last-byte features and beat order-1 counts, but lose to order-2 counts. The reservoir pass took 1.4 s for 300 KB in numpy. **my inference:** worth it only as an extra *mixer input* next to the n-gram memory, not alone.

**CPU test.** Add the reservoir readout as one mixer input in s13_cm on the whole book. *Prediction:* ≥ 0.01 bpb gain at 32 MiB. *Kill:* < 0.003 bpb.
**Rating:** plausible.

### J9. Split self-updating weights by job: rotations for maps, delta rule for facts

**Plain English.** §12 showed a Cayley rotation learner tracks a true rotation better than the delta rule. Here is the other side: a rotation is a poor *lookup table*. Store arbitrary key→value facts in the delta-rule memory, and use rotation fast-weights only for transformations (re-indexing, relative position, "same thing, other view").

**Check C10 (verified here).** 64×64 memories storing K random key→value pairs; mean recall cosine.

| K | Hebbian | Delta (least squares) | Best rotation |
|---|---|---|---|
| 8 | 0.953 | 1.000 | 0.974 |
| 32 | 0.852 | 1.000 | 0.895 |
| 64 | 0.710 | 1.000 | 0.752 |
| 128 | 0.584 | 0.713 | 0.568 |

When the true map *is* a rotation and K = 128 noisy examples, the rotation generalises to new keys at 0.998, against 0.995 for least squares. At K = 32 both fail (0.502 and 0.694), since there are too few examples to fix a 64-dim map. Related: fast weight programmers ([2102.11174](https://arxiv.org/abs/2102.11174)), modern Hopfield networks ([2008.02217](https://arxiv.org/abs/2008.02217)), the [orthogonal Procrustes problem](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem).

**CPU test.** In a tiny looped core, give half the fast-weight heads the rotation rule and half the delta rule; then swap them. *Prediction:* the "rotation for position, delta for content" split beats both uniform setups by ≥ 0.01 bpb. *Kill:* no difference.
**Rating:** plausible.

### J10. LLG mixer: mixer weights that precess on a sphere

**Plain English.** Keep each mixer weight vector on a sphere (fixed length), as an LLG spin, and let errors rotate it rather than stretch it. This is the hypersphere idea of nGPT ([2410.01131](https://arxiv.org/abs/2410.01131)) and weight normalisation ([1602.07868](https://arxiv.org/abs/1602.07868)), applied to the PAQ mixer.

**Check C8 (verified here).** Mixer weights limited to a ball of radius R:
- at 4 MiB: R = 1 gives 1.9651 (+0.0031), R = 2 gives 1.9626 (+0.0006), R = 4 gives 1.9620 (no change);
- at 32 MiB: R = 2 gives 1.7666 (+0.0007).

The mixer does not need it; its weights stay small anyway.

**Kill (met):** no gain.
**Rating:** killed here (for the mixer; it may still matter in a deep looped core, §12 H7).

### J11. Many solitons: several match pointers at once

**Plain English.** The match model is a soliton: a pointer that travels through past text without decaying. Run two of them at different minimum lengths (6 and 20 bytes) so a long, reliable "wave" and a short, nimble one coexist.

**Check C11 (verified here).** At equal total match-table memory (the second model takes half), the score is 1.9806 against 1.9620 at 4 MiB (+0.019), and 1.7665 against 1.7659 at 32 MiB (+0.0006). **Worse.** The single 6-byte match model already finds the long matches, and halving its table hurts more than the second pointer helps.

**Rescue to try.** Keep one table and track 2 candidate pointers from it (the most recent and the longest), as cmix/paq8 variants do ([cmix](https://github.com/byronknoll/cmix)).
**Kill (met for the simple form):** no gain at equal memory.
**Rating:** killed here (simple form).

### J12. A logic core: Tsetlin clauses instead of matrix math

**Plain English.** The most alien CPU "algebra": learn propositional clauses (AND of bits and negated bits) with tiny integer automata. Inference is bitwise AND plus popcount; training is integer increments, online, with no gradients. Feed it the memory's bit features (which orders hit, match state, partial byte) and let the clauses vote on the next bit, as one more mixer input.

**Math.** Clause C_j(x) = AND over i in S_j of literal_i(x). Vote = Σ_j sign_j·C_j(x). Each literal has a Tsetlin automaton (an integer state) that is rewarded or penalised. Related: the Tsetlin machine ([1804.01508](https://arxiv.org/abs/1804.01508)) and Tsetlin word embeddings ([2301.00709](https://arxiv.org/abs/2301.00709)).

**Not run here.** **CPU test.** 2,000 clauses over 256 binary features, one per bit position, on the whole book as a mixer input. *Prediction:* ≥ 0.01 bpb gain at under 2× the CPU time. *Kill:* < 0.003 bpb gain, or > 3× slower.
**Rating:** bold.

### J13. Grow sideways, not longer: add sparse contexts as the model learns

**Plain English.** "It grows as it learns" need not mean more layers. For the memory, check C4's controls show that longer contexts (order-12) add nothing at these sizes, while a *sparse* context (skipping the last byte) adds 0.014 bpb at 4 MiB. So grow by adding new context shapes (skips, word pairs, column position) when the mixer says the current ones are saturated. Related: [context tree weighting](https://en.wikipedia.org/wiki/Context_tree_weighting) (principled mixing over context shapes) and sparse models in PAQ ([Data Compression Explained](https://mattmahoney.net/dc/dce.html)).

**Math.** Every M bytes, try K candidate context shapes in shadow mode, with small tables and their inputs muted. Keep the one whose shadow log-loss gain is largest. Zero-init its mixer weight, so adding it is function-preserving (J1 lesson: never inherit).

**Check (verified here, from C4):**
- sparse skip context: −0.0137 bpb at 4 MiB, −0.0023 at 32 MiB;
- order-12: −0.0002 and −0.0004.

**CPU test.** 100 MB with 16 candidate shapes; add up to 6 over the run. *Prediction:* ≥ 0.02 bpb better than the fixed 8-table model at equal final memory. *Kill:* < 0.005.
**Rating:** plausible.

---

## 13.2 Summary

| # | Hypothesis | Rating | Check here | Kill rule |
|---|---|---|---|---|
| J1 | Growth that forgets its parents | grounded, rescued | growth gap 0.036 → 0.004 (no inherit), 0.0005 (tagged) | gap > 0.01 bpb on 100 MB |
| J2 | Doorkeeper admission | grounded | −0.032 bpb at 5 MiB, −0.015 at 42 MiB, equal memory | < 0.005 bpb at every size |
| J3 | Dual-rate counters per slot | killed here (simple) | about 0.02 bpb worse at equal memory | no gain at equal memory (met) |
| J4 | Oscillator-phase contexts | killed here | ≤ 0.0012 bpb; skip control −0.014 | < 0.005 bpb gain (met) |
| J5 | Entropy patches for the net | plausible | τ = 3 bits: 4.0-byte patches, 25% of bytes, 67% of bits | > 0.05 bpb loss at 3× fewer net FLOPs |
| J6 | Integer SU(2) spinor core | plausible | merges 0.07% of 4-grams vs 45.8% for phase sums | within 0.01 bpb of positional phase |
| J7 | XNOR-popcount core | plausible | 25× faster, 32× smaller than float32 | > 0.1 bpb worse than float MLP |
| J8 | Phase reservoir + online readout | plausible | 3.521 → 3.308 bpb with phases | < 0.003 bpb as a mixer input |
| J9 | Rotations for maps, delta for facts | plausible | delta recall 1.000 vs rotation 0.752 at K = 64 | no difference between splits |
| J10 | LLG sphere mixer | killed here | +0.0006 to +0.003 bpb (worse) | no gain (met) |
| J11 | Several match pointers | killed here (simple) | +0.019 bpb at 4 MiB (worse) | no gain at equal memory (met) |
| J12 | Tsetlin logic core | bold | not run | < 0.003 bpb, or > 3× slower |
| J13 | Grow sideways with sparse contexts | plausible | skip context −0.014 at 4 MiB; order-12 0 | < 0.005 bpb on 100 MB |

Four of thirteen died on the first cheap test, which is the point of the method: the CPU kills bad ideas in minutes.

---

## 13.3 CPU-only experiment ladder (each rung decides the next)

**Budgets.**
- *Memory model:* s13_cm runs at about 0.55 MB/s on one thread with 32 MiB tables (3.36 MB in 6.2 s, verified here). A 100 MB stream takes about 3 minutes, and 8 configurations run in parallel on 8 cores.
- *Net:* 6·N·D FLOPs. For N = 1.5M and D = 20 MB that is 1.8e14 FLOPs. At a realistic 50–100 GFLOP/s for small int8/fp32 matmuls on 8 cores, that is 30–60 minutes. The same model on 100 MB takes about 3–5 CPU-hours.
- *RAM:* under 1 GB for everything below (tables ≤ 128 MiB, net under 50 MB with optimiser state).

| Rung | Experiment | Budget | Go if | Else |
|---|---|---|---|---|
| K0 | Memory baseline: s13_cm with tags + doorkeeper (J2), 100 MB, sizes 8/32/128 MiB | 0.2 CPU-h, 0.2 GB | always: sets the bar | — |
| K1 | Growth (J1): grow 1 → 64 MiB with tag-checked copy | 0.1 CPU-h | gap ≤ 0.005 bpb | use fixed tables |
| K2 | Sideways growth (J13): shadow-test 16 context shapes | 1 CPU-h | ≥ 0.01 bpb gain | keep fixed shapes |
| K3 | Reservoir mixer input (J8) in C with int8 phases and LUTs | 0.5 CPU-h | ≥ 0.01 bpb gain | drop the reservoir |
| K4 | Tiny net on CPU (tinylab CompositionV3 at 1.5M) + mixer, 20 MB | 1 CPU-h | hybrid ≥ 0.05 bpb better than K0 alone | stop: the net is not worth CPU time; write up the memory-only result |
| K5 | Entropy patching (J5): net once per patch | 0.5 CPU-h | ≥ 3× fewer net FLOPs at ≤ 0.02 bpb | net per byte |
| K6 | Binary core (J7): XNOR MLP at 8× width | 1 CPU-h | ≤ 0.05 bpb loss, ≥ 5× throughput | keep int8 |
| K7 | Spinor core (J6) vs positional phase core | 2 CPU-h | ≥ 0.03 bpb gain | keep complex phases |
| K8 | Fast-weight split (J9) | 2 CPU-h | ≥ 0.01 bpb | uniform delta rule |
| K9 | Tsetlin mixer input (J12) | 1 CPU-h | ≥ 0.01 bpb, ≤ 2× time | drop |
| K10 | Rescues of J3 and J11 (second rate only in low orders; two pointers from one table) | 0.3 CPU-h | ≥ 0.005 bpb | leave them dead |

Total: about 10 CPU-hours, i.e. one night on a laptop. Rungs K0–K4 (about 3 CPU-hours) decide whether the net belongs in the system at all.

**Mapping onto tinylab** (local clone [tinylab_src/](tinylab_src/), read-only; never push):
- counting memory (J1, J2, J13): a new C or numba module beside tinylab/model/lookup_ffn.py, which already has hashed embeddings ([2403.07221](https://arxiv.org/abs/2403.07221)); its logits become one more input;
- growth: tinylab/model/moe.py has grow(); apply the J1 rule there (new experts zero-init, never copied);
- patching and routing (J5): tinylab/model/mor_router.py, tinylab/model/depth_sampler.py and tinylab/model/hapax.py (which already masks induction-predictable tokens, [2511.05743](https://arxiv.org/abs/2511.05743));
- reservoir and spinor cores (J6, J8): a new cell beside the SSD block used by tinylab/model/composition_model.py, looped by tinylab/model/loop_block.py;
- binary MLP (J7): a variant of tinylab/model/mlp.py / tinylab/model/glu_mlp.py;
- fast-weight split (J9): tinylab/model/linear_attention.py and tinylab/model/lin_attn.py;
- configs: new YAML files under experiments/, run with the existing training CLI on CPU.

---

## 13.4 Code shapes (not drop-in)

Doorkeeper admission (J2):

~~~c
if (TN[s] && TG[s] != tag) {                          /* slot holds another context */
  uint32_t b = H(hv * 0x9E3779B1u + order) % dbits;
  if (!(door[b >> 3] & (1 << (b & 7)))) { door[b >> 3] |= 1 << (b & 7); skip = 1; }  /* first sighting: remember only */
  else reset_slot(s, tag);                            /* second sighting: admit */
}
~~~

Reservoir step with int8 phases (J8):

~~~python
h = lam * h + E[x_t]                                   # (omega, gamma) bank, fixed
phi = (np.angle(h) * 128 / np.pi).astype(int) & 255    # Z_256 phase, stored as uint8
feat = np.r_[COS[phi], SIN[phi]]                       # 256-entry lookup tables
~~~

---

## 13.5 What would change my mind fastest

- If K4 fails (a 1.5M net adds < 0.05 bpb to a good memory), a CPU-only tiny LM should be "memory + clever mixing", and the physics cores are a side show.
- If J2 does not hold on 100 MB of other text, the memory-side wins here are artefacts of one book.
- If J6 loses to positional complex phases, "spinors" in the posts are branding, not mechanism.

---

## 13.6 References (verified)

arXiv (all resolved through the arXiv API on 2026-12-26):
- [1512.00727](https://arxiv.org/abs/1512.00727) TinyLFU: A Highly Efficient Cache Admission Policy
- [2412.09871](https://arxiv.org/abs/2412.09871) Byte Latent Transformer: Patches Scale Better Than Tokens
- [2305.07185](https://arxiv.org/abs/2305.07185) MEGABYTE
- [2404.14408](https://arxiv.org/abs/2404.14408) SpaceByte
- [2507.07955](https://arxiv.org/abs/2507.07955) Dynamic Chunking for End-to-End Hierarchical Sequence Modeling
- [1511.06464](https://arxiv.org/abs/1511.06464) Unitary Evolution Recurrent Neural Networks
- [1806.04418](https://arxiv.org/abs/1806.04418) Quaternion Recurrent Neural Networks
- [2305.18415](https://arxiv.org/abs/2305.18415) Geometric Algebra Transformer
- [1603.05279](https://arxiv.org/abs/1603.05279) XNOR-Net
- [2402.17764](https://arxiv.org/abs/2402.17764) The Era of 1-bit LLMs
- [2111.06077](https://arxiv.org/abs/2111.06077) A Survey on Hyperdimensional Computing aka Vector Symbolic Architectures, Part I
- [2106.07688](https://arxiv.org/abs/2106.07688) Next Generation Reservoir Computing
- [1808.04962](https://arxiv.org/abs/1808.04962) Recent Advances in Physical Reservoir Computing: A Review
- [1901.09049](https://arxiv.org/abs/1901.09049) Biologically inspired alternatives to backpropagation through time
- [2102.11174](https://arxiv.org/abs/2102.11174) Linear Transformers Are Secretly Fast Weight Programmers
- [2008.02217](https://arxiv.org/abs/2008.02217) Hopfield Networks is All You Need
- [2410.01131](https://arxiv.org/abs/2410.01131) nGPT: Normalized Transformer with Representation Learning on the Hypersphere
- [1602.07868](https://arxiv.org/abs/1602.07868) Weight Normalization
- [1804.01508](https://arxiv.org/abs/1804.01508) The Tsetlin Machine
- [2301.00709](https://arxiv.org/abs/2301.00709) Tsetlin Machine Embedding: Representing Words Using Logical Expressions
- [2403.07221](https://arxiv.org/abs/2403.07221) LookupFFN and [2511.05743](https://arxiv.org/abs/2511.05743) In-Context Learning Beyond Copying (both cited by tinylab; verified for §12)

Other (each returned HTTP 200):
- [Data Compression Explained](https://mattmahoney.net/dc/dce.html) (Mahoney)
- [cmix](https://github.com/byronknoll/cmix)
- Wikipedia: [Linear hashing](https://en.wikipedia.org/wiki/Linear_hashing), [Bloom filter](https://en.wikipedia.org/wiki/Bloom_filter), [Context tree weighting](https://en.wikipedia.org/wiki/Context_tree_weighting), [Orthogonal Procrustes problem](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem)

Files for §13: this file, [analysis/s13_cm.c](analysis/s13_cm.c), [analysis/s13_checks.py](analysis/s13_checks.py), [analysis/s13_popcount.c](analysis/s13_popcount.c), and the outputs listed in §13.0. One cost dump, analysis/costs_base32.f32, is the input to C5.
