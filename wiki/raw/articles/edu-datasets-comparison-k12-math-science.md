---
source_url: https://perplexity.ai
ingested: 2026-09-22
sha256: 80150074a8706b219ea56b031acf58b2b93e223f4235412d097377643bb8cc1c
---
# Edu Datasets Comparison for K-12 Math and Science

**Core argument:** For K-12 stratified data, curriculum-grounded sources beat generic math-reasoning corpora. MathFish is the best public starting point for K-12 math; EduAdapt for science.

## Best picks

| Dataset | Best use | Why clean | Main caution |
|---|---|---|---|
| **FineMath-4+** | Math continued pretraining; explanatory web math | 9.6B-token subset with stepwise reasoning, preserves Markdown/LaTeX | Web-derived; not canonical verified QA/SFT corpus |
| **FineWeb-Edu** | General educational continued pretraining | 1.3T-token educational subset, educational-quality classifier | Broad education, not primarily worked exercises |
| **OpenThoughts-114k** | Reasoning SFT across math, science, code, puzzles | 114k examples with DeepSeek-R1 traces and correctness verification | Synthetic rationales; independently recheck a sample |
| **NuminaMath-CoT / TIR** | Large math SFT, competition-style problems | ~860k problem-solution pairs with CoT | Contains benchmarks; bad for clean GSM8K/MATH/AIME evals |
| **MathOdyssey** | Small, high-quality held-out evaluation / seed set | 387 problems, expert-generated, with detailed solutions | Too small for standalone SFT; use for eval |
| **Lila** | Broad math benchmark mixture | 140k+ questions from 23 tasks | Benchmark aggregation; provenance matters |
| **AMPS** | Volume for procedural math | 100k+ Khan Academy-style + millions of Mathematica-generated | Synthetic; repetitive |

## K-12 grade-stratified sources

| Dataset / source | Scope | Grade granularity | Why useful | Caveats |
|---|---|---|---|---|
| **AllenAI MathFish** | K-12 mathematics | Fine-grained via CCSS | 21,776 problems from Illustrative Math + Fishtank Learning; 13,065 train / 4,356 dev / 4,355 test | 17,968 images; decide text-only or multimodal |
| **Illustrative Mathematics tasks** | K-12 math tasks | Kindergarten through HS / CCSS | High pedagogical quality; searchable by grade | CC BY-NC-SA licensing for many items |
| **Open Up Resources / IM 6-8** | Middle-school math | Grades 6-8 / units and lessons | Full coherent curriculum; CC BY 4.0 | Must extract and atomize lessons |
| **EduAdapt** | K-12 science QA + MCQ | Bands: 1-2, 3-5, 6-8, 9-12 | 55,602 questions; CC BY 4.0 | Grade bands, not individual grades; synthetic/compiled |
| **OpenStax K-12** | HS and some K-12 | Course / subject level | Peer-reviewed, openly licensed | Must derive grade tags from TOC |

## Recommended stack

1. **K-5 math:** MathFish filtered by CCSS grade K-5, supplemented by licensed IM tasks
2. **Grades 6-8 math:** MathFish + OpenUp Resources/IM 6-8, keeping grade/standard metadata
3. **Grades 9-12 math:** MathFish high-school standards + OpenStax high-school math
4. **Science:** EduAdapt as structured QA layer + OpenStax explanatory layer
5. **Evaluation:** Hold out entire standards/lessons, not random rows

## Clean build order

1. Start with MathFish training partition, retain CCSS labels
2. Normalize labels into `grade`, `course_band`, `standard`, `domain`, `skill`
3. Split examples into text-only, image-required, and optionally image-described variants
4. Add EduAdapt science only after stratified audit
5. Add OpenStax sections as explanation-first training examples
6. Construct held-out tests by standard and source-unit
7. Audit per-grade distributions

## What to avoid

- **GSM8K** as K-12 foundation — "grade school" is not a reliable per-item grade label
- **MATH / NuminaMath / competition corpora** for core K-12 tutoring — difficulty skew toward contest math
- **Generated standards datasets** as learning content — template-generated, not educator-reviewed
- **Mixing public benchmark test sets into SFT** — destroys measurement integrity

## Clean build order

1. Start with MathFish's training partition and retain its CCSS labels.
2. Normalize labels into `grade`, `course_band`, `standard`, `domain`, and `skill`.
3. Split examples into text-only, image-required, and optionally image-described variants.
4. Add EduAdapt science only after stratified audit.
5. Add OpenStax sections as explanation-first training examples.
6. Construct held-out tests by standard and source-unit.
7. Audit per-grade distributions.

## See Also

- [[architecture-search-methodology]]
- [[cpu-training-throughput-optimization]]
- [[edu-datasets-comparison]]
