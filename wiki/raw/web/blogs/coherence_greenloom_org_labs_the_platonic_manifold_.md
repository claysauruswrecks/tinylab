---
source_url: https://coherence.greenloom.org/labs/the-platonic-manifold/
ingested: 2026-12-28
kind: web-capture
sha256: cbb6b85b30c079d51aeddcc9911e55b5154fd567c1cdf1ac69128ec92d91aacf
---
[Coherence Lattice](../../)

[Paper PDF ↗](../../papers/the-platonic-manifold.pdf) [Results](#results) [Research](../../research/platonic-manifold/) [For agents](#investigate)

☼

What does [Plato’s Key](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) open?

# The Platonic *Manifold*

Michael Sharpe   ·   Project 89   ·   December 2026

[Plato’s Key](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) showed that one language model can use another’s map of meaning. **Did the models invent that shape, or discover it in language?**

With English text and coupled oscillators on a CPU, we recovered part of that geometry without training a neural network or using backpropagation.

Coupled oscillators

OpenAI model

Astronomy
Cells
Code

1   Start
2   Settle
3   Align
Play

<p>Each dot is a sentence. Shared words connect dots on the left. Look for the same groups in the OpenAI model on the right.</p>

What is recorded, and what is drawn?
<p>On the left, each sentence starts in a random direction. We connect sentences using shared words weighted by how distinctive they are. Topic colours help you follow three of the ten subjects. The simulation never receives the topic labels. On the right are the representations from OpenAI’s text-embedding-3-large.</p>
<p>Both maps use all 400 sentences. We interpolate saved positions, slowing the first few steps. The display projects through the final fitted alignment into three dimensions. We deliberately turn the left globe away and back so you can see what a rotation preserves, then slide the two spheres together so you can inspect the overlap directly (solid dots = coupled oscillators, open rings = OpenAI). Linking a dot to its counterpart uses the sentence ID.</p>
<p>The actual test runs in 128 dimensions. At each saved step we fit an alignment on 280 pairs. For the other 120, we ask whether the correct sentence in the model’s map is among the ten nearest of those 120 candidates. The count rises from 13 to 117, with small reversals along the way. [Inspect the recorded frames](data/manifold_demo_data.json).</p>
<figcaption><strong>Figure 1.</strong> The same 400 sentences, mapped two ways. Drag to rotate. Choose a colour to isolate a topic or
follow a sentence
on both maps.</figcaption>

Look at the red dots. One sentence describes a star dimming when a planet crosses it. Another describes a telescope searching for that dip. Nobody told the oscillators that either sentence was about astronomy. The words linked them.

The groups look alike. But we chose the angle and flattened many dimensions onto a screen. Could the map actually *find* the right word inside a language model?

## Cover up the names on the map.

Imagine two atlases of the same coastline. You’re given the names of a few ports on each. Once you’ve lined those up, can you identify the unnamed ports by their positions alone?

We tried this with GPT-2. It learned a position for each *token*, a word or piece of a word. We built a second map by counting which pieces appeared near one another across 300 million tokens of English. We used 8,000 known pairs to line up the maps, then set the system a test with 2,000 other tokens.

**1,791 of 2,000** found their GPT-2 match on the first try.

First choice
Among ten

<p>1,791 matched first. 209 missed.</p>
<figcaption><strong>Figure 2.</strong> One mark per test token, grouped by outcome. The positions in this tally carry no meaning. [Table 5](../../papers/the-platonic-manifold.pdf#page=23) · [Recorded results](../../data/platonic-manifold-oscillators.json)</figcaption>

The oscillator system had never seen GPT-2’s coordinates when it made its map. Yet after we lined up the landmarks, we could find the missing names. The relationships in the text carried enough information to recover much of this structure.

### How far inside a model does the resemblance go?

GPT-2’s word map sits at the entrance to the network. We also looked deeper, comparing points from our map with signals inside five language models. Could we recognise the same person or place on both sides?

We used 900 known subjects to align each model, then tested 388 others. With short Wikipedia profiles to locate them on our map, the correct subject appeared among the ten nearest matches **78.5% of the time**, averaged across the models. Masking identifying clues in the profiles brought that to **66.4%**. The resemblance reaches inside these models, and it has limits.

What exactly did the oscillators recover?

**PRELIMINARY / EXPLORATORY.** This comparison comes from the paper’s exploratory scaling study. We used GPT-2’s vocabulary and a window of five tokens. Directed word associations became links between two sets of oscillators. The 512-dimensional solver took about 932 seconds to settle. Model vectors entered at the comparison stage. We chose the token pairs from the 10,000 most frequent active tokens in the first million tokens of text.

We centred, reduced and normalised the two sets of vectors, then fitted an orthogonal alignment in 256 dimensions. The test tokens participated in the map but were withheld from the fit. The 89.55% first-choice and 98.25% top-ten rates measure retrieval among 2,000 candidates. They tell us neither the fraction of a network recovered nor how well the map can generate text.

In the [results file](../../data/platonic-manifold-oscillators.json), follow `by_scale → 300M → cc_dirjw_zero_svd → 512`. A separate comparison pooled token positions to represent sentences. After calibration on 1,400 sentence pairs, 554 of 600 test sentences found their OpenAI match first, and all 600 found it in the top ten. The opening animation shows a different experiment.

For the hidden-state comparison, we sampled one internal layer in each of five model families (Llama, Falcon, Gemma, Mistral and Qwen). We used profile text to locate subjects on the oscillator map. The full and redacted results are under `llm5_unred_mean` and `llm5_redacted_mean`.

How much agreement comes from shared vocabulary?

Matching whole sentences is easier than it sounds. In a control experiment, averaging random word vectors already put 71% of OpenAI sentence matches first. Two texts with the same words can look alike even before any relationships are learned.

One sharper test is to keep the words and scramble their neighbours. With a separate spectral map built from 50 million tokens, first-choice matches to GPT-2 words fell from **91.6%** with intact text to **28.9%** after shuffling inside documents and **0.25%** after shuffling globally. In the 256-dimensional oscillator run on that same text, first choices fell from 1,619 to 436 to 3 out of 2,000. See the [text controls](../../papers/the-platonic-manifold.pdf#page=26), [comparison chart](../../press/platonic-manifold/scramble.png) and [word results](../../data/platonic-manifold-shuffle.json).

## What happens as the map grows?

A star can be bright. So can a colour, or a child. More text gives the oscillators more examples of how people use *bright*. More dimensions give them more directions in which to keep those relationships apart.

We kept the same 2,000 test tokens and changed one thing at a time. With 256 dimensions, going from one million to 300 million tokens of English took us from **584 to 1,736** correct first choices. Keeping that text and doubling the width to 512 dimensions brought us to **1,791**.

By 20 million tokens we’d already gained 896 of those 1,152 extra GPT-2 matches. More text still helped, but the biggest gains came early.

How we measured scaling · See every oscillator run

**PRELIMINARY / EXPLORATORY.** The authors checked the numbers against the archived results. They describe this follow-up in Section 6 as exploratory. The scaling study used progressively longer portions of the same English corpus. For each run we built a fresh oscillator map, then fitted an alignment using the same 8,000 token pairs for GPT-2 or 1,400 sentence pairs for OpenAI’s text-embedding-3-large. We tested the remaining 2,000 tokens or 600 sentences. The two tasks have different candidate sets.

We compared the maps in up to 256 dimensions. Even when we doubled the map from 256 to 512 dimensions, the comparison stayed at 256. The curves show the range we measured. How far the trend continues is an open question.

In the [recorded results](../../data/platonic-manifold-oscillators.json), open `by_scale`, choose a text size, then `cc_dirjw_zero_svd` and a width. We plot `top1` in percent. The paper also studies a separate spectral method. [See the scaling study](../../papers/the-platonic-manifold.pdf#page=23).

## Why oscillators?

Put two pendulums on the same movable support. Each swing gives the support a tiny push. That push reaches the other pendulum and changes its timing.

Give each word a clock. Follow the tip of its hand as it rises and falls. That motion draws a sine wave. What happens if words in the same sentence can tug on each other’s hands?

A star shines beside the moon. The moon pulls the tide.

*Star* and *tide* never appear together in these sentences. Through *moon*, each can change how the other moves. That’s the appeal of oscillators. A local relationship can travel through a whole network.

That creates a puzzle. Once all three hands agree, you can’t tell a star from a tide by looking at their directions. What good is a map where everything ends up in the same place?

Try multiplying every connection by a million

Making all the links stronger changes the value of Coherence Capital. For positive coherence, the direction of its logarithmic ascent stays the same. Try the scale test and compare it with a fixed repulsion strength.

Hover a row in any square to see that sentence and its nearest neighbors.

1Three regimes
2Scale test: 1× → 1,000,000×

<p><strong>Three regimes.</strong> Similarity among 100 real sentences, sorted by topic. Too much pull: one smeared block (3.8 effective directions). Coherence Capital: ten clean topic tiles (85.7). Every direction forced equal: the tiles fade into static.</p>
<figcaption><strong>Scale test.</strong> Real similarity grids, 10 sentences per topic, sorted by subject (darker = more similar). Under a million-fold rescaling, the similarity grid for Coherence Capital drifts by at most 1.2×10<sup>−15</sup> while a hand-set push collapses. On our five-model benchmark, forcing every direction equal drops the match from 59.3% to 50.3% (see Boundary 4).</figcaption>

**Learn more in the curriculum** [Make two rhythms lock together ](../../curriculum/sections/00-phase-and-sound.html#fig-lock) [Follow a direction from a circle to a sphere ](../../curriculum/lohe-hypersphere/sections/01-sphere-dynamics.html#fig-ladder)

## How fast can a new sentence find its place?

A map has to make room for new ideas. Imagine adding one city to an atlas and discovering that every old map reference has moved. A fresh calculation of the whole map can change the orientation of its axes. The old alignment may stop working even though the underlying relationships survive.

In a separate experiment, we held 1,400 sentences fixed and let 600 new ones settle. On a CPU the settling step averaged **0.171 milliseconds per sentence** across that batch. The original points moved by exactly zero. With the old alignment still in place, 77.5% of the new sentences found their OpenAI match first.

That speed is the part that makes real-time use interesting. The initial map still took time to build. The timing covers insertion only, averaged across a batch. [Read the setup](../../papers/the-platonic-manifold.pdf#page=17) or [check the timing](../../data/platonic-manifold-insertion.json).

Try adding a sentence of your own. Where would you expect “a telescope detects a tiny change in light” to land?

Drag to rotate

1Drop one idea in
2Redraw the whole map instead

Drop in →

Settling…

<ul class="task-list">
</ul>
<figcaption><strong>Figure 5.</strong> This live exercise uses 400 fixed sentences. Amber threads indicate shared words. The comparison with rebuilding the map uses a recorded benchmark. This demonstration places a sentence on a map. It does not query a language model.</figcaption>

## Can a language model use this map?

Now return to Plato’s Key. What if we replace the signal from the first language model with a point built from English?

Keep this question on the screen. As the model reads *Kyoto*, slip it the internal signal for *Venice*. Which answer would you expect?

Ask
Find
Swap
Answer
Pause

<figcaption>The prompt stays fixed. Swap the internal cue for Kyoto with one for Venice and the answer can change from Japan to Italy.</figcaption>

The cities are an illustration. The real test used 437 pairs of facts that five models already knew. We changed a single internal state, leaving the question and weights fixed. A hit required the target answer to appear and the original to disappear.

**PRELIMINARY / EXPLORATORY.** When the oscillator map used short profiles with answer clues masked, the target replaced the original in **25.0%** of swaps. Substituting a wrong subject gave 1.8%. Masking can miss clues, so we also tried using just the name.

The name-only test below used the paper’s spectral method, which computes coordinates by factoring a matrix of word associations. Both methods start from relationships in text. They solve for positions differently.

<h3 id="how-often-did-the-target-answer-appear-instead">How often did the target answer appear instead?</h3>
Show results for All five models Llama 3.1 8B Qwen 2.5 7B Gemma 2 9B Mistral 7B Falcon 3 7B

Target name<strong>26.6%</strong>

Wrong name<strong>1.9%</strong>

<p>437 pairs × 5 models. Each condition includes 2,185 swaps.</p>

<figcaption>Each bar runs from 0 to 100%. The map used 300 million tokens of English text. We looked up the subject by name alone, without adding an article about it. [Paper §6.4](../../papers/the-platonic-manifold.pdf#page=26) · [Recorded results](../../data/platonic-manifold-steering.json)</figcaption>

How did the map get inside the model?

The name lookup uses a 256-dimensional spectral map of word associations. We fit a separate alignment to each recipient using 900 examples and the model’s own internal states. We transformed the new point into that model’s coordinates, adjusted its length and replaced the state at the final token of the original subject. No model weights changed.

For the control we drew a different subject, preferring the same relation and then the same domain, excluding the original and target answers where possible. The estimated gain was 24.71 percentage points. A 95% bootstrap interval resampling pairs across these five fixed models ran from 21.28 to 28.10 points. Both conditions used the same pairs.

The paper also studies coupled oscillators. The name-only comparison uses the spectral method. Later figures distinguish the two. See `CTRL_SubjOnly_300M_D256` in [Table 7’s data](../../data/platonic-manifold-steering.json) and [source and licence details](../../data/platonic-manifold.json).

Do we recover a city, or just its country?

We also tried another route, starting from a smaller graph that linked 1,775 subjects to information about them.

**MEASURED (Audited).** We masked answer clues in that graph. Across a separate set of 438 pairs tested on five models, the target answer appeared instead of the original in 24.6% of swaps. A wrong subject from the same domain scored 2.9%.

Here’s the surprise. Grouping similar points into clusters and using one point per cluster did just as well. Imagine two different Italian cities. If the answer to both questions is Italy, which city did the model actually recognise?

Labelled pairs (“pins”):
0 pins
16 pins
128 pins
900 pins

1Steer five live models
2How many labelled pairs?
▶

<p><strong>Five models.</strong> Compare the masked map with the wrong-subject control and with the clustered map.</p>
<figcaption><strong>Smaller graph.</strong> The diagram illustrates a swap. The chart shows the separate small-graph study, with 2,190 swaps per condition. The clustered control uses k-means within each domain. The second view varies how many known pairs anchor the alignment. [Read the study record](../../data/platonic-manifold-files/FINDINGS_E6_v4.md).</figcaption>

What changes if we give the map more clues?

**PRELIMINARY / EXPLORATORY.** We tried a wider spectral map on the same 437 pairs of facts. To locate a subject we now used a short Wikipedia profile. The answer could be in that profile. At 768 dimensions, the target replaced the original in **45.8%** of swaps. Redacting the profile brought it down to **28.3%**.

The name-only experiment used 256 dimensions. Changing both the input and the width makes a direct comparison misleading. At that same 256-dimensional width the redacted profile scored 24.9% and the unredacted one 38.2%.

What if the model supplies its own signal?

Using each model’s own internal state for the other subject scored 57.4%. A reference using the known answer class reached 60.4%. The first number is a comparison point. A model’s own state needn’t be the best possible cue.

At 768 dimensions we did not run a matching wrong-subject control or a different-subject, same-answer control. Across the eleven comparisons that did test for more than answer-class steering, none survived the correction for multiple comparisons. [Inspect Table 7](../../papers/the-platonic-manifold.pdf#page=29).

1Wider map
2More text
3Bigger AI
4Against self-swap
▶

<p><strong>Wider map.</strong> Steering across five live models rises from 20.7% at 32 dimensions to <strong>45.8%</strong> at 768. The oscillator solver (hollow diamonds) stays within a fraction of a point of its one-shot twin (43.5% at 512). The gain from more text grows with width (+1.5 points at 32, +7.8 at 512). At 768 dimensions the redacted result is <strong>28.3%</strong> and self-swap reaches 57.4%.</p>
<figcaption><strong>Scaling study.</strong> Tabs 1, 2 and 4 use a map made from books, web and math text mixed with WikiText-103. The steering comparison uses 2,185 swaps at each point. The word and sentence retrieval tests use 2,000 words and 600 sentences respectively. Lines show the spectral solver and diamonds the oscillator solver. The third tab holds the maps fixed while varying the size of the models. Hover or tap a point to inspect it.</figcaption>

## Who drew the map?

A telescope helps us see the relation between a star and a planet. A sentence preserves a little of that relation. And those words become part of the context for the next sentence, and the next.

The same relationship can play two very different roles. It can be an example a transformer learns from. Or it can be a coupling between oscillators, a physical influence that turns one direction towards another.

**What if part of the geometry a transformer learns is already present in the language we give it?** For the relationships tested here, we have a constructive reason to think so. We can recover them by letting a simulated physical system settle.

We have built a map. A mind would have to do far more. It would have to remember, revise what it believes, act and learn from what happens next. Could the same dynamics support those abilities, on a machine someone could run at home?

That is the invitation behind Coherence Lattice. And further out is a question this paper leaves open. How much of the geometry of language was there in the world before anyone put it into words?

Where the evidence stops

We also tried holding our map fixed while comparing larger and smaller models. Global agreement rose across Pythia sizes, while sentence retrieval depended on where and how we read out the model. [Section 6.6](../../papers/the-platonic-manifold.pdf#page=33) explains why those two measurements can tell different stories.

- **Generalisation.** The small graph tied its clustered control. Steering fell to 6.2% when a whole domain was left out of alignment, and to zero for cities in that test. Holding out entity types gave 3.2%. The most interesting next test may be the one where it fails.
- **Answer clues.** A map built without Wikipedia can still use Wikipedia profiles to locate subjects. Redaction removed many clues but missed some literal answer words. Sentence retrieval can also benefit from vocabulary shared by both systems.
- **The limits of text.** English text shows that a substantial core of the shared shape—and its data-and-width scaling curve—lives in how words relate. It does not prove that models converge on physical reality, and it doesn’t rule out a role for architecture in how fast or how completely a neural model approaches that shape. We test physical grounding separately, in 3-D molecular fields and brain recordings. Similarity also depends on context (color vs. size), which points past any single fixed geometry.
- **Flattening helps or hurts, depending on noise.** Forcing every direction equal cut our small-graph five-model score from 59.3% to 50.3%, because it amplifies noisy trailing directions. At 300M tokens, where the kept directions are mostly signal, a plain unweighted version ties or slightly leads (38.9% vs. 38.2% steering at 256 dimensions; 44.6% vs. 43.7% at 512), as classic word-vector studies found.
- **Transformers aren’t literally oscillators.** We prove in Lean 4 that layer-normalization blocks cannot be slices of a reversible continuous flow. Reading attention as coupled oscillators is a guiding hypothesis, not a theorem.

Beyond the paper

## How far does the map reach?

Change one atom in a molecule. Change one sentence in a story. Can we recognise the change in a map made from a different kind of evidence?

[Explore the full Platonic Manifold research programme →](../../research/platonic-manifold/)

[Molecules](../../research/platonic-manifold/#molecules) [Brain recordings](../../research/platonic-manifold/#reading) [Living maps](../../research/platonic-manifold/#memory) [Geometry of number](../../research/platonic-manifold/#number)

An open invitation

## What would convince you?

Try to separate a city from its country. Could a map distinguish two places that share an answer? Bring a harder comparison, a simpler explanation or a result that changes our minds.

[Learn the geometry →](../../study/?interest=language&amp;level=new&amp;length=short) [Check it with your agent →](../../agents/#verify-flagship) [Agent guide (JSON)](../../data/platonic-manifold.json) [Join the research →](../../research/) [Support open science →](../../contribute/#support)

Share the experiment

Start with [the two maps (15s)](../../press/platonic-manifold/the-manifold.mp4). The [illustrated swap (15s)](../../press/platonic-manifold/the-swap.mp4) ends with the recorded comparison. The [sentence replay (11s)](../../press/platonic-manifold/two-sentences.mp4) follows two points in the simulation. The [word shuffle (12s)](../../press/platonic-manifold/every-word.mp4) shows the number of correct matches after rearranging the text.

[Download the two scaling curves (PNG)](../../press/platonic-manifold/growth.png) or [explore the measurements](#scaling).

Credit Michael Sharpe, *The Platonic Manifold*, Project 89. [Sources for each visual](../../data/platonic-manifold.json).

[Read the paper (PDF)](../../papers/the-platonic-manifold.pdf) [Equations, receipts &amp; BibTeX](../../papers/the-platonic-manifold/) [Explore the Lean 4 proofs](../../lean/explorer.html) [CPU notebook &amp; library (ZIP)](../../data/platonic-manifold-files/cpu-notebook.zip) [Learn the geometry](../../manifold/) [Research programme](../../research/platonic-manifold/)

To try the notebook, unzip the folder and open the file in `notebooks` with Jupyter. Keep `zero_nn` alongside that folder. Python dependencies and the optional GPT-2 comparison may require internet access. [Source licence](../../data/platonic-manifold-files/LICENSE.txt)

Michael Sharpe · Project 89 · December 2026 · v1.1.0. The source guide distinguishes the paper’s measurements from the browser demonstration. [Globe data exporter](../../data/platonic-manifold-files/export_platonic_manifold_essay_data.py.txt) · [Coherence Lattice](../../)
