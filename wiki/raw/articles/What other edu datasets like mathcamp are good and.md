---
source_url: local ingest (no URL recorded)
ingested: 2026-09-22
sha256: 29caf776e4004c3dd99a684de10a4917d14e92d4b36f57045f0af80affcc1bf0
---
<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# What other edu datasets like mathcamp are good and clean?

If by “like MathCamp” you mean **clean, pedagogical problem/solution data for training or curating an LLM**, the best alternatives depend on whether you want broad educational pretraining text, tightly structured math SFT, or high-confidence evaluation data. I’d avoid treating any large web-derived corpus as “clean by default”—even the good ones need sampling, deduplication across your mixture, license review, and holdout-contamination checks.

## Best picks

| Dataset | Best use | Why it is comparatively clean | Main caution |
| :-- | :-- | :-- | :-- |
| **FineMath-4+** | Math continued pretraining; explanatory web math | The higher-quality 9.6B-token subset emphasizes detailed explanations and stepwise reasoning, preserving Markdown/LaTeX. It is a much more practical starting point than raw Common Crawl math. [^1_1] | Still web-derived; it is document-level math content, not a canonical verified QA/SFT corpus. |
| **FineWeb-Edu** | General educational continued pretraining | A 1.3T-token educational subset of FineWeb, selected using an educational-quality classifier; its construction also documents the extraction, filtering, and MinHash deduplication approach. [^1_2][^1_3] | Broad education rather than primarily worked exercises; use a much smaller quality-stratified slice for a startup-scale run. |
| **OpenThoughts-114k** | Reasoning SFT across math, science, code, and puzzles | Compact enough to inspect, with 114k examples whose DeepSeek-R1-generated traces were paired with correctness verification. Good when you want cross-domain reasoning behavior rather than only math. [^1_4] | Synthetic rationales can still teach stylistic artifacts; independently recheck a sample and retain answer-verification fields. |
| **NuminaMath-CoT / TIR** | Large math SFT, competition-style problems | Around 860k problem–solution pairs with chain-of-thought formatting; sources span high-school material through Olympiad problems. The TIR-oriented portion is useful if your stack supports Python/tool execution. [^1_5][^1_6] | It contains major public benchmarks and related sources, so it is **bad as a training set if you want clean GSM8K/MATH/AIME-style evals**. [^1_7] |
| **MathOdyssey** | Small, high-quality held-out evaluation / seed set | Only 387 problems, but expert-generated, with detailed solutions and metadata for difficulty, topic, and answer type. This is a good “quality over volume” dataset. [^1_8] | Too small for meaningful standalone SFT; use it for evaluation or as exemplars for a curation rubric. |
| **Lila** | Broad math benchmark mixture | More than 140k natural-language questions from 23 tasks gives much broader coverage than a single contest-math dataset. [^1_9] | A benchmark aggregation, so provenance and split hygiene matter; do not blindly train on all of it. |
| **AMPS** | Volume for procedural math | Includes over 100k Khan Academy-style problems plus millions of Mathematica-generated examples; useful for symbolic/procedural fluency. [^1_9] | Synthetic/generated material is less useful for natural-language tutoring quality and can become repetitive. |

## My practical shortlist

For a **high-signal, clean-ish training mixture**, I would start with:

1. **FineMath-4+** for mathematical explanatory language and notation.
2. **OpenThoughts-114k** for compact, inspectable multi-domain reasoning SFT.
3. **A selectively filtered NuminaMath subset** for contest-style solution behavior, excluding all items that overlap with your evaluation pool.
4. **Your own small gold set**—even 1k–10k carefully authored or manually accepted examples can have outsized value for response format, tool-use conventions, concise proofs, and error-correction behavior.
5. **MathOdyssey strictly held out** for a high-quality sanity check, rather than blending it into training.[^1_8]

That gives you a useful separation:

- **Pretraining/CPT:** FineWeb-Edu and FineMath-4+.
- **SFT:** OpenThoughts plus audited NuminaMath.
- **Evaluation:** MathOdyssey plus private holdouts that never appear in your SFT corpus.


## What “clean” should mean

For your use case, I’d score datasets on more than apparent answer correctness:

- **Provenance:** Can you identify the original source, creator, and license?
- **Formatting integrity:** Valid UTF-8, normalized LaTeX, no PDF/OCR debris, no broken answer extraction.
- **Pair validity:** One well-formed problem, a coherent solution, and an unambiguous final answer.
- **Verifiability:** Numeric/symbolic answers can be checked automatically; proof-like answers at least receive secondary review.
- **Deduplication:** Exact and near-duplicate removal both within the dataset and against every other component of the training mix.
- **Evaluation isolation:** No benchmark/test contamination, including paraphrases and source-family overlap.
- **Pedagogy:** The reasoning actually explains *why* each step follows, rather than emitting long generic “thinking” traces.

FineWeb-Edu is notable because it explicitly filters for educational value and applies large-scale deduplication; its card reports retaining documents scoring at least 3 on a 0–5 educational score, with a separate deduplicated version available through SmolLM-Corpus. FineMath similarly targets logical reasoning and clear step-by-step solutions rather than merely collecting math-related pages.[^1_1][^1_3]

## Recommended curation pipeline

Even for these datasets, I’d run a final local pipeline:

1. Parse to a canonical schema: `id`, `source`, `license`, `prompt`, `solution`, `final_answer`, `subject`, `difficulty`, `verification_status`.
2. Normalize Unicode, code fences, Markdown, and LaTeX; reject malformed or OCR-heavy samples.
3. MinHash/SimHash dedupe prompts and full prompt-solution pairs across the *whole mixture*, not per source.
4. Extract and verify final answers with SymPy, numeric tolerance tests, unit tests, or a second solver where feasible.
5. Filter out low-information verbose traces, answer leakage, “as an AI” artifacts, and accidental benchmark headers.
6. Manually audit stratified samples by source, difficulty, language, and length before committing compute.
7. Maintain a permanent, private evaluation set and block any source families that contaminate it.

A useful operational pattern is to keep **raw**, **normalized**, **verified**, and **training-ready** Parquet layers, plus a row-level `reject_reason` and source hash. That makes data regressions traceable when a fine-tune becomes unexpectedly verbose, benchmark-leaky, or brittle.

## Datasets I’d reserve for evaluation

Keep these out of the training mix unless you explicitly accept benchmark contamination:

- GSM8K, MATH, AIME/AMC-derived sets, and related contest benchmarks.
- MathOdyssey, because its small expert-authored set is unusually valuable as a clean diagnostic.[^1_8]
- Any test split or hidden/private leaderboard-derived item.
- Large NuminaMath portions when your reported metrics include common competition benchmarks, since its source composition overlaps broadly with public math evaluation sets.[^1_7]

For a locally trainable, high-quality initial corpus, **FineMath-4+ + OpenThoughts-114k + a benchmark-scrubbed NuminaMath subset** is probably the strongest baseline.

<span style="display:none">[^1_10][^1_11][^1_12][^1_13][^1_14][^1_15][^1_16][^1_17][^1_18][^1_19][^1_20][^1_21][^1_22][^1_23][^1_24][^1_25][^1_26][^1_27][^1_28][^1_29][^1_30]</span>

<div align="center">⁂</div>

[^1_1]: https://huggingface.co/datasets/HuggingFaceTB/finemath

[^1_2]: https://arxiv.org/html/2406.17557v1

[^1_3]: https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu

[^1_4]: https://huggingface.co/datasets/open-thoughts/OpenThoughts-114k

[^1_5]: https://huggingface.co/datasets/AI-MO/NuminaMath-CoT

[^1_6]: https://huggingface.co/collections/AI-MO/numinamath

[^1_7]: https://github.com/huggingface/evaluation-guidebook/blob/main/contents/automated-benchmarks/some-evaluation-datasets.md

[^1_8]: https://pmc.ncbi.nlm.nih.gov/articles/PMC12334620/

[^1_9]: https://github.com/amao0o0/awesome-AI-Math-Datasets

[^1_10]: https://www.cs.virginia.edu/~rmw7my/Courses/AgenticAISpring2026/datasets2025.html

[^1_11]: https://arxiv.org/html/2602.17314v1

[^1_12]: https://news.mit.edu/2026/mit-scientists-build-worlds-largest-collection-olympiad-level-math-problems-open-0424

[^1_13]: https://archive.ics.uci.edu/dataset/1031/dataset+for+assessing+mathematics+learning+in+higher+education

[^1_14]: https://huggingface.co/datasets/AI4Math/MathVista

[^1_15]: https://github.com/huggingface/open-r1/issues/24

[^1_16]: https://huggingface.co/collections/open-r1/reasoning-datasets

[^1_17]: https://huggingface.co/papers?q=MATH dataset

[^1_18]: https://huggingface.co/blog/codelion/scaling-pedagogical-pretraining-10-billion-tokens

[^1_19]: https://huggingface.co/blog/cfahlgren1/the-beginners-guide-to-cleaning-a-dataset

[^1_20]: https://www.marktechpost.com/2024/12/20/hugging-face-releases-finemath-the-ultimate-open-math-pre-training-dataset-with-50b-tokens/

[^1_21]: https://discuss.huggingface.co/t/updated-grade-school-math-from-openai-datasets/135338

[^1_22]: https://huggingface.co/spaces/HuggingFaceFW/blogpost-fineweb-v1

[^1_23]: https://huggingface.co/AI-MO/NuminaMath-72B-CoT

[^1_24]: https://huggingface.co/QuantFactory/NuminaMath-7B-CoT-GGUF

[^1_25]: https://www.modelscope.cn/datasets/HuggingFaceFW/fineweb-edu

[^1_26]: https://www.kaggle.com/competitions/ai-mathematical-olympiad-prize/discussion/519303?ref=mlcontests

[^1_27]: http://faculty.bicmr.pku.edu.cn/~dongbin/Publications/numina_dataset.pdf

[^1_28]: https://www.reddit.com/r/LocalLLaMA/comments/1e8kme3/numinamath_datasets_the_largest_collection_of_1m/

[^1_29]: https://thesalt.substack.com/p/fineweb-edu-how-to-make-a-very-high

[^1_30]: https://www.emergentmind.com/topics/fineweb-edu-dataset


---

# Need something grade stratified and/or limited to K-12

For **strict K–12 with grade-stratified metadata**, I’d shift away from generic math-reasoning sets and use curriculum- or standards-grounded sources. The best readily usable option is **MathFish** for math; for science, **EduAdapt** is useful but should be treated as a candidate corpus to audit rather than unquestioned gold data.[^2_1][^2_2]

## Best fits

| Dataset / source | Scope | Grade granularity | Why it is useful | Caveats |
| :-- | :-- | --: | :-- | :-- |
| **AllenAI MathFish** | K–12 mathematics | Fine-grained via Common Core standards | 21,776 math problems from **Illustrative Mathematics** and **Fishtank Learning**, with publisher-provided math-standard labels; 13,065 train, 4,356 dev, and 4,355 test items. It is the best public starting point for curriculum-aware K–12 math. [^2_1] | Many questions are multimodal—17,968 math images—so decide whether you support diagrams or filter to a text-only subset. Preserve official split boundaries. |
| **Illustrative Mathematics tasks** | K–12 math tasks, instruction, and assessment | Kindergarten through HS course bands / CCSS | High pedagogical quality; tasks are searchable by grade and aligned to standards. It is a strong source for worked-task generation and a curation rubric. [^2_3][^2_4] | Licensing is important: task materials are commonly described as CC BY-NC-SA, so do not assume commercial-training rights without checking the exact item/version. [^2_5] |
| **Open Up Resources / IM 6–8** | Middle-school math | Grades 6–8 / units and lessons | Full coherent curriculum material rather than isolated word problems; the referenced curriculum adaptation is CC BY 4.0, making it more straightforward for commercial use if the exact source/version carries that license. [^2_6] | You must build your own extraction pipeline and atomize lessons into examples. It is best for 6–8, not the full K–12 range. |
| **EduAdapt** | K–12 science QA + MCQ | Bands: 1–2, 3–5, 6–8, 9–12 | 55,602 topics/questions organized into 29 JSONL files, spanning biology, chemistry, physics, computer science, ecology, medicine, and—at upper grades—geography, geology, and metrology. It is CC BY 4.0. [^2_7][^2_2] | Grade **bands**, not individual grades. The examples suggest a synthetic/compiled corpus; sample heavily for factuality, age appropriateness, and question-quality consistency before SFT. |
| **OpenStax K–12** | HS and some K–12 curriculum content | Course / subject level, not per-question grade tags | Peer-reviewed, standards-aligned, openly licensed textbooks and curriculum in math, science, social studies, CTE, and more. Excellent for a clean explanatory textbook layer. [^2_8] | You must derive granular labels yourself from table of contents, sections, standards mapping, and readability. It is source material, not an already-normalized QA set. |
| **K12-KGraph** | Curriculum-aligned cross-subject training/evaluation | Curriculum graph, not necessarily US grade labels | Contains 7,335 training QA pairs—2,267 text-only and 5,068 multimodal—and a 23,640-question benchmark over multiple curriculum reasoning tasks. [^2_9] | It appears focused on a specific curriculum/subject configuration and has multimodal content. Verify licensing and inspect language/curriculum fit before mixing it with US K–12 materials. |

## Recommended stack

For a high-quality local corpus with a deliberate grade curriculum, I would use:

1. **K–5 math:** MathFish filtered by CCSS grade `K` through `5`, supplemented by explicitly licensed Illustrative Mathematics tasks only after license verification.
2. **Grades 6–8 math:** MathFish plus Open Up Resources/IM 6–8 material, keeping grade, unit, lesson, and CCSS identifiers attached.
3. **Grades 9–12 math:** MathFish high-school standards, then OpenStax high-school math and science text broken into bounded instructional chunks.
4. **Science:** EduAdapt as a structured QA/MCQ layer, but combine it with an OpenStax explanatory layer so the model learns both concise answers and coherent teaching prose.[^2_2][^2_8]
5. **Evaluation:** Hold out entire standards, lessons, or source units—not random rows. Random splits leak near-duplicate questions and make a curriculum model look better than it is.

For your likely goal—pedagogical SFT or staged continued pretraining—I would not use grade bands as just prompt text. Put grade and standards into explicit metadata and train/control on them.

```json
{
  "source": "mathfish",
  "subject": "mathematics",
  "grade": "6",
  "standard": "6.RP.A.3",
  "domain": "Ratios and Proportional Relationships",
  "modality": "text",
  "skill": "Solve unit-rate word problems",
  "difficulty": "on_grade_level",
  "prompt": "A recipe uses 3 cups of flour for 8 servings ...",
  "solution": "First find the flour per serving ...",
  "final_answer": "..."
}
```

At inference, you can then condition on a compact, reliable control header such as:

```text
<grade_6><subject_math><ccss_6.RP.A.3><explain_briefly>
```

Only add such tokens if you will apply them consistently during training. Otherwise, normal structured system/context fields are simpler and less likely to become brittle.

## Grade labels vs standards

Use **both**, but treat standards as authoritative:

- A **grade tag** controls vocabulary, expected prerequisite knowledge, reading load, depth, and explanation style.
- A **standard identifier** controls the actual concept or skill.
- A **prerequisite graph** defines the correct progression. For example, a sixth-grade ratio task should connect to prior fraction and multiplication/division skills rather than being ordered solely by a crude difficulty score.

MathFish’s advantage is that it has standards labels tied to the Common Core taxonomy, which is far more actionable than a generic “elementary” label.[^2_1]

## What I would avoid

- **GSM8K** as the foundation for K–12 stratification. It contains 8.5K high-quality grade-school word problems, but “grade school” is not a reliable per-item grade label or full curriculum map. It is better retained as an external benchmark or optional diagnostic set.[^2_10]
- **MATH / NuminaMath / competition corpora** for core K–12 tutoring data. Their difficulty distribution and style skew substantially toward contest/advanced secondary mathematics, not normal instructional progression.
- **Generated standards datasets as learning content.** For example, `robworks-software/k12-standards-instruction-tasks` includes individual grade metadata and 2,489 records, but the card explicitly says it is template-generated, not educator-written/reviewed, and not official standard text. It may be useful as a formatting/control-data supplement, but not as the intellectual core of training.[^2_11]
- **Mixing public benchmark test sets into SFT.** This destroys your ability to measure whether the model actually learned grade-level reasoning.


## A clean build order

1. Start with MathFish’s training partition and retain its CCSS labels.
2. Normalize labels into `grade`, `course_band`, `standard`, `domain`, and `skill`.
3. Split examples into text-only, image-required, and optionally image-described variants—do not silently train a text model on questions requiring diagrams.
4. Add a grade-aware science corpus from EduAdapt only after a stratified audit: 50–100 samples per grade band × subject × QA/MCQ format.
5. Add openly licensed OpenStax sections as explanation-first training examples, mapped to grade/course and standards where possible.
6. Construct held-out tests by standard and source-unit; e.g., train on some `6.RP.A.*` materials but hold out complete tasks or an entire publisher source—not shuffled sibling questions.
7. Audit per-grade distributions so grades 1–5 do not get overwhelmed by 9–12 web content just because the latter has longer texts.

If you need a **single immediate download**, use **MathFish for K–12 math** and **EduAdapt for stratified K–12 science**; then treat OpenStax and IM/OER material as the higher-authority source layer from which to build your own audited curriculum corpus.

<span style="display:none">[^2_12][^2_13][^2_14][^2_15][^2_16][^2_17][^2_18][^2_19][^2_20][^2_21][^2_22][^2_23][^2_24][^2_25][^2_26][^2_27][^2_28][^2_29][^2_30][^2_31][^2_32][^2_33][^2_34][^2_35][^2_36][^2_37][^2_38][^2_39][^2_40][^2_41][^2_42][^2_43][^2_44][^2_45][^2_46][^2_47][^2_48][^2_49][^2_50][^2_51][^2_52][^2_53][^2_54][^2_55][^2_56][^2_57][^2_58][^2_59][^2_60][^2_61][^2_62][^2_63][^2_64][^2_65][^2_66][^2_67]</span>

<div align="center">⁂</div>

[^2_1]: https://huggingface.co/datasets/allenai/mathfish

[^2_2]: https://huggingface.co/datasets/notefill/eduadapt

[^2_3]: https://tasks.illustrativemathematics.org/

[^2_4]: https://tasks.illustrativemathematics.org/content-standards/5/OA/B/3/tasks

[^2_5]: https://oercommons.org/courseware/lesson/77977/overview

[^2_6]: https://forefront.education/illustrative-mathematics-data/

[^2_7]: https://huggingface.co/datasets/notefill/eduadapt/blame/main/README.md

[^2_8]: https://openstax.org/k12

[^2_9]: https://arxiv.org/html/2605.09635v3

[^2_10]: https://www.kaggle.com/datasets/johnsonhk88/gsm8k-grade-school-math-8k-dataset-for-llm

[^2_11]: https://huggingface.co/datasets/robworks-software/k12-standards-instruction-tasks

[^2_12]: https://hdsr.mitpress.mit.edu/pub/89bpbwa6

[^2_13]: https://nces.ed.gov/nationsreportcard/blog/dataset_mathematics.aspx

[^2_14]: https://www.sciencedirect.com/science/article/pii/S0950705125022890

[^2_15]: https://huggingface.co/datasets/notefill/eduadapt/commit/8bb3c561c00f9c478bfaef466e32b3f7d30ebe46

[^2_16]: https://huggingface.co/datasets/HuggingFaceH4/MATH-500

[^2_17]: https://huggingface.co/datasets/notefill/eduadapt/blob/main/README.md

[^2_18]: https://huggingface.co/datasets?other=k12\&p=0\&sort=trending

[^2_19]: https://huggingface.co/datasets/GenAIJake/k12aifriend

[^2_20]: https://huggingface.co/datasets/lmms-lab-encoder/k12

[^2_21]: https://github.com/haolpku/K12-KGraph

[^2_22]: https://openstax.org/

[^2_23]: https://illustrativemathematics.org/math-curriculum/6-8-math/

[^2_24]: https://illustrativemathematics.org/math-curriculum/

[^2_25]: https://openstax.org/k12/cte

[^2_26]: https://huggingface.co/learnk-12math/datasets

[^2_27]: https://huggingface.co/datasets/robworks-software/k12-mathematics-standards-expanded/tree/main

[^2_28]: https://illustrativemathematics.blog/2019/01/25/realizing-the-promise-of-open-resources/

[^2_29]: interests.ai.literature_and_publications

[^2_30]: programming.machine_learning

[^2_31]: tools.llamacpp.model_selection.orchestrator_subagent_strategy

[^2_32]: interests.color_theory

[^2_33]: interests.signal_processing.waveform_deep_learning

[^2_34]: projects.tokenomics_change

[^2_35]: work.startup_acceleration

[^2_36]: programming.ai_benchmarking.model_selection

[^2_37]: work.startup_central.pricing

[^2_38]: preferences.personal_style

[^2_39]: projects.ai_workloads.concurrent_robotics_models

[^2_40]: projects.gpu_container.environmental_requirements

[^2_41]: projects.gpu_container.integration_constraints

[^2_42]: projects.gpu_container.rack_classes

[^2_43]: tools.cad.autodesk_fusion_mcp

[^2_44]: tools.virtualization.ubuntu_host

[^2_45]: tools.virtualization.vagrant

[^2_46]: materials.composites.armor_materials

[^2_47]: preferences.software.open_source

[^2_48]: tools.virtualization.hermes_desktop_vm

[^2_49]: https://www.perplexity.ai/search/024c790c-2684-40bd-9629-63913cb0a14e

[^2_50]: https://www.perplexity.ai/search/df36cb10-8dc2-4366-a22e-764f6cc2e4d7

[^2_51]: https://www.perplexity.ai/search/1d44ccb7-c46f-467b-961a-73460c8f6cf1

[^2_52]: https://www.perplexity.ai/search/d6d15828-1392-43b6-93c5-ce63103420fe

[^2_53]: https://www.perplexity.ai/search/ec8d6662-7419-4231-9855-dc586ae81bd0

[^2_54]: https://www.perplexity.ai/search/67091c26-cba8-4e2d-89e6-4550e9e1a395

[^2_55]: https://www.perplexity.ai/search/acdb962d-63c9-43c0-be77-f989f17c85ee

[^2_56]: https://www.perplexity.ai/search/05043e3a-d178-4787-b6f3-6d9e7e79cdba

[^2_57]: https://www.perplexity.ai/search/ac30aad7-a8d1-4719-86df-98ab2fbe47b7

[^2_58]: https://www.perplexity.ai/search/06954378-1fa0-453a-b303-9001d7bc22a6

[^2_59]: https://www.perplexity.ai/search/cbaf9f5d-2154-478e-82d8-25b8d565a47d

[^2_60]: https://www.perplexity.ai/search/d80d783c-1460-4b05-9ce8-dab898a5e297

[^2_61]: https://www.perplexity.ai/search/6fee6423-9faf-41e6-b3fb-326b639e9185

[^2_62]: https://www.perplexity.ai/search/7865f84c-1a0d-4344-91dd-7782658ff93f

[^2_63]: https://www.perplexity.ai/search/be8f949a-30fe-4487-b421-bccf34b92799

[^2_64]: https://www.perplexity.ai/search/5a8f27bf-b692-4965-bdab-f5f28a0e3609

[^2_65]: https://www.perplexity.ai/search/80a31111-c801-40f2-aeee-73331c0c4ed4

[^2_66]: https://www.perplexity.ai/search/abd0caaf-0388-4894-b99f-05fe57685485

[^2_67]: https://www.perplexity.ai/search/ebb0d7b2-44d7-4f10-886d-b87c1e2f9212


## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
