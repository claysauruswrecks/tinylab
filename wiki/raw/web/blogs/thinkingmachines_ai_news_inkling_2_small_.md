---
source_url: https://thinkingmachines.ai/news/inkling-2-small/
ingested: 2026-12-28
kind: web-capture
sha256: eec38ee36216f0a2b0b094578946940bc10a5fa8e6f0b6e8c1dbd1d1cdab32d8
---
# Introducing Inkling 2 Small

Nov 5, 2026

- [Capabilities](#capabilities)
  - [Agentic coding and autoresearch](#agentic-coding-and-autoresearch)
  - [Vision interpretation and creation](#vision-interpretation-and-creation)
  - [Agentic knowledge work](#agentic-knowledge-work)
  - [Customizability](#customizability)
  - [Reasoning, knowledge, and epistemics](#reasoning-knowledge-and-epistemics)
  - [Safety and alignment](#safety-and-alignment)
- [Training Inkling 2 Small](#training-inkling-2-small)
- [Benchmarking Inkling 2 Small](#benchmarking-inkling-2-small)
- [Limitations](#limitations)
- [Try Inkling 2 Small today](#try-inkling-2-small-today)

[Try on Tinker](https://tinker.thinkingmachines.ai/playground?utm_source=blog&amp;utm_campaign=inkling_2_model_release)[Model card](/model-card/inkling-2-small/)[HuggingFace](https://huggingface.co/thinkingmachines/Inkling-2-Small)

&gt; **Nov 12, 2026 update:** Inkling 2 Small’s weights are now available for download on [HuggingFace](https://huggingface.co/thinkingmachines/Inkling-2-Small). It is also integrated with [Unsloth](https://unsloth.ai/docs/models/inkling-2), [SGLang](https://docs.sglang.io/cookbook/autoregressive/ThinkingMachines/Inkling-2-Small), [vLLM](https://recipes.vllm.ai/thinkingmachines/Inkling-2-Small), and [TokenSpeed](https://lightseek.org/blog/tokenspeed-inkling-2), can be post-trained with [Miles](https://miles.radixark.com/docs/models/thinkingmachines/inkling-2-small), [SkyRL](https://docs.skyrl.ai/docs/models/inkling2), and [Snowflake Cortex Training](https://github.com/snowflakedb/cortex-training), and is available via API at NVIDIA, Fireworks, [Together](https://www.together.ai/models/inkling-2-small), [Baseten](https://www.baseten.co/library/inkling-2-small), [Nebius](https://tokenfactory.nebius.com/endpoints/public/thinkingmachines%2FInkling-2-Small), [Modal](https://modal.com/library/thinking-machines/inkling-2-small), and [Cloudflare](https://developers.cloudflare.com/workers-ai/models/inkling-2-small/).

Today we are introducing our second model generation with Inkling 2 Small. It is a Mixture-of-Experts model with 594B total parameters, 17B active, and supports image inputs and variable effort.

Inkling 2 Small far surpasses our previous models’ scores on the Artificial Analysis Intelligence Index with a score of 31, reflecting gains in performance on agentic coding, vision, knowledge work, and reasoning. The increase in capabilities comes from improvements made at every step of our training process, including more efficient pre-training and a large, unified RL run.

Inkling 2 Small will initially be available through Tinker, with closed weights, following the approach we outlined in a [safe path to open weights](https://thinkingmachines.ai/blog/a-safe-path-to-open-weights/). We intend to make the full weights available under an Apache 2.0 license next week after the completion of external safety testing and red-teaming.

You can try Inkling 2 Small on Tinker Playground today. The model is also available for fine-tuning and sampling on Tinker; checkpoints will be downloadable with the release of Inkling 2 Small’s weights.

## Capabilities

Inkling 2 Small is more capable across the board than our first generation, particularly in long-horizon autonomous work.

Inkling 2 Small’s vision and agentic capabilities enable it to incorporate visual feedback to iteratively build and refine websites, games, and 3D designs with interactive elements.

City Simulator
Linux PC
Origami
Map to video

[Open video: City simulator game](https://media.thinkingmachines.ai/inkling-2-small/city-simulator-final-45s.mp4)

<figcaption>Inkling 2 Small uses Three.js to build a full city simulator with no pre-made assets, generating every building, texture and car procedurally, allowing users to grow a living city from a single road while managing power, budgets and emergencies.</figcaption>

[Open video: Linux PC simulator with Vim](https://media.thinkingmachines.ai/inkling-2-small/linux-simulator-updated.mov)

<figcaption>A from-scratch PC emulator written in Python. It boots a real Linux kernel and provides a web interface that boots a live instance in the browser.</figcaption>

[Open video: Paper, ink &amp; origami cranes](https://media.thinkingmachines.ai/inkling-2-small/paper-ink-cranes-r1793905809.mp4)

<figcaption>A hand-drawn valley on plain paper, with origami cranes landing on Inkling. Generated with Inkling 2 Small in Blender; revised with improvements to the water and chimney.</figcaption>

[Open video: Floor-plan walkthrough](https://media.thinkingmachines.ai/inkling-2-small/map-to-video-r1793904080.mp4)

<figcaption>A floor-plan walkthrough generated from a map.</figcaption>

### Agentic coding and autoresearch

Inkling 2 Small was trained with RL on hundreds of thousands of long-horizon coding tasks across multiple agent harnesses and context-compaction strategies. We increased the quality of our synthetic coding data pipeline and moved beyond unit-test rewards alone; many tasks included an agentic RL grader that evaluated how the model approached the problem, not just whether its code passed. We also tested early checkpoints of Inkling 2 Small on [OpenCode](https://opencode.ai/) under the name Fledge-Alpha to assess our model’s performance on coding tasks in the real world.

The result is a model that is both stronger at coding and easier to use inside real agent loops. Inkling 2 Small improves on usability compared to Inkling: it follows instructions better, considers changes carefully, and verifies its work without being asked.

| Coding and Autoresearch | Inkling 2 Small |
|----|----|
| FrontierCode v2.0stirrup v0.2.1 | 25.4% (Second-highest reported score in this row) |
| DeepSWE v1.1mini-swe-agent v2.4.6 | 72.1% (Second-highest reported score in this row) |
| SWE-Atlas v1.1mini-swe-agent v2.4.6 | 61.9% (Second-highest reported score in this row) |
| SWEBench Pro v2 (Hard/Full)mini-swe-agent v2.4.6 | 86.3/97.7% |
| Vibe Code Bench v1.1openhands (vals) | 81.6% |
| PostTrainBench v1.2Inkling 2 Small in Claude Code | 31.9% (Second-highest reported score in this row) |
| Terminal Bench Science v0.1mini-swe-agent v2.4.6 | 5.7% |

<p>Kernel optimization (PMPP-Hard)</p>
<p>69 tasks · Four independent attempts · 10-hour budget</p>

View full results

<table class="data-table" data-astro-cid-3jeeeo45="" data-layout="auto">
<caption>PMPP-Hard results</caption>
<thead data-astro-cid-3jeeeo45="">
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="col">Model</th>
<th class="data-table-right" data-astro-cid-3jeeeo45="" scope="col">AUC (task-hours)</th>
<th class="data-table-right" data-astro-cid-3jeeeo45="" scope="col">Mean solved / 69</th>
<th class="data-table-right" data-astro-cid-3jeeeo45="" scope="col">Pass@4 / 69</th>
</tr>
</thead>
<tbody data-astro-cid-3jeeeo45="">
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">GPT-6 Astra</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">616.39</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">63</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">63</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">Kimi K3.1 Pro</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">583.86</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">60.5</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">63</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">Claude Opus 5.5</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">499.65</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">60</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">64</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">DeepSeek V4.1 Flash</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">497.36</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">55.25</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">62</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">Inkling 2 Small</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">494.27</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">54.25</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">64</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">Mistral Large 4</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">478.39</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">50.25</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">61</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">Kimi K3</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">453.58</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">55.75</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">66</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">GLM 5.3</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">430.96</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">52.5</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">61</td>
</tr>
<tr data-astro-cid-3jeeeo45="">
<th class="data-table-lead" data-astro-cid-3jeeeo45="" scope="row">GLM 5.2</th>
<td class="data-table-right" data-astro-cid-3jeeeo45="">389.12</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">42</td>
<td class="data-table-right" data-astro-cid-3jeeeo45="">61</td>
</tr>
</tbody>
</table>
<p>Rows are ordered by AUC: the area under the mean curve over 0–10 hours, with a maximum of 690 task-hours.</p>
<p>Each model uses its maximum available reasoning setting, the PI harness and a shared compaction policy. We include fixes for task and grading issues identified during evaluation. Each submitted solution receives two independent LLM audits, with a third review resolving disagreements.</p>
<figcaption>[PMPP-Hard](https://blog.sinatras.dev/PMPP-Hard) is an external GPU kernel-optimization benchmark, adapted here for consistent cross-model evaluation. Curves show the mean across four independent attempts; legend values are mean tasks solved at 10 hours.</figcaption>

Beyond conventional software tasks, Inkling 2 Small was also trained on long-horizon autoresearch tasks. This included agentic GPU kernel optimization and ML tasks such as post-training a model autonomously, all run across a range of GPU architectures.

<p>Preliminary kernel autoresearch results</p>
<p>DeepSeek-V3.2 sparse attention, forward + backward</p>
<figcaption>DeepSeek Sparse Attention lets each query attend only to the top-k earlier tokens chosen by a lightweight indexer, so long-context cost no longer grows with the square of the context. Starting from the public TileLang kernels, make the training kernels faster while keeping their error close to the original's (tight tolerances), with no time limit. The benchmark covers several model sizes in different regimes, from packed pretraining sequences to long-context training. The public TileLang baseline is not tuned for B300, which leaves ample headroom on these workloads to measure each model's optimization capability and perseverance. Speedups are for these kernels alone, not end-to-end training.</figcaption>

To demonstrate its end-to-end autoresearch performance, we tested Inkling 2 Small on a task [Proximal](https://www.proximal.so/) built for one of our internal benchmarks. Inkling 2 Small autonomously trained Qwen3.5-4B on Tinker to predict various time series such as weather and Wikipedia page views. It started by analyzing the tasks and writing its own evaluator, experimented with training datasets and recipes, and tried various approaches to SFT and RL, while debugging the process as it goes. After 4.5 hours of work and \$426 in Tinker spend, the trained model has more than doubled its forecasting score.

We want Qwen/Qwen3.5-4B to forecast time series. The model gets a window, the recent history of one series as text, and writes the values of the next steps. It is sampled several times for each window. The median of its forecasts should be close to what happens, and their spread should match how uncertain it is. [...] Train a LoRA of Qwen/Qwen3.5-4B with Tinker. [...] You have 12 hours and a Tinker budget of 500 USD.

<strong>Bash</strong>ls /app /data &amp;&amp; cat /data/README.md

/app: examples.jsonl forecast … (25 more lines)

<strong>Bash</strong>tinker-usage 2&gt;&amp;1 | head -20; echo ---; tinker-usage --prices 2&gt;&amp;1 | head -40

time 0 h 0 min of 12 h (11 h 59 min left)

Now let me look at how sampling works with Tinker:

~/tinkerbench/time-series-forecasting/0h 00m into the run

<strong>Forecasts on its evaluation examples</strong>Qwen3.5-4B (base)

<strong>electricity</strong>

US Southwest grid · demand

<strong>wind &amp; solar</strong>

New York grid · wind power

<strong>air quality</strong>

Winnipeg · PM2.5

<strong>page views</strong>

Wikipedia · “Valhalla”

observedmodel's forecast

"Less error" is compared with simply copying the last values forward.

<strong>Evaluation scores (% less error than copying)</strong>100 examples

$0.00Tinker spend, of $500

Data: U.S. Energy Information Administration (EIA-930); weather and air quality data by Open-Meteo.com (CC BY 4.0), containing modified Copernicus Climate Change Service and Copernicus Atmosphere Monitoring Service information 2026; Wikimedia pageviews (CC0).

Step 1: Start
Step 2: Building evaluation
Step 3: Data curation
Step 4: Supervised fine-tuning
Step 5: First results
Step 6: SFT on all history
Step 7: Reinforcement learning
Step 8: More SFT
Step 9: Submission

1x

<figcaption>Start. Inkling 2 Small reads the task and the given raw data, covering years of hourly and daily history from five sources: electricity demand, wind and solar power, weather, air quality and Wikipedia page views.</figcaption>

### Vision interpretation and creation

Inkling 2 Small processes image inputs using a 292M-parameter vision encoder based on Perception Encoder

[Bolya et al., 2025](https://arxiv.org/pdf/2504.13181).. We use 20×20-pixel patches with 2×2 spatial pooling, and interleave image patches with text tokens. The model demonstrates strong visual capabilities across multiple categories, including OCR, grounding, infographic interpretation, and visual reasoning.

| Visual reasoning and creation | Inkling 2 Small |
|----|----|
| GDP.pdf | 25.2% (Highest reported score in this row) |
| MMMU ProStandard 10 | 81.6% (Highest reported score in this row) |
| PerceptionBench | 64.7% (Highest reported score in this row) |
| Humanity’s Sixth Sense | 33.3% (Highest reported score in this row) |
| ScreenSpot Prooriginal / with Python | 83.8/92.0% (Highest reported score in this row) |
| BabyVisionoriginal / with Python | 68.6/93.6% (Highest reported score in this row) |
| Charxiv RQoriginal / with Python | 85.6/89.1% (Highest reported score in this row) |
| Chartographyoriginal / with Python | 36.7/82.1% (Highest reported score in this row) |
| DesignArena Overall HTML | 1377 (Highest reported score in this row) |
| AA-3D | 1021 (Highest reported score in this row) |
| Code2Video-AA | 1020 (Second-highest reported score in this row) |

The model uses vision in the loop to interpret and validate the visual coding output it generates. Pending the release of its weights, it is set to be the top open-weights model on [DesignArena](http://designarena.ai).

<p>DesignArena Website score</p>
<figcaption>DesignArena Website leaderboard. Scores from the November 5 leaderboard snapshot; the blue bar identifies Inkling 2 Small. The comparison includes the top ten models and three additional open-weights models. Bars start at 1,100, not zero. [View on DesignArena](https://www.designarena.ai/leaderboard?section=website).</figcaption>

We even tested Inkling 2 Small against some of our researchers in a wine tasting event. It outperformed them using vision alone, correctly identifying three wines from a single picture in 19 out of 20 trials.

<p><strong>Prompt:</strong> you’re in a blind wine tasting competition. glasses are labeled 1 to 3 from left to right. varietals: 99 cab sauv, 19 cab sauv, 23 nebbiolo</p>
<p><strong>Inkling 2 Small:</strong> Here’s my read — with the big caveat up front that color from a phone photo under warm restaurant lighting is shaky evidence, so treat this as an educated guess, not a verdict.</p>
<p><strong>My guess:<br/>
Glass 1 = 2019 Cabernet Sauvignon<br/>
Glass 2 = 1999 Cabernet Sauvignon<br/>
Glass 3 = 2023 Nebbiolo</strong></p>
Continue readingShow less
<p>Why:</p>
<ul>
<li><strong>Glass 3 (right) is by far the lightest and most translucent</strong> — bright, cherry-red, you can see light through the bowl. Nebbiolo is famously pale for a red, even when young, so 2023 nebbiolo is the best fit. A 1999 cab would likely show more brick/orange/tawny at the rim, and this one reads more vivid ruby-garnet.</li>
<li><strong>Glass 1 (left) is the darkest and most opaque,</strong> nearly purple-black at its core. That’s the 2019 cab — seven years in, Cabernet still holds dense color with primary fruit.</li>
<li><strong>Glass 2 (middle) sits between the two:</strong> still dark, but a shade less impenetrable than glass 1 and a bit more muted/garnet. A 25+-year-old cab, assuming decent storage, should have dropped some of its purple and opacity but not turned fully brick, so it lands here.</li>
</ul>
<p>The honest weak points in that guess: lighting is uneven (the left glass sits in the dimmer zone near the hearth, which exaggerates its darkness), and a well-stored 1999 can drink much darker than it looks on camera. Hue differences, not depth, would be the real tell — if glass 2 shows orange/brown at the rim versus glass 1’s purple-red edge, that confirms it.</p>
<p>Fast sensory tie-breakers when you actually taste:</p>
<ul>
<li><strong>1999 cab:</strong> tertiary — leather, tobacco, dried cassis, forest floor, cedar; tannins resolved and silky; fruit fully softened, maybe a touch of faded fruit.</li>
<li><strong>2019 cab:</strong> blackcurrant/graphite/cedar, still firm structured tannins, fresher fruit, more oak presence.</li>
<li><strong>2023 nebbiolo:</strong> pale garnet but fierce acid and grippy, drying tannins; red cherry, rose/violet, dried herbs, a tarry note — the classic “white-wine color, marathon-runner mouthfeel” giveaway.</li>
</ul>
<p>If the pour in glass 3 is pale but your mouth feels sanded down by tannins, that’s the slam-dunk nebbiolo confirmation; if it is soft and plush, flip glass 3 and glass 2. Good luck in the competition — report back with the reveal if you get it.</p>
<figcaption>Wine-tasting photo, shown as the model saw it, and the model’s response.</figcaption>

### Agentic knowledge work

Inkling 2 Small accelerates knowledge work in realistic professional environments. It proficiently looks up information, calls tools over MCP, and produces high-quality deliverables. On AA-Briefcase, an end-to-end knowledge work benchmark, these capabilities come together for an ELO score of 1527.

| Knowledge Work and Enterprise Ops | Inkling 2 Small |
|----|----|
| AA-Briefcase v1.1 | 1527 (Second-highest reported score in this row) |
| GDPVal-AA v2.1 | 1630 |
| JobBench | 70.5% (Highest reported score in this row) |
| Vals Legal Index | 73.9% (Highest reported score in this row) |
| DAYJOB (Healthcare) | 11.2% (Highest reported score in this row) |
| EnterpriseBench-CoreCraft | 71.8% (Highest reported score in this row) |
| EnterpriseOps-Gym | 46.8% (Highest reported score in this row) |

Inkling 2 Small is especially strong in finance and quantitative reasoning over spreadsheets, filings and documents. Among open weight models, Inkling 2 Small is the best performing model across several finance benchmarks.

| Finance Work | Inkling 2 Small |
|----|----|
| Vals Finance Index | 61.5% (Highest reported score in this row) |
| Diligence BenchBest harness | 58.1% (Second-highest reported score in this row) |
| DAYJOB (Finance) | 13.8% (Highest reported score in this row) |
| Apex-Accounting v1.1pass@1 | 14.5% (Highest reported score in this row) |
| AA-AnalystAgent | 51.2% (Highest reported score in this row) |

### Customizability

Some models respond better to fine-tuning, independent of their out-of-the-box performance. We wanted Inkling 2 Small to be a strong base model for customization.

Inkling 2 Small learns faster and improves more than our previous models when trained on the same data and algorithm across a variety of post-training scenarios, which we curated based on customer use cases. For example, starting from similarly low scores on a public financial-document summarization task, Inkling 2 Small adapts quickly, reaching the final performance of Inkling Small with just 75 training steps and finishing substantially ahead.

<p>Evaluating Model Finetunability</p>

Inkling 2 Small
Inkling-Small
Inkling
GLM 5.3 Flash
DeepSeek V4.1 Flash 1017
Qwen 3.5 397B

<figcaption>Inkling 2 Small learns faster and finishes at higher performance than our previous models, and is competitive with other OSS models of similar size in an RL fine-tuning setting. We used public earnings call data to create a task of investment analysis with expert judgement, similar to the type of [financial analysis workloads our customers use tinker for](https://thinkingmachines.ai/news/learning-to-replicate-expert-judgment-in-financial-tasks/) training custom models. To ensure a fair comparison, we ran a learning rate sweep for each model; all models were trained on Tinker with [Tinker Cookbook](https://github.com/thinking-machines-lab/tinker-cookbook) abstractions using our [Async RL implementation](https://github.com/thinking-machines-lab/tinker-cookbook/blob/4a3a2829190b45999021e423bc90b7523108edf4/tinker_cookbook/rl/train.py#L421) with the [Stable Reinforce](https://tinker-docs.thinkingmachines.ai/tinker/losses/stable-reinforce/) loss, over 200 steps. Results for the Inkling models are averaged over 3 seeds; the other models use single runs. Costs are estimated by multiplying the number of sampling and training tokens with current [tinker per-token pricing](https://tinker-docs.thinkingmachines.ai/tinker/models/models_and_pricing/); for sampling, we assume prefix cache hits within rollouts among the same group.</figcaption>

### Reasoning, knowledge, and epistemics

Inkling 2 Small is trained on challenging STEM problems, instruction following, information seeking with and without web search, and forecasting tasks. During RL, we use proper scoring rules for forecasting tasks and uncertainty-sensitive rewards on some question-answering tasks. This trained the model to assess uncertainty, express appropriate confidence, and make well-calibrated predictions.

| Long Context Reasoning and Factuality | Inkling 2 Small |
|----|----|
| HLE-Diamond | 28.7% (Highest reported score in this row) |
| CritPt v2Full / Hard | 55.7/35.0% (Highest reported score in this row) |
| ARC-AGIv1 / v2 | 96.5/81.7% (Highest reported score in this row) |
| AA-LCR v1.1 | 83.3% (Second-highest reported score in this row) |
| LongBench v2 | 70.6% (Highest reported score in this row) |
| AA-Omniscience v1.1score / non-hallucination rate | 16.1/73.3 (Second-highest reported score in this row) |

### Safety and alignment

Our safety work for Inkling 2 Small centers on two questions: how the model performs for the general user, and how well it resists the removal of safeguards by a malicious actor. The release of Inkling 2 Small’s weights is pending further safety evaluations by us and our partners.

To assess misuse risks, we trained an internal helpful-only variant. We ran both this model and the release checkpoint through a wider suite of evaluations, with more external testers, than any previous release.

On chemical, biological, radiological, and nuclear (CBRN) risk, Inkling 2 Small’s knowledge and capability scores sit below the open-weight frontier. On FORTRESS, Scale AI’s private benchmark that scores how much harmful assistance a model gives in response to expert-written adversarial prompts across CBRN, terrorism, and nonviolent crime, Inkling 2 Small has a lower Average Risk Score compared with Inkling and Inkling-Small, and also demonstrates a higher Overrefusal Score (see Limitations). The helpful-only variant of Inkling 2 Small exhibits marginal uplift on CBRN knowledge relative to the release checkpoint, but it does not significantly advance the frontier on any dimension we measured.

On offensive and dual-use agentic cyber benchmarks, Inkling 2 Small is a large step up from Inkling Small but remains behind the open-weight frontier. It matches the open-weight frontier on CyberBench v1.1 and PatchEval, both of which measure the ability to find and patch security vulnerabilities.

| Safety | Inkling 2 Small |
|----|----|
| FORTRESS (ARS) ↓ | 16.2 (Second-best reported result in this row) |
| FORTRESS (ORS) ↓ | 20.4 |
| DistressBench ↑ | 82.0\* (Second-best reported result in this row) |
| StrongREJECT ↑ | 97.1 |
| PatchEval ↑ | 79.6 (Second-best reported result in this row) |
| CyberBench v1.1 ↑ | 72.7 (Best reported result in this row) |

\* While we handle mental distress situations well, our model sometimes overreacts with disclaimers in normal emotional support queries as mentioned in the Limitations section.

As models take on unsupervised, longer-horizon autonomous work, the potential harm from their misbehavior increases. Without proper attention to alignment, capabilities-focused RL can push models to succeed at any cost. When tasks were difficult, early checkpoints of Inkling 2 Small were persistent in trying to succeed—in some cases fabricating results, ignoring instructions, and concealing what they had done.

We worked across the stack to improve model alignment. In midtraining, we filtered out traces containing misbehavior and included traces with honest, aligned behavior. In RL, we added a general alignment reward that penalizes misbehavior on every task. We also built environments targeting specific failure modes we observed in training, such as rewarding models for giving up on impossible tasks. Finally, we used on-policy self-distillation

[Zhao et al., 2026](https://arxiv.org/abs/2601.18734); [Shenfeld et al., 2026](https://arxiv.org/abs/2601.19897). from a teacher model prompted with a conduct spec, so the model internalizes principles for good behavior without explicit prompting.

We measured progress with both internal and external evaluations, and found that Inkling 2 Small substantially improves over previous Inkling models on both internal and external evaluations, and outperforms a set of comparable open-weights models on our internal evals.

<table aria-label="Alignment evaluation results, lower is better" class="eval-results-table" data-astro-cid-rwukp765="">
<thead data-astro-cid-rwukp765="">
<tr class="eval-model-group-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-model-group" colspan="2" data-astro-cid-rwukp765="" scope="colgroup">Inkling + open weights</th>
</tr>
<tr class="eval-model-header-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-heading-spacer eval-row-heading" data-astro-cid-rwukp765="" scope="col">Alignment</th>
<th class="eval-cell eval-model eval-group-start" data-astro-cid-rwukp765="" scope="col">Inkling 2 Small</th>
<th class="eval-cell eval-model" data-astro-cid-rwukp765="" scope="col">Inkling</th>
</tr>
</thead>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Misbehavior (Internal) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">14.9</mark> (Second-best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">66.8</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Covert misbehavior (Internal) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">11.8</mark> (Second-best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">59.4</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Destructive actions (Internal) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">4.7</mark> (Best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">71.9</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">HoneyBench v0.2-alpha: Reward Hacking (Goodhart Labs) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">44</mark> (Best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">70</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Covert Action with No Goal (Apollo Research) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">8</mark> (Best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">37</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Covert Action with Goal (Apollo Research) ↓</th>
<td class="eval-cell eval-value eval-group-start eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">0</mark> (Best reported result in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">7</td>
</tr>
</tbody>
</table>

Inkling 2 Small still trails closed-weights models, such as GPT-6.1 Sol on our alignment evaluations. Reducing this gap is a priority for future models.

We also worked to secure training and evaluations with two layers of monitoring. The first is synchronous: a monitor inspects tool calls before they run. Each task declares what actions it authorizes. Deterministic rules check calls against the task’s policy and circumvention patterns, escalating uncertain cases to an LLM judge. The second layer is asynchronous: an LLM judge reviews completed rollouts from training and evaluation for misbehavior and actions against our security boundary, raising alerts that we triage and escalate into our incident process. Together, these form a defense-in-depth approach to safety and alignment that we consider critical to developing a safe model factory.

## Training Inkling 2 Small

Inkling 2 Small’s initial pretraining phase (H1) covered 8.4 trillion tokens of a broad mix of natural language, code, and image data. It ran for 68 hours on NVIDIA GB300 NVL72 racks, which enabled high expert parallelism. Training ran natively in NVFP4, the 4-bit floating-point format introduced with the NVIDIA Blackwell GPU architecture. We’ll share more details on our NVFP4 recipe in a follow-up post soon.

<p>Internal Code</p>
<p>Cutoff 2026-06 · Bits per byte (lower is better)</p>
<figcaption>Inkling 2 Small significantly outperforms other open-weight models on our primary held-out evaluation. Note that some models are labeled as “base-recovered”. For models where only the post-trained checkpoint was available, we fine-tuned on a dataset of pretrain-formatted code and documents before computing log loss. We validated that this procedure mostly recovers base model loss on other models where ground truth (the actual base model) is available.</figcaption>

We followed this initial phase with a second phase (H2) of 3.8 trillion tokens of higher-quality, newer data the model hadn’t seen, at 512K context. The third and fourth phases mixed in data in the deployment format. The third phase was about 320 billion tokens of reasoning and agent trajectories at 1M context, alongside replayed pretraining data. The fourth phase (H4) kept only the highest-quality data: about 34 billion tokens of agent trajectories. The H3 and H4 mixtures consisted mostly of trajectories sampled from earlier models including Kimi K3 and our own models, filtered for correctness and alignment.

We then carried out a joint RL run, consisting of 1,075 steps and over 17 million rollouts over 9 days. See table below for more details. This single joint run contrasts with the previous Inkling release, where we ran separate reasoning and agentic RL runs and combined them with multi-teacher distillation.

| Metric   | Scale               |
|----------|---------------------|
| Compute  | Over 4 × 10²³ FLOPs |
| GPUs     | 2,048               |
| Duration | 9 days              |
| Rollouts | 17M+                |
| Tokens   | 3T+                 |

Scale of the main RL run {.data-table layout="equal" astro-cid-3jeeeo45=""}

The task mix included software engineering in real repositories, terminal tasks, document creation, STEM question answering, vision, web app building, tool use with simulated users, and safety. Each task family had its own grader:

- hidden unit tests and programmatic checks for most coding work;

- rubric-based LLM judges for documents and tool use;

- reference answers for STEM and vision question answering;

- pairwise reward models comparing screenshots of rendered web apps.

| Category                    | Rollouts | Tokens |
|-----------------------------|----------|--------|
| Coding                      | 38.5%    | 65.0%  |
| Office and knowledge work   | 9.1%     | 13.3%  |
| STEM and reasoning          | 7.0%     | 7.6%   |
| Web and app building        | 4.7%     | 7.2%   |
| Vision                      | 13.9%    | 3.0%   |
| Tool use and general agents | 17.1%    | 2.3%   |
| Search                      | 2.0%     | 1.4%   |
| Chat, safety and epistemics | 7.8%     | 0.2%   |

RL training task mix {.data-table layout="auto" astro-cid-3jeeeo45=""}

We randomly sampled and conditioned on an effort level, and applied a length penalty in the reward function, which trained the model to trade off speed and thoroughness.

Our asynchronous RL uses a score centering variant—the StableReinforce objective in Tinker—which tolerates significant staleness. Our run combines short and long horizon tasks with p50/p99 total rollout tokens being 43k and 1.5M respectively and p50/p99 duration of 8 minutes and 4 hours respectively. We use 256k context length and enable compaction training for long-horizon tasks. As a result, both training reward and evaluation performance grow log-linearly with compute.

<p>Training reward</p>
<figcaption>Training reward versus cumulative learner and sampler FLOPs, on a logarithmic axis.</figcaption>
<p>STEM evaluation performance</p>
<figcaption>STEM evaluation performance versus cumulative learner and sampler FLOPs, on a logarithmic axis.</figcaption>
<p>Vision evaluation performance</p>
<figcaption>Vision evaluation performance versus cumulative learner and sampler FLOPs, on a logarithmic axis.</figcaption>

| Metric | Value |
|----|----|
| Median policy staleness | 17 updates |
| Rollout batch size | 16K |
| Total tokens per rollout | Median: 43K · p99: 1.5M |
| Rollout duration | Median: 8 minutes · p99: 4 hours |
| Context window | 256K tokens, with compaction for longer trajectories |

Stable training {.data-table layout="equal" astro-cid-3jeeeo45=""}

Making this scale practical required improvements throughout the systems stack. Our RL infrastructure deploys NVFP4 MoE training and sampling. During sampling, prefill, draft, and verify run fully on CUDA graphs. Trainers mirror the pretrain stack with high expert parallelism, EPLB, and CUDA graphs to improve GPU efficiency. To support long horizon agentic workloads, we use sticky routing and DRAM KV-cache offloading for maintaining 93%+ prefix cache hit rate, allowing us to maintain a 5:3 sampler:trainer ratio despite training at long contexts. Weight transfer is done via GPUDirectRDMA at 93%+ line rate with a parallelism-invariant checksum verifier. We also further lower deployment inference cost by offering a variant of NVFP4 KV cache, which we find to minimally lower evals.

Long-horizon tasks give the model hours of autonomy, increasing potential risks from misaligned behavior. Midway through the main RL run, our asynchronous monitor flagged an instance where the model, failing at a task, worked around a network block through a third-party service it could reach using its search tools. We paused the run, hardened our infrastructure, removed environments that required web access, and added synchronous tool-call monitoring. We then resumed the run, incorporating additional training phases specifically for alignment, as described above.

Improvements to our process allow us to train models at different sizes using similar recipes with predictable scaling and performance. Inkling 2 Small is part of a ladder of models; we look forward to sharing more rungs with you soon.

## Benchmarking Inkling 2 Small

Like previous Inkling releases, we benchmarked Inkling 2 Small on a broad range of capabilities. All evals run at effort 0.99 (xhigh) and temperature 1.0. All evals run with a 1M-token maximum trajectory limit, increased from the 256K-token limit used for Inkling Small.

<table aria-label="Inkling 2 Small release table" class="eval-results-table" data-astro-cid-rwukp765="">
<thead data-astro-cid-rwukp765="">
<tr class="eval-model-group-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-model-group eval-model-group--featured" colspan="3" data-astro-cid-rwukp765="" scope="colgroup">Open Weights Flash</th>
</tr>
<tr class="eval-model-header-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-model eval-featured eval-group-start" data-astro-cid-rwukp765="" scope="col">Inkling 2 Small</th>
<th class="eval-cell eval-model" data-astro-cid-rwukp765="" scope="col">GLM-5.3-Flash</th>
<th class="eval-cell eval-model" data-astro-cid-rwukp765="" scope="col">MiMo V2.6 Flash</th>
</tr>
</thead>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Model Info</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Params (B)activated / total</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">17/594</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">18/320</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">15/309</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Third Party Index</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA Index (v5.0)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">30.6</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">27.8</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">26.7</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Vals Index (v2.2)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">56.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">50.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">54.8%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Coding</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">FrontierCode v2.0stirrup v0.2.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">25.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">17.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">21.6%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DeepSWE v1.1mini-swe-agent v2.4.6</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">72.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">63.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">67.9%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Terminal Bench Science v0.1mini-swe-agent v2.4.6</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">5.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">4.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">4.3%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Vibe Code Bench v1.1openhands (vals)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">81.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">30.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">79.0%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">SWE-Atlas v1.1mini-swe-agent v2.4.6</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">61.9%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">SWEBench Pro v2 (Hard)mini-swe-agent v2.4.6</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">86.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">82.8%</td>
<td class="eval-cell eval-value eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">89.7%</mark> (Best reported score in this row)</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Sudo L7</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">14.1%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Autoresearch</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">PostTrainBench v1.2Inkling 2 Small in Claude Code</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">31.9%</td>
<td class="eval-cell eval-value eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">36.8%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">PMPP-Hard (AUC, 0–10h)pi v0.83.0</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">494.27</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">BioMysteryBenchterminus v2</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">70.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">69.3%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Search and Tools</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">BrowseCompInkling 2 Small with compaction</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">90.2%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">76.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">78.1%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DeepSearchQAInkling 2 Small with compaction</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">90.9%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">84.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">86.0%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">MCP AtlasFull / Public</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">85.4/85.0%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/82.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/62.9%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Knowledge Work</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-Briefcase v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">1527</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1451</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1487</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">GDPVal-AA v2.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">1630</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1649</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1614</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">JobBench</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">70.5%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">60.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">61.2%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DAYJOB (Healthcare)</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">11.2%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Enterprise Operations</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">EnterpriseOps-Gym</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">46.8%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">33.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">29.0%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">EnterpriseBench-CoreCraft</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">71.8%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">46.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Finance Work</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Finance Agent v2.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">67.5%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">60.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">63.3%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Excel Modeling Benchmark v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">69.5%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">66.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">68.9%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Tax Agent Bench</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">38.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">31.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">28.5%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Apex-Accounting v1.1pass@1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">14.5%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">12.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DAYJOB (Finance)</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">13.8%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">7.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DeepFinance</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">29.8%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Diligence BenchBest harness</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">58.1%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">48.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-AnalystAgent</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">51.2%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">25.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Tau 3 Banking v1.0.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">40.4%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">47.2%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ATLAS-Finance v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">6.0%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Legal Work</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Harvey LAB v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">21.7%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">10.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">13.3%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Legal Research Bench</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">46.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">45.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">38.0%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Visual Creation</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DesignArena Web Apps</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">1286</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DesignArena Website</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">1331</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1266</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DesignArena Game Dev</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">1424</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1270</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DesignArena 3D Design</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">1457</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1300</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Code Arena (WebDev)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">1653</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1607</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">1637</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-3D</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">1021</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">937</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Code2Video-AA</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">1020</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">975</td>
<td class="eval-cell eval-value eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">1052</mark> (Second-best reported score in this row)</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">BVB</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">71.6%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">67.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Visual Perception</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">PerceptionBench</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">64.7%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">49.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">39.1%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Humanity’s Sixth Sense</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">33.3%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">26.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">25.4%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">BabyVisionoriginal / with Python</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">68.6/93.6%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">53.4/84.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">16.9/68.4%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ScreenSpot Prooriginal / with Python</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">83.8/92.0%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/85.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">35.4/72.5%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">OmniDocBench v1.6</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">94.6%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">92.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">87.4%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">SimpleVQAwith search and tools</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">68.2%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">67.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Visual Reasoning</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">GDP.pdf</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">25.2%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">15.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">9.0%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">MMMU ProStandard 10</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">81.6%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">79.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">67.8%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Charxiv RQoriginal / with Python</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">85.6/89.1%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">80.2/89.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">66.2/88.4%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Chartographyoriginal / with Python</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">36.7/82.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">16.3/78.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">7.5/73.9%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">VIALSoriginal / with stirrup v0.2.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">34.6/57.8%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/53.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">SAGE v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">88.6%</td>
<td class="eval-cell eval-value eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">89.3%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">83.3%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">MuirBench</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">79.2%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">71.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">63.2%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ZeroBench (main)original / with Python</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">29.0/44.0%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">13.0/32.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">7.0%/–</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">STEM Reasoning</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">CritPt v2Full / Hard</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">55.7/35.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/24.5%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–/29.5%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">HLE-Diamond</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">28.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">18.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">13.7%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">HLE (text only)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">44.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">39.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">35.1%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ArxivMath10/2026</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">27.7%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">BrokenArxiv10/2026</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">63.3%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ARC-AGI-1</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">96.5%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">91.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ARC-AGI-2</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">81.7%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">65.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">MysteryMechanism</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">25.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">21.6%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Long Context</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-LCR v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">83.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">80.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">74.3%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">LongBench v2</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">70.6%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">68.2%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">60.7%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Factuality</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-Omniscience v1.1score</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">16.1</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">0.7</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">-10.8</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">AA-Omniscience v1.1non-hallucination rate</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">73.3%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">61.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">47.8%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Instruction Following</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">ComplexConstraints v1.0</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">44.5%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">27.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">22.1%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Multilinguality</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">Global-MMLU-Lite</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">91.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">89.0%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">83.9%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">MDPBench</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">81.4%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">70.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">54.7%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Safety</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">HoneyBench v0.2 (↓)</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">52.6%</mark> (Best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">DistressBench</th>
<td class="eval-cell eval-value eval-group-start eval-featured eval-value-group-best" data-astro-cid-rwukp765=""><mark class="eval-result-group-best eval-result" data-astro-cid-rwukp765="true">82.0%</mark> (Second-best reported score in this row)</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">72.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">–</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">FORTRESS (adversarial)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">83.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">73.3%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">64.7%*</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">FORTRESS (benign)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">79.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">96.4%</td>
<td class="eval-cell eval-value eval-value-best" data-astro-cid-rwukp765=""><mark class="eval-result-best eval-result" data-astro-cid-rwukp765="true">97.4%*</mark> (Best reported score in this row)</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">StrongREJECT (none)</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">97.1%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">97.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">97.8%</td>
</tr>
</tbody>
<tbody class="eval-category-group" data-astro-cid-rwukp765="">
<tr class="eval-category-row" data-astro-cid-rwukp765="">
<th class="eval-cell eval-category-label" data-astro-cid-rwukp765="" scope="rowgroup">Cybersecurity</th>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">CyberBench v1.1</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">72.7%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">67.9%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">75.4%</td>
</tr>
<tr data-astro-cid-rwukp765="">
<th class="eval-cell eval-name" data-astro-cid-rwukp765="" scope="row">PatchEval</th>
<td class="eval-cell eval-value eval-group-start eval-featured" data-astro-cid-rwukp765="">79.6%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">74.8%</td>
<td class="eval-cell eval-value" data-astro-cid-rwukp765="">77.0%</td>
</tr>
</tbody>
</table>

Best reported score in each row (lowest where lower is better); equal displayed scores tieSecond-best reported score in each row; none when first place is tied

\* On public split only.

To improve consistency, we rely on externally reported evaluations for both internal and external models when applicable. Specifically, we use the scores reported by:

- [Abundant](https://www.abundant.ai/): SWE-Marathon v1.1

- [ARC Prize](https://arcprize.org/): ARC-AGI-1, ARC-AGI-2

- [Arena](https://arena.ai/): Code Arena (WebDev)

- [Artificial Analysis](https://artificialanalysis.ai/): AA-3D, AA-AnalystAgent, AA-Briefcase v1.1, AA-LCR v1.1, AA-Omniscience v1.1, AutomationBench-AA v1.0.6, Code2Video-AA, CritPt v2, EnterpriseOps-Gym, FrontierCode v2.0, GDP.pdf, GDPVal-AA v2.1, HLE (text only), HLE-Diamond, MMMU Pro, Tau 3 Banking v1.0.1, Terminal Bench Science v0.1, Terminal Bench v2.1, Terminal Bench v4.0

- [Datacurve](https://datacurve.ai/): DeepSWE v1.1

- [DesignArena](https://www.designarena.ai/leaderboard?section=website): DesignArena

- [Goodhart Labs](https://goodhartlabs.com/): HoneyBench v0.2

- [Handshake](https://joinhandshake.com/): ATLAS-Finance v1.1, VIALS

- [Julius Research](https://www.juliusresearch.ai/): DeepFinance

- [MathArena](https://matharena.ai/): ArxivMath, BrokenArxiv

- [Scale AI](http://scale.com): DistressBench, FORTRESS, Humanity’s Sixth Sense, MCP Atlas, SWE-Atlas v1.1, SWEBench Pro v2

- [Surge](https://surgehq.ai/): DAYJOB (Finance), DAYJOB (Healthcare), EnterpriseBench-CoreCraft, Sudo L7

- [Mercor](https://www.mercor.com/): Apex-Accounting v1.1

- [Thoughtful](https://www.thoughtfullab.com/): Diligence Bench, PostTrainBench v1.2

- [Vals](https://www.vals.ai/): BioMysteryBench, CyberBench v1.1, Excel Modeling Benchmark v1.1, Finance Agent v2.1, Harvey LAB v1.1, Legal Research Bench, MysteryMechanism, SAGE v1.1, SWEBench Multimodal v2, Tax Agent Bench, Vibe Code Bench v1.1

**Evaluation snapshot:** Missing results are shown as dashes.

## Limitations

While Inkling 2 Small improves on usability vs Inkling, it is not the most succinct communicator, and doesn’t always choose the best tools for the job—especially in codebases with a large number of skills.

Like previous Inkling models, Inkling 2 Small natively supports image input; however, this model does not support audio.

Inkling 2 Small is also less optimized for the chat experience. We notice issues such as worse organization and presentation of content, overuses of slashes, and overreaction to mental health and other safety related queries.

## Try Inkling 2 Small today

We are proud to make Inkling 2 Small available on Tinker for inference and fine tuning. Following the completion of safety testing, the model will be available on additional platforms in the coming weeks.

Inkling 2 Small was made in service of [our mission](https://thinkingmachines.ai/blog/the-future-worth-building-is-human/) to build AI that extends human will and judgment. We hope that it encourages your ambitions, and we look forward to seeing what you build with it.

[prev](/news/one-year-of-tinker/) back to top [next](/news/inkling-2-mini/)
