---
source_url: https://www.cartesia.ai/blog/from-tokens-to-bytes-part-1
ingested: 2026-12-28
kind: web-capture
sha256: 9a7e83197d38ed8d53058ba2e0aa687d7eb3337e7356e4013cda03a73d6d3cdf
---
<div class="overflow-x-clip text-foreground" role="main">

<div class="site-cols">

<div class="col-[content] border-border border-x bg-background">

<div class="relative px-4 sm:px-6 py-10 md:px-12 md:py-16">

<div class="grid grid-cols-1 gap-10 lg:gap-16 items-center lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">

<div class="flex flex-col gap-10">

<div class="flex flex-col gap-10">

<a href="/blog" class="transition-opacity hover:opacity-80 text-cartesia-verdant">Blog</a> / <a href="/blog?category=research" class="transition-opacity hover:opacity-80">Research</a>

# From Tokens to Bytes I: Scaling Hierarchical Networks

</div>

<div class="flex items-center justify-between gap-6">

<div class="flex items-center gap-3">

<div class="text-foreground eyebrow">

Cartesia Research <span class="inline-block size-1 bg-foreground align-middle" aria-hidden="true"></span> Oct 28, 2026

</div>

</div>

<div class="shrink-0">

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXNoYXJlMiBsdWNpZGUtc2hhcmUtMiIgYXJpYS1oaWRkZW49InRydWUiPjxjaXJjbGUgY3g9IjE4IiBjeT0iNSIgcj0iMyI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iNiIgY3k9IjEyIiByPSIzIj48L2NpcmNsZT48Y2lyY2xlIGN4PSIxOCIgY3k9IjE5IiByPSIzIj48L2NpcmNsZT48bGluZSB4MT0iOC41OSIgeDI9IjE1LjQyIiB5MT0iMTMuNTEiIHkyPSIxNy40OSI+PC9saW5lPjxsaW5lIHgxPSIxNS40MSIgeDI9IjguNTkiIHkxPSI2LjUxIiB5Mj0iMTAuNDkiPjwvbGluZT48L3N2Zz4=" class="lucide lucide-share2 lucide-share-2" />Share

</div>

</div>

</div>

<div class="relative w-full media-frame aspect-video bg-accent">

<img src="/_astro/cover.i2qy3Up-_26pl06.webp?dpl=dpl_J2XXBfAnQqJMA4evLfib9uew8497" class="h-full w-full object-cover" slot="media" loading="eager" decoding="async" width="1600" height="900" alt="The bytes of &quot;The_end_of_tokens&quot; chunked by an H-Net in two stages: first into &quot;The_&quot;, &quot;end_&quot;, &quot;of_&quot;, and &quot;tokens&quot;, then into &quot;The end of&quot; and &quot;tokens&quot;" />

</div>

</div>

<div class="pointer-events-none absolute bottom-0 left-1/2 h-px w-screen -translate-x-1/2 bg-border" aria-hidden="true">

</div>

</div>

<div class="relative px-4 py-6 sm:px-6 md:p-12">

<div class="article-centered">

<div class="article-rail article-rail-start hidden xl:block" article-rail="">

Table of contents

<div class="h-px w-full bg-border" aria-hidden="true">

</div>

- <a href="#hierarchical-networks-h-nets" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Hierarchical Networks (H-Nets)</span></a>
- <a href="#part-1-bpe-and-h-net-scaling-ladders" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Part 1: BPE and H-Net Scaling Ladders</span></a>
  - <a href="#a-data-controlled-comparison" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>A data-controlled comparison</span></a>
  - <a href="#creating-a-robust-bpe-baseline" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Creating a robust BPE baseline</span></a>
  - <a href="#an-equivalent-h-net-ladder" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>An equivalent H-Net ladder</span></a>
  - <a href="#compute-multipliers-validation-downstreams" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Compute multipliers: validation, downstreams</span></a>
  - <a href="#compute-multipliers-code" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Compute multipliers: code</span></a>
  - <a href="#limitations-of-the-h-net-ladder" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-1-bpe-and-h-net-scaling-ladders"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Limitations of the H-Net ladder</span></a>
- <a href="#part-2-training-a-larger-h-net" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Part 2: Training a larger H-Net</span></a>
  - <a href="#where-are-the-flops-spent" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-2-training-a-larger-h-net"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Where are the FLOPs spent?</span></a>
  - <a href="#results" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-2-training-a-larger-h-net"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Results</span></a>
- <a href="#part-3-qualitative-analysis-of-learned-behaviors" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Part 3: Qualitative analysis of learned behaviors</span></a>
  - <a href="#training-dynamics" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-3-qualitative-analysis-of-learned-behaviors"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Training dynamics</span></a>
  - <a href="#visualizing-h-nets-dynamic-tokens" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-3-qualitative-analysis-of-learned-behaviors"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Visualizing H-Net’s dynamic tokens</span></a>
  - <a href="#aside-how-does-this-compare-to-the-original-h-net" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-3-qualitative-analysis-of-learned-behaviors"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Aside: How does this compare to the original H-Net?</span></a>
  - <a href="#new-emergent-behaviors-in-context-tokenization" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-3-qualitative-analysis-of-learned-behaviors"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>New emergent behaviors: in-context tokenization</span></a>
  - <a href="#out-of-domain-programming-languages" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-3-qualitative-analysis-of-learned-behaviors"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Out-of-domain Programming Languages</span></a>
- <a href="#part-4-from-tokens-to-atoms-hierarchical-networks-beyond-language" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Part 4: From tokens to atoms: hierarchical networks beyond language</span></a>
  - <a href="#biology-dna" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-4-from-tokens-to-atoms-hierarchical-networks-beyond-language"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Biology (DNA)</span></a>
  - <a href="#vision" class="group flex items-start gap-2 text-xs leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-foreground" data-toc-sub-link="part-4-from-tokens-to-atoms-hierarchical-networks-beyond-language"><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Vision</span></a>
- <a href="#next-post-ii" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Next: Post II</span></a>
- <a href="#citation" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Citation</span></a>
- <a href="#footnote-label" class="group flex items-start gap-2 text-sm leading-snug text-cartesia-neutral-600 transition-colors hover:text-foreground data-[active]:text-muted-foreground" data-toc-link=""><span class="mt-1.5 size-1 shrink-0 bg-cartesia-neutral-600 opacity-0 transition-opacity group-data-[active]:opacity-100" aria-hidden="true"></span><span>Footnotes</span></a>

</div>

<div class="article-centered-column">

Since Richard Sutton’s [influential essay](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) in 2019, the concept of the **bitter lesson** has guided much of modern progress in AI. This concept espouses general methods that leverage computation and learn with scale, as free of human-engineered priors as possible. Our interpretation is that, fundamentally, **intelligence is about learning from raw data**: autonomously finding patterns, building abstractions, and developing meaning from messy low-level inputs, ideally *end-to-end* and as data-efficiently as possible. As AI advances into complex domains such as science, robotics, and biology – where data is scarce and often difficult for humans to understand, let alone engineer for – internalizing this philosophy to develop more general learning algorithms is more important than ever.

Language models are perhaps AI’s biggest success story today, and largely embrace the bitter lesson. Their abilities are largely attributable to scaling a few simple algorithms such as the Transformer architecture, next-token prediction, reinforcement learning, and test-time computation. However, they still rely on hand-crafted encoding steps such as tokenizers, which severely hinder their ability to learn end-to-end from the underlying data. Towards unlocking another step change of scaling, **we believe that developing byte-level language models is foundational for AI progress** – not just for improving standalone LLMs, but also as a litmus test for general learning methods. If we can’t even learn language well from characters and bytes, what right do we have to make progress on the next frontier?

In 2025, we developed the concept of **hierarchical networks (H-Nets)**, which not only addressed tokenization in language models, but took a step toward even more general-purpose architectures that could learn from raw data across different modalities. We’ve since significantly improved the technology of H-Nets and are excited to share their capabilities! In this series of two posts, we’ll dig into new results and discuss the implications.

In this first post of a two-part series, we’ll explore scaling laws for H-Nets and their qualitative behaviors.

1.  We produce a standard scaling ladder for tokenized Transformers, and show that carefully controlled 1-stage **H-Nets provide meaningful compute efficiency gains** (up to 3-5x) purely through **learned tokenization.**
2.  We show empirical results from scaling up a more flexible 2-stage H-Net, where it **outperforms a matched open-source model** with **extreme efficiency improvements (10x less compute and data).**
3.  We analyze the patterns that H-Nets learn, where they show a **rich diversity of new behaviors** previously unseen in language models, such as **in-context tokenization.**
4.  We discuss how H-Nets go beyond language modeling, with ongoing research results in biology and vision, showing promise as a **general architecture across modalities.**

In the [next post](/blog/from-tokens-to-bytes-part-2), we’ll do a deeper exploration of a larger range of models to understand better why H-Nets can be so much more efficient for language modeling.

Altogether, our results provide evidence that H-Nets are a foundational architecture that **truly aligns with the bitter lesson**, learning meaning directly from raw data and significantly improving efficiency and scalability. This research agenda represents a major opportunity to advance how AI can learn from all data, and we couldn’t be more excited to push the frontier!

## Hierarchical Networks (H-Nets)

We introduced hierarchical networks ([paper](https://arxiv.org/abs/2507.07955), [blog](https://goombalab.github.io/blog/2025/hnet-past/)) last year as a new end-to-end architecture that models multiple levels of abstraction in data, showing promise in language modeling and beyond. In a nutshell:

<div class="callout-body">

Hierarchical networks (H-Nets) compress data through a recursive, data-dependent dynamic chunking process.

</div>

The terminology was inspired by the existing concept of [chunking](https://en.wikipedia.org/wiki/Chunking_(psychology)) in cognitive psychology, which is an essential part of human intelligence. We believe it is also necessary for the frontier of artificial intelligence.

In the context of language modeling, the idea is to build new learning primitives that allow models to recursively chunk low-level data into higher-level meaning: characters into words, words into phrases, phrases into concepts.

In the context of this post, for the most part, one can think of hierarchical networks as replacing tokenization. Instead of pre-processing data from bytes into tokens (fixed chunks of bytes), H-Nets perform the chunking *dynamically* directly inside the model. Furthermore, the signature characterization of H-Nets is that they hierarchically perform this chunking *end-to-end*. In contrast, standard tokenized language models and even other alternatives (some of which we’ll see in [Post II](/blog/from-tokens-to-bytes-part-2#how-much-does-end-to-end-training-help)) employ multiple stages of training, and the process of chunking / tokenizing the data is performed entirely offline.

<span class="flex-1">Details: Tokenization and BPE</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgdGV4dC1tdXRlZC1mb3JlZ3JvdW5kIHRyYW5zaXRpb24tdHJhbnNmb3JtIGdyb3VwLW9wZW46cm90YXRlLTE4MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />

<div class="disclosure-body px-4 pb-4">

Language models don’t read text directly but instead take as input a sequence of tokens from a fixed vocabulary. A natural vocabulary is the 256 byte values, producing one token per UTF-8 byte. Byte-level sequences, however, are long and expensive for standard language models to process. Tokenization aims to alleviate this problem by compressing the byte sequence into frequently occurring chunks. The most common approach, Byte Pair Encoding (BPE), starts from the 256 bytes and repeatedly merges the most frequent pair of adjacent tokens on a fixed training corpus, until the vocabulary reaches a set size (e.g. 128k for Llama-3). On our data mix, each BPE token covers about 4.57 bytes, making sequences much shorter than at the byte level. However, this compression is fixed, and tokenization remains one of the last parts of the language-modeling pipeline that is designed by hand rather than learned.

</div>

We’ll see in this post series that even in the narrower context of replacing tokenization, the end-to-end property of H-Nets provides real performance gains. Beyond tokenization, H-Nets have broad utility as a foundational architecture:

- H-Nets can be nested recursively, allowing for multiple levels of abstraction to be built. The [main result](#part-2-training-a-larger-h-net) of this post is a larger two-stage hierarchical network matched against an open-source baseline.
- H-Nets can operate over any type of data, not just bytes, and not just discrete data. In contrast, tokenizing continuous data is a serious challenge. In the [final part](#part-4-from-tokens-to-atoms-hierarchical-networks-beyond-language) of this post, we’ll preview some future research applying H-Nets beyond text.

<span id="fig-1"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose hnet-ar flex flex-col gap-3">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
H-Net architecture
</div>
<div class="hnet-fig-tag">
Two-stage byte H-Net
</div>
</div>
</div>
<div class="mx-auto flex w-full max-w-[640px] flex-col gap-2 px-[18px]" role="group" aria-label="H-Net architecture: input bytes go through an encoder E and a chunking step into five chunk vectors, a main network M that is itself a smaller H-Net with its own encoder, chunking, main network, dechunking and decoder, then dechunking and a decoder D with a residual connection from the encoder, predicting the output bytes shifted by one.">
<div class="hnet-ar-bytes" aria-hidden="true">
<div class="hnet-ar-byte">
h
</div>
<div class="hnet-ar-byte">
e
</div>
<div class="hnet-ar-byte">
_
</div>
<div class="hnet-ar-byte">
e
</div>
<div class="hnet-ar-byte">
n
</div>
<div class="hnet-ar-byte">
d
</div>
<div class="hnet-ar-byte">
_
</div>
<div class="hnet-ar-byte">
o
</div>
<div class="hnet-ar-byte">
f
</div>
<div class="hnet-ar-byte">
_
</div>
<div class="hnet-ar-byte">
t
</div>
<div class="hnet-ar-byte">
o
</div>
<div class="hnet-ar-byte">
k
</div>
<div class="hnet-ar-byte">
e
</div>
<div class="hnet-ar-byte">
n
</div>
<div class="hnet-ar-byte">
s
</div>
<div class="hnet-ar-byte">
!
</div>
</div>
<div class="relative flex flex-col gap-2">
<div class="hnet-ar-res top-[22px] bottom-[22px] -left-4 w-4">
<div class="hnet-ar-tip">

</div>
</div>
<div class="hnet-ar-block h-11 rounded-lg border" style="background:#D1E2E8;border-color:#99B0C8">
Decoder
</div>
<div class="hnet-ar-trap h-14">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMTAwIDEwMCIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSIgYXJpYS1oaWRkZW49InRydWUiPjxwb2x5Z29uIHBvaW50cz0iMCwwIDEwMCwwIDc4LDEwMCAyMiwxMDAiIGZpbGw9IiNFNEUzREIiPjwvcG9seWdvbj48L3N2Zz4=" /><span>Dechunking</span>
</div>
<div class="flex justify-center gap-1">
<div class="flex-none size-[26px] rounded-[3px]" style="background:#99B0C8">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#D1E2E8">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#ABD49E">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#E4E3DB">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#309D4B">

</div>
</div>
<div class="mx-auto box-border w-[48%] min-w-[170px] rounded-lg border py-2.5 pr-2.5 pl-[22px]" style="background:#F4FAEF;border-color:#ABD49E">
<div class="hnet-ar-inner-body relative flex flex-col gap-1.5">
<span class="hnet-ar-cover-t">Main network</span><span class="hnet-ar-cover-s">A recursive H-Net</span>
<div class="hnet-ar-res top-[15px] bottom-[15px] -left-[13px] w-[13px]">
<div class="hnet-ar-tip">

</div>
</div>
<div class="hnet-ar-block h-[30px] rounded-md border" style="background:#FEFEFE;border-color:#ABD49E">
Decoder
</div>
<div class="hnet-ar-trap h-10">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMTAwIDEwMCIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSIgYXJpYS1oaWRkZW49InRydWUiPjxwb2x5Z29uIHBvaW50cz0iMCwwIDEwMCwwIDgwLDEwMCAyMCwxMDAiIGZpbGw9IiNFNEUzREIiPjwvcG9seWdvbj48L3N2Zz4=" /><span>Dechunking</span>
</div>
<div class="flex justify-center gap-1">
<div class="flex-none size-[18px] rounded-[2px]" style="background:#D1E2E8">

</div>
<div class="flex-none size-[18px] rounded-[2px]" style="background:#E4E3DB">

</div>
</div>
<div class="hnet-ar-block mx-auto h-16 w-[70%] rounded-md" style="background:#004E23;color:#FEFEFE">
Main network
</div>
<div class="flex justify-center gap-1">
<div class="flex-none size-[18px] rounded-[2px]" style="background:#D1E2E8">

</div>
<div class="flex-none size-[18px] rounded-[2px]" style="background:#E4E3DB">

</div>
</div>
<div class="hnet-ar-trap h-10">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMTAwIDEwMCIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSIgYXJpYS1oaWRkZW49InRydWUiPjxwb2x5Z29uIHBvaW50cz0iMjAsMCA4MCwwIDEwMCwxMDAgMCwxMDAiIGZpbGw9IiNBQkQ0OUUiPjwvcG9seWdvbj48L3N2Zz4=" /><span>Chunking</span>
</div>
<div class="hnet-ar-block h-[30px] rounded-md border" style="background:#FEFEFE;border-color:#ABD49E">
Encoder
</div>
</div>
</div>
<div class="flex justify-center gap-1">
<div class="flex-none size-[26px] rounded-[3px]" style="background:#99B0C8">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#D1E2E8">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#ABD49E">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#E4E3DB">

</div>
<div class="flex-none size-[26px] rounded-[3px]" style="background:#309D4B">

</div>
</div>
<div class="hnet-ar-trap h-14">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMTAwIDEwMCIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSIgYXJpYS1oaWRkZW49InRydWUiPjxwb2x5Z29uIHBvaW50cz0iMjIsMCA3OCwwIDEwMCwxMDAgMCwxMDAiIGZpbGw9IiNBQkQ0OUUiPjwvcG9seWdvbj48L3N2Zz4=" /><span>Chunking</span>
</div>
<div class="hnet-ar-block h-11 rounded-lg border" style="background:#D1E2E8;border-color:#99B0C8">
Encoder
</div>
</div>
<div class="hnet-ar-bytes">
T
h
e
_
e
n
d
_
o
f
_
t
o
k
e
n
s
</div>
</div>
<strong>Figure 1.</strong> The hierarchical network (H-Net) architecture. Inputs go through a series of 5 modules: (1) an encoder reads the inputs, such as bytes; (2) a learned chunking step compresses them into a few chunks; (3) the main network operates over coarse chunks (analogous to tokens); (4) the chunks are decompressed back into the input resolution and summed with a residual; (5) a decoder finishes processing the combined representations. A 1-stage H-Net performs one level of dynamic chunking; the main network itself can be an H-Net, allowing the chunking process to be recursively nested. Hover over different bytes to see how they’re routed through this 2-stage hierarchical network!
</div>
</figure>

</div>

[Figure 1](#fig-1) illustrates a 2-stage H-Net and defines the main components of the model: the encoder, main network, and decoder. We sometimes call the encoder/decoder together the *outer networks* and the main model the *inner network*.

Throughout this post, we show results with a much improved version of H-Nets, which we plan to release. We’ll comment more on differences from the earlier architecture [later in this post](#aside-how-does-this-compare-to-the-original-h-net).

## Part 1: BPE and H-Net Scaling Ladders

<div class="callout-body">

Carefully controlled H-Nets - varying *only* the tokenizer - show a serious efficiency gain over tokenized language models. Expanding the H-Net design space can only improve its relative advantage.

</div>

As with many architecture papers, the original paper on hierarchical networks focused on tuning language models of particular fixed sizes and data horizons (e.g. ~1.3B-parameter models on 100B tokens from FineWeb-Edu have been very common). Although they looked very promising, a missing piece was the lack of compute-optimal scaling laws, now a standard way to measure pretraining innovations. For example, Kimi’s popular innovations on [Kimi Delta Attention (KDA)](https://arxiv.org/abs/2510.26692) and [attention residuals](https://arxiv.org/abs/2603.15031) measured compute multipliers of 1.16x and 1.25x, respectively.

In order to validate the gains of our improved H-Net architecture, we first set out to build a modern LLM scaling ladder, and then replaced its tokenization components with a carefully controlled hierarchical network.

- We set up a training mixture for comparing byte-level and BPE scaling laws on equal terms, carefully matching the processing and even re-training a BPE tokenizer for the baseline.
- We set up a scaling ladder for a baseline BPE Transformer language model according to standard practices, reproducing results from the literature.
- We then converted each rung to a byte-level H-Net as a drop-in replacement, reusing the BPE backbone architecture and hyperparameters.

This recipe directly showed stronger results on validation loss (1.3x), with gains increasing on subdomains such as code (2x), as well as improving out of distribution (2x on evaluation, and up to 5x on out-of-domain code).

### A data-controlled comparison

Since byte-level and BPE models process the same data at different granularities, extra care is needed to keep the methodology controlled.

**Data mixture**: Our training dataset consisted of 70% English, 20% code, 5% math, and 5% multilingual, measured by the number of bytes.

**Data processing**: Every sample is processed as both bytes and BPE tokens, splitting at the same boundaries; both byte- and BPE- processed datasets therefore contain exactly the same text with aligned document boundaries.

**Metric**: We use the standard bits-per-byte (bpb) metric for measuring next-token prediction loss in a way normalized between different tokenizers.

**In-corpus BPE tokenizer**: LLMs generally use off-the-shelf BPE tokenizers; an advantage of H-Nets is that they learn their chunking directly on the training distribution. To be extra careful, we also trained a BPE tokenizer on the corpus. We used this for the BPE scaling laws below, which ended up resulting in about a 1.1x compute gain on both validation loss and downstream evals (so the H-Net would have an even greater compute multiplier against a standard off-the-shelf tokenizer!).

The BPE tokenizer’s vocab size is 128k, matching the Llama-3 tokenizer that we were working off of. The in-corpus tokenizer compressed the dataset slightly more, increasing the average BPE token length from 4.45 (Llama-3 tokenizer) to 4.57. Measured in tokens of the in-corpus BPE tokenizer, the training dataset comprised 64.7% English, 23.7% code, 6.1% math, and 5.5% multilingual.

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose cmp-fig flex flex-col gap-3">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Bytes per BPE token
</div>
<div class="hnet-seg" role="group" aria-label="Tokenizer">
In-corpus tokenizer
Llama-3 tokenizer
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="cmp-bars" role="group" aria-label="Bar chart of UTF-8 bytes per in-corpus BPE token for every source in the pretraining mix, ranked. English 4.95, code 3.85, multilingual 4.16, math 3.75, overall 4.57; target mixture 4.57.">
<div class="cmp-row cmp-cols">
<span>Source</span><span>UTF-8 bytes per BPE token</span>
Ratio
Bytes
Tokens
</div>
<div class="cmp-body">
<div class="cmp-grid" aria-hidden="true">
<span class="cmp-gl" style="left:0.00%"></span><span class="cmp-gl" style="left:16.13%"></span><span class="cmp-gl" style="left:32.26%"></span><span class="cmp-gl" style="left:48.39%"></span><span class="cmp-gl" style="left:64.52%"></span><span class="cmp-gl" style="left:80.65%"></span><span class="cmp-gl" style="left:96.77%"></span><span class="cmp-mix" style="left:73.73%"></span>
</div>
<span class="cmp-name">fineweb2-hq-russian<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:87.58%"></span></span><span class="cmp-num">5.43</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.56%</span>
<span class="cmp-name">fineweb-edu<span class="cmp-tag">English</span></span><span class="cmp-track"><span class="cmp-bar" style="width:79.84%"></span></span><span class="cmp-num">4.95</span><span class="cmp-num cmp-share">70.00%</span><span class="cmp-num cmp-share">64.68%</span>
<span class="cmp-name">stack-v2-csharp<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:77.26%"></span></span><span class="cmp-num">4.79</span><span class="cmp-num cmp-share">1.92%</span><span class="cmp-num cmp-share">1.83%</span>
<span class="cmp-name">stack-v2-swift<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:72.26%"></span></span><span class="cmp-num">4.48</span><span class="cmp-num cmp-share">0.26%</span><span class="cmp-num cmp-share">0.26%</span>
<span class="cmp-name">fineweb2-hq-arabic<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:71.77%"></span></span><span class="cmp-num">4.45</span><span class="cmp-num cmp-share">0.33%</span><span class="cmp-num cmp-share">0.34%</span>
<span class="cmp-name">stack-v2-java<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:70.65%"></span></span><span class="cmp-num">4.38</span><span class="cmp-num cmp-share">2.27%</span><span class="cmp-num cmp-share">2.36%</span>
<span class="cmp-name">fineweb2-hq-spanish<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:66.94%"></span></span><span class="cmp-num">4.15</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.73%</span>
<span class="cmp-name">stack-v2-typescript<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:66.61%"></span></span><span class="cmp-num">4.13</span><span class="cmp-num cmp-share">0.58%</span><span class="cmp-num cmp-share">0.65%</span>
<span class="cmp-name">fineweb2-hq-portuguese<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:65.97%"></span></span><span class="cmp-num">4.09</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.75%</span>
<span class="cmp-name">fineweb2-hq-french<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:65.16%"></span></span><span class="cmp-num">4.04</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.75%</span>
<span class="cmp-name">fineweb2-hq-italian<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:64.52%"></span></span><span class="cmp-num">4.00</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.76%</span>
<span class="cmp-name">fineweb2-hq-german<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:63.23%"></span></span><span class="cmp-num">3.92</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.78%</span>
<span class="cmp-name">stack-v2-python<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:62.74%"></span></span><span class="cmp-num">3.89</span><span class="cmp-num cmp-share">2.29%</span><span class="cmp-num cmp-share">2.69%</span>
<span class="cmp-name">stack-v2-javascript<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:62.58%"></span></span><span class="cmp-num">3.88</span><span class="cmp-num cmp-share">2.33%</span><span class="cmp-num cmp-share">2.74%</span>
<span class="cmp-name">infiwebmath-3plus<span class="cmp-tag">Math</span></span><span class="cmp-track"><span class="cmp-bar" style="width:62.26%"></span></span><span class="cmp-num">3.86</span><span class="cmp-num cmp-share">1.93%</span><span class="cmp-num cmp-share">2.28%</span>
<span class="cmp-name">stack-v2-rust<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:62.26%"></span></span><span class="cmp-num">3.86</span><span class="cmp-num cmp-share">0.15%</span><span class="cmp-num cmp-share">0.18%</span>
<span class="cmp-name">stack-v2-c<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:60.97%"></span></span><span class="cmp-num">3.78</span><span class="cmp-num cmp-share">3.29%</span><span class="cmp-num cmp-share">3.97%</span>
<span class="cmp-name">fineweb2-hq-chinese<span class="cmp-tag">Multilingual</span></span><span class="cmp-track"><span class="cmp-bar" style="width:60.48%"></span></span><span class="cmp-num">3.75</span><span class="cmp-num cmp-share">0.67%</span><span class="cmp-num cmp-share">0.81%</span>
<span class="cmp-name">stack-v2-php<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:59.84%"></span></span><span class="cmp-num">3.71</span><span class="cmp-num cmp-share">2.00%</span><span class="cmp-num cmp-share">2.46%</span>
<span class="cmp-name">finemath-3plus<span class="cmp-tag">Math</span></span><span class="cmp-track"><span class="cmp-bar" style="width:59.52%"></span></span><span class="cmp-num">3.69</span><span class="cmp-num cmp-share">3.07%</span><span class="cmp-num cmp-share">3.80%</span>
<span class="cmp-name">stack-v2-markdown<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:59.35%"></span></span><span class="cmp-num">3.68</span><span class="cmp-num cmp-share">1.28%</span><span class="cmp-num cmp-share">1.59%</span>
<span class="cmp-name">stack-v2-ruby<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:58.23%"></span></span><span class="cmp-num">3.61</span><span class="cmp-num cmp-share">0.27%</span><span class="cmp-num cmp-share">0.34%</span>
<span class="cmp-name">stack-v2-go<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:54.68%"></span></span><span class="cmp-num">3.39</span><span class="cmp-num cmp-share">0.31%</span><span class="cmp-num cmp-share">0.42%</span>
<span class="cmp-name">stack-v2-cpp<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:54.52%"></span></span><span class="cmp-num">3.38</span><span class="cmp-num cmp-share">2.50%</span><span class="cmp-num cmp-share">3.39%</span>
<span class="cmp-name">stack-v2-shell<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:49.68%"></span></span><span class="cmp-num">3.08</span><span class="cmp-num cmp-share">0.16%</span><span class="cmp-num cmp-share">0.23%</span>
<span class="cmp-name">stack-v2-sql<span class="cmp-tag">Code</span></span><span class="cmp-track"><span class="cmp-bar" style="width:46.45%"></span></span><span class="cmp-num">2.88</span><span class="cmp-num cmp-share">0.40%</span><span class="cmp-num cmp-share">0.64%</span>
<span class="cmp-name">Overall</span><span class="cmp-track"><span class="cmp-bar" style="width:73.71%"></span></span><span class="cmp-num">4.57</span><span class="cmp-num cmp-share">100.00%</span><span class="cmp-num cmp-share">100.00%</span>
</div>
<div class="cmp-row cmp-axis" aria-hidden="true">
<span></span><span class="cmp-track"><span class="cmp-tl" style="left:0.00%">0</span><span class="cmp-tl" style="left:16.13%">1</span><span class="cmp-tl" style="left:32.26%">2</span><span class="cmp-tl" style="left:48.39%">3</span><span class="cmp-tl" style="left:64.52%">4</span><span class="cmp-tl" style="left:80.65%">5</span><span class="cmp-tl" style="left:96.77%">6</span></span><span></span><span class="cmp-share"></span><span class="cmp-share"></span>
</div>
</div>
</div>
<div class="mt-6 flex flex-wrap justify-center gap-x-6 gap-y-2 text-sm text-foreground">
<span class="cmp-sw" data-group="English" aria-hidden="true"></span>English
<span class="cmp-sw" data-group="Code" aria-hidden="true"></span>Code
<span class="cmp-sw" data-group="Multilingual" aria-hidden="true"></span>Multilingual
<span class="cmp-sw" data-group="Math" aria-hidden="true"></span>Math
<span class="inline-flex items-center gap-2 text-muted-foreground"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTYiIGhlaWdodD0iMTAiIGFyaWEtaGlkZGVuPSJ0cnVlIj48bGluZSB4MT0iOCIgeDI9IjgiIHkxPSIwIiB5Mj0iMTAiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2Utd2lkdGg9IjEuNSIgc3Ryb2tlLWRhc2hhcnJheT0iMyAyIj48L2xpbmU+PC9zdmc+" />Target mixture 4.57</span>
</div>
<strong>Figure 2.</strong> How much the BPE tokenizers compress each source in the pretraining mix, in UTF-8 bytes per token. Each bar is a source's total bytes over its total tokens. Out of the four categories, English web text packs the most bytes into each token because BPE is biased toward data frequency; code, math, and most other languages use fewer.
</div>
</figure>

</div>

### Creating a robust BPE baseline

For our baseline, we fit a well-tuned scaling law for a standard BPE Transformer. To do this, we constructed a scaling ladder, following modern scaling recipes such as [Kimi](https://arxiv.org/abs/2607.24653) and [MAI](https://microsoft.ai/pdf/mai-thinking-1.pdf#page=6), fully defining a family of models by the number of layers *L*. We set the hidden dimension *D* to a multiple of 128 such that the aspect ratio *D*/*L* is approximately 75. For all models, we use multi-head attention with the number of heads equal to the number of layers and a fixed head dimension of 128. For the MLPs, we use SwiGLU layers with the intermediate dimension set to 3.6*D*, again rounding to the nearest multiple of 128.<sup><a href="#user-content-fn-1" id="user-content-fnref-1" data-footnote-ref="" aria-describedby="footnote-label">1</a></sup>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose">
<div class="hnet-frame">
<div class="hnet-t-wrap max-w-172" role="region" aria-label="Table 1: BPE Transformer ladder" tabindex="0">
<table class="bare-table hnet-t hnet-t-ladder min-w-150">
<thead>
<tr>
<th>Model</th>
<th>Total params</th>
<th>Backbone params</th>
<th>Layers</th>
<th>Hidden dim</th>
<th>Attn heads</th>
<th>Head dim</th>
<th>FFN dim</th>
</tr>
</thead>
<tbody>
<tr>
<th scope="row">L08</th>
<td>221M</td>
<td>56.4M</td>
<td>8</td>
<td>640</td>
<td>8</td>
<td>128</td>
<td>2304</td>
</tr>
<tr>
<th scope="row">L12</th>
<td>399M</td>
<td>169M</td>
<td>12</td>
<td>896</td>
<td>12</td>
<td>128</td>
<td>3200</td>
</tr>
<tr>
<th scope="row">L16</th>
<td>673M</td>
<td>378M</td>
<td>16</td>
<td>1152</td>
<td>16</td>
<td>128</td>
<td>4096</td>
</tr>
<tr>
<th scope="row">L20</th>
<td>1.22B</td>
<td>822M</td>
<td>20</td>
<td>1536</td>
<td>20</td>
<td>128</td>
<td>5504</td>
</tr>
<tr>
<th scope="row">L24</th>
<td>1.81B</td>
<td>1.35B</td>
<td>24</td>
<td>1792</td>
<td>24</td>
<td>128</td>
<td>6400</td>
</tr>
<tr>
<th scope="row">L28</th>
<td>2.62B</td>
<td>2.10B</td>
<td>28</td>
<td>2048</td>
<td>28</td>
<td>128</td>
<td>7424</td>
</tr>
</tbody>
</table>
</div>
<strong>Table 1.</strong> Example rungs from the BPE Transformer ladder. Rungs are named by depth, and width grows with depth. Every rung uses 128-dimensional attention heads, with one key/value head per query head. Backbone parameters exclude the token embedding and output layers.
</div>
</figure>

</div>

We then fit compute-optimal scaling laws with the standard iso-FLOP sweep methodology.

- All runs use the Muon optimizer and WSD learning rate schedule with fixed-fraction warmup and decay.
- We tuned batch size and learning rate on selected rungs and fitted hyperparameter scaling laws to extrapolate to larger ones.
- We counted FLOPs carefully in all models, including all sequence-mixing layers and the LM head. For softmax attention, we also count only causal FLOPs, as, due to the quadratic complexity, over-counting non-causal FLOPs penalizes byte-level models which process longer sequences.

### An equivalent H-Net ladder

Because H-Nets over bytes are so different from standard tokenized models, it’s highly nontrivial to compare them directly. There are so many moving parts: how many stages of chunking, the respective compression rates, the architecture configurations of each stage (outer vs. inner networks), and the hyperparameters for each component.

We decided to investigate a narrower setting: how do H-Nets compare against BPE models, if restricted to being interpreted as purely replacing the tokenization portion of the language model?

To do this, we converted each rung of the BPE ladder to a **byte-level 1-stage H-Net**. A 1-stage H-Net can be viewed as a standard language model with learned tokenization: the inner network operates over chunks (which play the role of tokens) and the outer networks perform the role of *dynamic* tokenization, encoding bytes into chunks and decoding them back. Each rung is matched very carefully:

- The H-Net’s inner network is exactly the same Transformer architecture.
- The H-Net’s outer network (encoder and decoder) is FLOP- and parameter- matched to the tokenization layers (embedding and “unembedding” or projection head).
- The H-Net’s compression ratio is matched to the BPE compression rate (4.57) by using a strong auxiliary loss.
- The BPE Transformer’s hyperparameters (batch size and learning rate) are directly transferred.

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose hnet-static-fig">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Converting a BPE rung into an H-Net
</div>
<div class="hnet-fig-tag">
One rung of the ladder
</div>
</div>
</div>
<div class="hnet-fig-body">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgNjgwIDQ1NiIgd2lkdGg9IjEwMCUiIHJvbGU9ImltZyIgYXJpYS1sYWJlbGxlZGJ5PSJmaWctbWF0Y2gtdCBmaWctbWF0Y2gtZCIgY2xhc3M9ImhuZXQtc3ZnLXNhbnMgYmxvY2sgaC1hdXRvIj48dGl0bGUgaWQ9ImZpZy1tYXRjaC10Ij5PbmUgcnVuZyBvZiB0aGUgQlBFIGxhZGRlciBhbmQgaXRzIGVxdWl2YWxlbnQgSC1OZXQ8L3RpdGxlPjxkZXNjIGlkPSJmaWctbWF0Y2gtZCI+Qm90aCBtb2RlbHMgcmVhZCBpZGVudGljYWwgdGV4dCBpbiBieXRlcy4gRWFjaCBoYXMgaXRzIG93biBtYWluIGJhY2tib25lIHJ1bm5pbmcgb24gdW5pdHMgb2YgYWJvdXQgNC41IGJ5dGVzLCBhbmQgdGhlIHR3byBiYWNrYm9uZXMgaGF2ZSBpZGVudGljYWwgYXJjaGl0ZWN0dXJlLiBUaGUgdG9rZW5pemVkIGxhbmd1YWdlIG1vZGVs4oCZcyB0b2tlbml6ZXIgYW5kIGVtYmVkZGluZyAocGFyYW1ldGVycywgYWxtb3N0IG5vIEZMT1BzKSBhbmQgcHJvamVjdGlvbiBoZWFkIChwYXJhbWV0ZXJzIGFuZCBGTE9QcykgYXJlIGJyYWNrZXRlZCB0b2dldGhlciwgYXMgYXJlIHRoZSBILU5ldOKAmXMgZW5jb2RlciBhbmQgY2h1bmtlciBhbmQgaXRzIGRlY29kZXIgYW5kIGRlY2h1bmtlci4gVGhlIG91dGVyIG5ldHdvcmtzIGFyZSBtYXRjaGVkIGluIHRvdGFsIHBhcmFtZXRlcnMgYW5kIEZMT1BzLjwvZGVzYz48ZGVmcz48bWFya2VyIGlkPSJmbS1hcnJvdyIgdmlld2JveD0iMCAwIDEwIDEwIiByZWZ4PSI4IiByZWZ5PSI1IiBtYXJrZXJ3aWR0aD0iNiIgbWFya2VyaGVpZ2h0PSI2IiBvcmllbnQ9ImF1dG8tc3RhcnQtcmV2ZXJzZSI+PHBhdGggZD0iTTIgMUw4IDVMMiA5IiBmaWxsPSJub25lIiBzdHlsZT0ic3Ryb2tlOiM1MjUxNTAiIHN0cm9rZS13aWR0aD0iMS41IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+PC9tYXJrZXI+PG1hcmtlciBpZD0iZm0tYXJyb3ctZyIgdmlld2JveD0iMCAwIDEwIDEwIiByZWZ4PSI4IiByZWZ5PSI1IiBtYXJrZXJ3aWR0aD0iNiIgbWFya2VyaGVpZ2h0PSI2IiBvcmllbnQ9ImF1dG8tc3RhcnQtcmV2ZXJzZSI+PHBhdGggZD0iTTIgMUw4IDVMMiA5IiBmaWxsPSJub25lIiBzdHlsZT0ic3Ryb2tlOnZhcigtLWhuZXQtYy1pbmspIiBzdHJva2Utd2lkdGg9IjEuNSIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiAvPjwvbWFya2VyPjwvZGVmcz48Zz48cmVjdCB4PSI4MCIgeT0iMjAiIHdpZHRoPSIyMjAiIGhlaWdodD0iMzYiIHJ4PSI0IiBzdHlsZT0iZmlsbDojRkZGRkZGO3N0cm9rZTojQzlDOEMwIiBzdHJva2Utd2lkdGg9IjAuNzUiIC8+PHRleHQgeD0iMTkwIiB5PSIzOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSI1MDAiIHN0eWxlPSJmaWxsOiMxRTFDMUEiPlRva2VuaXplZCBMYW5ndWFnZSBNb2RlbDwvdGV4dD48L2c+PGc+PHJlY3QgeD0iMzgwIiB5PSIyMCIgd2lkdGg9IjIyMCIgaGVpZ2h0PSIzNiIgcng9IjQiIHN0eWxlPSJmaWxsOiNGRkZGRkY7c3Ryb2tlOiNDOUM4QzAiIHN0cm9rZS13aWR0aD0iMC43NSIgLz48dGV4dCB4PSI0OTAiIHk9IjM4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9IjUwMCIgc3R5bGU9ImZpbGw6IzFFMUMxQSI+MS1zdGFnZSBILU5ldDwvdGV4dD48L2c+PGc+PHJlY3QgeD0iODAiIHk9Ijc2IiB3aWR0aD0iMjIwIiBoZWlnaHQ9IjU2IiByeD0iOCIgc3R5bGU9ImZpbGw6I0VBRjNFNDtzdHJva2U6dmFyKC0taG5ldC1jLWhuZXQpIiBzdHJva2Utd2lkdGg9IjAuNzUiIC8+PHRleHQgeD0iMTkwIiB5PSI5NiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSI1MDAiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1pbmspIj5Qcm9qZWN0aW9uIGhlYWQ8L3RleHQ+PHRleHQgeD0iMTkwIiB5PSIxMTQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIiBzdHlsZT0iZmlsbDojM0U3QTUyIj5QYXJhbWV0ZXJzIGFuZCBGTE9QczwvdGV4dD48L2c+PGc+PHJlY3QgeD0iMzgwIiB5PSI3NiIgd2lkdGg9IjIyMCIgaGVpZ2h0PSI1NiIgcng9IjgiIHN0eWxlPSJmaWxsOiNFQUYzRTQ7c3Ryb2tlOnZhcigtLWhuZXQtYy1obmV0KSIgc3Ryb2tlLXdpZHRoPSIwLjc1IiAvPjx0ZXh0IHg9IjQ5MCIgeT0iOTYiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjE0IiBmb250LXdlaWdodD0iNTAwIiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaW5rKSI+RGVjb2RlciArIGRlY2h1bmtlcjwvdGV4dD48dGV4dCB4PSI0OTAiIHk9IjExNCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiIHN0eWxlPSJmaWxsOiMzRTdBNTIiPlBhcmFtZXRlcnMgYW5kIEZMT1BzPC90ZXh0PjwvZz48Zz48cmVjdCB4PSI5MCIgeT0iMTcyIiB3aWR0aD0iMjAwIiBoZWlnaHQ9IjU2IiByeD0iOCIgc3R5bGU9ImZpbGw6I0VGRUVFODtzdHJva2U6IzlGQTA5RiIgc3Ryb2tlLXdpZHRoPSIwLjc1IiAvPjx0ZXh0IHg9IjE5MCIgeT0iMTkyIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9IjUwMCIgc3R5bGU9ImZpbGw6IzFFMUMxQSI+TWFpbiBiYWNrYm9uZTwvdGV4dD48dGV4dCB4PSIxOTAiIHk9IjIxMCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiIHN0eWxlPSJmaWxsOiM1MjUxNTAiPlJ1bnMgb24gfjQuNS1ieXRlIHVuaXRzPC90ZXh0PjwvZz48Zz48cmVjdCB4PSIzOTAiIHk9IjE3MiIgd2lkdGg9IjIwMCIgaGVpZ2h0PSI1NiIgcng9IjgiIHN0eWxlPSJmaWxsOiNFRkVFRTg7c3Ryb2tlOiM5RkEwOUYiIHN0cm9rZS13aWR0aD0iMC43NSIgLz48dGV4dCB4PSI0OTAiIHk9IjE5MiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSI1MDAiIHN0eWxlPSJmaWxsOiMxRTFDMUEiPk1haW4gYmFja2JvbmU8L3RleHQ+PHRleHQgeD0iNDkwIiB5PSIyMTAiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIiBzdHlsZT0iZmlsbDojNTI1MTUwIj5SdW5zIG9uIH40LjUtYnl0ZSB1bml0czwvdGV4dD48L2c+PGc+PHJlY3QgeD0iODAiIHk9IjI2OCIgd2lkdGg9IjIyMCIgaGVpZ2h0PSI1NiIgcng9IjgiIHN0eWxlPSJmaWxsOiNFQUYzRTQ7c3Ryb2tlOnZhcigtLWhuZXQtYy1obmV0KSIgc3Ryb2tlLXdpZHRoPSIwLjc1IiAvPjx0ZXh0IHg9IjE5MCIgeT0iMjg4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9IjUwMCIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWluaykiPlRva2VuaXplciArIGVtYmVkZGluZzwvdGV4dD48dGV4dCB4PSIxOTAiIHk9IjMwNiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiIHN0eWxlPSJmaWxsOiMzRTdBNTIiPlBhcmFtZXRlcnMsIGFsbW9zdCBubyBGTE9QczwvdGV4dD48L2c+PGc+PHJlY3QgeD0iMzgwIiB5PSIyNjgiIHdpZHRoPSIyMjAiIGhlaWdodD0iNTYiIHJ4PSI4IiBzdHlsZT0iZmlsbDojRUFGM0U0O3N0cm9rZTp2YXIoLS1obmV0LWMtaG5ldCkiIHN0cm9rZS13aWR0aD0iMC43NSIgLz48dGV4dCB4PSI0OTAiIHk9IjI4OCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSI1MDAiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1pbmspIj5FbmNvZGVyICsgY2h1bmtlcjwvdGV4dD48dGV4dCB4PSI0OTAiIHk9IjMwNiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiIHN0eWxlPSJmaWxsOiMzRTdBNTIiPlBhcmFtZXRlcnMgYW5kIEZMT1BzPC90ZXh0PjwvZz48Zz48cmVjdCB4PSI4MCIgeT0iNDAwIiB3aWR0aD0iNTIwIiBoZWlnaHQ9IjM2IiByeD0iNCIgc3R5bGU9ImZpbGw6I0Y0RjRGMTtzdHJva2U6I0M5QzhDMCIgc3Ryb2tlLXdpZHRoPSIwLjc1IiAvPjx0ZXh0IHg9IjM0MCIgeT0iNDE4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9IjQwMCIgc3R5bGU9ImZpbGw6IzFFMUMxQSI+SWRlbnRpY2FsIHRleHQgaW4gYnl0ZXM8L3RleHQ+PC9nPjxsaW5lIHgxPSIxOTAiIHkxPSIxNzAiIHgyPSIxOTAiIHkyPSIxMzYiIHN0cm9rZT0iIzUyNTE1MCIgc3Ryb2tlLXdpZHRoPSIxLjIiIG1hcmtlci1lbmQ9InVybCgjZm0tYXJyb3cpIj48L2xpbmU+PGxpbmUgeDE9IjQ5MCIgeTE9IjE3MCIgeDI9IjQ5MCIgeTI9IjEzNiIgc3Ryb2tlPSIjNTI1MTUwIiBzdHJva2Utd2lkdGg9IjEuMiIgbWFya2VyLWVuZD0idXJsKCNmbS1hcnJvdykiPjwvbGluZT48bGluZSB4MT0iMTkwIiB5MT0iMjY2IiB4Mj0iMTkwIiB5Mj0iMjMyIiBzdHJva2U9IiM1MjUxNTAiIHN0cm9rZS13aWR0aD0iMS4yIiBtYXJrZXItZW5kPSJ1cmwoI2ZtLWFycm93KSI+PC9saW5lPjxsaW5lIHgxPSI0OTAiIHkxPSIyNjYiIHgyPSI0OTAiIHkyPSIyMzIiIHN0cm9rZT0iIzUyNTE1MCIgc3Ryb2tlLXdpZHRoPSIxLjIiIG1hcmtlci1lbmQ9InVybCgjZm0tYXJyb3cpIj48L2xpbmU+PGxpbmUgeDE9IjE5MCIgeTE9IjM5OCIgeDI9IjE5MCIgeTI9IjMyOCIgc3Ryb2tlPSIjNTI1MTUwIiBzdHJva2Utd2lkdGg9IjEuMiIgbWFya2VyLWVuZD0idXJsKCNmbS1hcnJvdykiPjwvbGluZT48bGluZSB4MT0iNDkwIiB5MT0iMzk4IiB4Mj0iNDkwIiB5Mj0iMzI4IiBzdHJva2U9IiM1MjUxNTAiIHN0cm9rZS13aWR0aD0iMS4yIiBtYXJrZXItZW5kPSJ1cmwoI2ZtLWFycm93KSI+PC9saW5lPjx0ZXh0IHg9IjM0MCIgeT0iMTkwIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzUyNTE1MCI+SWRlbnRpY2FsPC90ZXh0Pjx0ZXh0IHg9IjM0MCIgeT0iMjA0IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzUyNTE1MCI+YXJjaGl0ZWN0dXJlPC90ZXh0PjxsaW5lIHgxPSIyOTYiIHkxPSIyMjAiIHgyPSIzODQiIHkyPSIyMjAiIHN0cm9rZT0iIzUyNTE1MCIgc3Ryb2tlLXdpZHRoPSIxLjIiIG1hcmtlci1zdGFydD0idXJsKCNmbS1hcnJvdykiIG1hcmtlci1lbmQ9InVybCgjZm0tYXJyb3cpIj48L2xpbmU+PHBhdGggZD0iTTc2IDEwNCBINjIgVjI5NiBINzYiIGZpbGw9Im5vbmUiIHN0eWxlPSJzdHJva2U6dmFyKC0taG5ldC1jLWhuZXQpIiBzdHJva2Utd2lkdGg9IjEuNSIgLz48cGF0aCBkPSJNNjA0IDEwNCBINjE4IFYyOTYgSDYwNCIgZmlsbD0ibm9uZSIgc3R5bGU9InN0cm9rZTp2YXIoLS1obmV0LWMtaG5ldCkiIHN0cm9rZS13aWR0aD0iMS41IiAvPjxsaW5lIHgxPSIzMDQiIHkxPSIzMTYiIHgyPSIzNzYiIHkyPSIzMTYiIHN0eWxlPSJzdHJva2U6dmFyKC0taG5ldC1jLWluaykiIHN0cm9rZS13aWR0aD0iMS4yIiBtYXJrZXItc3RhcnQ9InVybCgjZm0tYXJyb3ctZykiIG1hcmtlci1lbmQ9InVybCgjZm0tYXJyb3ctZykiPjwvbGluZT48dGV4dCB4PSIzNDAiIHk9IjM0MiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSI1MDAiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1pbmspIj5PdXRlciBuZXR3b3JrcyBtYXRjaGVkIGluPC90ZXh0Pjx0ZXh0IHg9IjM0MCIgeT0iMzYwIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxNCIgZm9udC13ZWlnaHQ9IjUwMCIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWluaykiPnRvdGFsIHBhcmFtZXRlcnMgYW5kIEZMT1BzPC90ZXh0Pjwvc3ZnPg==" class="hnet-svg-sans block h-auto" />
</div>
<strong>Figure 3.</strong> Converting one rung of the BPE ladder into a byte-level 1-stage H-Net. The main backbone keeps the same architecture and runs on units of about 4.5 bytes in both models. The H-Net’s outer networks replace the tokenization layers and are matched to them in total parameters and FLOPs.
</div>
</figure>

</div>

### Compute multipliers: validation, downstreams

<span id="fig-4"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose" data-scaling-chart="plot" data-scaling-plot="">
<div class="hnet-frame sp-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Compute-optimal scaling laws
</div>
<div class="hnet-fig-tag">
Byte H-Net vs. BPE Transformer
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="sp-panels">
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
1.28×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
Validation BPB
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJWYWxpZGF0aW9uIEJQQiB2cy4gY29tcHV0ZSBmb3IgQlBFIGFuZCBILU5ldDsgQlBFIG5lZWRzIDEuMjjDlyB0aGUgY29tcHV0ZSBvZiB0aGUgSC1OZXQgZm9yIGVxdWFsIGxvc3MuIiBjbGFzcz0iYmxvY2sgaC1hdXRvIHctZnVsbCBvdmVyZmxvdy12aXNpYmxlIj48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMTgzLjIzMjU1MDE0MDUyNTQzIiB5Mj0iMTgzLjIzMjU1MDE0MDUyNTQzIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iMTgzLjIzMjU1MDE0MDUyNTQzIiB5Mj0iMTgzLjIzMjU1MDE0MDUyNTQzIj48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxNTMuNjM4NjUwNzg4NDI0NjYiIHkyPSIxNTMuNjM4NjUwNzg4NDI0NjYiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxNTMuNjM4NjUwNzg4NDI0NjYiIHkyPSIxNTMuNjM4NjUwNzg4NDI0NjYiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjEyNi4wODczODk2MjkwNzE1IiB5Mj0iMTI2LjA4NzM4OTYyOTA3MTUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxMjYuMDg3Mzg5NjI5MDcxNSIgeTI9IjEyNi4wODczODk2MjkwNzE1Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxMDAuMzE0OTA2MDAzMTk0OTkiIHkyPSIxMDAuMzE0OTA2MDAzMTk0OTkiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxMDAuMzE0OTA2MDAzMTk0OTkiIHkyPSIxMDAuMzE0OTA2MDAzMTk0OTkiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9Ijc2LjEwNTM3ODk1NTY0MzE4IiB5Mj0iNzYuMTA1Mzc4OTU1NjQzMTgiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI3Ni4xMDUzNzg5NTU2NDMxOCIgeTI9Ijc2LjEwNTM3ODk1NTY0MzE4Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSI1My4yODAwMjk3MDk4NjQyNCIgeTI9IjUzLjI4MDAyOTcwOTg2NDI0Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iNTMuMjgwMDI5NzA5ODY0MjQiIHkyPSI1My4yODAwMjk3MDk4NjQyNCI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMzEuNjg5MTAxNTI3MzgzMzQzIiB5Mj0iMzEuNjg5MTAxNTI3MzgzMzQzIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iMzEuNjg5MTAxNTI3MzgzMzQzIiB5Mj0iMzEuNjg5MTAxNTI3MzgzMzQzIj48L2xpbmU+PC9nPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIyMDAiIHkyPSIyMDAiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ4IiB4Mj0iNDgiIHkxPSIyNCIgeTI9IjIwMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNTguNzI3MjcyNzI3MjcyNjM0IiB4Mj0iNTguNzI3MjcyNzI3MjcyNjM0IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIxMzAuMjQyNDI0MjQyNDI0MiIgeDI9IjEzMC4yNDI0MjQyNDI0MjQyIiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIyMDEuNzU3NTc1NzU3NTc1NzgiIHgyPSIyMDEuNzU3NTc1NzU3NTc1NzgiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjI3My4yNzI3MjcyNzI3MjczNyIgeDI9IjI3My4yNzI3MjcyNzI3MjczNyIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxwYXRoIGNsYXNzPSJzcC1nYXAiIGQ9Ik01OS4zLDMyLjJMNjQuNCwzNy4wTDY5LjQsNDEuN0w3NC41LDQ2LjNMNzkuNiw1MC45TDg0LjcsNTUuNEw4OS44LDU5LjlMOTQuOCw2NC40TDk5LjksNjguOEwxMDUuMCw3My4xTDExMC4xLDc3LjRMMTE1LjIsODEuN0wxMjAuMyw4NS45TDEyNS4zLDkwLjBMMTMwLjQsOTQuMUwxMzUuNSw5OC4yTDE0MC42LDEwMi4yTDE0NS43LDEwNi4xTDE1MC43LDExMC4wTDE1NS44LDExMy45TDE2MC45LDExNy43TDE2Ni4wLDEyMS41TDE3MS4xLDEyNS4yTDE3Ni4yLDEyOC44TDE4MS4yLDEzMi40TDE4Ni4zLDEzNi4wTDE5MS40LDEzOS41TDE5Ni41LDE0My4wTDIwMS42LDE0Ni40TDIwNi42LDE0OS44TDIxMS43LDE1My4yTDIxNi44LDE1Ni41TDIyMS45LDE1OS43TDIyNy4wLDE2Mi45TDIzMi4xLDE2Ni4xTDIzNy4xLDE2OS4yTDI0Mi4yLDE3Mi4yTDI0Ny4zLDE3NS4yTDI1Mi40LDE3OC4yTDI1Ny41LDE4MS4xTDI2Mi41LDE4NC4wTDI2Mi41LDE4OC4zTDI1Ny41LDE4NS41TDI1Mi40LDE4Mi42TDI0Ny4zLDE3OS43TDI0Mi4yLDE3Ni44TDIzNy4xLDE3My44TDIzMi4xLDE3MC43TDIyNy4wLDE2Ny42TDIyMS45LDE2NC41TDIxNi44LDE2MS4zTDIxMS43LDE1OC4xTDIwNi42LDE1NC45TDIwMS42LDE1MS41TDE5Ni41LDE0OC4yTDE5MS40LDE0NC44TDE4Ni4zLDE0MS4zTDE4MS4yLDEzNy44TDE3Ni4yLDEzNC4zTDE3MS4xLDEzMC43TDE2Ni4wLDEyNy4wTDE2MC45LDEyMy40TDE1NS44LDExOS42TDE1MC43LDExNS44TDE0NS43LDExMi4wTDE0MC42LDEwOC4xTDEzNS41LDEwNC4yTDEzMC40LDEwMC4yTDEyNS4zLDk2LjJMMTIwLjMsOTIuMUwxMTUuMiw4OC4wTDExMC4xLDgzLjhMMTA1LjAsNzkuNkw5OS45LDc1LjNMOTQuOCw3MS4wTDg5LjgsNjYuNkw4NC43LDYyLjJMNzkuNiw1Ny43TDc0LjUsNTMuMkw2OS40LDQ4LjdMNjQuNCw0NC4wTDU5LjMsMzkuNFoiIC8+PHBhdGggY2xhc3M9InNwLWZpdCIgZGF0YS10b25lPSJicGUiIGQ9Ik01OC43LDMxLjdMNjMuOCwzNi41TDY4LjksNDEuMkw3NC4wLDQ1LjhMNzkuMSw1MC40TDg0LjIsNTUuMEw4OS4zLDU5LjVMOTQuNCw2NC4wTDk5LjUsNjguNEwxMDQuNiw3Mi43TDEwOS43LDc3LjFMMTE0LjgsODEuM0wxMTkuOSw4NS41TDEyNS4wLDg5LjdMMTMwLjEsOTMuOEwxMzUuMiw5Ny45TDE0MC4yLDEwMS45TDE0NS4zLDEwNS45TDE1MC40LDEwOS44TDE1NS41LDExMy43TDE2MC42LDExNy41TDE2NS43LDEyMS4zTDE3MC44LDEyNS4wTDE3NS45LDEyOC43TDE4MS4wLDEzMi4zTDE4Ni4xLDEzNS45TDE5MS4yLDEzOS40TDE5Ni4zLDE0Mi45TDIwMS40LDE0Ni4zTDIwNi41LDE0OS43TDIxMS42LDE1My4xTDIxNi43LDE1Ni40TDIyMS44LDE1OS42TDIyNi45LDE2Mi44TDIzMi4wLDE2Ni4wTDIzNy4xLDE2OS4xTDI0Mi4yLDE3Mi4yTDI0Ny4zLDE3NS4yTDI1Mi40LDE3OC4yTDI1Ny40LDE4MS4xTDI2Mi41LDE4NC4wIiAvPjxwYXRoIGNsYXNzPSJzcC1maXQiIGRhdGEtdG9uZT0iaG5ldCIgZD0iTTU5LjMsMzkuNEw2NC40LDQ0LjBMNjkuNCw0OC43TDc0LjUsNTMuMkw3OS42LDU3LjdMODQuNyw2Mi4yTDg5LjgsNjYuNkw5NC44LDcxLjBMOTkuOSw3NS4zTDEwNS4wLDc5LjZMMTEwLjEsODMuOEwxMTUuMiw4OC4wTDEyMC4zLDkyLjFMMTI1LjMsOTYuMkwxMzAuNCwxMDAuMkwxMzUuNSwxMDQuMkwxNDAuNiwxMDguMUwxNDUuNywxMTIuMEwxNTAuNywxMTUuOEwxNTUuOCwxMTkuNkwxNjAuOSwxMjMuNEwxNjYuMCwxMjcuMEwxNzEuMSwxMzAuN0wxNzYuMiwxMzQuM0wxODEuMiwxMzcuOEwxODYuMywxNDEuM0wxOTEuNCwxNDQuOEwxOTYuNSwxNDguMkwyMDEuNiwxNTEuNUwyMDYuNiwxNTQuOUwyMTEuNywxNTguMUwyMTYuOCwxNjEuM0wyMjEuOSwxNjQuNUwyMjcuMCwxNjcuNkwyMzIuMSwxNzAuN0wyMzcuMSwxNzMuOEwyNDIuMiwxNzYuOEwyNDcuMywxNzkuN0wyNTIuNCwxODIuNkwyNTcuNSwxODUuNUwyNjIuNSwxODguMyIgLz48cGF0aCBjbGFzcz0ic3AtYXJyb3ciIGQ9Ik0xMzUuNiwxMDAuN0gxMzguN00xMzQuMiw5Ny43TDEzOC43LDEwMC43TDEzNC4yLDEwMy43IiAvPjxwYXRoIGNsYXNzPSJzcC1kb3QiIGRhdGEtdG9uZT0iYnBlIiBkPSJNNTUuMiwzMS43YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME05MS4wLDY0LjBhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTEyNi43LDk0LjBhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTE2Mi41LDEyMS41YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xOTguMywxNDYuNmEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjM0LjAsMTY5LjRhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwIiAvPjxwYXRoIGNsYXNzPSJzcC1kb3QiIGRhdGEtdG9uZT0iaG5ldCIgZD0iTTU1LjgsMzkuNGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNOTEuNCw3MS4xYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xMjcuNiwxMDAuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTYzLjQsMTI3LjdhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTE5OS4xLDE1Mi4yYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0yMzQuOCwxNzQuNWEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDAiIC8+PC9zdmc+" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:20.25%;top:86.25%">10<sup>18</sup></span><span class="sp-xl" style="left:44.91%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:69.57%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:94.23%;top:86.25%">10<sup>21</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:76.35%">0.65</span><span class="sp-yl" style="left:16.55%;top:64.02%">0.70</span><span class="sp-yl" style="left:16.55%;top:52.54%">0.75</span><span class="sp-yl" style="left:16.55%;top:41.80%">0.80</span><span class="sp-yl" style="left:16.55%;top:31.71%">0.85</span><span class="sp-yl" style="left:16.55%;top:22.20%">0.90</span><span class="sp-yl" style="left:16.55%;top:13.20%">0.95</span><span class="sp-ml" style="left:49.22%;top:41.13%">1.28×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
1.83×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
Paloma Average
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJQYWxvbWEgQXZlcmFnZSB2cy4gY29tcHV0ZSBmb3IgQlBFIGFuZCBILU5ldDsgQlBFIG5lZWRzIDEuODPDlyB0aGUgY29tcHV0ZSBvZiB0aGUgSC1OZXQgZm9yIGVxdWFsIGxvc3MuIiBjbGFzcz0iYmxvY2sgaC1hdXRvIHctZnVsbCBvdmVyZmxvdy12aXNpYmxlIj48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMTYzLjk0MjA3NzAwMjkwMDI1IiB5Mj0iMTYzLjk0MjA3NzAwMjkwMDI1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iMTYzLjk0MjA3NzAwMjkwMDI1IiB5Mj0iMTYzLjk0MjA3NzAwMjkwMDI1Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxMTYuNjc5MjU5ODc2MzQxMDUiIHkyPSIxMTYuNjc5MjU5ODc2MzQxMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxMTYuNjc5MjU5ODc2MzQxMDUiIHkyPSIxMTYuNjc5MjU5ODc2MzQxMDUiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjczLjIwMTY4MjczNjc0NjQzIiB5Mj0iNzMuMjAxNjgyNzM2NzQ2NDMiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI3My4yMDE2ODI3MzY3NDY0MyIgeTI9IjczLjIwMTY4MjczNjc0NjQzIj48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIzMi45NDc3MzM2OTM1MjAyMzUiIHkyPSIzMi45NDc3MzM2OTM1MjAyMzUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIzMi45NDc3MzM2OTM1MjAyMzUiIHkyPSIzMi45NDc3MzM2OTM1MjAyMzUiPjwvbGluZT48L2c+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjIwMCIgeTI9IjIwMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDgiIHgyPSI0OCIgeTE9IjI0IiB5Mj0iMjAwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI1OC43MjcyNzI3MjcyNzI2MzQiIHgyPSI1OC43MjcyNzI3MjcyNzI2MzQiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjEzMC4yNDI0MjQyNDI0MjQyIiB4Mj0iMTMwLjI0MjQyNDI0MjQyNDIiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjIwMS43NTc1NzU3NTc1NzU3OCIgeDI9IjIwMS43NTc1NzU3NTc1NzU3OCIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMjczLjI3MjcyNzI3MjcyNzM3IiB4Mj0iMjczLjI3MjcyNzI3MjcyNzM3IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PHBhdGggY2xhc3M9InNwLWdhcCIgZD0iTTU5LjMsMzIuNkw2NC40LDM3LjNMNjkuNCw0Mi4wTDc0LjUsNDYuNkw3OS42LDUxLjFMODQuNyw1NS42TDg5LjgsNjAuMEw5NC44LDY0LjNMOTkuOSw2OC42TDEwNS4wLDcyLjlMMTEwLjEsNzcuMUwxMTUuMiw4MS4yTDEyMC4zLDg1LjNMMTI1LjMsODkuM0wxMzAuNCw5My4zTDEzNS41LDk3LjJMMTQwLjYsMTAxLjFMMTQ1LjcsMTA0LjlMMTUwLjcsMTA4LjdMMTU1LjgsMTEyLjRMMTYwLjksMTE2LjFMMTY2LjAsMTE5LjdMMTcxLjEsMTIzLjNMMTc2LjIsMTI2LjhMMTgxLjIsMTMwLjNMMTg2LjMsMTMzLjdMMTkxLjQsMTM3LjBMMTk2LjUsMTQwLjNMMjAxLjYsMTQzLjZMMjA2LjYsMTQ2LjhMMjExLjcsMTUwLjBMMjE2LjgsMTUzLjFMMjIxLjksMTU2LjJMMjI3LjAsMTU5LjNMMjMyLjEsMTYyLjJMMjM3LjEsMTY1LjJMMjQyLjIsMTY4LjFMMjQ3LjMsMTcwLjlMMjUyLjQsMTczLjdMMjU3LjUsMTc2LjVMMjYyLjUsMTc5LjJMMjYyLjUsMTg5LjBMMjU3LjUsMTg2LjRMMjUyLjQsMTgzLjhMMjQ3LjMsMTgxLjFMMjQyLjIsMTc4LjVMMjM3LjEsMTc1LjdMMjMyLjEsMTcyLjlMMjI3LjAsMTcwLjFMMjIxLjksMTY3LjJMMjE2LjgsMTY0LjNMMjExLjcsMTYxLjRMMjA2LjYsMTU4LjRMMjAxLjYsMTU1LjNMMTk2LjUsMTUyLjJMMTkxLjQsMTQ5LjFMMTg2LjMsMTQ1LjlMMTgxLjIsMTQyLjdMMTc2LjIsMTM5LjRMMTcxLjEsMTM2LjFMMTY2LjAsMTMyLjdMMTYwLjksMTI5LjNMMTU1LjgsMTI1LjhMMTUwLjcsMTIyLjJMMTQ1LjcsMTE4LjdMMTQwLjYsMTE1LjBMMTM1LjUsMTExLjRMMTMwLjQsMTA3LjZMMTI1LjMsMTAzLjhMMTIwLjMsMTAwLjBMMTE1LjIsOTYuMUwxMTAuMSw5Mi4yTDEwNS4wLDg4LjJMOTkuOSw4NC4xTDk0LjgsODAuMEw4OS44LDc1LjlMODQuNyw3MS43TDc5LjYsNjcuNEw3NC41LDYzLjFMNjkuNCw1OC43TDY0LjQsNTQuM0w1OS4zLDQ5LjhaIiAvPjxwYXRoIGNsYXNzPSJzcC1maXQiIGRhdGEtdG9uZT0iYnBlIiBkPSJNNTguNywzMi4xTDYzLjgsMzYuOEw2OC45LDQxLjVMNzQuMCw0Ni4xTDc5LjEsNTAuNkw4NC4yLDU1LjFMODkuMyw1OS42TDk0LjQsNjMuOUw5OS41LDY4LjNMMTA0LjYsNzIuNUwxMDkuNyw3Ni43TDExNC44LDgwLjlMMTE5LjksODUuMEwxMjUuMCw4OS4wTDEzMC4xLDkzLjBMMTM1LjIsOTcuMEwxNDAuMiwxMDAuOUwxNDUuMywxMDQuN0wxNTAuNCwxMDguNUwxNTUuNSwxMTIuMkwxNjAuNiwxMTUuOUwxNjUuNywxMTkuNUwxNzAuOCwxMjMuMUwxNzUuOSwxMjYuNkwxODEuMCwxMzAuMUwxODYuMSwxMzMuNUwxOTEuMiwxMzYuOUwxOTYuMywxNDAuMkwyMDEuNCwxNDMuNUwyMDYuNSwxNDYuN0wyMTEuNiwxNDkuOUwyMTYuNywxNTMuMUwyMjEuOCwxNTYuMkwyMjYuOSwxNTkuMkwyMzIuMCwxNjIuMkwyMzcuMSwxNjUuMUwyNDIuMiwxNjguMUwyNDcuMywxNzAuOUwyNTIuNCwxNzMuN0wyNTcuNCwxNzYuNUwyNjIuNSwxNzkuMiIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik01OS4zLDQ5LjhMNjQuNCw1NC4zTDY5LjQsNTguN0w3NC41LDYzLjFMNzkuNiw2Ny40TDg0LjcsNzEuN0w4OS44LDc1LjlMOTQuOCw4MC4wTDk5LjksODQuMUwxMDUuMCw4OC4yTDExMC4xLDkyLjJMMTE1LjIsOTYuMUwxMjAuMywxMDAuMEwxMjUuMywxMDMuOEwxMzAuNCwxMDcuNkwxMzUuNSwxMTEuNEwxNDAuNiwxMTUuMEwxNDUuNywxMTguN0wxNTAuNywxMjIuMkwxNTUuOCwxMjUuOEwxNjAuOSwxMjkuM0wxNjYuMCwxMzIuN0wxNzEuMSwxMzYuMUwxNzYuMiwxMzkuNEwxODEuMiwxNDIuN0wxODYuMywxNDUuOUwxOTEuNCwxNDkuMUwxOTYuNSwxNTIuMkwyMDEuNiwxNTUuM0wyMDYuNiwxNTguNEwyMTEuNywxNjEuNEwyMTYuOCwxNjQuM0wyMjEuOSwxNjcuMkwyMjcuMCwxNzAuMUwyMzIuMSwxNzIuOUwyMzcuMSwxNzUuN0wyNDIuMiwxNzguNUwyNDcuMywxODEuMUwyNTIuNCwxODMuOEwyNTcuNSwxODYuNEwyNjIuNSwxODkuMCIgLz48cGF0aCBjbGFzcz0ic3AtYXJyb3ciIGQ9Ik0xMzUuNiwxMDguMUgxNDkuOU0xNDUuNCwxMDUuMUwxNDkuOSwxMDguMUwxNDUuNCwxMTEuMSIgLz48cGF0aCBjbGFzcz0ic3AtZG90IiBkYXRhLXRvbmU9ImJwZSIgZD0iTTU1LjIsMzIuMWEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNOTEuMCw2NC4wYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xMjYuNyw5My4yYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xNjIuNSwxMTkuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTk4LjMsMTQzLjdhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTIzNC4wLDE2NS40YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48cGF0aCBjbGFzcz0ic3AtZG90IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik01NS44LDQ5LjhhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTkxLjQsODAuMWEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTI3LjYsMTA4LjFhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTE2My40LDEzMy4zYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xOTkuMSwxNTYuMGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjM0LjgsMTc2LjRhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwIiAvPjwvc3ZnPg==" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:20.25%;top:86.25%">10<sup>18</sup></span><span class="sp-xl" style="left:44.91%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:69.57%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:94.23%;top:86.25%">10<sup>21</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:68.31%">1.1</span><span class="sp-yl" style="left:16.55%;top:48.62%">1.2</span><span class="sp-yl" style="left:16.55%;top:30.50%">1.3</span><span class="sp-yl" style="left:16.55%;top:13.73%">1.4</span><span class="sp-ml" style="left:53.07%;top:44.21%">1.83×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
2.06×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
OLMES Average
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJPTE1FUyBBdmVyYWdlIHZzLiBjb21wdXRlIGZvciBCUEUgYW5kIEgtTmV0OyBCUEUgbmVlZHMgMi4wNsOXIHRoZSBjb21wdXRlIG9mIHRoZSBILU5ldCBmb3IgZXF1YWwgbG9zcy4iIGNsYXNzPSJibG9jayBoLWF1dG8gdy1mdWxsIG92ZXJmbG93LXZpc2libGUiPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxNzcuMDIwMzI1NjE3OTYyODQiIHkyPSIxNzcuMDIwMzI1NjE3OTYyODQiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxNzcuMDIwMzI1NjE3OTYyODQiIHkyPSIxNzcuMDIwMzI1NjE3OTYyODQiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjE0NC4wMzA1NjY1MTQwMzQ2NiIgeTI9IjE0NC4wMzA1NjY1MTQwMzQ2NiI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjE0NC4wMzA1NjY1MTQwMzQ2NiIgeTI9IjE0NC4wMzA1NjY1MTQwMzQ2NiI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMTE0LjUyMDIyMTQwMTUzODMiIHkyPSIxMTQuNTIwMjIxNDAxNTM4MyI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjExNC41MjAyMjE0MDE1MzgzIiB5Mj0iMTE0LjUyMDIyMTQwMTUzODMiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9Ijg3LjgyNDg2NzA2MzE2MjA2IiB5Mj0iODcuODI0ODY3MDYzMTYyMDYiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI4Ny44MjQ4NjcwNjMxNjIwNiIgeTI9Ijg3LjgyNDg2NzA2MzE2MjA2Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSI2My40NTM5MTc5Njg1NjM4NCIgeTI9IjYzLjQ1MzkxNzk2ODU2Mzg0Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iNjMuNDUzOTE3OTY4NTYzODQiIHkyPSI2My40NTM5MTc5Njg1NjM4NCI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iNDEuMDM0ODE4MDU3Nzc4MDQiIHkyPSI0MS4wMzQ4MTgwNTc3NzgwNCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjQxLjAzNDgxODA1Nzc3ODA0IiB5Mj0iNDEuMDM0ODE4MDU3Nzc4MDQiPjwvbGluZT48L2c+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjIwMCIgeTI9IjIwMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDgiIHgyPSI0OCIgeTE9IjI0IiB5Mj0iMjAwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI1OC43MjcyNzI3MjcyNzI2MzQiIHgyPSI1OC43MjcyNzI3MjcyNzI2MzQiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjEzMC4yNDI0MjQyNDI0MjQyIiB4Mj0iMTMwLjI0MjQyNDI0MjQyNDIiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjIwMS43NTc1NzU3NTc1NzU3OCIgeDI9IjIwMS43NTc1NzU3NTc1NzU3OCIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMjczLjI3MjcyNzI3MjcyNzM3IiB4Mj0iMjczLjI3MjcyNzI3MjcyNzM3IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PHBhdGggY2xhc3M9InNwLWdhcCIgZD0iTTU5LjMsMzEuNkw2NC40LDM1LjdMNjkuNCwzOS45TDc0LjUsNDQuMEw3OS42LDQ4LjBMODQuNyw1Mi4xTDg5LjgsNTYuMUw5NC44LDYwLjFMOTkuOSw2NC4xTDEwNS4wLDY4LjBMMTEwLjEsNzEuOUwxMTUuMiw3NS44TDEyMC4zLDc5LjZMMTI1LjMsODMuNUwxMzAuNCw4Ny4yTDEzNS41LDkxLjBMMTQwLjYsOTQuN0wxNDUuNyw5OC40TDE1MC43LDEwMi4xTDE1NS44LDEwNS43TDE2MC45LDEwOS4zTDE2Ni4wLDExMi45TDE3MS4xLDExNi40TDE3Ni4yLDExOS45TDE4MS4yLDEyMy40TDE4Ni4zLDEyNi44TDE5MS40LDEzMC4yTDE5Ni41LDEzMy42TDIwMS42LDEzNi45TDIwNi42LDE0MC4zTDIxMS43LDE0My41TDIxNi44LDE0Ni44TDIyMS45LDE1MC4wTDIyNy4wLDE1My4yTDIzMi4xLDE1Ni4zTDIzNy4xLDE1OS40TDI0Mi4yLDE2Mi41TDI0Ny4zLDE2NS42TDI1Mi40LDE2OC42TDI1Ny41LDE3MS42TDI2Mi41LDE3NC41TDI2Mi41LDE4Ny4yTDI1Ny41LDE4NC40TDI1Mi40LDE4MS41TDI0Ny4zLDE3OC42TDI0Mi4yLDE3NS43TDIzNy4xLDE3Mi44TDIzMi4xLDE2OS44TDIyNy4wLDE2Ni44TDIyMS45LDE2My44TDIxNi44LDE2MC43TDIxMS43LDE1Ny42TDIwNi42LDE1NC41TDIwMS42LDE1MS4zTDE5Ni41LDE0OC4xTDE5MS40LDE0NC45TDE4Ni4zLDE0MS42TDE4MS4yLDEzOC4zTDE3Ni4yLDEzNS4wTDE3MS4xLDEzMS42TDE2Ni4wLDEyOC4yTDE2MC45LDEyNC44TDE1NS44LDEyMS4zTDE1MC43LDExNy44TDE0NS43LDExNC4zTDE0MC42LDExMC44TDEzNS41LDEwNy4yTDEzMC40LDEwMy42TDEyNS4zLDk5LjlMMTIwLjMsOTYuMkwxMTUuMiw5Mi41TDExMC4xLDg4LjhMMTA1LjAsODUuMEw5OS45LDgxLjJMOTQuOCw3Ny40TDg5LjgsNzMuNUw4NC43LDY5LjZMNzkuNiw2NS43TDc0LjUsNjEuN0w2OS40LDU3LjhMNjQuNCw1My44TDU5LjMsNDkuN1oiIC8+PHBhdGggY2xhc3M9InNwLWZpdCIgZGF0YS10b25lPSJicGUiIGQ9Ik01OC43LDMxLjFMNjMuOCwzNS4zTDY4LjksMzkuNEw3NC4wLDQzLjVMNzkuMSw0Ny42TDg0LjIsNTEuN0w4OS4zLDU1LjdMOTQuNCw1OS43TDk5LjUsNjMuN0wxMDQuNiw2Ny43TDEwOS43LDcxLjZMMTE0LjgsNzUuNUwxMTkuOSw3OS4zTDEyNS4wLDgzLjJMMTMwLjEsODcuMEwxMzUuMiw5MC43TDE0MC4yLDk0LjVMMTQ1LjMsOTguMkwxNTAuNCwxMDEuOEwxNTUuNSwxMDUuNUwxNjAuNiwxMDkuMUwxNjUuNywxMTIuN0wxNzAuOCwxMTYuMkwxNzUuOSwxMTkuN0wxODEuMCwxMjMuMkwxODYuMSwxMjYuN0wxOTEuMiwxMzAuMUwxOTYuMywxMzMuNUwyMDEuNCwxMzYuOEwyMDYuNSwxNDAuMkwyMTEuNiwxNDMuNEwyMTYuNywxNDYuN0wyMjEuOCwxNDkuOUwyMjYuOSwxNTMuMUwyMzIuMCwxNTYuM0wyMzcuMSwxNTkuNEwyNDIuMiwxNjIuNUwyNDcuMywxNjUuNkwyNTIuNCwxNjguNkwyNTcuNCwxNzEuNkwyNjIuNSwxNzQuNSIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik01OS4zLDQ5LjdMNjQuNCw1My44TDY5LjQsNTcuOEw3NC41LDYxLjdMNzkuNiw2NS43TDg0LjcsNjkuNkw4OS44LDczLjVMOTQuOCw3Ny40TDk5LjksODEuMkwxMDUuMCw4NS4wTDExMC4xLDg4LjhMMTE1LjIsOTIuNUwxMjAuMyw5Ni4yTDEyNS4zLDk5LjlMMTMwLjQsMTAzLjZMMTM1LjUsMTA3LjJMMTQwLjYsMTEwLjhMMTQ1LjcsMTE0LjNMMTUwLjcsMTE3LjhMMTU1LjgsMTIxLjNMMTYwLjksMTI0LjhMMTY2LjAsMTI4LjJMMTcxLjEsMTMxLjZMMTc2LjIsMTM1LjBMMTgxLjIsMTM4LjNMMTg2LjMsMTQxLjZMMTkxLjQsMTQ0LjlMMTk2LjUsMTQ4LjFMMjAxLjYsMTUxLjNMMjA2LjYsMTU0LjVMMjExLjcsMTU3LjZMMjE2LjgsMTYwLjdMMjIxLjksMTYzLjhMMjI3LjAsMTY2LjhMMjMyLjEsMTY5LjhMMjM3LjEsMTcyLjhMMjQyLjIsMTc1LjdMMjQ3LjMsMTc4LjZMMjUyLjQsMTgxLjVMMjU3LjUsMTg0LjRMMjYyLjUsMTg3LjIiIC8+PHBhdGggY2xhc3M9InNwLWFycm93IiBkPSJNMTM1LjYsMTA0LjBIMTUzLjVNMTQ5LjAsMTAxLjBMMTUzLjUsMTA0LjBMMTQ5LjAsMTA3LjAiIC8+PHBhdGggY2xhc3M9InNwLWRvdCIgZGF0YS10b25lPSJicGUiIGQ9Ik01NS4yLDMxLjFhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTkxLjAsNTkuOGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTI2LjcsODcuMWEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTYyLjUsMTEyLjlhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTE5OC4zLDEzNy4xYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0yMzQuMCwxNTkuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDAiIC8+PHBhdGggY2xhc3M9InNwLWRvdCIgZGF0YS10b25lPSJobmV0IiBkPSJNNTUuOCw0OS43YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME05MS40LDc3LjVhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTEyNy42LDEwNC4wYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xNjMuNCwxMjguOGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTk5LjEsMTUyLjBhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTIzNC44LDE3My41YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48L3N2Zz4=" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:20.25%;top:86.25%">10<sup>18</sup></span><span class="sp-xl" style="left:44.91%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:69.57%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:94.23%;top:86.25%">10<sup>21</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:73.76%">0.8</span><span class="sp-yl" style="left:16.55%;top:60.01%">0.9</span><span class="sp-yl" style="left:16.55%;top:47.72%">1.0</span><span class="sp-yl" style="left:16.55%;top:36.59%">1.1</span><span class="sp-yl" style="left:16.55%;top:26.44%">1.2</span><span class="sp-yl" style="left:16.55%;top:17.10%">1.3</span><span class="sp-ml" style="left:54.30%;top:42.51%">2.06×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
</div>
</div>
<div class="mt-6 flex flex-wrap justify-center gap-6 text-sm text-foreground">
<span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="hnet" aria-hidden="true"></span>Byte H-Net</span><span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="bpe" aria-hidden="true"></span>BPE Transformer</span>
</div>
<strong>Figure 4.</strong> Compute-optimal scaling of the BPE Transformer ladder and matched H-Net models. The H-Net reaches the BPE Transformer's loss with 22% less compute on held-out pretraining data (validation bpb), and the gap widens on downstream evaluation suites.
</div>
</figure>

</div>

At all model sizes, **the H-Net run achieved lower loss than the matching BPE Transformer rung** – the “dynamic tokenization” interpretation outperformed the static tokenizer out of the box!

After fitting compute-to-loss power laws to both ladders, we can compare the compute efficiency of both architectures, quantified by how much less compute the H-Net takes to reach the same loss as the BPE ladder ([Figure 4](#fig-4)).

**In-domain**: The H-Net is 1.28x more compute efficient than the BPE Transformer.

**Evaluations**: We examined standard downstream evaluation suites such as [Paloma](https://arxiv.org/abs/2312.10523) and [OLMES](https://github.com/allenai/olmes), each of which consists of a mixture of dozens of datasets and tasks spanning human languages and domains (code, math, etc.). For each one, we measured the “soft accuracy” of a model as the bits-per-byte it assigns to the correct answer. Re-fitting compute-to-bpb scaling laws to each suite, we see that the gap between H-Nets and BPE Transformers grows further to around 2x.

In [the second post of this series](/blog/from-tokens-to-bytes-part-2#loss-to-loss-scaling-laws-how-pretraining-transfers-downstream), we analyze the out-of-distribution behavior of a range of language models more deeply, providing support for the hypothesis that more flexible and semantic chunking leads to stronger downstream transfer.

### Compute multipliers: code

Interestingly, H-Nets particularly excel on code. Fitting the same laws to each programming language it was trained on, the H-Net’s compute multiplier rises for all 15 languages: from 1.49x on Markdown to 2.40x on Go, with a median of 2.04x ([Figure 5](#fig-5)).

The gains are larger still on languages outside the training mix. On ten Stack v2 languages that were not part of the data mix, including OCaml, Prolog, Lean, and Fortran, H-Net’s multiplier rises to a median of 3.10x, from 2.19x on Haskell to **5.37x** on Prolog.

(Why is this important? LLMs are often asked to work with code they may not have seen much data for, and are increasingly used to invent or reason over new languages such as DSLs, kernel programming languages, and hardware abstraction layers. So OOD code performance may actually be quite meaningful to frontier models.)

<span id="fig-5"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose" data-scaling-chart="plot" data-scaling-plot="">
<div class="hnet-frame sp-code-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Compute efficiency gain on code
</div>
<div class="hnet-seg" role="group" aria-label="Code evaluation set">
In distribution
Out of distribution
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="sp-code" tabindex="0" role="group" aria-label="Use the arrow keys to move between languages">
<div class="sp-code-main">
<div class="relative">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgNjQwIDQwNSIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJNYXJrZG93biB2cy4gY29tcHV0ZSBmb3IgQlBFIGFuZCBILU5ldDsgQlBFIG5lZWRzIDEuNDnDlyB0aGUgY29tcHV0ZSBvZiB0aGUgSC1OZXQgZm9yIGVxdWFsIGxvc3MuIiBjbGFzcz0iYmxvY2sgaC1hdXRvIHctZnVsbCBvdmVyZmxvdy12aXNpYmxlIj48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjY0IiB4Mj0iNjIwIiB5MT0iMzUwLjE0NTIwNTQ3MjgzOTkiIHkyPSIzNTAuMTQ1MjA1NDcyODM5OSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNjAiIHgyPSI2NCIgeTE9IjM1MC4xNDUyMDU0NzI4Mzk5IiB5Mj0iMzUwLjE0NTIwNTQ3MjgzOTkiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI2NCIgeDI9IjYyMCIgeTE9IjI2NC42NjEyMDkzNDY5NzYzNiIgeTI9IjI2NC42NjEyMDkzNDY5NzYzNiI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNjAiIHgyPSI2NCIgeTE9IjI2NC42NjEyMDkzNDY5NzYzNiIgeTI9IjI2NC42NjEyMDkzNDY5NzYzNiI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjY0IiB4Mj0iNjIwIiB5MT0iMTg5LjI1ODk4MDk1ODIyMTYzIiB5Mj0iMTg5LjI1ODk4MDk1ODIyMTYzIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI2MCIgeDI9IjY0IiB5MT0iMTg5LjI1ODk4MDk1ODIyMTYzIiB5Mj0iMTg5LjI1ODk4MDk1ODIyMTYzIj48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNjQiIHgyPSI2MjAiIHkxPSIxMjEuODA5Mzg5MjUzMzA3NjciIHkyPSIxMjEuODA5Mzg5MjUzMzA3NjciPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjYwIiB4Mj0iNjQiIHkxPSIxMjEuODA5Mzg5MjUzMzA3NjciIHkyPSIxMjEuODA5Mzg5MjUzMzA3NjciPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI2NCIgeDI9IjYyMCIgeTE9IjYwLjc5MzgxMTcwOTk5MzU4IiB5Mj0iNjAuNzkzODExNzA5OTkzNTgiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjYwIiB4Mj0iNjQiIHkxPSI2MC43OTM4MTE3MDk5OTM1OCIgeTI9IjYwLjc5MzgxMTcwOTk5MzU4Ij48L2xpbmU+PC9nPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNjQiIHgyPSI2MjAiIHkxPSIzNTUiIHkyPSIzNTUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjY0IiB4Mj0iNjQiIHkxPSIyNCIgeTI9IjM1NSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iODkuMjcyNzI3MjcyNzI3MDUiIHgyPSI4OS4yNzI3MjcyNzI3MjcwNSIgeTE9IjM1NSIgeTI9IjM2MCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMjU3Ljc1NzU3NTc1NzU3NTY0IiB4Mj0iMjU3Ljc1NzU3NTc1NzU3NTY0IiB5MT0iMzU1IiB5Mj0iMzYwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0MjYuMjQyNDI0MjQyNDI0MyIgeDI9IjQyNi4yNDI0MjQyNDI0MjQzIiB5MT0iMzU1IiB5Mj0iMzYwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI1OTQuNzI3MjcyNzI3MjczIiB4Mj0iNTk0LjcyNzI3MjcyNzI3MyIgeTE9IjM1NSIgeTI9IjM2MCI+PC9saW5lPjxwYXRoIGNsYXNzPSJzcC1nYXAiIGQ9Ik05MC42LDM5LjBMMTAyLjUsNDcuNUwxMTQuNSw1Ni4wTDEyNi41LDY0LjRMMTM4LjUsNzIuN0wxNTAuNCw4MC45TDE2Mi40LDg5LjBMMTc0LjQsOTcuMUwxODYuMywxMDUuMEwxOTguMywxMTIuOUwyMTAuMywxMjAuNkwyMjIuMywxMjguM0wyMzQuMiwxMzUuOEwyNDYuMiwxNDMuM0wyNTguMiwxNTAuN0wyNzAuMiwxNTguMEwyODIuMSwxNjUuMkwyOTQuMSwxNzIuM0wzMDYuMSwxNzkuM0wzMTguMCwxODYuMkwzMzAuMCwxOTMuMEwzNDIuMCwxOTkuOEwzNTQuMCwyMDYuNEwzNjUuOSwyMTMuMEwzNzcuOSwyMTkuNEwzODkuOSwyMjUuOEw0MDEuOCwyMzIuMUw0MTMuOCwyMzguM0w0MjUuOCwyNDQuNEw0MzcuOCwyNTAuNEw0NDkuNywyNTYuNEw0NjEuNywyNjIuMkw0NzMuNywyNjguMEw0ODUuNiwyNzMuN0w0OTcuNiwyNzkuM0w1MDkuNiwyODQuOEw1MjEuNiwyOTAuMkw1MzMuNSwyOTUuNUw1NDUuNSwzMDAuOEw1NTcuNSwzMDUuOUw1NjkuNSwzMTEuMEw1NjkuNSwzMjMuMUw1NTcuNSwzMTguMkw1NDUuNSwzMTMuM0w1MzMuNSwzMDguMkw1MjEuNiwzMDMuMUw1MDkuNiwyOTcuOUw0OTcuNiwyOTIuNkw0ODUuNiwyODcuMkw0NzMuNywyODEuN0w0NjEuNywyNzYuMkw0NDkuNywyNzAuNkw0MzcuOCwyNjQuOEw0MjUuOCwyNTkuMEw0MTMuOCwyNTMuMUw0MDEuOCwyNDcuMUwzODkuOSwyNDEuMUwzNzcuOSwyMzQuOUwzNjUuOSwyMjguN0wzNTQuMCwyMjIuM0wzNDIuMCwyMTUuOUwzMzAuMCwyMDkuNEwzMTguMCwyMDIuOEwzMDYuMSwxOTYuMUwyOTQuMSwxODkuM0wyODIuMSwxODIuNEwyNzAuMiwxNzUuNEwyNTguMiwxNjguNEwyNDYuMiwxNjEuMkwyMzQuMiwxNTQuMEwyMjIuMywxNDYuNkwyMTAuMywxMzkuMkwxOTguMywxMzEuN0wxODYuMywxMjQuMUwxNzQuNCwxMTYuNEwxNjIuNCwxMDguNkwxNTAuNCwxMDAuN0wxMzguNSw5Mi43TDEyNi41LDg0LjZMMTE0LjUsNzYuNEwxMDIuNSw2OC4yTDkwLjYsNTkuOFoiIC8+PHBhdGggY2xhc3M9InNwLWZpdCIgZGF0YS10b25lPSJicGUiIGQ9Ik04OS4yLDM4LjBMMTAxLjIsNDYuNkwxMTMuMiw1NS4xTDEyNS4zLDYzLjZMMTM3LjMsNzEuOUwxNDkuMyw4MC4xTDE2MS4zLDg4LjNMMTczLjMsOTYuM0wxODUuMywxMDQuM0wxOTcuMywxMTIuMkwyMDkuMywxMjAuMEwyMjEuMywxMjcuNkwyMzMuMywxMzUuMkwyNDUuMywxNDIuN0wyNTcuMywxNTAuMkwyNjkuMywxNTcuNUwyODEuMywxNjQuN0wyOTMuMywxNzEuOEwzMDUuMywxNzguOUwzMTcuMywxODUuOEwzMjkuMywxOTIuN0wzNDEuNCwxOTkuNEwzNTMuNCwyMDYuMUwzNjUuNCwyMTIuN0wzNzcuNCwyMTkuMkwzODkuNCwyMjUuNkw0MDEuNCwyMzEuOUw0MTMuNCwyMzguMUw0MjUuNCwyNDQuMkw0MzcuNCwyNTAuM0w0NDkuNCwyNTYuMkw0NjEuNCwyNjIuMUw0NzMuNCwyNjcuOUw0ODUuNCwyNzMuNkw0OTcuNCwyNzkuMkw1MDkuNCwyODQuN0w1MjEuNCwyOTAuMUw1MzMuNCwyOTUuNUw1NDUuNCwzMDAuN0w1NTcuNCwzMDUuOUw1NjkuNSwzMTEuMCIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik05MC42LDU5LjhMMTAyLjUsNjguMkwxMTQuNSw3Ni40TDEyNi41LDg0LjZMMTM4LjUsOTIuN0wxNTAuNCwxMDAuN0wxNjIuNCwxMDguNkwxNzQuNCwxMTYuNEwxODYuMywxMjQuMUwxOTguMywxMzEuN0wyMTAuMywxMzkuMkwyMjIuMywxNDYuNkwyMzQuMiwxNTQuMEwyNDYuMiwxNjEuMkwyNTguMiwxNjguNEwyNzAuMiwxNzUuNEwyODIuMSwxODIuNEwyOTQuMSwxODkuM0wzMDYuMSwxOTYuMUwzMTguMCwyMDIuOEwzMzAuMCwyMDkuNEwzNDIuMCwyMTUuOUwzNTQuMCwyMjIuM0wzNjUuOSwyMjguN0wzNzcuOSwyMzQuOUwzODkuOSwyNDEuMUw0MDEuOCwyNDcuMUw0MTMuOCwyNTMuMUw0MjUuOCwyNTkuMEw0MzcuOCwyNjQuOEw0NDkuNywyNzAuNkw0NjEuNywyNzYuMkw0NzMuNywyODEuN0w0ODUuNiwyODcuMkw0OTcuNiwyOTIuNkw1MDkuNiwyOTcuOUw1MjEuNiwzMDMuMUw1MzMuNSwzMDguMkw1NDUuNSwzMTMuM0w1NTcuNSwzMTguMkw1NjkuNSwzMjMuMSIgLz48cGF0aCBjbGFzcz0ic3AtYXJyb3ciIGQ9Ik0yNjQuMiwxNjkuM0gyODkuME0yODQuNSwxNjYuM0wyODkuMCwxNjkuM0wyODQuNSwxNzIuMyIgLz48cGF0aCBjbGFzcz0ic3AtZG90IiBkYXRhLXRvbmU9ImJwZSIgZD0iTTg1LjcsMzguMGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTcwLjAsOTYuNWEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjU0LjMsMTUwLjRhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTMzOC41LDE5OS44YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME00MjIuNywyNDQuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNNTA3LjAsMjg1LjJhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwIiAvPjxwYXRoIGNsYXNzPSJzcC1kb3QiIGRhdGEtdG9uZT0iaG5ldCIgZD0iTTg3LjEsNTkuOGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTcxLjEsMTE2LjVhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTI1Ni4yLDE2OS4zYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0zNDAuNiwyMTcuMGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNNDI0LjgsMjYwLjJhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTUwOC45LDI5OS4xYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48L3N2Zz4=" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:13.95%;top:89.38%">10<sup>18</sup></span><span class="sp-xl" style="left:40.27%;top:89.38%">10<sup>19</sup></span><span class="sp-xl" style="left:66.60%;top:89.38%">10<sup>20</sup></span><span class="sp-xl" style="left:92.93%;top:89.38%">10<sup>21</sup></span><span class="sp-xt" style="left:53.44%;top:94.32%">Compute (FLOPs)</span><span class="sp-yt" style="left:1.88%;top:46.79%">Loss (BPB)</span><span class="sp-yl" style="left:10.00%;top:86.46%">0.7</span><span class="sp-yl" style="left:10.00%;top:65.35%">0.8</span><span class="sp-yl" style="left:10.00%;top:46.73%">0.9</span><span class="sp-yl" style="left:10.00%;top:30.08%">1.0</span><span class="sp-yl" style="left:10.00%;top:15.01%">1.1</span><span class="sp-ml" style="left:45.79%;top:41.31%">1.49×</span>
<div class="sp-corner">
<span class="sp-corner-n">1.49×</span><span class="sp-corner-l">Markdown</span>
</div>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
<div class="sp-code-side">
<div class="sp-code-nav">
‹
<span>1 / 15</span>
›
</div>
<div class="sp-code-view" role="listbox" aria-label="Languages, ranked by compute multiplier; scroll over the list to move through them">
<div class="sp-code-list">
<div class="sp-code-ptr" aria-hidden="true" style="transform:translateY(0px)">

</div>
<span class="sp-row-name">Markdown</span><span class="sp-bar"><span style="width:35.2%"></span></span>
<span class="sp-row-name">Swift</span><span class="sp-bar"><span style="width:40.5%"></span></span>
<span class="sp-row-name">C#</span><span class="sp-bar"><span style="width:54.4%"></span></span>
<span class="sp-row-name">C++</span><span class="sp-bar"><span style="width:60.0%"></span></span>
<span class="sp-row-name">TypeScript</span><span class="sp-bar"><span style="width:65.9%"></span></span>
<span class="sp-row-name">PHP</span><span class="sp-bar"><span style="width:71.3%"></span></span>
<span class="sp-row-name">Java</span><span class="sp-bar"><span style="width:73.5%"></span></span>
<span class="sp-row-name">SQL</span><span class="sp-bar"><span style="width:74.3%"></span></span>
<span class="sp-row-name">C</span><span class="sp-bar"><span style="width:78.1%"></span></span>
<span class="sp-row-name">Ruby</span><span class="sp-bar"><span style="width:80.3%"></span></span>
<span class="sp-row-name">Shell</span><span class="sp-bar"><span style="width:84.9%"></span></span>
<span class="sp-row-name">JavaScript</span><span class="sp-bar"><span style="width:85.1%"></span></span>
<span class="sp-row-name">Rust</span><span class="sp-bar"><span style="width:87.6%"></span></span>
<span class="sp-row-name">Python</span><span class="sp-bar"><span style="width:88.7%"></span></span>
<span class="sp-row-name">Go</span><span class="sp-bar"><span style="width:100.0%"></span></span>
</div>
</div>
</div>
</div>
</div>
<div class="mt-6 flex flex-wrap justify-center gap-6 text-sm text-foreground">
<span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="hnet" aria-hidden="true"></span>Byte H-Net</span><span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="bpe" aria-hidden="true"></span>BPE Transformer</span>
</div>
<strong>Figure 5.</strong> Compute multiplier on code, one language at a time: how much more compute BPE needs to match the H-Net. The H-Net’s compute efficiency grows on code, from 1.49× (Markdown) to 2.40× (Go) on the 15 languages in the training mix (In distribution), and further on 10 languages outside it (Out of distribution), from 2.19× (Haskell) to 5.37× (Prolog). Scroll the list or use the arrows to move between languages.
</div>
</figure>

</div>

Intuitively, we hypothesize these phenomena arise for a few reasons:

- H-Nets perform better on new distributions in general because they learn how to create semantic concepts from lower-level data, which generalize better. This is reflected in the rise from in-distribution (1.28x) to downstream evaluations (2.06x), and from in-domain programming languages (median 2.04x) to out-of-domain programming languages (median 3.10x). [Post II](/blog/from-tokens-to-bytes-part-2) will discuss out-of-distribution transfer in much more detail.
- H-Nets are better on data that’s difficult to tokenize, in the sense of lacking a small vocabulary of reusable patterns. This is particularly evident in code, which is very dynamic and possesses a wide range of whitespace and symbols, syntax structure, and variable names (essentially an infinite vocabulary even over Latin characters!). Pre-defined tokens are less likely to capture the full range of semantics.
- In [Part 3](#new-emergent-behaviors-in-context-tokenization), we show that H-Nets learn semantics on the fly at inference time, for example being able to learn variable names in code as one token; we hypothesize this is one particular mechanism that lets them excel at code.

Finally, we make the interesting observation that the H-Net’s improved performance on code is *not* due to spending additional compute.

<span id="fig-6"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose hnet-static-fig">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Compression by data source
</div>
</div>
</div>
<div class="hnet-fig-body">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDI4IDY4MCA2MzkiIHdpZHRoPSIxMDAlIiByb2xlPSJpbWciIGFyaWEtbGFiZWxsZWRieT0iZmlnLWNtcC10IGZpZy1jbXAtZCIgY2xhc3M9ImhuZXQtc3ZnLXNhbnMgYmxvY2sgaC1hdXRvIj48dGl0bGUgaWQ9ImZpZy1jbXAtdCI+Q29tcHJlc3Npb24gb2YgdGhlIEgtTmV0IHJlbGF0aXZlIHRvIEJQRSBvbiBlYWNoIGRhdGEgc291cmNlPC90aXRsZT48ZGVzYyBpZD0iZmlnLWNtcC1kIj5Mb2xsaXBvcCBjaGFydCBvZiBILU5ldCBieXRlcyBwZXIgY2h1bmsgZGl2aWRlZCBieSBCUEUgYnl0ZXMgcGVyIHRva2VuIGZvciAyNiBkYXRhIHNvdXJjZXMsIHNvcnRlZCBmcm9tIG1vc3QgdG8gbGVhc3QgSC1OZXQgY29tcHJlc3Npb24uIEhpZ2hlc3Q6IHN0YWNrLXYyLXNxbCAxLjQwLCBzdGFjay12Mi1nbyAxLjI2LCBzdGFjay12Mi10eXBlc2NyaXB0IDEuMjEuIExvd2VzdDogZmluZXdlYjItaHEtY2hpbmVzZSAwLjQzLCBmaW5ld2ViMi1ocS1hcmFiaWMgMC42NCwgZmluZXdlYjItaHEtcnVzc2lhbiAwLjY1LjwvZGVzYz48bGluZSB4MT0iMjQwLjk1IiB5MT0iNTIiIHgyPSIyNDAuOTUiIHkyPSI2MDMiIHN0cm9rZT0iI0VDRUJFNiIgc3Ryb2tlLXdpZHRoPSIxIj48L2xpbmU+PGxpbmUgeDE9IjM0My4yMjUiIHkxPSI1MiIgeDI9IjM0My4yMjUiIHkyPSI2MDMiIHN0cm9rZT0iI0VDRUJFNiIgc3Ryb2tlLXdpZHRoPSIxIj48L2xpbmU+PGxpbmUgeDE9IjU0Ny43NzUiIHkxPSI1MiIgeDI9IjU0Ny43NzUiIHkyPSI2MDMiIHN0cm9rZT0iI0VDRUJFNiIgc3Ryb2tlLXdpZHRoPSIxIj48L2xpbmU+PGxpbmUgeDE9IjY1MC4wNSIgeTE9IjUyIiB4Mj0iNjUwLjA1IiB5Mj0iNjAzIiBzdHJva2U9IiNFQ0VCRTYiIHN0cm9rZS13aWR0aD0iMSI+PC9saW5lPjxsaW5lIHgxPSI0NDUuNSIgeTE9IjUyIiB4Mj0iNDQ1LjUiIHkyPSI2MDMiIHN0cm9rZT0iIzlGQTA5RiIgc3Ryb2tlLXdpZHRoPSIxIiBzdHJva2UtZGFzaGFycmF5PSIzIDMiPjwvbGluZT48dGV4dCB4PSI0NDUuNSIgeT0iNDQiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiM1MjUxNTAiPkVxdWFsIGNvbXByZXNzaW9uPC90ZXh0PjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJzdGFjay12Mi1zcWw6IDEuNDDDlywgSC1OZXQgNC4wMyB2cyBCUEUgMi44OSBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjU1LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSI2NiIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5zdGFjay12Mi1zcWw8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iNjYiIHgyPSI2MDcuNTAzNiIgeTI9IjY2IiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojQ0ZFNUM4Ij48L2xpbmU+PGNpcmNsZSBjeD0iNjA3LjUwMzYiIGN5PSI2NiIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWhuZXQpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9InN0YWNrLXYyLWdvOiAxLjI2w5csIEgtTmV0IDQuMjcgdnMgQlBFIDMuNDAgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSI3Ni41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iODciIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItZ288L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iODciIHgyPSI1NTEuMDQ3OCIgeTI9Ijg3IiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojQ0ZFNUM4Ij48L2xpbmU+PGNpcmNsZSBjeD0iNTUxLjA0NzgiIGN5PSI4NyIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWhuZXQpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9InN0YWNrLXYyLXR5cGVzY3JpcHQ6IDEuMjHDlywgSC1OZXQgNC45OSB2cyBCUEUgNC4xMiBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9Ijk3LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIxMDgiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItdHlwZXNjcmlwdDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIxMDgiIHgyPSI1MzEuMDAxOSIgeTI9IjEwOCIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjUzMS4wMDE5IiBjeT0iMTA4IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItcHl0aG9uOiAxLjE5w5csIEgtTmV0IDQuNjQgdnMgQlBFIDMuODkgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSIxMTguNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjEyOSIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5zdGFjay12Mi1weXRob248L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iMTI5IiB4Mj0iNTI0Ljg2NTQiIHkyPSIxMjkiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNDRkU1QzgiPjwvbGluZT48Y2lyY2xlIGN4PSI1MjQuODY1NCIgY3k9IjEyOSIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWhuZXQpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9InN0YWNrLXYyLXJ1Ynk6IDEuMTnDlywgSC1OZXQgNC4zMSB2cyBCUEUgMy42MSBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjEzOS41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iMTUwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPnN0YWNrLXYyLXJ1Ynk8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iMTUwIiB4Mj0iNTI0LjA0NzIiIHkyPSIxNTAiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNDRkU1QzgiPjwvbGluZT48Y2lyY2xlIGN4PSI1MjQuMDQ3MiIgY3k9IjE1MCIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWhuZXQpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9InN0YWNrLXYyLWNwcDogMS4xOMOXLCBILU5ldCAzLjk4IHZzIEJQRSAzLjM4IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMTYwLjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIxNzEiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItY3BwPC90ZXh0PjxsaW5lIHgxPSI0NDUuNSIgeTE9IjE3MSIgeDI9IjUxNy45MTA3IiB5Mj0iMTcxIiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojQ0ZFNUM4Ij48L2xpbmU+PGNpcmNsZSBjeD0iNTE3LjkxMDciIGN5PSIxNzEiIHI9IjUiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1obmV0KSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJzdGFjay12Mi1waHA6IDEuMTjDlywgSC1OZXQgNC4zOCB2cyBCUEUgMy43MiBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjE4MS41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iMTkyIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPnN0YWNrLXYyLXBocDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIxOTIiIHgyPSI1MTcuOTEwNyIgeTI9IjE5MiIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjUxNy45MTA3IiBjeT0iMTkyIiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItY3NoYXJwOiAxLjE1w5csIEgtTmV0IDUuNTIgdnMgQlBFIDQuNzkgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSIyMDIuNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjIxMyIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5zdGFjay12Mi1jc2hhcnA8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iMjEzIiB4Mj0iNTA3LjY4MzE5OTk5OTk5OTk0IiB5Mj0iMjEzIiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojQ0ZFNUM4Ij48L2xpbmU+PGNpcmNsZSBjeD0iNTA3LjY4MzE5OTk5OTk5OTk0IiBjeT0iMjEzIiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItamF2YXNjcmlwdDogMS4xMsOXLCBILU5ldCA0LjM1IHZzIEJQRSAzLjg5IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMjIzLjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIyMzQiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItamF2YXNjcmlwdDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIyMzQiIHgyPSI0OTQuMTgyOSIgeTI9IjIzNCIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjQ5NC4xODI5IiBjeT0iMjM0IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItamF2YTogMS4wOcOXLCBILU5ldCA0Ljc3IHZzIEJQRSA0LjM5IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMjQ0LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIyNTUiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItamF2YTwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIyNTUiIHgyPSI0ODEuNTAwOCIgeTI9IjI1NSIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjQ4MS41MDA4IiBjeT0iMjU1IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItcnVzdDogMS4wOMOXLCBILU5ldCA0LjE3IHZzIEJQRSAzLjg3IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMjY1LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIyNzYiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItcnVzdDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIyNzYiIHgyPSI0NzcuODE4OSIgeTI9IjI3NiIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjQ3Ny44MTg5IiBjeT0iMjc2IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0iZmluZXdlYjItaHEtaXRhbGlhbjogMS4wNsOXLCBILU5ldCA0LjIzIHZzIEJQRSA0LjAwIGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMjg2LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIyOTciIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+ZmluZXdlYjItaHEtaXRhbGlhbjwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIyOTciIHgyPSI0NjkuMjI3OCIgeTI9IjI5NyIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjQ2OS4yMjc4IiBjeT0iMjk3IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItYzogMS4wNMOXLCBILU5ldCAzLjk0IHZzIEJQRSAzLjc5IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMzA3LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIzMTgiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItYzwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIzMTgiIHgyPSI0NjEuMDQ1OCIgeTI9IjMxOCIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0NGRTVDOCI+PC9saW5lPjxjaXJjbGUgY3g9IjQ2MS4wNDU4IiBjeT0iMzE4IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtaG5ldCkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0ic3RhY2stdjItc3dpZnQ6IDEuMDLDlywgSC1OZXQgNC41OSB2cyBCUEUgNC40OSBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjMyOC41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iMzM5IiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPnN0YWNrLXYyLXN3aWZ0PC90ZXh0PjxsaW5lIHgxPSI0NDUuNSIgeTE9IjMzOSIgeDI9IjQ1NC41MDAyIiB5Mj0iMzM5IiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojQ0ZFNUM4Ij48L2xpbmU+PGNpcmNsZSBjeD0iNDU0LjUwMDIiIGN5PSIzMzkiIHI9IjUiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1obmV0KSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5lbWF0aC0zcGx1czogMS4wMMOXLCBILU5ldCAzLjcxIHZzIEJQRSAzLjY5IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMzQ5LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSIzNjAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+ZmluZW1hdGgtM3BsdXM8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iMzYwIiB4Mj0iNDQ3LjEzNjQiIHkyPSIzNjAiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNDRkU1QzgiPjwvbGluZT48Y2lyY2xlIGN4PSI0NDcuMTM2NCIgY3k9IjM2MCIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWhuZXQpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9ImZpbmV3ZWItZWR1OiAwLjk5w5csIEgtTmV0IDQuOTIgdnMgQlBFIDQuOTUgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSIzNzAuNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjM4MSIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5maW5ld2ViLWVkdTwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSIzODEiIHgyPSI0NDMuMDQ1NCIgeTI9IjM4MSIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjQ0My4wNDU0IiBjeT0iMzgxIiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJpbmZpd2VibWF0aC0zcGx1czogMC45NsOXLCBILU5ldCAzLjY5IHZzIEJQRSAzLjg1IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iMzkxLjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSI0MDIiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+aW5maXdlYm1hdGgtM3BsdXM8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iNDAyIiB4Mj0iNDI3LjkwODY5OTk5OTk5OTk1IiB5Mj0iNDAyIiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojREFEN0QxIj48L2xpbmU+PGNpcmNsZSBjeD0iNDI3LjkwODY5OTk5OTk5OTk1IiBjeT0iNDAyIiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5ld2ViMi1ocS1mcmVuY2g6IDAuOTTDlywgSC1OZXQgMy44MiB2cyBCUEUgNC4wNCBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjQxMi41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iNDIzIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPmZpbmV3ZWIyLWhxLWZyZW5jaDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSI0MjMiIHgyPSI0MjIuOTk5NDk5OTk5OTk5OTUiIHkyPSI0MjMiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNEQUQ3RDEiPjwvbGluZT48Y2lyY2xlIGN4PSI0MjIuOTk5NDk5OTk5OTk5OTUiIGN5PSI0MjMiIHI9IjUiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1icGUpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9ImZpbmV3ZWIyLWhxLXBvcnR1Z3Vlc2U6IDAuOTPDlywgSC1OZXQgMy43OCB2cyBCUEUgNC4wOSBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjQzMy41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iNDQ0IiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPmZpbmV3ZWIyLWhxLXBvcnR1Z3Vlc2U8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iNDQ0IiB4Mj0iNDE1LjIyNjYiIHkyPSI0NDQiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNEQUQ3RDEiPjwvbGluZT48Y2lyY2xlIGN4PSI0MTUuMjI2NiIgY3k9IjQ0NCIgcj0iNSIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgc3R5bGU9ImZpbGw6dmFyKC0taG5ldC1jLWJwZSkiPjwvY2lyY2xlPjwvZz48ZyBjbGFzcz0iY2JzLXJvdyIgcm9sZT0iYnV0dG9uIiB0YWJpbmRleD0iMCIgYXJpYS1sYWJlbD0iZmluZXdlYjItaHEtc3BhbmlzaDogMC45MsOXLCBILU5ldCAzLjg0IHZzIEJQRSA0LjE1IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iNDU0LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSI0NjUiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+ZmluZXdlYjItaHEtc3BhbmlzaDwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSI0NjUiIHgyPSI0MTMuOTk5MyIgeTI9IjQ2NSIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjQxMy45OTkzIiBjeT0iNDY1IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJzdGFjay12Mi1zaGVsbDogMC44OMOXLCBILU5ldCAyLjcxIHZzIEJQRSAzLjA4IGJ5dGVzIHBlciB1bml0IiBhcmlhLXByZXNzZWQ9ImZhbHNlIj48cmVjdCBjbGFzcz0iY2JzLWhpdCIgeD0iMCIgeT0iNDc1LjUiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjEiIC8+PHRleHQgeD0iMTg2IiB5PSI0ODYiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzFFMUMxQSI+c3RhY2stdjItc2hlbGw8L3RleHQ+PGxpbmUgeDE9IjQ0NS41IiB5MT0iNDg2IiB4Mj0iMzk2LjQwOCIgeTI9IjQ4NiIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjM5Ni40MDgiIGN5PSI0ODYiIHI9IjUiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1icGUpIj48L2NpcmNsZT48L2c+PGcgY2xhc3M9ImNicy1yb3ciIHJvbGU9ImJ1dHRvbiIgdGFiaW5kZXg9IjAiIGFyaWEtbGFiZWw9InN0YWNrLXYyLW1hcmtkb3duOiAwLjgzw5csIEgtTmV0IDMuMDYgdnMgQlBFIDMuNjggYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSI0OTYuNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjUwNyIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5zdGFjay12Mi1tYXJrZG93bjwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSI1MDciIHgyPSIzNzYuMzYyMSIgeTI9IjUwNyIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjM3Ni4zNjIxIiBjeT0iNTA3IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5ld2ViMi1ocS1nZXJtYW46IDAuNzjDlywgSC1OZXQgMy4wNiB2cyBCUEUgMy45MiBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjUxNy41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iNTI4IiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPmZpbmV3ZWIyLWhxLWdlcm1hbjwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSI1MjgiIHgyPSIzNTYuMzE2MiIgeTI9IjUyOCIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjM1Ni4zMTYyIiBjeT0iNTI4IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5ld2ViMi1ocS1ydXNzaWFuOiAwLjY1w5csIEgtTmV0IDMuNTMgdnMgQlBFIDUuNDMgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSI1MzguNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjU0OSIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5maW5ld2ViMi1ocS1ydXNzaWFuPC90ZXh0PjxsaW5lIHgxPSI0NDUuNSIgeTE9IjU0OSIgeDI9IjMwMi4zMTUiIHkyPSI1NDkiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHlsZT0ic3Ryb2tlOiNEQUQ3RDEiPjwvbGluZT48Y2lyY2xlIGN4PSIzMDIuMzE1IiBjeT0iNTQ5IiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5ld2ViMi1ocS1hcmFiaWM6IDAuNjTDlywgSC1OZXQgMi44NSB2cyBCUEUgNC40NSBieXRlcyBwZXIgdW5pdCIgYXJpYS1wcmVzc2VkPSJmYWxzZSI+PHJlY3QgY2xhc3M9ImNicy1oaXQiIHg9IjAiIHk9IjU1OS41IiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIxIiAvPjx0ZXh0IHg9IjE4NiIgeT0iNTcwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTIiIGZpbGw9IiMxRTFDMUEiPmZpbmV3ZWIyLWhxLWFyYWJpYzwvdGV4dD48bGluZSB4MT0iNDQ1LjUiIHkxPSI1NzAiIHgyPSIyOTguNjMzMSIgeTI9IjU3MCIgc3Ryb2tlLXdpZHRoPSIzIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0eWxlPSJzdHJva2U6I0RBRDdEMSI+PC9saW5lPjxjaXJjbGUgY3g9IjI5OC42MzMxIiBjeT0iNTcwIiByPSI1IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiBzdHlsZT0iZmlsbDp2YXIoLS1obmV0LWMtYnBlKSI+PC9jaXJjbGU+PC9nPjxnIGNsYXNzPSJjYnMtcm93IiByb2xlPSJidXR0b24iIHRhYmluZGV4PSIwIiBhcmlhLWxhYmVsPSJmaW5ld2ViMi1ocS1jaGluZXNlOiAwLjQzw5csIEgtTmV0IDEuNjIgdnMgQlBFIDMuNzUgYnl0ZXMgcGVyIHVuaXQiIGFyaWEtcHJlc3NlZD0iZmFsc2UiPjxyZWN0IGNsYXNzPSJjYnMtaGl0IiB4PSIwIiB5PSI1ODAuNSIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMSIgLz48dGV4dCB4PSIxODYiIHk9IjU5MSIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjEyIiBmaWxsPSIjMUUxQzFBIj5maW5ld2ViMi1ocS1jaGluZXNlPC90ZXh0PjxsaW5lIHgxPSI0NDUuNSIgeTE9IjU5MSIgeDI9IjIxMy41NDAzIiB5Mj0iNTkxIiBzdHJva2Utd2lkdGg9IjMiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3R5bGU9InN0cm9rZTojREFEN0QxIj48L2xpbmU+PGNpcmNsZSBjeD0iMjEzLjU0MDMiIGN5PSI1OTEiIHI9IjUiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0eWxlPSJmaWxsOnZhcigtLWhuZXQtYy1icGUpIj48L2NpcmNsZT48L2c+PGxpbmUgeDE9IjIwMCIgeTE9IjYwNSIgeDI9IjY1MCIgeTI9IjYwNSIgc3Ryb2tlPSIjOUZBMDlGIiBzdHJva2Utd2lkdGg9IjEiPjwvbGluZT48dGV4dCB4PSIyNDAuOTUiIHk9IjYyMSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgY2xhc3M9ImhuZXQtc3ZnLW1vbm8iIGZvbnQtc2l6ZT0iMTEiIGZpbGw9IiM1MjUxNTAiPjAuNTA8L3RleHQ+PHRleHQgeD0iMzQzLjIyNSIgeT0iNjIxIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMSIgZmlsbD0iIzUyNTE1MCI+MC43NTwvdGV4dD48dGV4dCB4PSI0NDUuNSIgeT0iNjIxIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMSIgZmlsbD0iIzUyNTE1MCI+MS4wMDwvdGV4dD48dGV4dCB4PSI1NDcuNzc1IiB5PSI2MjEiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGNsYXNzPSJobmV0LXN2Zy1tb25vIiBmb250LXNpemU9IjExIiBmaWxsPSIjNTI1MTUwIj4xLjI1PC90ZXh0Pjx0ZXh0IHg9IjY1MC4wNSIgeT0iNjIxIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBjbGFzcz0iaG5ldC1zdmctbW9ubyIgZm9udC1zaXplPSIxMSIgZmlsbD0iIzUyNTE1MCI+MS41MDwvdGV4dD48dGV4dCB4PSI0MjUiIHk9IjY0NyIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiIgZmlsbD0iIzUyNTE1MCI+SC1OZXQgYnl0ZXMtcGVyLWNodW5rIMO3IEJQRSBieXRlcy1wZXItdG9rZW48L3RleHQ+PC9zdmc+" class="hnet-svg-sans block h-auto" />
<div class="mt-6 flex flex-wrap justify-center gap-6 text-sm text-foreground">
<span class="inline-flex items-center gap-2"><span class="cbs-dot" data-tone="more" aria-hidden="true"></span>H-Net compresses more</span><span class="inline-flex items-center gap-2"><span class="cbs-dot" data-tone="less" aria-hidden="true"></span>H-Net compresses less</span>
</div>
</div>
<strong>Figure 6.</strong> Compression rates of the lowest-validation-loss H-Net at the largest FLOP budget, on every data source, relative to BPE. H-Net compresses almost every single code language more than the BPE baseline, indicating that it spends less compute despite modeling code much better.
</div>
</figure>

</div>

[Figure 6](#fig-6) supports our thesis that language modeling ability is not just about compute and parameters, but learning the right meaning from the data. By finding semantic chunks from raw bytes, H-Nets perform much better on difficult-to-tokenize domains while spending less compute.

### Limitations of the H-Net ladder

Controlling H-Nets to match BPE-tokenized models in the way we did is actually seriously restrictive. Hierarchical networks have a tremendous degree of flexibility:

- They can involve multiple stages of chunking, compared to a single static phase by BPE.
- The compression rates are freely controllable; equating them to the ratio defined by BPE is actually against the spirit of H-Nets, which ideally should find *natural compression rates of the data* (loosely governed by information content and semantics of the data).
- The hyperparameters of each network should be tunable; in fact, we’ve found that setting them equal to a BPE model is suboptimal.

Importantly, the H-Net ladder we defined by changing just the tokenization part of a BPE Transformer is *not an optimal H-Net architecture* at all. In fact, it can be viewed as being very favorable to the BPE Transformer baseline. What happens when we remove these restrictions?

## Part 2: Training a larger H-Net

<div class="callout-body">

Training a larger hierarchical network following an open-source recipe, varying only the architecture with two stages of dynamic chunking, led to \>10x compute and data efficiency improvements

</div>

<span id="fig-7"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose" data-smollm3-figure="true">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Data efficiency vs. SmolLM3
</div>
<div class="hnet-seg" role="group" aria-label="Figure view">
Average
Downstream
</div>
</div>
</div>
<div class="hnet-fig-body">
<div>
<div class="mx-auto mt-3.5" style="max-width:756px">
<div class="relative">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgNzU2IDM3OCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJBdmVyYWdlIHNjb3JlIG92ZXIgdHJhaW5pbmcgdG9rZW5zLiBTbW9sTE0zLTNCIGVuZHMgYXQgNjMuOCUgYWZ0ZXIgMTEuMDRUOyB0aGUgQnl0ZSBILU5ldCBlbmRzIGF0IDYzLjclIGFmdGVyIDAuOTlULiIgY2xhc3M9ImJsb2NrIGgtYXV0byB3LWZ1bGwgb3ZlcmZsb3ctdmlzaWJsZSI+PGRlZnM+PGNsaXBwYXRoIGlkPSJzbW9sLWNsaXAtNyI+PHJlY3QgeD0iNjAiIHk9IjEwIiB3aWR0aD0iNjgyIiBoZWlnaHQ9IjMyNCIgLz48L2NsaXBwYXRoPjwvZGVmcz48cGF0aCBjbGFzcz0ic21vbC1ncmlkIiBkPSJNNjAsMzM0LjBINzQyTTYwLDI4Ni4wSDc0Mk02MCwyMzguMEg3NDJNNjAsMTkwLjBINzQyTTYwLDE0Mi4wSDc0Mk02MCw5NC4wSDc0Mk02MCw0Ni4wSDc0MiIgLz48cGF0aCBjbGFzcz0ic21vbC1heGlzIiBkPSJNNjAsMTBWMzM0SDc0Mk01NiwzMzQuMEg2ME01NiwyODYuMEg2ME01NiwyMzguMEg2ME01NiwxOTAuMEg2ME01NiwxNDIuMEg2ME01Niw5NC4wSDYwTTU2LDQ2LjBINjBNNjAuMCwzMzR2NU0xNzMuNywzMzR2NU0yODcuMywzMzR2NU00MDEuMCwzMzR2NU01MTQuNywzMzR2NU02MjguMywzMzR2NU03NDIuMCwzMzR2NSIgLz48ZyBjbGlwLXBhdGg9InVybCgjc21vbC1jbGlwLTcpIj48cGF0aCBjbGFzcz0ic21vbC1kb3QiIGRhdGEtc2VyaWVzPSJicGUiIGQgLz48cGF0aCBjbGFzcz0ic21vbC1kb3QiIGRhdGEtc2VyaWVzPSJobmV0IiBkIC8+PHBhdGggY2xhc3M9InNtb2wtcmVmIiBkYXRhLXNlcmllcz0iYnBlIiBkIC8+PHBhdGggY2xhc3M9InNtb2wtcmVmIiBkYXRhLXNlcmllcz0iaG5ldCIgZCAvPjxwYXRoIGNsYXNzPSJzbW9sLWdhcC1saW5lIiBkIC8+PHBhdGggY2xhc3M9InNtb2wtZ3VpZGUiIGQgLz48cGF0aCBjbGFzcz0ic21vbC1saW5lIiBkYXRhLXNlcmllcz0iYnBlIiBkIC8+PHBhdGggY2xhc3M9InNtb2wtbGluZSIgZGF0YS1zZXJpZXM9ImhuZXQiIGQgLz48cGF0aCBjbGFzcz0ic21vbC1hcnJvdyIgZCAvPjxwYXRoIGNsYXNzPSJzbW9sLWVuZCIgZCAvPjxwYXRoIGNsYXNzPSJzbW9sLXJpbmciIGRhdGEtc2VyaWVzPSJicGUiIGQgLz48cGF0aCBjbGFzcz0ic21vbC1yaW5nIiBkYXRhLXNlcmllcz0iaG5ldCIgZCAvPjwvZz48L3N2Zz4=" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:90.48%">0</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:22.97%;top:90.48%">2</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:38.01%;top:90.48%">4</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:53.04%;top:90.48%">6</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:68.08%;top:90.48%">8</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:83.11%;top:90.48%">10</span><span class="smol-xl font-mono text-xs leading-3.5 text-muted-foreground" style="left:98.15%;top:90.48%">12</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:88.36%">52</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:75.66%">54</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:62.96%">56</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:50.26%">58</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:37.57%">60</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:24.87%">62</span><span class="smol-yl font-mono text-xs leading-3.5 text-muted-foreground" style="left:7.94%;top:12.17%">64</span><span class="smol-xt text-[13px] leading-4 text-muted-foreground" style="left:53.04%;top:95.50%">Training tokens (T)</span><span class="smol-yt text-[13px] leading-4 text-muted-foreground" style="left:2.12%;top:45.50%">Average score, six tasks (%)</span><span class="smol-clock font-mono text-xs leading-4 text-muted-foreground" style="left:97.62%;top:12.05%;transform:translate(-100%, -100%)">0.000T tokens</span>
</div>
<div class="smol-probe" role="slider" tabindex="0" aria-label="Read Average scores at a token count" aria-valuemin="0" aria-valuemax="12">

</div>
</div>
</div>
<div class="mt-5 flex flex-wrap justify-center gap-x-4 gap-y-1.5 text-[13px] leading-4.5 text-foreground">
<span class="inline-flex items-center gap-2"><span class="smol-swatch" data-series="hnet" aria-hidden="true"></span>Byte H-Net</span><span class="inline-flex items-center gap-2"><span class="smol-swatch" data-series="bpe" aria-hidden="true"></span>SmolLM3-3B (BPE Transformer)</span>
</div>
</div>
</div>
<strong>Figure 7.</strong> Byte-level 2-stage H-Net vs. SmolLM3 (compute and data matched) on pretraining evaluations.
</div>
</figure>

</div>

We aimed to scale H-Nets up larger than the scaling ladders and the earlier versions (the first paper trained up to the equivalent of a 1.3B parameter model for 100B tokens). As a baseline, we chose [SmolLM3](https://huggingface.co/blog/smollm3), a 3B Transformer LLM released by Hugging Face with a fully documented training recipe. Because the SmolLM3 team released the model architecture, the training datamix, and several checkpoints throughout the training run, we were able to reproduce the recipe and compare the models throughout the training process - including past the horizon we trained to!

**Data**: SmolLM3’s pretraining consisted of three phases with 8T/2T/1T tokens, using the Llama-3 tokenizer, for a total of 11.1T tokens. As our target horizon was much shorter, we used only the stage-1 data mixture. We made a best-effort reproduction built from the same public sources. Controlling for data is subtle; most training recipes report their data mixture as a fraction (e.g. SmolLM3’s is `73.2 / 12.1 / 12.0 / 2.7` for English web / multilingual / code / math), but this is usually in *tokens*. To try to control for data properly, we decided to match the underlying *byte-level* mixture (just as we did for the [scaling ladders](#part-1-bpe-and-h-net-scaling-ladders)), which ended up being `76.5 / 10.9 / 10.3 / 2.2`.

**Optimization**: We match the baseline identically without additional tuning for the H-Net: AdamW (0.9, 0.95), weight decay 0.1, clipping 1.0, peak LR 2e-4, same WSD schedule with 5B token-equivalents of warmup. We cooled down for the last 15% of training; one difference from the baseline is that SmolLM3’s cooldown phase appeared during its 3rd pretraining stage (after 10T tokens), with a different data mixture.

**Architecture**: We built a two-stage hierarchical network over bytes.

- The outermost (byte-level) stage uses four Mamba-2 layers in the encoder and four in the decoder.
- The next stage adds a sliding-window attention block and four more Mamba-2 layers on each side.
- The main network is a 40-layer Transformer with the same per-layer shape as SmolLM3, with global attention in every layer.
- The compression ratios were set according to prior work (targeting 4x and 2x in the two outer encoder stages).

### Where are the FLOPs spent?

Unlike the scaling ladders, we focused more on aligning with the philosophy of hierarchical networks: allowing the model to perform dynamic chunking in multiple stages, ideally following the semantics of the data. This made matching all axes to the baseline impossible, as parameters and compute get spent in very different ways. We aimed to control for **FLOPs/byte**, so that every minibatch of training sees the same underlying data and spends the same amount of compute as the baseline.

- The compression ratios were set so the main network sees roughly one position for every 8 bytes (the trained model ends up at ~7.6×). Compared to ~4.5 bytes per Llama-3 token, this is about 40% fewer tokens than SmolLM3 processes on the same text.
- That saving trades off for the outer encoder/decoder stages, which account for about 43% of the H-Net’s FLOPs (compared to 8% for the embedding and LM head in the tokenized Transformer).
- The resulting models are compute matched to within 2% FLOPs/byte.

The H-Net’s total parameter count ended up at 3.67B, against 3.08B for the baseline. The difference is mostly the encoders and decoders plus the four extra main-stage layers; the byte embedding is tiny.

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose pf-fig">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Parameters and FLOPs per component
</div>
<div class="hnet-fig-tag">
H-Net vs. SmolLM3
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="pf-panels">
<div class="pf-panel">
<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0icGYtc3ZnIiB2aWV3Ym94PSIwIDAgNDkwIDQyMCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJILU5ldDogMy42NyBiaWxsaW9uIHBhcmFtZXRlcnMgYW5kIDQuNDQgR0ZMT1BzIHBlciBieXRlLiBTdGFnZSAwIGhvbGRzIDYgcGVyY2VudCBvZiB0aGUgcGFyYW1ldGVycyBhbmQgMzEgcGVyY2VudCBvZiB0aGUgRkxPUHMuIFN0YWdlIDEgaG9sZHMgOSBwZXJjZW50IG9mIHRoZSBwYXJhbWV0ZXJzIGFuZCAxMiBwZXJjZW50IG9mIHRoZSBGTE9Qcy4gTWFpbiBzdGFnZSBob2xkcyA4NSBwZXJjZW50IG9mIHRoZSBwYXJhbWV0ZXJzIGFuZCA1NyBwZXJjZW50IG9mIHRoZSBGTE9Qcy4iPjxnIGNsYXNzPSJwZi1oaXQiIG9wYWNpdHk9IjEiPjxwYXRoIGQ9Ik0xOTIsMTM1LjJDMjUxLDEzNS4yIDI1MSw3OC4wIDMxMCw3OC4wTDMxMCwxNzkuOEMyNTEsMTc5LjggMjUxLDE1MS42IDE5MiwxNTEuNloiIGZpbGw9IiNBQkQ0OUUiIGZpbGwtb3BhY2l0eT0iMC4zIiAvPjxwYXRoIGQ9Ik0xNTgsMTM1LjJoMzRWMTUxLjZoLTM0Wk0zMTAsNzguMGgzNFYxNzkuOGgtMzRaIiBmaWxsPSIjQUJENDlFIiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiAvPjwvZz48ZyBjbGFzcz0icGYtaGl0IiBvcGFjaXR5PSIxIj48cGF0aCBkPSJNMTkyLDE1MS42QzI1MSwxNTEuNiAyNTEsMTc5LjggMzEwLDE3OS44TDMxMCwyMTguNUMyNTEsMjE4LjUgMjUxLDE3NS40IDE5MiwxNzUuNFoiIGZpbGw9IiMzMDlENEIiIGZpbGwtb3BhY2l0eT0iMC4zIiAvPjxwYXRoIGQ9Ik0xNTgsMTUxLjZoMzRWMTc1LjRoLTM0Wk0zMTAsMTc5LjhoMzRWMjE4LjVoLTM0WiIgZmlsbD0iIzMwOUQ0QiIgc3Ryb2tlPSIjRkZGRkZGIiBzdHJva2Utd2lkdGg9IjEuNSIgLz48L2c+PGcgY2xhc3M9InBmLWhpdCIgb3BhY2l0eT0iMSI+PHBhdGggZD0iTTE5MiwxNzUuNEMyNTEsMTc1LjQgMjUxLDIxOC41IDMxMCwyMTguNUwzMTAsNDA4LjBDMjUxLDQwOC4wIDI1MSw0MDguMCAxOTIsNDA4LjBaIiBmaWxsPSIjMDA0RTIzIiBmaWxsLW9wYWNpdHk9IjAuMyIgLz48cGF0aCBkPSJNMTU4LDE3NS40aDM0VjQwOC4waC0zNFpNMzEwLDIxOC41aDM0VjQwOC4waC0zNFoiIGZpbGw9IiMwMDRFMjMiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIC8+PC9nPjxwYXRoIGQ9Ik0xNTQsMTQzLjRIMTQ4TDE0MSwxMTMuNUgxMzZNMzQ4LDEyOC45SDM1NEwzNjEsMTI4LjlIMzY2IiBvcGFjaXR5PSIxIiBmaWxsPSJub25lIiBzdHJva2U9InZhcigtLXBmLW5ldXRyYWwpIiBzdHJva2Utd2lkdGg9IjEiIC8+PHBhdGggZD0iTTE1NCwxNjMuNUgxNDhMMTQxLDE2My41SDEzNk0zNDgsMTk5LjFIMzU0TDM2MSwxOTkuMUgzNjYiIG9wYWNpdHk9IjEiIGZpbGw9Im5vbmUiIHN0cm9rZT0idmFyKC0tcGYtbmV1dHJhbCkiIHN0cm9rZS13aWR0aD0iMSIgLz48cGF0aCBkPSJNMTU0LDI5MS43SDE0OEwxNDEsMjkxLjdIMTM2TTM0OCwzMTMuMkgzNTRMMzYxLDMxMy4ySDM2NiIgb3BhY2l0eT0iMSIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ2YXIoLS1wZi1uZXV0cmFsKSIgc3Ryb2tlLXdpZHRoPSIxIiAvPjwvc3ZnPg==" class="pf-svg" />
<div class="pf-labels">
<span class="pf-label" aria-hidden="true" style="left:51.22%;top:4.76%;transform:translate(-50%, -82%);font-size:3.265cqw;font-weight:500;color:#004E23;opacity:1">H-Net</span><span class="pf-label" aria-hidden="true" style="left:35.71%;top:10.95%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Parameters</span><span class="pf-label" aria-hidden="true" style="left:35.71%;top:15.00%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:500;color:var(--foreground);opacity:1">3.67 B</span><span class="pf-label" aria-hidden="true" style="left:66.73%;top:10.95%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:400;color:var(--muted-foreground);opacity:1">FLOPs per byte</span><span class="pf-label" aria-hidden="true" style="left:66.73%;top:15.00%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:500;color:var(--foreground);opacity:1">4.44 GFLOPs</span><span class="pf-label" aria-hidden="true" style="left:26.94%;top:26.30%;transform:translate(-100%, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">0.22 B · 6%</span>
Stage 0
<span class="pf-label" aria-hidden="true" style="left:75.51%;top:29.98%;transform:translate(0, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">1.37 GFLOPs · 31%</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:33.79%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Stage 0</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:37.12%;transform:translate(0, -82%);font-size:2.347cqw;font-weight:400;color:var(--pf-note);opacity:1">bytes</span><span class="pf-label" aria-hidden="true" style="left:26.94%;top:38.21%;transform:translate(-100%, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">0.32 B · 9%</span>
Stage 1
<span class="pf-label" aria-hidden="true" style="left:75.51%;top:46.70%;transform:translate(0, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">0.52 GFLOPs · 12%</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:50.51%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Stage 1</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:53.84%;transform:translate(0, -82%);font-size:2.347cqw;font-weight:400;color:var(--pf-note);opacity:1">~4× compressed</span><span class="pf-label" aria-hidden="true" style="left:26.94%;top:68.73%;transform:translate(-100%, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">3.13 B · 85%</span>
Main stage
<span class="pf-label" aria-hidden="true" style="left:75.51%;top:73.87%;transform:translate(0, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">2.55 GFLOPs · 57%</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:77.68%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Main stage</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:81.01%;transform:translate(0, -82%);font-size:2.347cqw;font-weight:400;color:var(--pf-note);opacity:1">~8× compressed</span>
</div>
</div>
<div class="pf-panel">
<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0icGYtc3ZnIiB2aWV3Ym94PSIwIDAgNDkwIDQyMCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJTbW9sTE0zOiAzLjA4IGJpbGxpb24gcGFyYW1ldGVycyBhbmQgNC4zNiBHRkxPUHMgcGVyIGJ5dGUuIEVtYmVkZGluZyArIExNIGhlYWQgaG9sZHMgOSBwZXJjZW50IG9mIHRoZSBwYXJhbWV0ZXJzIGFuZCA4IHBlcmNlbnQgb2YgdGhlIEZMT1BzLiBNYWluIG1vZGVsIGhvbGRzIDkxIHBlcmNlbnQgb2YgdGhlIHBhcmFtZXRlcnMgYW5kIDkyIHBlcmNlbnQgb2YgdGhlIEZMT1BzLiI+PGcgY2xhc3M9InBmLWhpdCIgb3BhY2l0eT0iMSI+PHBhdGggZD0iTTE5MiwxNzkuOEMyNTEsMTc5LjggMjUxLDg0LjcgMzEwLDg0LjdMMzEwLDExMC43QzI1MSwxMTAuNyAyNTEsMTk5LjEgMTkyLDE5OS4xWiIgZmlsbD0iI0UzQTQ4RiIgZmlsbC1vcGFjaXR5PSIwLjMiIC8+PHBhdGggZD0iTTE1OCwxNzkuOGgzNFYxOTkuMWgtMzRaTTMxMCw4NC43aDM0VjExMC43aC0zNFoiIGZpbGw9IiNFM0E0OEYiIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSIxLjUiIC8+PC9nPjxnIGNsYXNzPSJwZi1oaXQiIG9wYWNpdHk9IjEiPjxwYXRoIGQ9Ik0xOTIsMTk5LjFDMjUxLDE5OS4xIDI1MSwxMTAuNyAzMTAsMTEwLjdMMzEwLDQwOC4wQzI1MSw0MDguMCAyNTEsNDA4LjAgMTkyLDQwOC4wWiIgZmlsbD0iIzhFM0IyNiIgZmlsbC1vcGFjaXR5PSIwLjMiIC8+PHBhdGggZD0iTTE1OCwxOTkuMWgzNFY0MDguMGgtMzRaTTMxMCwxMTAuN2gzNFY0MDguMGgtMzRaIiBmaWxsPSIjOEUzQjI2IiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMS41IiAvPjwvZz48cGF0aCBkPSJNMTU0LDE4OS41SDE0OEwxNDEsMTg5LjVIMTM2TTM0OCw5Ny43SDM1NEwzNjEsOTcuN0gzNjYiIG9wYWNpdHk9IjEiIGZpbGw9Im5vbmUiIHN0cm9rZT0idmFyKC0tcGYtbmV1dHJhbCkiIHN0cm9rZS13aWR0aD0iMSIgLz48cGF0aCBkPSJNMTU0LDMwMy42SDE0OEwxNDEsMzAzLjZIMTM2TTM0OCwyNTkuNEgzNTRMMzYxLDI1OS40SDM2NiIgb3BhY2l0eT0iMSIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ2YXIoLS1wZi1uZXV0cmFsKSIgc3Ryb2tlLXdpZHRoPSIxIiAvPjwvc3ZnPg==" class="pf-svg" />
<div class="pf-labels">
<span class="pf-label" aria-hidden="true" style="left:51.22%;top:4.76%;transform:translate(-50%, -82%);font-size:3.265cqw;font-weight:500;color:#8E3B26;opacity:1">SmolLM3</span><span class="pf-label" aria-hidden="true" style="left:35.71%;top:10.95%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Parameters</span><span class="pf-label" aria-hidden="true" style="left:35.71%;top:15.00%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:500;color:var(--foreground);opacity:1">3.08 B</span><span class="pf-label" aria-hidden="true" style="left:66.73%;top:10.95%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:400;color:var(--muted-foreground);opacity:1">FLOPs per byte</span><span class="pf-label" aria-hidden="true" style="left:66.73%;top:15.00%;transform:translate(-50%, -82%);font-size:2.551cqw;font-weight:500;color:var(--foreground);opacity:1">4.36 GFLOPs</span><span class="pf-label" aria-hidden="true" style="left:26.94%;top:42.50%;transform:translate(-100%, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">0.26 B · 9%</span>
Embedding +
<span class="pf-label" aria-hidden="true" style="left:26.94%;top:49.64%;transform:translate(-100%, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">LM head</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:20.64%;transform:translate(0, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">0.35 GFLOPs · 8%</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:24.45%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Embedding +</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:27.78%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">LM head</span><span class="pf-label" aria-hidden="true" style="left:26.94%;top:71.57%;transform:translate(-100%, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">2.81 B · 91%</span>
Main model
<span class="pf-label" aria-hidden="true" style="left:75.51%;top:61.04%;transform:translate(0, -82%);font-size:2.653cqw;font-weight:500;color:var(--foreground);opacity:1">4.00 GFLOPs · 92%</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:64.85%;transform:translate(0, -82%);font-size:2.449cqw;font-weight:400;color:var(--muted-foreground);opacity:1">Main model</span><span class="pf-label" aria-hidden="true" style="left:75.51%;top:68.18%;transform:translate(0, -82%);font-size:2.347cqw;font-weight:400;color:var(--pf-note);opacity:1">36 layers</span>
</div>
</div>
</div>
</div>
<strong>Figure 8.</strong> Parameters and (training) FLOPs/byte for H-Net and SmolLM3.
</div>
</figure>

</div>

### Results

We evaluated using benchmarks and the same evaluation suite as the official [SmolLM3 results](https://huggingface.co/HuggingFaceTB/SmolLM3-3B#english-benchmarks), among their set of “Reasoning & Commonsense” and “Knowledge & Understanding” evaluations.

[Figure 7](#fig-7) shows both models’ benchmark scores over training. The H-Net reaches SmolLM3’s final average score after ~1T tokens compared to ~11T tokens. Since the two models are compute-matched per byte, the saving in training FLOPs is proportional.

<span class="flex-1">Discussion: Data controls</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgdGV4dC1tdXRlZC1mb3JlZ3JvdW5kIHRyYW5zaXRpb24tdHJhbnNmb3JtIGdyb3VwLW9wZW46cm90YXRlLTE4MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />

<div class="disclosure-body px-4 pb-4">

Despite our effort to control for data and compute fairly, in hindsight we realized it’s still not obvious what a proper methodology should be. For example, let’s look at English vs. code: the reason SmolLM3’s token mix of `73.2% / 12.0%` respectively becomes `76.5% / 10.3%` at the byte level is because tokenizers compress English more (see [Figure 8b](#fig-8b)), which itself is an artifact of BPE tokenization (it spends more effort compressing more frequently appearing data, so it’s tied to the arbitrary data distribution).

On the other hand, the philosophy of H-Nets is to compress data according to an “intrinsic” notion of compressibility and semantics. For example, we find that H-Nets compress code a lot more because code is naturally compressible; and we attribute much of H-Net’s [improvements on code](#compute-multipliers-code) to this ability to understand the data better. But at the same time, this means that H-Nets spend *less compute* on code (because the same piece of code data gets turned into far fewer chunks sent into the main network) relative to the BPE baseline! So would a better way to control it be to let the models spend similar amounts of compute per source instead?

In short, BPE models and H-Nets can compress subdomains in opposite ways - for example, BPE compresses code less than English while H-Nets compress it more - so it’s impossible to both data- and compute- match, and the right way to compare models is subtle. These are all open research problems!

<span id="fig-8b"></span>

<figure class="not-prose" data-compression-compute="true">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Compression and compute per source
</div>
<div class="flex flex-wrap items-center gap-x-3.5 gap-y-2.5">
<div class="hnet-seg" role="group" aria-label="Figure scale">
Relative to SmolLM3
Absolute
</div>
<span class="inline-flex items-center gap-2"><span class="font-mono text-xs whitespace-nowrap text-muted-foreground">Sort by</span></span>
<div class="hnet-seg" role="group" aria-label="Sort order">
Compute per byte
Compression
</div>
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="ccp-plot rounded-sm" role="group" tabindex="0" aria-label="Sources: use the arrow keys to step through them, Escape to clear">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgNjgwIDg3MiIgd2lkdGg9IjY4MCIgaGVpZ2h0PSI4NzIiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iQ29tcHJlc3Npb24gYW5kIHRyYWluaW5nIGNvbXB1dGUgcGVyIGJ5dGUgZm9yIDM4IHNvdXJjZXMsIEgtTmV0IGFnYWluc3QgU21vbExNMywgcmVsYXRpdmUsIGF0IHRoZSBmaW5hbCBjaGVja3BvaW50IiBjbGFzcz0iYmxvY2sgaC1hdXRvIG1heC13LWZ1bGwgb3ZlcmZsb3ctdmlzaWJsZSI+PHBhdGggY2xhc3M9ImNjcC1ncmlkIiBkPSJNMTk2IDYwVjgyME0yMzkuNCA2MFY4MjBNMjgyLjggNjBWODIwTTMyNi4yIDYwVjgyME0zNjkuNiA2MFY4MjBNNDEzIDYwVjgyME00NTMgNjBWODIwTTUwNy4yNSA2MFY4MjBNNTYxLjUgNjBWODIwTTYxNS43NSA2MFY4MjBNNjcwIDYwVjgyMCIgLz48cGF0aCBjbGFzcz0iY2NwLWF4aXMiIGQ9Ik0xOTYgNjBWODIwTTQ1MyA2MFY4MjAiIC8+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSgzNjBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+SGluZGk8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIzMTIuMTQ2NTgyMzMwMTM2NyIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjU2MS41IiB4Mj0iNTM4LjE0MTM5NTkxOTQyMTUiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMzEyLjE0NjU4MjMzMDEzNjciIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTM4LjE0MTM5NTkxOTQyMTUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNDgwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkMjPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjk1Ljg0OTY1ODMxNDM1MDgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjU0Ni44MjU2MjE1OTA5MDkxIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI5NS44NDk2NTgzMTQzNTA4IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjU0Ni44MjU2MjE1OTA5MDkxIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDMyMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5KYXZhPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMzA0LjI2MjI4NDgyMDAzMTMiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUzNy4xNzQyNDM5NTY2MTE2IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjMwNC4yNjIyODQ4MjAwMzEzIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjUzNy4xNzQyNDM5NTY2MTE2IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDQ2MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5HcmVlazwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI5NC4wOTQyMzM2NTQ4NzY3IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1NDYuNDkwNDAzNjY3MzU1NCIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyOTQuMDk0MjMzNjU0ODc2NyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1NDYuNDkwNDAzNjY3MzU1NCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg3NDBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+UnVzc2lhbjwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI1NS43MzE3MDczMTcwNzMxNiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0icyIgeDE9IjU2MS41IiB4Mj0iNTk4LjQ0MTMzNTc0MzgwMTciIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjU1LjczMTcwNzMxNzA3MzE2IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0icyIgY3g9IjU5OC40NDEzMzU3NDM4MDE3IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDc4MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5UaGFpPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjQ4LjcwNzg1ODcxMjE4NTIiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9InMiIHgxPSI1NjEuNSIgeDI9IjYwNi42MDM1Mzk2Njk0MjE1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI0OC43MDc4NTg3MTIxODUyIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0icyIgY3g9IjYwNi42MDM1Mzk2Njk0MjE1IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDEyMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5DPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMzMzLjEzMTIwMzkzMTIwMzkiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUwOS4xODExNzY3MDQ1NDU0NiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIzMzMuMTMxMjAzOTMxMjAzOSIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1MDkuMTgxMTc2NzA0NTQ1NDYiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoMjQwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPlR5cGVTY3JpcHQ8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIzMDUuOTU3ODU0MDM1NzY2MSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjU2MS41IiB4Mj0iNTI4Ljg2NjQ5NTM1MTIzOTciIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMzA1Ljk1Nzg1NDAzNTc2NjEiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTI4Ljg2NjQ5NTM1MTIzOTciIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoMTQwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPlBIUDwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjMyMy42NjMyNjM2ODY4NTUzIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MTYuMTM5MDQxODM4ODQzIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjMyMy42NjMyNjM2ODY4NTUzIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjUxNi4xMzkwNDE4Mzg4NDMiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNTQwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPlN3aWZ0PC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjg0Ljc1NjA1NjMzODAyODIiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjU1Mi4xMzYzODI3NDc5MzM5IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI4NC43NTYwNTYzMzgwMjgyIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjU1Mi4xMzYzODI3NDc5MzM5IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDE4MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5KYXZhU2NyaXB0PC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMzEwLjEyNDI4NTcxNDI4NTciIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUyMi44ODgzNDcxMDc0MzgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMzEwLjEyNDI4NTcxNDI4NTciIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTIyLjg4ODM0NzEwNzQzOCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSgyNjBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+UHl0aG9uPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMzAxLjI3OTcxNzgxMzA1MTE1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MzEuMjU3NDQwODA1Nzg1MSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIzMDEuMjc5NzE3ODEzMDUxMTUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTMxLjI1NzQ0MDgwNTc4NTEiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoMTAwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkMrKzwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjMzOS41NjI5NDI3NzkyOTE2IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MDEuMTA0MTY5OTM4MDE2NSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIzMzkuNTYyOTQyNzc5MjkxNiIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1MDEuMTA0MTY5OTM4MDE2NSIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg3NjBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+UGVyc2lhbjwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI0NC4yNzgwODE0NDc5NjM4IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJzIiB4MT0iNTYxLjUiIHgyPSI2MDQuNDExNTgxODY5ODM0OCIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyNDQuMjc4MDgxNDQ3OTYzOCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9InMiIGN4PSI2MDQuNDExNTgxODY5ODM0OCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg2MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5TUUw8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIzNjYuNjgxNTk0NDU0MDcyOCIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjU2MS41IiB4Mj0iNDgzLjQ4NDU3Njk2MjgwOTkiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMzY2LjY4MTU5NDQ1NDA3MjgiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNDgzLjQ4NDU3Njk2MjgwOTkiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoODBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+SFRNTDwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjMzOS4xNzI3NTI3MjE2MTc1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI0OTkuOTIyODMxMzUzMzA1NzUiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMzM5LjE3Mjc1MjcyMTYxNzUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNDk5LjkyMjgzMTM1MzMwNTc1IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDI4MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5SdXN0PC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjk2LjcxODIzNzcwNDkxOCIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjU2MS41IiB4Mj0iNTMyLjg4MTEwNzQzODAxNjYiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjk2LjcxODIzNzcwNDkxOCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1MzIuODgxMTA3NDM4MDE2NiIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg2MjBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+cGVTMm8gcGFwZXJzPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjU3LjE2MjcwOTY0OTMxMzg1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJzIiB4MT0iNTYxLjUiIHgyPSI1NzkuMzU5MDU1MTY1Mjg5MyIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyNTcuMTYyNzA5NjQ5MzEzODUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJzIiBjeD0iNTc5LjM1OTA1NTE2NTI4OTMiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNjYwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkZpbmVXZWItRWR1IChlbik8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIyNTEuMzM5MzM5MDg2NTA4MTIiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9InMiIHgxPSI1NjEuNSIgeDI9IjU4Mi4wMDU4Mjc0NzkzMzg5IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI1MS4zMzkzMzkwODY1MDgxMiIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9InMiIGN4PSI1ODIuMDA1ODI3NDc5MzM4OSIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSgzMDBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+SXNzdWVzICsgS2FnZ2xlIG5vdGVib29rczwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI4NC44NTkxMjQwODc1OTEyIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MzcuMTI0MjY0NDYyODEiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjg0Ljg1OTEyNDA4NzU5MTIiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTM3LjEyNDI2NDQ2MjgxIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDQwMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5TdGFja0V4Y2hhbmdlPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjgwLjQ3MTYwMTc1MzkzMzUiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUzOS4zMTM0NDI1MTAzMzA2IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI4MC40NzE2MDE3NTM5MzM1IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjUzOS4zMTM0NDI1MTAzMzA2IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDIyMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5SdWJ5PC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjkwLjk4MzcyNzMyMjcwNDgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUyNi4zNjYxNzU2MTk4MzQ3IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI5MC45ODM3MjczMjI3MDQ4IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjUyNi4zNjYxNzU2MTk4MzQ3IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDE2MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5HbzwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjMwMS4yMjIxMzExNDc1NDEiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUxOC4yMTY0ODA1Nzg1MTIzIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjMwMS4yMjIxMzExNDc1NDEiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTE4LjIxNjQ4MDU3ODUxMjMiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNjQwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkRDTE0gKGVuKTwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI1MC41MDM2NjEyMjYyOTAyNiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0icyIgeDE9IjU2MS41IiB4Mj0iNTgxLjQyMzUxNDI1NjE5ODQiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjUwLjUwMzY2MTIyNjI5MDI2IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0icyIgY3g9IjU4MS40MjM1MTQyNTYxOTg0IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDM4MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5GaW5lTWF0aCAzKzwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI4Mi4yNzIxOTQ1ODI2NDIzIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MzguNTg2NjM4MjIzMTQwNSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyODIuMjcyMTk0NTgyNjQyMyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1MzguNTg2NjM4MjIzMTQwNSIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg2ODBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+V2lraXBlZGlhPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjQ3LjA3OTI3ODg3ODI1NTAyIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJzIiB4MT0iNTYxLjUiIHgyPSI1ODQuMzY3NDg0NjU5MDkwOSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyNDcuMDc5Mjc4ODc4MjU1MDIiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJzIiBjeD0iNTg0LjM2NzQ4NDY1OTA5MDkiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNDIwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkluZmlXZWJNYXRoIDMrPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjc0LjkzODY5MjM5MDEzOTM1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1NDUuNDU1MDkxNzM1NTM3MiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyNzQuOTM4NjkyMzkwMTM5MzUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTQ1LjQ1NTA5MTczNTUzNzIiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoMzQwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPk1hcmtkb3duPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjgxLjcxMTkwODgzMTkwODgzIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1MzcuNjcxNDcyMTA3NDM4IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI4MS43MTE5MDg4MzE5MDg4MyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1MzcuNjcxNDcyMTA3NDM4IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDU4MHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5TcGFuaXNoPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjY0LjQ1MDU2OTk0ODE4NjUiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjU1NS41NDkwODg4NDI5NzUyIiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI2NC40NTA1Njk5NDgxODY1IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjU1NS41NDkwODg4NDI5NzUyIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDUyMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5GcmVuY2g8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIyNjcuNTQ2OTMyMTg1MTQ1MzUiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjU1MS4yOTk0MzA3ODUxMjQiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjY3LjU0NjkzMjE4NTE0NTM1IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjU1MS4yOTk0MzA3ODUxMjQiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNTAwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPlBvcnR1Z3Vlc2U8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIyNjcuMDIyNDg5MDgyOTY5NCIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjU2MS41IiB4Mj0iNTUwLjI1MzY2MTE1NzAyNDgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjY3LjAyMjQ4OTA4Mjk2OTQiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTUwLjI1MzY2MTE1NzAyNDgiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoMjAwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPlNoZWxsPC90ZXh0PjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iMTk2IiB4Mj0iMjkyLjk5MDUzMTAzMDA3MDQiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjUyNC41NjE5NTk2MDc0MzgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjkyLjk5MDUzMTAzMDA3MDQiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTI0LjU2MTk1OTYwNzQzOCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg0NDBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+SXRhbGlhbjwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI2Ny43OTYiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSI1NjEuNSIgeDI9IjU0Ni4wMjY0MjA0NTQ1NDU1IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI2Ny43OTYiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iNTQ2LjAyNjQyMDQ1NDU0NTUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PHJlY3QgY2xhc3M9ImNjcC1oaXQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PC9nPjxnIGNsYXNzPSJjY3Atcm93IiBzdHlsZT0idHJhbnNmb3JtOnRyYW5zbGF0ZVkoNTYwcHgpIj48cmVjdCBjbGFzcz0iY2NwLWJhbmQiIHg9IjAiIHk9IjAiIHdpZHRoPSI2ODAiIGhlaWdodD0iMjAiIC8+PHRleHQgY2xhc3M9ImNjcC1sYWJlbCIgeD0iMTg5IiB5PSIxMCIgdGV4dC1hbmNob3I9ImVuZCIgZG9taW5hbnQtYmFzZWxpbmU9ImNlbnRyYWwiIGZvbnQtc2l6ZT0iMTIiPkdlcm1hbjwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjI2My4yNDA0NTU2ODIxMzM5IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJjY3Atc3RlbSIgZGF0YS10b25lPSJnIiB4MT0iNTYxLjUiIHgyPSI1NTMuMzgwNjgwNDc1MjA2NiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyNjMuMjQwNDU1NjgyMTMzOSIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSI1NTMuMzgwNjgwNDc1MjA2NiIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg4MDBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+VmlldG5hbWVzZTwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjIyNC4wMTg1NDMwNDYzNTc2MiIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0icyIgeDE9IjU2MS41IiB4Mj0iNjE5LjI3Mzk3NDYzODQyOTgiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJnIiBjeD0iMjI0LjAxODU0MzA0NjM1NzYyIiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0icyIgY3g9IjYxOS4yNzM5NzQ2Mzg0Mjk4IiBjeT0iMTAiIHI9IjQiPjwvY2lyY2xlPjxyZWN0IGNsYXNzPSJjY3AtaGl0IiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjwvZz48ZyBjbGFzcz0iY2NwLXJvdyIgc3R5bGU9InRyYW5zZm9ybTp0cmFuc2xhdGVZKDYwMHB4KSI+PHJlY3QgY2xhc3M9ImNjcC1iYW5kIiB4PSIwIiB5PSIwIiB3aWR0aD0iNjgwIiBoZWlnaHQ9IjIwIiAvPjx0ZXh0IGNsYXNzPSJjY3AtbGFiZWwiIHg9IjE4OSIgeT0iMTAiIHRleHQtYW5jaG9yPSJlbmQiIGRvbWluYW50LWJhc2VsaW5lPSJjZW50cmFsIiBmb250LXNpemU9IjEyIj5Lb3JlYW48L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIyNTAuMDQ3OTM1MjIyNjcyMDQiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9InMiIHgxPSI1NjEuNSIgeDI9IjU2NC43MjM3ODM4MzI2NDQ3IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjI1MC4wNDc5MzUyMjI2NzIwNCIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9InMiIGN4PSI1NjQuNzIzNzgzODMyNjQ0NyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg3MjBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+SmFwYW5lc2U8L3RleHQ+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9ImciIHgxPSIxOTYiIHgyPSIyMzYuNzEzNjQ3ODk0NDY5ODMiIHkxPSIxMCIgeTI9IjEwIj48L2xpbmU+PGxpbmUgY2xhc3M9ImNjcC1zdGVtIiBkYXRhLXRvbmU9InMiIHgxPSI1NjEuNSIgeDI9IjU4Ny4wMjkzMTAyMjcyNzI3IiB5MT0iMTAiIHkyPSIxMCI+PC9saW5lPjxjaXJjbGUgY2xhc3M9ImNjcC1kb3QiIGRhdGEtdG9uZT0iZyIgY3g9IjIzNi43MTM2NDc4OTQ0Njk4MyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9InMiIGN4PSI1ODcuMDI5MzEwMjI3MjcyNyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PGcgY2xhc3M9ImNjcC1yb3ciIHN0eWxlPSJ0cmFuc2Zvcm06dHJhbnNsYXRlWSg3MDBweCkiPjxyZWN0IGNsYXNzPSJjY3AtYmFuZCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48dGV4dCBjbGFzcz0iY2NwLWxhYmVsIiB4PSIxODkiIHk9IjEwIiB0ZXh0LWFuY2hvcj0iZW5kIiBkb21pbmFudC1iYXNlbGluZT0iY2VudHJhbCIgZm9udC1zaXplPSIxMiI+Q2hpbmVzZTwvdGV4dD48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0iZyIgeDE9IjE5NiIgeDI9IjIzMy4wNjkyNDQyODgyMjQ5NSIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48bGluZSBjbGFzcz0iY2NwLXN0ZW0iIGRhdGEtdG9uZT0icyIgeDE9IjU2MS41IiB4Mj0iNTg1Ljk2MTE0NTY2MTE1NyIgeTE9IjEwIiB5Mj0iMTAiPjwvbGluZT48Y2lyY2xlIGNsYXNzPSJjY3AtZG90IiBkYXRhLXRvbmU9ImciIGN4PSIyMzMuMDY5MjQ0Mjg4MjI0OTUiIGN5PSIxMCIgcj0iNCI+PC9jaXJjbGU+PGNpcmNsZSBjbGFzcz0iY2NwLWRvdCIgZGF0YS10b25lPSJzIiBjeD0iNTg1Ljk2MTE0NTY2MTE1NyIgY3k9IjEwIiByPSI0Ij48L2NpcmNsZT48cmVjdCBjbGFzcz0iY2NwLWhpdCIgeD0iMCIgeT0iMCIgd2lkdGg9IjY4MCIgaGVpZ2h0PSIyMCIgLz48L2c+PHBhdGggY2xhc3M9ImNjcC1yZWYiIGQ9Ik0xOTYgNTZWODIwTTU2MS41IDU2VjgyMCIgLz48dGV4dCBjbGFzcz0iY2NwLXJlZi1sYWJlbCIgeD0iMTk2IiB5PSI1MiIgdGV4dC1hbmNob3I9Im1pZGRsZSI+ZXF1YWwgY29tcHJlc3Npb248L3RleHQ+PHRleHQgY2xhc3M9ImNjcC1yZWYtbGFiZWwiIHg9IjU2MS41IiB5PSI1MiIgdGV4dC1hbmNob3I9Im1pZGRsZSI+ZXF1YWwgY29tcHV0ZTwvdGV4dD48dGV4dCBjbGFzcz0iY2NwLWhlYWQiIHg9IjMwNC41IiB5PSIxOSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMyI+PHRzcGFuIHg9IjMwNC41IiBkeT0iMCI+Q29tcHJlc3Npb248L3RzcGFuPjwvdGV4dD48dGV4dCBjbGFzcz0iY2NwLWhlYWQiIHg9IjU2MS41IiB5PSIxOSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMyI+PHRzcGFuIHg9IjU2MS41IiBkeT0iMCI+Q29tcHV0ZSBwZXIgYnl0ZTwvdHNwYW4+PC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGljayIgeD0iMTk2IiB5PSI4MzgiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTIiPjE8L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aWNrIiB4PSIyMzkuNCIgeT0iODM4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmb250LXNpemU9IjEyIj4xLjU8L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aWNrIiB4PSIyODIuOCIgeT0iODM4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmb250LXNpemU9IjEyIj4yPC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGljayIgeD0iMzI2LjIiIHk9IjgzOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiI+Mi41PC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGljayIgeD0iMzY5LjYiIHk9IjgzOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiI+MzwvdGV4dD48dGV4dCBjbGFzcz0iY2NwLXRpY2siIHg9IjQxMyIgeT0iODM4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmb250LXNpemU9IjEyIj4zLjU8L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aWNrIiB4PSI0NTMiIHk9IjgzOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiI+MC41PC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGljayIgeD0iNTA3LjI1IiB5PSI4MzgiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTIiPjAuNzU8L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aWNrIiB4PSI1NjEuNSIgeT0iODM4IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmb250LXNpemU9IjEyIj4xPC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGljayIgeD0iNjE1Ljc1IiB5PSI4MzgiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTIiPjEuMjU8L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aWNrIiB4PSI2NzAiIHk9IjgzOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMiI+MS41PC90ZXh0Pjx0ZXh0IGNsYXNzPSJjY3AtdGl0bGUiIHg9IjMwNC41IiB5PSI4NTkiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZvbnQtc2l6ZT0iMTMiPjx0c3BhbiB4PSIzMDQuNSIgZHk9IjAiPkgtTmV0IMO3IFNtb2xMTTMsIGJ5dGVzIHBlciB1bml0PC90c3Bhbj48L3RleHQ+PHRleHQgY2xhc3M9ImNjcC10aXRsZSIgeD0iNTYxLjUiIHk9Ijg1OSIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZm9udC1zaXplPSIxMyI+PHRzcGFuIHg9IjU2MS41IiBkeT0iMCI+SC1OZXQgw7cgU21vbExNMywgR0ZMT1BzIHBlciBieXRlPC90c3Bhbj48L3RleHQ+PC9zdmc+" class="block h-auto max-w-full overflow-visible" />
</div>
</div>
<div class="mt-3 flex flex-wrap justify-center gap-x-4 gap-y-1.5 text-[13px] leading-4.5 text-foreground">
<span class="inline-flex items-center gap-2"><span class="ccp-swatch" data-shape="dot" data-tone="g" aria-hidden="true"></span>H-Net compresses more or spends less</span><span class="inline-flex items-center gap-2"><span class="ccp-swatch" data-shape="dot" data-tone="s" aria-hidden="true"></span>H-Net spends more</span><span class="inline-flex items-center gap-2"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTYiIGhlaWdodD0iNCIgYXJpYS1oaWRkZW49InRydWUiPjxsaW5lIHgxPSIwIiB4Mj0iMTYiIHkxPSIyIiB5Mj0iMiIgc3Ryb2tlPSIjMUUxQzFBIiBzdHJva2Utd2lkdGg9IjEuMiIgc3Ryb2tlLWRhc2hhcnJheT0iNSA0IiBvcGFjaXR5PSIwLjYiPjwvbGluZT48L3N2Zz4=" />Equal to SmolLM3</span>
</div>
<div class="mt-3 min-h-8.5 text-center font-mono text-xs leading-4.25 text-muted-foreground" aria-live="polite">
Hover over a source to see its numbers.
</div>
<strong>Figure 8b.</strong> Compression and training compute per byte for each of the 38 sources in the training mix, for the 1T-token byte H-Net against SmolLM3’s Llama-3 tokenizer. Compression is bytes of text per H-Net chunk in the main network, and per SmolLM3 token. Compute is training GFLOPs per byte of text.
</div>
</figure>

</div>

## Part 3: Qualitative analysis of learned behaviors

<div class="callout-body">

Visualizing the larger hierarchical network’s learned chunks shows rich, context-dependent semantics learned both at training and at inference (*in-context tokenization*)

</div>

### Training dynamics

We show how the H-Net learns from the beginning of training, continually updating its representations on a particular held-out piece of text (the abstract from the original H-Net paper!).

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose" data-train-dynamics-figure="true">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Chunking over training
</div>
<div class="hnet-fig-tag">
Held-out text
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col gap-3.5 text-sm leading-5 text-foreground">
<div class="flex flex-wrap items-center gap-x-3 gap-y-2">
<span class="min-w-57.5 text-right font-mono text-xs text-muted-foreground tabular-nums">step 71,856 · 671.0B bytes</span>
</div>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net stage-1 chunks">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--tdf-green-light) 0.00% 50.00%, var(--tdf-blue-light) 50.00% 100.00%)"></span>H-Net
stage 0
<span class="tdf-sep" aria-hidden="true">|</span>
stage 1
<span class="text-[13px] text-muted-foreground tabular-nums">H-Net abstract · 208 chunks · 8.4 bytes each</span>
</div>
</section>
<div class="flex flex-col gap-1">
<div class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
<span class="font-mono text-[11px] leading-3.5 tracking-wider text-muted-foreground uppercase">Chunks in this text</span><span class="inline-flex gap-4 text-[13px] text-foreground"><span class="inline-flex items-center gap-1.5"><em></em>Stage 0</span><span class="inline-flex items-center gap-1.5"><em></em>Stage 1</span></span>
</div>
</div>
</div>
</div>
<strong>Figure 9.</strong> Training dynamics of a two-stage H-Net on the original H-Net paper’s English abstract.
</div>
</figure>

</div>

### Visualizing H-Net’s dynamic tokens

We show an H-Net’s chunks for several examples (that it was not trained on) for every source of its data mixture. We also show various baselines including three BPE tokenizers:

- the Llama-3 tokenizer (which SmolLM3 uses)
- a new BPE tokenizer trained directly on the SmolLM3 training corpus, to show what BPE would learn completely in-distribution (**Corpus**)
- an in-corpus BPE tokenizer with *no pretokenization* (**Corpus (NP)**), which we will cover more in the [next post](/blog/from-tokens-to-bytes-part-2#bpe-with-no-pretokenization)

We also provide chunks of the originally published H-Net (denoted [LH-Net](#aside-how-does-this-compare-to-the-original-h-net)) to illustrate qualitative improvements from our internal version.

#### Language

<span id="fig-10a"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose cv-fig scroll-mt-6" data-chunk-viewer="true" data-chunk-link="fig-10a">
<div class="hnet-frame">
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col gap-3.5 text-sm text-foreground">
<div class="grid grid-cols-1 gap-4">
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net stage-1 chunks">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-green) 0.00% 50.00%, var(--cv-blue) 50.00% 100.00%)"></span>H-Net
stage 0
<span class="text-border" aria-hidden="true">|</span>
stage 1
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="H-Net stage-1 chunks. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="BPE Llama-3 tokens">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-bpe-a) 0.00% 50.00%, var(--cv-bpe-b) 50.00% 100.00%)"></span>Compare with:
Llama-3
<span class="text-border" aria-hidden="true">|</span>
Corpus
<span class="text-border" aria-hidden="true">|</span>
Corpus (NP)
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="BPE Llama-3 tokens. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
</div>
<div class="min-h-[18px] text-center text-[13px] leading-[18px] text-muted-foreground tabular-nums">

</div>
</div>
</div>
<strong>Figure 10a.</strong> Natural-language text chunked by H-Net (left) and tokenized by various BPE methods (right). Pick a language and an example; H-Net can display stage-1 chunks (the default) or its finer-grained stage-0 chunks. Hovering a byte shows its chunk, the router’s boundary probability p, and the BPE token it falls in.
</div>
</figure>

</div>

[Figure 10a](#fig-10a) shows examples from human languages.

- H-Net presents coherent and semantically meaningful boundaries for natural languages including Latin-based/Germanic languages that use spaces as delimiters, as well as multi-byte character languages (e.g. CJK, Hindi) with and without explicit delimiters.
- H-Net merges multiple words into a single chunk that can be naturally grouped together. For example, “a foot”, “quite a few”.
  - Interestingly, tokens from the BPE tokenizer without pretokenization also often comprise multiple words. However, they exhibit many weird boundaries, such as `beat a bear` being separated into `be` `at a ` `bear`.
- H-Net boundaries are not pattern-based. Rather, they are context-based. For example, while “a” frequently gets merged with the following noun in English, `a` less frequently is grouped with other words in Italian as it has different meanings.
- For all languages, H-Net achieves much higher compression than BPE tokenizers. This is more pronounced in certain languages that require many bytes to form a character such as Hindi.

#### Code

<span id="fig-10b"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose cv-fig scroll-mt-6" data-chunk-viewer="true">
<div class="hnet-frame">
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col gap-3.5 text-sm text-foreground">
<div class="grid grid-cols-1 gap-4">
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net stage-1 chunks">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-green) 0.00% 50.00%, var(--cv-blue) 50.00% 100.00%)"></span>H-Net
stage 0
<span class="text-border" aria-hidden="true">|</span>
stage 1
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="H-Net stage-1 chunks. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="BPE Llama-3 tokens">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-bpe-a) 0.00% 50.00%, var(--cv-bpe-b) 50.00% 100.00%)"></span>Compare with:
Llama-3
<span class="text-border" aria-hidden="true">|</span>
Corpus
<span class="text-border" aria-hidden="true">|</span>
Corpus (NP)
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="BPE Llama-3 tokens. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
</div>
<div class="min-h-[18px] text-center text-[13px] leading-[18px] text-muted-foreground tabular-nums">

</div>
</div>
</div>
<strong>Figure 10b.</strong> Coding examples chunked by H-Net (left) and tokenized by various BPE methods (right). Pick a language and an example; H-Net can display stage-1 chunks (the default) or its finer-grained stage-0 chunks. Hovering a byte shows its chunk, the router’s boundary probability p, and the BPE token it falls in.
</div>
</figure>

</div>

[Figure 10b](#fig-10b) shows examples from programming languages.

- H-Net boundaries for coding languages also exhibit interesting characteristics derived from their context-based properties. For instance, BPE tokenizers strictly use newline as a boundary, whereas H-Nets accept multi-{space/tab/newline} chunks (example: `__init__(\n self,`).
- H-Nets can generally compress code far more than BPE (also see discussion for [Figure 8b](#fig-8b)).
- H-Nets can benefit from [in-context tokenization](#in-context-tokenization) to recognize repeated motifs such as new variable/function names as they keep recurring.

### Aside: How does this compare to the original H-Net?

Since we published the concept of [hierarchical networks](https://arxiv.org/abs/2507.07955) in 2025, we’ve made many significant improvements to the core architecture and learning mechanisms. We plan to release some of these architectures to the community over time. Here we discuss some concrete qualitative areas of improvement.

For the purposes of this comparison, we’ll call the earlier model the **LH-Net**, where L can be thought of as meaning “lazy” or “lookahead”. In brief, this original model aims to draw chunk boundaries only after it sees the start of the next chunk.<sup><a href="#user-content-fn-2" id="user-content-fnref-2" data-footnote-ref="" aria-describedby="footnote-label">2</a></sup> This allows LH-Net to have more context in creating chunks, but turns out to negatively impact its ability to perform next-token (byte) prediction as well as model multiple hierarchies.

Qualitative differences between LH-Net and our current internal H-Net can especially be seen when examining recursive hierarchical networks with multiple stages.

- In English, consider the first example. <style>astro-island,astro-slot,astro-static-slot{display:contents}</style>
  English example
  - Stage 0 chunks from H-Net are generally more meaningful than LH-Net’s. For example, when they occur in the middle of English words, they generally align better with linguistically meaningful stems.
  - H-Net examples: `trackers` → `track` `ers`, `wondered` → `wonder` `ed`, `nearby` → `near` `by`
  - LH-Net examples: `rhino` → `r` `hino`, `from the fact` → `fro` `m the` ` fact`, `mass` → `mas` `s`, `Over` → `Ove` `r`, `ethical` → `e` `thical`
- In scripts where characters are represented with multiple bytes, such as CJK (Chinese, Japanese, Korean), a multistage LH-Net doesn’t segment characters correctly, even after both stages of chunking.
  Chinese example

### New emergent behaviors: in-context tokenization

#### In-context tokenization

An H-Net’s tokenization not only changes over training time, but can also evolve during inference, which we call *in-context tokenization*. We previously discussed some simple cases of how boundaries of H-Nets are context-based, and not pattern-based. In [Figure 11](#fig-11), we highlight four interesting examples of the in-context tokenization:

- **New concepts**: When an H-Net encounters an unfamiliar word or a new concept, it tends to split the word into multiple chunks (similar to how BPE would read unfamiliar strings). As it encounters the same word multiple times, it progressively learns to group the word into fewer chunks.
- **Repeated formats**: If there is a repeating phrase, we can easily expect what would come next. Similarly, in such a scenario, H-Nets learn to further compress inputs, drawing very large chunks to conserve compute.
- **Recurring motifs**: As shown in the figure, H-Nets learn to discover implicit patterns in inputs. In the letter blocks example, the recurring blocks – `LURD`, `WHYV`, and `FYB` – get grouped together. The digit blocks example is an interesting case that shows how an H-Net can discover the repeated motifs (`2526`, `3987`, and `3526`) underlying the data. The behavior of stage 0 vs. stage 1 is also interesting to observe.

<span id="fig-11"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose cv-fig scroll-mt-6" data-chunk-viewer="true">
<div class="hnet-frame">
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col gap-3.5 text-sm text-foreground">
<div class="grid grid-cols-1 gap-4">
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net stage-1 chunks">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-green) 0.00% 50.00%, var(--cv-blue) 50.00% 100.00%)"></span>H-Net
stage 0
<span class="text-border" aria-hidden="true">|</span>
stage 1
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="H-Net stage-1 chunks. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="BPE Llama-3 tokens">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-bpe-a) 0.00% 50.00%, var(--cv-bpe-b) 50.00% 100.00%)"></span>Compare with:
Llama-3
<span class="text-border" aria-hidden="true">|</span>
Corpus
<span class="text-border" aria-hidden="true">|</span>
Corpus (NP)
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="BPE Llama-3 tokens. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
</div>
<div class="min-h-[18px] text-center text-[13px] leading-[18px] text-muted-foreground tabular-nums">

</div>
</div>
</div>
<strong>Figure 11.</strong> In-context tokenization: made-up words that recur in a paragraph, lines that repeat one format, and runs of repeating letter and digit blocks.
</div>
</figure>

</div>

### Out-of-domain Programming Languages

Finally, we visualize how H-Nets handle programming languages that they haven’t seen. We saw [previously](#compute-multipliers-code) that the H-Net ladder was particularly effective (relative to the baseline) for out-of-domain programming languages. [Figure 12](#fig-12) shows examples from these 10 programming languages.

<span id="fig-12"></span>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose cv-fig scroll-mt-6" data-chunk-viewer="true">
<div class="hnet-frame">
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col gap-3.5 text-sm text-foreground">
<div class="grid grid-cols-1 gap-4">
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net stage-1 chunks">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-green) 0.00% 50.00%, var(--cv-blue) 50.00% 100.00%)"></span>H-Net
stage 0
<span class="text-border" aria-hidden="true">|</span>
stage 1
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="H-Net stage-1 chunks. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="BPE Llama-3 tokens">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-block size-3.5" aria-hidden="true" style="background:linear-gradient(90deg, var(--cv-bpe-a) 0.00% 50.00%, var(--cv-bpe-b) 50.00% 100.00%)"></span>Compare with:
Llama-3
<span class="text-border" aria-hidden="true">|</span>
Corpus
<span class="text-border" aria-hidden="true">|</span>
Corpus (NP)
</div>
<div class="overflow-x-hidden overflow-y-auto overscroll-contain" style="max-height:520px">
<div class="cv-text relative box-border cursor-default text-foreground outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="BPE Llama-3 tokens. Arrow keys step through the text and show each cell&#39;s chunk and token; Escape clears." style="padding:12px 14px 6px;min-height:160px">

</div>
</div>
</section>
</div>
<div class="min-h-[18px] text-center text-[13px] leading-[18px] text-muted-foreground tabular-nums">

</div>
</div>
</div>
<strong>Figure 12.</strong> Programming languages that the H-Net never saw in training.
</div>
</figure>

</div>

## Part 4: From tokens to atoms: hierarchical networks beyond language

<div class="callout-body">

Ongoing research applies hierarchical networks to modalities beyond language, showing promise as a general learning algorithm that learns from raw data in any domain

</div>

This post has so far focused on the capabilities of hierarchical networks as applied to language modeling on bytes, which captures the ideal of learning from raw data in the context of language.

We believe that the utility of H-Nets goes far beyond language: the **core concept of chunking low-level data into higher-level patterns is fundamental to intelligence**, and can be applied to any domain.

One such area is audio, a core focus of Cartesia, where the inability of models to autonomously abstract raw audio into phonemes and words represents a major bottleneck toward multimodal speech-to-speech models (and in fact was a motivation for us to start investigating H-Nets years ago!).

More broadly, bytes are not necessarily a universal encoding for all domains. Most domains have a concept of “primitive building blocks”, such as characters or bytes for language, pixels for images and video, waveforms for audio, nucleotides for biology, and so on. We’ve started thinking of different modalities as being built from various base *atoms*, and of so-called *atomic models* as the truly bitter-lesson-pilled way to build powerful foundation models for multimodality. We highlight some examples of additional domains.

### Biology (DNA)

DNA is the lowest-level programming language of biology. Depending on the context, its natural level of abstraction, and therefore its natural primitive units, changes drastically. Because of this, we hypothesized that H-Net’s dynamic tokenization would be significantly more effective than a static tokenization scheme on the DNA domain.

#### DNA scaling ladder

We compare an H-Net and a Transformer on autoregressive modeling of DNA sequences. Both models operate at the nucleotide resolution as input (so the vocabulary size is 4, plus some special token IDs). The H-Net has a target compression ratio of 6×: its main network sees approximately one chunk for each six nucleotides.

We fit compute-optimal scaling ladders using a similar procedure as in Part 1. The H-Net leads to a 6–7× compute gain on all three sets.

<span class="flex-1">Details: DNA Datasets</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgdGV4dC1tdXRlZC1mb3JlZ3JvdW5kIHRyYW5zaXRpb24tdHJhbnNmb3JtIGdyb3VwLW9wZW46cm90YXRlLTE4MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />

<div class="disclosure-body px-4 pb-4">

- **Training data.** The GTDB set of prokaryote genomes from OpenGenome (stage 1), approximately 274 billion nucleotides. We cut each contig into segments of 8,192 nucleotides or less, and we mix the segments.
- **Validation set**. 8,192 segments that we keep out of training (approximately 56 million nucleotides). Other segments of the same genomes are in the training data.
- **`gtdb_valid_small` and `gtdb_test`.** The two official held-out sets of OpenGenome: 5 contigs (26 thousand nucleotides) and 50 contigs (374 thousand nucleotides). All of these contigs come from one genome. We do not train on these contigs, but other contigs of this genome are in the training data.

</div>

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose" data-scaling-chart="plot" data-scaling-plot="">
<div class="hnet-frame sp-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Compute-optimal scaling on DNA
</div>
<div class="hnet-fig-tag">
H-Net vs. Transformer
</div>
</div>
</div>
<div class="hnet-fig-body">
<div class="sp-panels">
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
5.95×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
Validation BPB
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJWYWxpZGF0aW9uIEJQQiB2cy4gY29tcHV0ZSBmb3IgVHJhbnNmb3JtZXIgYW5kIEgtTmV0OyBUcmFuc2Zvcm1lciBuZWVkcyA1Ljk1w5cgdGhlIGNvbXB1dGUgb2YgdGhlIEgtTmV0IGZvciBlcXVhbCBsb3NzLiIgY2xhc3M9ImJsb2NrIGgtYXV0byB3LWZ1bGwgb3ZlcmZsb3ctdmlzaWJsZSI+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjE3Ni41MDkwNzMxNTQ0NjA2IiB5Mj0iMTc2LjUwOTA3MzE1NDQ2MDYiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxNzYuNTA5MDczMTU0NDYwNiIgeTI9IjE3Ni41MDkwNzMxNTQ0NjA2Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxMzYuMjM4NzgxODczNDg0NTYiIHkyPSIxMzYuMjM4NzgxODczNDg0NTYiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxMzYuMjM4NzgxODczNDg0NTYiIHkyPSIxMzYuMjM4NzgxODczNDg0NTYiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9Ijk4Ljc0ODAzNzYyMDkzMjAxIiB5Mj0iOTguNzQ4MDM3NjIwOTMyMDEiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI5OC43NDgwMzc2MjA5MzIwMSIgeTI9Ijk4Ljc0ODAzNzYyMDkzMjAxIj48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSI2My42Nzc3ODg1MDMwMzIwNzYiIHkyPSI2My42Nzc3ODg1MDMwMzIwNzYiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI2My42Nzc3ODg1MDMwMzIwNzYiIHkyPSI2My42Nzc3ODg1MDMwMzIwNzYiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjMwLjczNDM1MzI5MDkyNDAyIiB5Mj0iMzAuNzM0MzUzMjkwOTI0MDIiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIzMC43MzQzNTMyOTA5MjQwMiIgeTI9IjMwLjczNDM1MzI5MDkyNDAyIj48L2xpbmU+PC9nPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIyMDAiIHkyPSIyMDAiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ4IiB4Mj0iNDgiIHkxPSIyNCIgeTI9IjIwMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNjIuNzQ5OTk5OTk5OTk5ODciIHgyPSI2Mi43NDk5OTk5OTk5OTk4NyIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMTExLjkxNjY2NjY2NjY2NjU3IiB4Mj0iMTExLjkxNjY2NjY2NjY2NjU3IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIxNjEuMDgzMzMzMzMzMzMzMjYiIHgyPSIxNjEuMDgzMzMzMzMzMzMzMjYiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjIxMC4yNDk5OTk5OTk5OTk5NCIgeDI9IjIxMC4yNDk5OTk5OTk5OTk5NCIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMjU5LjQxNjY2NjY2NjY2NjYzIiB4Mj0iMjU5LjQxNjY2NjY2NjY2NjYzIiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PHBhdGggY2xhc3M9InNwLWdhcCIgZD0iTTYyLjcsMzIuMUw2OC4wLDM1LjBMNzMuMywzNy45TDc4LjYsNDAuOEw4My45LDQzLjZMODkuMSw0Ni41TDk0LjQsNDkuNEw5OS43LDUyLjNMMTA1LjAsNTUuMkwxMTAuMyw1OC4xTDExNS42LDYwLjlMMTIwLjksNjMuOEwxMjYuMSw2Ni43TDEzMS40LDY5LjZMMTM2LjcsNzIuNUwxNDIuMCw3NS40TDE0Ny4zLDc4LjJMMTUyLjYsODEuMUwxNTcuOSw4NC4wTDE2My4yLDg2LjlMMTY4LjQsODkuOEwxNzMuNyw5Mi43TDE3OS4wLDk1LjVMMTg0LjMsOTguNEwxODkuNiwxMDEuM0wxOTQuOSwxMDQuMkwyMDAuMiwxMDcuMUwyMDUuNCwxMTAuMEwyMTAuNywxMTIuOEwyMTYuMCwxMTUuN0wyMjEuMywxMTguNkwyMjYuNiwxMjEuNUwyMzEuOSwxMjQuNEwyMzcuMiwxMjcuM0wyNDIuNCwxMzAuMUwyNDcuNywxMzMuMEwyNTMuMCwxMzUuOUwyNTguMywxMzguOEwyNjMuNiwxNDEuN0wyNjguOSwxNDQuNkwyNzQuMiwxNDcuNEwyNzQuMiwxODkuMEwyNjguOSwxODYuMUwyNjMuNiwxODMuMkwyNTguMywxODAuM0wyNTMuMCwxNzcuNEwyNDcuNywxNzQuNkwyNDIuNCwxNzEuN0wyMzcuMiwxNjguOEwyMzEuOSwxNjUuOUwyMjYuNiwxNjMuMEwyMjEuMywxNjAuMUwyMTYuMCwxNTcuM0wyMTAuNywxNTQuNEwyMDUuNCwxNTEuNUwyMDAuMiwxNDguNkwxOTQuOSwxNDUuN0wxODkuNiwxNDIuOEwxODQuMywxNDAuMEwxNzkuMCwxMzcuMUwxNzMuNywxMzQuMkwxNjguNCwxMzEuM0wxNjMuMiwxMjguNEwxNTcuOSwxMjUuNUwxNTIuNiwxMjIuN0wxNDcuMywxMTkuOEwxNDIuMCwxMTYuOUwxMzYuNywxMTQuMEwxMzEuNCwxMTEuMUwxMjYuMSwxMDguMkwxMjAuOSwxMDUuNEwxMTUuNiwxMDIuNUwxMTAuMyw5OS42TDEwNS4wLDk2LjdMOTkuNyw5My44TDk0LjQsOTAuOUw4OS4xLDg4LjFMODMuOSw4NS4yTDc4LjYsODIuM0w3My4zLDc5LjRMNjguMCw3Ni41TDYyLjcsNzMuNloiIC8+PHBhdGggY2xhc3M9InNwLWZpdCIgZGF0YS10b25lPSJkbmF0ZiIgZD0iTTYyLjcsMzIuMUw2OC4wLDM1LjBMNzMuMywzNy45TDc4LjYsNDAuOEw4My45LDQzLjZMODkuMSw0Ni41TDk0LjQsNDkuNEw5OS43LDUyLjNMMTA1LjAsNTUuMkwxMTAuMyw1OC4xTDExNS42LDYwLjlMMTIwLjksNjMuOEwxMjYuMSw2Ni43TDEzMS40LDY5LjZMMTM2LjcsNzIuNUwxNDIuMCw3NS40TDE0Ny4zLDc4LjJMMTUyLjYsODEuMUwxNTcuOSw4NC4wTDE2My4yLDg2LjlMMTY4LjQsODkuOEwxNzMuNyw5Mi43TDE3OS4wLDk1LjVMMTg0LjMsOTguNEwxODkuNiwxMDEuM0wxOTQuOSwxMDQuMkwyMDAuMiwxMDcuMUwyMDUuNCwxMTAuMEwyMTAuNywxMTIuOEwyMTYuMCwxMTUuN0wyMjEuMywxMTguNkwyMjYuNiwxMjEuNUwyMzEuOSwxMjQuNEwyMzcuMiwxMjcuM0wyNDIuNCwxMzAuMUwyNDcuNywxMzMuMEwyNTMuMCwxMzUuOUwyNTguMywxMzguOEwyNjMuNiwxNDEuN0wyNjguOSwxNDQuNkwyNzQuMiwxNDcuNCIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik02Mi43LDczLjZMNjguMCw3Ni41TDczLjMsNzkuNEw3OC42LDgyLjNMODMuOCw4NS4yTDg5LjEsODguMUw5NC40LDkwLjlMOTkuNyw5My44TDEwNS4wLDk2LjdMMTEwLjMsOTkuNkwxMTUuNiwxMDIuNUwxMjAuOSwxMDUuNEwxMjYuMSwxMDguMkwxMzEuNCwxMTEuMUwxMzYuNywxMTQuMEwxNDIuMCwxMTYuOUwxNDcuMywxMTkuOEwxNTIuNiwxMjIuN0wxNTcuOSwxMjUuNUwxNjMuMSwxMjguNEwxNjguNCwxMzEuM0wxNzMuNywxMzQuMkwxNzkuMCwxMzcuMUwxODQuMywxNDAuMEwxODkuNiwxNDIuOEwxOTQuOSwxNDUuN0wyMDAuMiwxNDguNkwyMDUuNCwxNTEuNUwyMTAuNywxNTQuNEwyMTYuMCwxNTcuM0wyMjEuMywxNjAuMUwyMjYuNiwxNjMuMEwyMzEuOSwxNjUuOUwyMzcuMiwxNjguOEwyNDIuNCwxNzEuN0wyNDcuNywxNzQuNkwyNTMuMCwxNzcuNEwyNTguMywxODAuM0wyNjMuNiwxODMuMkwyNjguOSwxODYuMUwyNzQuMiwxODkuMCIgLz48cGF0aCBjbGFzcz0ic3AtYXJyb3ciIGQ9Ik0xMTYuNCwxMDAuNEgxODguME0xODMuNSw5Ny40TDE4OC4wLDEwMC40TDE4My41LDEwMy40IiAvPjxwYXRoIGNsYXNzPSJzcC1kb3QiIGRhdGEtdG9uZT0iZG5hdGYiIGQ9Ik01OS4yLDMzLjJhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTEwOC40LDU3LjlhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTE1Ny41LDg1LjJhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTIwNi43LDExMS4zYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0yNTUuOSwxMzkuNmEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDAiIC8+PHBhdGggY2xhc3M9InNwLWRvdCIgZGF0YS10b25lPSJobmV0IiBkPSJNNTkuMiw3Mi40YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xMDguNCwxMDAuNGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTU3LjUsMTI3LjBhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTIwNi43LDE1NS4wYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0yNTUuOSwxODIuNGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDAiIC8+PC9zdmc+" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:21.64%;top:86.25%">10<sup>18.5</sup></span><span class="sp-xl" style="left:38.59%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:55.55%;top:86.25%">10<sup>19.5</sup></span><span class="sp-xl" style="left:72.50%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:89.45%;top:86.25%">10<sup>20.5</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:73.55%">1.3</span><span class="sp-yl" style="left:16.55%;top:56.77%">1.4</span><span class="sp-yl" style="left:16.55%;top:41.15%">1.5</span><span class="sp-yl" style="left:16.55%;top:26.53%">1.6</span><span class="sp-yl" style="left:16.55%;top:12.81%">1.7</span><span class="sp-ml" style="left:66.22%;top:41.01%">5.95×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
5.83×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
gtdb_valid_small
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJndGRiX3ZhbGlkX3NtYWxsIHZzLiBjb21wdXRlIGZvciBUcmFuc2Zvcm1lciBhbmQgSC1OZXQ7IFRyYW5zZm9ybWVyIG5lZWRzIDUuODPDlyB0aGUgY29tcHV0ZSBvZiB0aGUgSC1OZXQgZm9yIGVxdWFsIGxvc3MuIiBjbGFzcz0iYmxvY2sgaC1hdXRvIHctZnVsbCBvdmVyZmxvdy12aXNpYmxlIj48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMTg1LjY0MzA3NjE4ODg3Mzk4IiB5Mj0iMTg1LjY0MzA3NjE4ODg3Mzk4Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0NCIgeDI9IjQ4IiB5MT0iMTg1LjY0MzA3NjE4ODg3Mzk4IiB5Mj0iMTg1LjY0MzA3NjE4ODg3Mzk4Ij48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxNTQuOTE4MDcyNTcxNzkxOTUiIHkyPSIxNTQuOTE4MDcyNTcxNzkxOTUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxNTQuOTE4MDcyNTcxNzkxOTUiIHkyPSIxNTQuOTE4MDcyNTcxNzkxOTUiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjEyNS4xNjg2MzI0NTM3Njk3MyIgeTI9IjEyNS4xNjg2MzI0NTM3Njk3MyI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjEyNS4xNjg2MzI0NTM3Njk3MyIgeTI9IjEyNS4xNjg2MzI0NTM3Njk3MyI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iOTYuMzM0NzA2NDg0MDExMDYiIHkyPSI5Ni4zMzQ3MDY0ODQwMTEwNiI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9Ijk2LjMzNDcwNjQ4NDAxMTA2IiB5Mj0iOTYuMzM0NzA2NDg0MDExMDYiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjY4LjM2MTYyNDU0MDA3ODAzIiB5Mj0iNjguMzYxNjI0NTQwMDc4MDMiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI2OC4zNjE2MjQ1NDAwNzgwMyIgeTI9IjY4LjM2MTYyNDU0MDA3ODAzIj48L2xpbmU+PC9nPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSI0MS4xOTk0NzE4MTY5OTMyMjQiIHkyPSI0MS4xOTk0NzE4MTY5OTMyMjQiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSI0MS4xOTk0NzE4MTY5OTMyMjQiIHkyPSI0MS4xOTk0NzE4MTY5OTMyMjQiPjwvbGluZT48L2c+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjIwMCIgeTI9IjIwMCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDgiIHgyPSI0OCIgeTE9IjI0IiB5Mj0iMjAwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI2Mi43NDk5OTk5OTk5OTk4NyIgeDI9IjYyLjc0OTk5OTk5OTk5OTg3IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIxMTEuOTE2NjY2NjY2NjY2NTciIHgyPSIxMTEuOTE2NjY2NjY2NjY2NTciIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjE2MS4wODMzMzMzMzMzMzMyNiIgeDI9IjE2MS4wODMzMzMzMzMzMzMyNiIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMjEwLjI0OTk5OTk5OTk5OTk0IiB4Mj0iMjEwLjI0OTk5OTk5OTk5OTk0IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIyNTkuNDE2NjY2NjY2NjY2NjMiIHgyPSIyNTkuNDE2NjY2NjY2NjY2NjMiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48cGF0aCBjbGFzcz0ic3AtZ2FwIiBkPSJNNjIuNywzMi42TDY4LjAsMzUuNUw3My4zLDM4LjRMNzguNiw0MS4zTDgzLjksNDQuMkw4OS4xLDQ3LjFMOTQuNCw1MC4wTDk5LjcsNTIuOUwxMDUuMCw1NS44TDExMC4zLDU4LjdMMTE1LjYsNjEuNkwxMjAuOSw2NC41TDEyNi4xLDY3LjRMMTMxLjQsNzAuM0wxMzYuNyw3My4yTDE0Mi4wLDc2LjFMMTQ3LjMsNzkuMEwxNTIuNiw4MS45TDE1Ny45LDg0LjhMMTYzLjIsODcuN0wxNjguNCw5MC41TDE3My43LDkzLjRMMTc5LjAsOTYuM0wxODQuMyw5OS4yTDE4OS42LDEwMi4xTDE5NC45LDEwNS4wTDIwMC4yLDEwNy45TDIwNS40LDExMC44TDIxMC43LDExMy43TDIxNi4wLDExNi42TDIyMS4zLDExOS41TDIyNi42LDEyMi40TDIzMS45LDEyNS4zTDIzNy4yLDEyOC4yTDI0Mi40LDEzMS4xTDI0Ny43LDEzNC4wTDI1My4wLDEzNi45TDI1OC4zLDEzOS44TDI2My42LDE0Mi43TDI2OC45LDE0NS42TDI3NC4yLDE0OC41TDI3NC4yLDE4OS43TDI2OC45LDE4Ni44TDI2My42LDE4My45TDI1OC4zLDE4MS4wTDI1My4wLDE3OC4xTDI0Ny43LDE3NS4yTDI0Mi40LDE3Mi4zTDIzNy4yLDE2OS40TDIzMS45LDE2Ni41TDIyNi42LDE2My42TDIyMS4zLDE2MC43TDIxNi4wLDE1Ny44TDIxMC43LDE1NC45TDIwNS40LDE1Mi4wTDIwMC4yLDE0OS4xTDE5NC45LDE0Ni4zTDE4OS42LDE0My40TDE4NC4zLDE0MC41TDE3OS4wLDEzNy42TDE3My43LDEzNC43TDE2OC40LDEzMS44TDE2My4yLDEyOC45TDE1Ny45LDEyNi4wTDE1Mi42LDEyMy4xTDE0Ny4zLDEyMC4yTDE0Mi4wLDExNy4zTDEzNi43LDExNC40TDEzMS40LDExMS41TDEyNi4xLDEwOC42TDEyMC45LDEwNS43TDExNS42LDEwMi44TDExMC4zLDk5LjlMMTA1LjAsOTcuMEw5OS43LDk0LjFMOTQuNCw5MS4yTDg5LjEsODguM0w4My45LDg1LjRMNzguNiw4Mi41TDczLjMsNzkuN0w2OC4wLDc2LjhMNjIuNyw3My45WiIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImRuYXRmIiBkPSJNNjIuNywzMi42TDY4LjAsMzUuNUw3My4zLDM4LjRMNzguNiw0MS4zTDgzLjksNDQuMkw4OS4xLDQ3LjFMOTQuNCw1MC4wTDk5LjcsNTIuOUwxMDUuMCw1NS44TDExMC4zLDU4LjdMMTE1LjYsNjEuNkwxMjAuOSw2NC41TDEyNi4xLDY3LjRMMTMxLjQsNzAuM0wxMzYuNyw3My4yTDE0Mi4wLDc2LjFMMTQ3LjMsNzkuMEwxNTIuNiw4MS45TDE1Ny45LDg0LjhMMTYzLjIsODcuN0wxNjguNCw5MC41TDE3My43LDkzLjRMMTc5LjAsOTYuM0wxODQuMyw5OS4yTDE4OS42LDEwMi4xTDE5NC45LDEwNS4wTDIwMC4yLDEwNy45TDIwNS40LDExMC44TDIxMC43LDExMy43TDIxNi4wLDExNi42TDIyMS4zLDExOS41TDIyNi42LDEyMi40TDIzMS45LDEyNS4zTDIzNy4yLDEyOC4yTDI0Mi40LDEzMS4xTDI0Ny43LDEzNC4wTDI1My4wLDEzNi45TDI1OC4zLDEzOS44TDI2My42LDE0Mi43TDI2OC45LDE0NS42TDI3NC4yLDE0OC41IiAvPjxwYXRoIGNsYXNzPSJzcC1maXQiIGRhdGEtdG9uZT0iaG5ldCIgZD0iTTYyLjcsNzMuOUw2OC4wLDc2LjhMNzMuMyw3OS42TDc4LjYsODIuNUw4My44LDg1LjRMODkuMSw4OC4zTDk0LjQsOTEuMkw5OS43LDk0LjFMMTA1LjAsOTcuMEwxMTAuMyw5OS45TDExNS42LDEwMi44TDEyMC45LDEwNS43TDEyNi4xLDEwOC42TDEzMS40LDExMS41TDEzNi43LDExNC40TDE0Mi4wLDExNy4zTDE0Ny4zLDEyMC4yTDE1Mi42LDEyMy4xTDE1Ny45LDEyNi4wTDE2My4xLDEyOC45TDE2OC40LDEzMS44TDE3My43LDEzNC43TDE3OS4wLDEzNy42TDE4NC4zLDE0MC41TDE4OS42LDE0My40TDE5NC45LDE0Ni4yTDIwMC4yLDE0OS4xTDIwNS40LDE1Mi4wTDIxMC43LDE1NC45TDIxNi4wLDE1Ny44TDIyMS4zLDE2MC43TDIyNi42LDE2My42TDIzMS45LDE2Ni41TDIzNy4yLDE2OS40TDI0Mi40LDE3Mi4zTDI0Ny43LDE3NS4yTDI1My4wLDE3OC4xTDI1OC4zLDE4MS4wTDI2My42LDE4My45TDI2OC45LDE4Ni44TDI3NC4yLDE4OS43IiAvPjxwYXRoIGNsYXNzPSJzcC1hcnJvdyIgZD0iTTExNi40LDEwMC45SDE4Ny4xTTE4Mi42LDk3LjlMMTg3LjEsMTAwLjlMMTgyLjYsMTAzLjkiIC8+PHBhdGggY2xhc3M9InNwLWRvdCIgZGF0YS10b25lPSJkbmF0ZiIgZD0iTTU5LjIsMzYuMGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTA4LjQsNTcuMmEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTU3LjUsODUuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjA2LjcsMTEzLjdhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTI1NS45LDE0Mi40YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48cGF0aCBjbGFzcz0ic3AtZG90IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik01OS4yLDcxLjlhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTEwOC40LDEwMC45YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xNTcuNSwxMzEuMGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjA2LjcsMTU0LjJhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTI1NS45LDE4My4yYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48L3N2Zz4=" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:21.64%;top:86.25%">10<sup>18.5</sup></span><span class="sp-xl" style="left:38.59%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:55.55%;top:86.25%">10<sup>19.5</sup></span><span class="sp-xl" style="left:72.50%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:89.45%;top:86.25%">10<sup>20.5</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:77.35%">1.50</span><span class="sp-yl" style="left:16.55%;top:64.55%">1.55</span><span class="sp-yl" style="left:16.55%;top:52.15%">1.60</span><span class="sp-yl" style="left:16.55%;top:40.14%">1.65</span><span class="sp-yl" style="left:16.55%;top:28.48%">1.70</span><span class="sp-yl" style="left:16.55%;top:17.17%">1.75</span><span class="sp-ml" style="left:65.91%;top:41.20%">5.83×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
<div class="sp-panel">
<div class="pr-[2.07%] pl-[16.55%] text-center">
<div class="sp-mult font-display text-5xl leading-none font-medium tracking-tight">
7.06×
</div>
<div class="mt-1.5 font-mono text-[11px] leading-4 tracking-wider text-muted-foreground uppercase">
gtdb_test
</div>
</div>
<div class="relative sp-zoomable -mt-3.5">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjkwIDI0MCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJndGRiX3Rlc3QgdnMuIGNvbXB1dGUgZm9yIFRyYW5zZm9ybWVyIGFuZCBILU5ldDsgVHJhbnNmb3JtZXIgbmVlZHMgNy4wNsOXIHRoZSBjb21wdXRlIG9mIHRoZSBILU5ldCBmb3IgZXF1YWwgbG9zcy4iIGNsYXNzPSJibG9jayBoLWF1dG8gdy1mdWxsIG92ZXJmbG93LXZpc2libGUiPjxnPjxsaW5lIGNsYXNzPSJzcC1ncmlkIiB4MT0iNDgiIHgyPSIyODQiIHkxPSIxODYuNjE4NTk1MTQwOTIwNzIiIHkyPSIxODYuNjE4NTk1MTQwOTIwNzIiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ0IiB4Mj0iNDgiIHkxPSIxODYuNjE4NTk1MTQwOTIwNzIiIHkyPSIxODYuNjE4NTk1MTQwOTIwNzIiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjEzNi45NTkxNzQ5ODQzMjU3OCIgeTI9IjEzNi45NTkxNzQ5ODQzMjU3OCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjEzNi45NTkxNzQ5ODQzMjU3OCIgeTI9IjEzNi45NTkxNzQ5ODQzMjU3OCI+PC9saW5lPjwvZz48Zz48bGluZSBjbGFzcz0ic3AtZ3JpZCIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iOTAuNTA1ODg5NzYyNTAyNzgiIHkyPSI5MC41MDU4ODk3NjI1MDI3OCI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjkwLjUwNTg4OTc2MjUwMjc4IiB5Mj0iOTAuNTA1ODg5NzYyNTAyNzgiPjwvbGluZT48L2c+PGc+PGxpbmUgY2xhc3M9InNwLWdyaWQiIHgxPSI0OCIgeDI9IjI4NCIgeTE9IjQ2Ljg2OTczNTc0MDYxMzYzNSIgeTI9IjQ2Ljg2OTczNTc0MDYxMzYzNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iNDQiIHgyPSI0OCIgeTE9IjQ2Ljg2OTczNTc0MDYxMzYzNSIgeTI9IjQ2Ljg2OTczNTc0MDYxMzYzNSI+PC9saW5lPjwvZz48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjQ4IiB4Mj0iMjg0IiB5MT0iMjAwIiB5Mj0iMjAwIj48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSI0OCIgeDI9IjQ4IiB5MT0iMjQiIHkyPSIyMDAiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjYyLjc0OTk5OTk5OTk5OTg3IiB4Mj0iNjIuNzQ5OTk5OTk5OTk5ODciIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjExMS45MTY2NjY2NjY2NjY1NyIgeDI9IjExMS45MTY2NjY2NjY2NjY1NyIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxsaW5lIGNsYXNzPSJzcC1heGlzIiB4MT0iMTYxLjA4MzMzMzMzMzMzMzI2IiB4Mj0iMTYxLjA4MzMzMzMzMzMzMzI2IiB5MT0iMjAwIiB5Mj0iMjA1Ij48L2xpbmU+PGxpbmUgY2xhc3M9InNwLWF4aXMiIHgxPSIyMTAuMjQ5OTk5OTk5OTk5OTQiIHgyPSIyMTAuMjQ5OTk5OTk5OTk5OTQiIHkxPSIyMDAiIHkyPSIyMDUiPjwvbGluZT48bGluZSBjbGFzcz0ic3AtYXhpcyIgeDE9IjI1OS40MTY2NjY2NjY2NjY2MyIgeDI9IjI1OS40MTY2NjY2NjY2NjY2MyIgeTE9IjIwMCIgeTI9IjIwNSI+PC9saW5lPjxwYXRoIGNsYXNzPSJzcC1nYXAiIGQ9Ik02Mi43LDMyLjRMNjguMCwzNS43TDczLjMsMzkuMEw3OC42LDQyLjJMODMuOSw0NS41TDg5LjEsNDguN0w5NC40LDUxLjlMOTkuNyw1NS4xTDEwNS4wLDU4LjNMMTEwLjMsNjEuNEwxMTUuNiw2NC41TDEyMC45LDY3LjdMMTI2LjEsNzAuOEwxMzEuNCw3My44TDEzNi43LDc2LjlMMTQyLjAsNzkuOUwxNDcuMyw4My4wTDE1Mi42LDg2LjBMMTU3LjksODkuMEwxNjMuMiw5MS45TDE2OC40LDk0LjlMMTczLjcsOTcuOEwxNzkuMCwxMDAuOEwxODQuMywxMDMuN0wxODkuNiwxMDYuNUwxOTQuOSwxMDkuNEwyMDAuMiwxMTIuM0wyMDUuNCwxMTUuMUwyMTAuNywxMTcuOUwyMTYuMCwxMjAuN0wyMjEuMywxMjMuNUwyMjYuNiwxMjYuM0wyMzEuOSwxMjkuMEwyMzcuMiwxMzEuN0wyNDIuNCwxMzQuNEwyNDcuNywxMzcuMUwyNTMuMCwxMzkuOEwyNTguMywxNDIuNUwyNjMuNiwxNDUuMUwyNjguOSwxNDcuOEwyNzQuMiwxNTAuNEwyNzQuMiwxODkuNEwyNjguOSwxODcuMEwyNjMuNiwxODQuN0wyNTguMywxODIuM0wyNTMuMCwxNzkuOUwyNDcuNywxNzcuNUwyNDIuNCwxNzUuMEwyMzcuMiwxNzIuNkwyMzEuOSwxNzAuMUwyMjYuNiwxNjcuNkwyMjEuMywxNjUuMUwyMTYuMCwxNjIuNkwyMTAuNywxNjAuMUwyMDUuNCwxNTcuNkwyMDAuMiwxNTUuMEwxOTQuOSwxNTIuNEwxODkuNiwxNDkuOEwxODQuMywxNDcuMkwxNzkuMCwxNDQuNkwxNzMuNywxNDEuOUwxNjguNCwxMzkuMkwxNjMuMiwxMzYuNkwxNTcuOSwxMzMuOUwxNTIuNiwxMzEuMUwxNDcuMywxMjguNEwxNDIuMCwxMjUuN0wxMzYuNywxMjIuOUwxMzEuNCwxMjAuMUwxMjYuMSwxMTcuM0wxMjAuOSwxMTQuNUwxMTUuNiwxMTEuN0wxMTAuMywxMDguOEwxMDUuMCwxMDUuOUw5OS43LDEwMy4wTDk0LjQsMTAwLjFMODkuMSw5Ny4yTDgzLjksOTQuM0w3OC42LDkxLjNMNzMuMyw4OC4zTDY4LjAsODUuM0w2Mi43LDgyLjNaIiAvPjxwYXRoIGNsYXNzPSJzcC1maXQiIGRhdGEtdG9uZT0iZG5hdGYiIGQ9Ik02Mi43LDMyLjRMNjguMCwzNS43TDczLjMsMzkuMEw3OC42LDQyLjJMODMuOSw0NS41TDg5LjEsNDguN0w5NC40LDUxLjlMOTkuNyw1NS4xTDEwNS4wLDU4LjNMMTEwLjMsNjEuNEwxMTUuNiw2NC41TDEyMC45LDY3LjdMMTI2LjEsNzAuOEwxMzEuNCw3My44TDEzNi43LDc2LjlMMTQyLjAsNzkuOUwxNDcuMyw4My4wTDE1Mi42LDg2LjBMMTU3LjksODkuMEwxNjMuMiw5MS45TDE2OC40LDk0LjlMMTczLjcsOTcuOEwxNzkuMCwxMDAuOEwxODQuMywxMDMuN0wxODkuNiwxMDYuNUwxOTQuOSwxMDkuNEwyMDAuMiwxMTIuM0wyMDUuNCwxMTUuMUwyMTAuNywxMTcuOUwyMTYuMCwxMjAuN0wyMjEuMywxMjMuNUwyMjYuNiwxMjYuM0wyMzEuOSwxMjkuMEwyMzcuMiwxMzEuN0wyNDIuNCwxMzQuNEwyNDcuNywxMzcuMUwyNTMuMCwxMzkuOEwyNTguMywxNDIuNUwyNjMuNiwxNDUuMUwyNjguOSwxNDcuOEwyNzQuMiwxNTAuNCIgLz48cGF0aCBjbGFzcz0ic3AtZml0IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik02Mi43LDgyLjNMNjguMCw4NS4zTDczLjMsODguM0w3OC42LDkxLjNMODMuOCw5NC4zTDg5LjEsOTcuMkw5NC40LDEwMC4xTDk5LjcsMTAzLjBMMTA1LjAsMTA1LjlMMTEwLjMsMTA4LjhMMTE1LjYsMTExLjZMMTIwLjksMTE0LjVMMTI2LjEsMTE3LjNMMTMxLjQsMTIwLjFMMTM2LjcsMTIyLjlMMTQyLjAsMTI1LjdMMTQ3LjMsMTI4LjRMMTUyLjYsMTMxLjFMMTU3LjksMTMzLjlMMTYzLjEsMTM2LjZMMTY4LjQsMTM5LjJMMTczLjcsMTQxLjlMMTc5LjAsMTQ0LjZMMTg0LjMsMTQ3LjJMMTg5LjYsMTQ5LjhMMTk0LjksMTUyLjRMMjAwLjIsMTU1LjBMMjA1LjQsMTU3LjZMMjEwLjcsMTYwLjFMMjE2LjAsMTYyLjZMMjIxLjMsMTY1LjFMMjI2LjYsMTY3LjZMMjMxLjksMTcwLjFMMjM3LjIsMTcyLjZMMjQyLjQsMTc1LjBMMjQ3LjcsMTc3LjVMMjUzLjAsMTc5LjlMMjU4LjMsMTgyLjNMMjYzLjYsMTg0LjdMMjY4LjksMTg3LjBMMjc0LjIsMTg5LjQiIC8+PHBhdGggY2xhc3M9InNwLWFycm93IiBkPSJNMTE2LjQsMTExLjFIMTk1LjNNMTkwLjgsMTA4LjFMMTk1LjMsMTExLjFMMTkwLjgsMTE0LjEiIC8+PHBhdGggY2xhc3M9InNwLWRvdCIgZGF0YS10b25lPSJkbmF0ZiIgZD0iTTU5LjIsMzIuM2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTA4LjQsNjEuM2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMTU3LjUsOTEuOGEzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjA2LjcsMTE3LjdhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTI1NS45LDE0Mi44YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48cGF0aCBjbGFzcz0ic3AtZG90IiBkYXRhLXRvbmU9ImhuZXQiIGQ9Ik01OS4yLDgxLjhhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTEwOC40LDExMS4xYTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsME0xNTcuNSwxMzQuN2EzLjUsMy41IDAgMSwwIDcsMGEzLjUsMy41IDAgMSwwIC03LDBNMjA2LjcsMTU5LjdhMy41LDMuNSAwIDEsMCA3LDBhMy41LDMuNSAwIDEsMCAtNywwTTI1NS45LDE4My42YTMuNSwzLjUgMCAxLDAgNywwYTMuNSwzLjUgMCAxLDAgLTcsMCIgLz48L3N2Zz4=" class="block h-auto w-full overflow-visible" />
<div class="pointer-events-none absolute inset-0" aria-hidden="true">
<span class="sp-xl" style="left:21.64%;top:86.25%">10<sup>18.5</sup></span><span class="sp-xl" style="left:38.59%;top:86.25%">10<sup>19</sup></span><span class="sp-xl" style="left:55.55%;top:86.25%">10<sup>19.5</sup></span><span class="sp-xl" style="left:72.50%;top:86.25%">10<sup>20</sup></span><span class="sp-xl" style="left:89.45%;top:86.25%">10<sup>20.5</sup></span><span class="sp-xt" style="left:57.24%;top:92.08%">Compute (FLOPs)</span><span class="sp-yt" style="left:3.10%;top:46.67%">Loss (BPB)</span><span class="sp-yl" style="left:16.55%;top:77.76%">1.4</span><span class="sp-yl" style="left:16.55%;top:57.07%">1.5</span><span class="sp-yl" style="left:16.55%;top:37.71%">1.6</span><span class="sp-yl" style="left:16.55%;top:19.53%">1.7</span><span class="sp-ml" style="left:68.73%;top:45.45%">7.06×</span>
</div>
<div class="pointer-events-none absolute inset-0">

</div>
</div>
</div>
</div>
</div>
<div class="mt-6 flex flex-wrap justify-center gap-6 text-sm text-foreground">
<span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="hnet" aria-hidden="true"></span>H-Net</span><span class="inline-flex items-center gap-2"><span class="sp-swatch" data-tone="dnatf" aria-hidden="true"></span>Transformer</span>
</div>
<strong>Figure 13.</strong> Compute-optimal scaling of Transformers and H-Nets on DNA, from <span>10<sup>18.5</sup></span> to <span>10<sup>20.5</sup></span> FLOPs.
</div>
</figure>

</div>

#### Qualitative analysis in DNA: Biology’s context-dependent atomics

H-Net was trained only on the next-letter prediction task for prokaryote (bacterial and archaeal) genomes, so the adherence of H-Net’s token segmentation to biology’s natural structure in the human genome is purely emergent behavior. Here we display some of these examples:

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose dnaf-fig scroll-mt-6" data-dna-examples="true">
<div class="hnet-frame">
<div class="hnet-fig-body">
<div class="flex min-w-0 flex-col text-sm text-foreground">
<div class="mb-5 flex justify-center">
<div class="dnaf-seg" role="tablist" aria-label="DNA visualizations">
Examples
Learning dynamics
</div>
</div>
<div id="dnaf_r50R_0_-panel-examples" class="flex min-w-0 flex-col gap-3.5" role="tabpanel" aria-labelledby="dnaf_r50R_0_-tab-examples">
<div class="flex flex-wrap items-end justify-center gap-x-4 gap-y-3">
<div class="flex min-w-0 max-w-115 flex-[2_1_260px] flex-col gap-1.5">
Example
<div class="group/native-select relative has-[select:disabled]:opacity-50 w-full" data-slot="native-select-wrapper" data-size="default">
1. A whole human histone gene (H2BC17): coding and non-coding regions2. Human zeta-globin (HBZ): an exon between two introns3. Human mitochondrial ATP8 and ATP6: switching reading frame4. Human tRNA gene for alanine (tRNA-Ala-AGC-11-1): a different atomic unit5. Chromosome 12 telomere: information-sparse repeats<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBwb2ludGVyLWV2ZW50cy1ub25lIGFic29sdXRlIHRvcC0xLzIgcmlnaHQtMi41IHNpemUtNCAtdHJhbnNsYXRlLXktMS8yIHRleHQtbXV0ZWQtZm9yZWdyb3VuZCBzZWxlY3Qtbm9uZSIgYXJpYS1oaWRkZW49InRydWUiIGRhdGEtc2xvdD0ibmF0aXZlLXNlbGVjdC1pY29uIj48cGF0aCBkPSJtNiA5IDYgNiA2LTYiIC8+PC9zdmc+" class="lucide lucide-chevron-down pointer-events-none absolute top-1/2 right-2.5 size-4 -translate-y-1/2 text-muted-foreground select-none" />
</div>
</div>
<div class="flex flex-col gap-1.5">
<span class="font-mono text-[11px] leading-[14px] tracking-[0.04em] uppercase text-muted-foreground">1 of 5</span>
<div class="flex gap-2">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tbGVmdCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im0xNSAxOC02LTYgNi02IiAvPjwvc3ZnPg==" class="lucide lucide-chevron-left" />
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tcmlnaHQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtOSAxOCA2LTYtNi02IiAvPjwvc3ZnPg==" class="lucide lucide-chevron-right" />
</div>
</div>
</div>
<section class="flex min-w-0 flex-col rounded-lg border border-border bg-card" aria-label="H-Net chunks on A whole human histone gene (H2BC17): coding and non-coding regions">
<div class="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border px-3.5 py-2.5">
<span class="inline-flex items-center gap-2 font-medium"><span class="dnaf-sw dnaf-sw-band size-3.5" aria-hidden="true"></span>H-Net chunks</span><span class="text-[13px] text-muted-foreground">Human chromosome 6, histone gene H2BC17 · never seen in training</span>
</div>
<div class="dnaf-body relative overflow-auto outline-none focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-focus" role="application" tabindex="0" aria-label="H-Net chunks on A whole human histone gene (H2BC17): coding and non-coding regions. Arrow keys step through the letters and show each letter&#39;s chunk; Escape clears." style="padding:14px 14px 6px">

</div>
<div class="flex flex-wrap justify-between gap-x-4 gap-y-1.5 border-t border-border px-3.5 py-2 text-[13px] leading-[18px] text-muted-foreground tabular-nums">
<div class="flex flex-wrap items-center gap-x-3.5 gap-y-1">
<span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>one chunk per band</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>1st letter of a codon</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>2nd letter of a codon</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>3rd letter of a codon</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>start / stop codon</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>promoter</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>hairpin</span><span class="inline-flex items-center gap-1.5 whitespace-nowrap"><em></em>end of the RNA</span>
</div>
<span>86 chunks in 680 letters · 7.9 letters each</span>
</div>
</section>
</div>
</div>
</div>
<strong>Figure 14a.</strong> A whole human histone gene (H2BC17): coding and non-coding regions. <span>Histones are the proteins that DNA wraps around. This example window runs from the gene's promoter (non-coding region), through its 126 codons (coding), and to the hairpin at which the RNA terminates (non-coding region). Within the coding region, the unit is the codon. H-Net learns chunks that start on codon borders and almost all run one to three codons long </span>
[1B]
<span>. The non-coding DNA on either side (the promoter region before and the termination signal after) has far less structure and is not read in threes. There the H-Net draws chunks that are long and less structured </span>
[1A]
<span> </span>
[1C]
<span>.</span>
</div>
</figure>

</div>

<span class="flex-1">Quick primer on Biology/DNA</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgdGV4dC1tdXRlZC1mb3JlZ3JvdW5kIHRyYW5zaXRpb24tdHJhbnNmb3JtIGdyb3VwLW9wZW46cm90YXRlLTE4MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />

<div class="disclosure-body px-4 pb-4">

DNA and genes. DNA is a string of four letters: A, C, G, and T. A gene is the stretch of DNA responsible for producing an RNA sequence, which is usually translated into a protein. Only its coding region actually spells out the protein, while the DNA around it is far less constrained and more information-sparse: the promoter region before it, the signal that ends the RNA after it. They control when and how the protein is made, not what it is. Additionally, in human genes, introns, non-coding regions that sit in the middle of the coding region, are spliced out and also do not contribute to the protein sequence.

Codons and the reading frame. The coding region is read three letters at a time, from a start codon (usually ATG) to a stop codon (TAA, TAG, or TGA). Each three-letter codon names one amino acid in a protein sequence. Where reading starts sets the reading frame: shift it by one letter and every codon downstream changes.

</div>

Some notable learned behaviors:

- Inside a gene, the H-Net router settles on a different atomic unit depending on what it is reading; we see biologically aligned treatments of:
  - Example 1
    coding region vs. non-coding regions
  - Example 2
    exons vs. introns
- Example 3
  Robustness: H-Net’s learned codon grid isn’t fixed; where two coding regions overlap and the second is offset, H-Net’s boundaries adapt quickly
- Example 4
  In a transfer RNA (tRNA) gene, the natural unit shrinks to a single letter. H-Net boundaries learn to adhere to this new natural unit
- Example 5
  Large sections of repeats in DNA are typically information-sparse, so in a repeat, the natural biological unit grows to the whole repeat

Learning dynamics Interestingly, as one may expect, a lot of these biologically adherent behaviors aren’t learned until late into training, as shown through the learning trajectory animation. The late onset of these behaviors highlights the nontriviality of the “tokenization task” in the DNA domain, and supports the thesis that **hand-crafted tokenization schemes would be even more difficult and less effective in multimodal domains than in language**.

### Vision

Hierarchical networks are naturally defined for one-dimensional sequential data, where chunking and segmentation are intuitive. Extending them to higher-dimensional modalities, however, presents a significant technical challenge – and simultaneously a great opportunity, as vision is a domain naturally suited to hierarchies. In ongoing research, we’ve developed new techniques to apply H-Nets to N-dimensional data such as images and videos. When integrated into a pixel-space diffusion model, H-Nets not only improve generation quality, but also uncover unsupervised semantic concepts directly from raw data – mirroring the emergent behaviors [we saw with language](#part-3-qualitative-analysis-of-learned-behaviors).

In more detail, we take a standard pixel-space flow-matching baseline [JiT](https://arxiv.org/abs/2511.13720), and replace its backbone with a multi-dimensional H-Net. Just as with 1D H-Nets, the model learns both where to chunk and how much to compress. This allows it to dynamically reallocate compute across three axes: *spatially* (focusing on detailed regions over simple ones), *integration time* (varying effort by denoising step), and *samples* (allocating more compute on complex images). Consequently, the model consolidates homogeneous or low-information areas and focuses on salient details, and discovers semantic segmentations of the image completely without supervision. A final interesting detail is that unlike existing token-merging methods that rely on the similarity of contiguous patches, our 2D H-Net doesn’t enforce local grouping. Because of this, the model often appears to infer underlying 3D structure from flat 2D projections. For instance, it routinely groups disjointed background regions into a single coherent chunk, even when they are separated in the image by occluding foreground objects.

<div class="article-wide-figure" wide-figure="">

<figure class="not-prose vch-fig">
<div class="hnet-frame">
<div class="hnet-fig-head">
<div class="hnet-fig-head-row">
<div class="hnet-fig-title">
Learned chunks on images
</div>
<div class="hnet-fig-tag">
Held-out images
</div>
</div>
</div>
<div class="hnet-fig-body flex flex-col gap-3.5">
<div class="vch-row">
<div class="flex min-w-0 flex-col gap-2">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0icmVkc2hhbmssIHNwbGl0IGludG8gMTc3IGxlYXJuZWQgY2h1bmtzIiB0YWJpbmRleD0iMCIgY2xhc3M9InZjaC1zdmcgdmNoLXNvZnQiPjxpbWFnZSBocmVmPSIvX2FzdHJvL3JlZHNoYW5rLkRfS2FkZHlyLndlYnAiIHg9IjAiIHk9IjAiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSI+PC9pbWFnZT48cGF0aCBjbGFzcz0idmNoLWcwIiBkPSJNMjEgM2gxdjFoLTF6TTI0IDNoMXYxaC0xek0yMCA0aDF2MWgtMXpNMjUgNGgxdjFoLTF6TTE5IDVoMXYxaC0xek0yMiA1aDF2MWgtMXpNMjQgNWgxdjFoLTF6TTE3IDZoMnYxaC0yek0yMSA2aDF2MWgtMXpNMTUgN2gxdjFoLTF6TTIwIDdoMXYxaC0xek0yNCA3aDJ2MWgtMnpNMjcgN2gxdjFoLTF6TTE0IDhoMXYxaC0xek0yMSA4aDF2MWgtMXpNMjkgOGgxdjFoLTF6TTExIDloM3YxaC0zek0xNiA5aDJ2MWgtMnpNMTkgOWgxdjFoLTF6TTIyIDloMXYxaC0xek04IDEwaDF2MWgtMXpNMTAgMTBoMnYxaC0yek0yMSAxMGgxdjFoLTF6TTI0IDEwaDF2MWgtMXpNNyAxMWgxdjFoLTF6TTE4IDExaDF2MWgtMXpNMTQgMTJoMnYxaC0yek0yMCAxMmgxdjFoLTF6TTIyIDEyaDF2MWgtMXpNMjYgMTJoMXYxaC0xek0yIDEzaDJ2MWgtMnpNNiAxM2gxdjFoLTF6TTE0IDEzaDF2MWgtMXpNMTYgMTNoMXYxaC0xek0xOSAxM2gxdjFoLTF6TTQgMTRoMXYxaC0xek04IDE0aDJ2MWgtMnpNMTEgMTRoM3YxaC0zek0xNyAxNGgxdjFoLTF6TTIxIDE0aDF2MWgtMXpNMTggMTVoMXYxaC0xek0yMCAxNWgxdjFoLTF6TTMxIDE1aDF2MWgtMXpNMTIgMTZoMXYxaC0xek0xNSAxNmgydjFoLTJ6TTE5IDE2aDF2MWgtMXpNMjQgMTZoMXYxaC0xek0yNiAxNmgxdjFoLTF6TTMxIDE2aDF2MWgtMXpNMTQgMTdoMXYxaC0xek0xNyAxN2gxdjFoLTF6TTIwIDE3aDF2MWgtMXpNMTIgMThoMnYxaC0yek0xNSAxOGgxdjFoLTF6TTE3IDE4aDV2MWgtNXpNMjMgMThoMXYxaC0xek0yNSAxOGgzdjFoLTN6TTI5IDE4aDF2MWgtMXpNMzEgMThoMXYxaC0xek0xMiAxOWgxdjFoLTF6TTE0IDE5aDF2MWgtMXpNMTYgMTloNXYxaC01ek0yNyAxOWgydjFoLTJ6TTMwIDE5aDJ2MWgtMnpNMTAgMjBoMXYxaC0xek0xMiAyMGgxdjFoLTF6TTE2IDIwaDd2MWgtN3pNMjcgMjBoNXYxaC01ek05IDIxaDR2MWgtNHpNMTQgMjFoMXYxaC0xek0xNiAyMWgxMXYxaC0xMXpNMjggMjFoNHYxaC00ek01IDIyaDl2MWgtOXpNMTYgMjJoMTZ2MWgtMTZ6TTIgMjNoMnYxaC0yek01IDIzaDl2MWgtOXpNMTYgMjNoMTV2MWgtMTV6TTAgMjRoMTR2MWgtMTR6TTE2IDI0aDEwdjFoLTEwek0wIDI1aDE0djFoLTE0ek0xNiAyNWg2djFoLTZ6TTAgMjZoMTR2MWgtMTR6TTAgMjdoMTF2MWgtMTF6TTE1IDI3aDF2MWgtMXpNMCAyOGg2djFoLTZ6TTE3IDI4aDF2MWgtMXpNMCAyOWgzdjFoLTN6TTE5IDI5aDF2MWgtMXoiIC8+PHBhdGggY2xhc3M9InZjaC1nMSIgZD0iTTAgMmgxdjFoLTF6TTUgMmgxdjFoLTF6TTAgM2gxMHYxaC0xMHpNMTIgM2gxdjFoLTF6TTIzIDNoMXYxaC0xek0wIDRoMTV2MWgtMTV6TTIxIDRoMXYxaC0xek0wIDVoMTd2MWgtMTd6TTIwIDVoMXYxaC0xek0yMyA1aDF2MWgtMXpNMjUgNWgxdjFoLTF6TTAgNmgxN3YxaC0xN3pNMjIgNmgxdjFoLTF6TTI2IDZoMXYxaC0xek0wIDdoMTR2MWgtMTR6TTE4IDdoMnYxaC0yek0yMSA3aDF2MWgtMXpNMjggN2gxdjFoLTF6TTAgOGgxMnYxaC0xMnpNMjIgOGgxdjFoLTF6TTAgOWgxMHYxaC0xMHpNMjAgOWgxdjFoLTF6TTI0IDloMXYxaC0xek0wIDEwaDh2MWgtOHpNMTMgMTBoMnYxaC0yek0xNiAxMGgydjFoLTJ6TTE5IDEwaDF2MWgtMXpNMjIgMTBoMXYxaC0xek0wIDExaDd2MWgtN3pNMTUgMTFoM3YxaC0zek0yMCAxMWgxdjFoLTF6TTIzIDExaDF2MWgtMXpNMCAxMmgzdjFoLTN6TTExIDEyaDN2MWgtM3pNMTggMTJoMXYxaC0xek0yMSAxMmgxdjFoLTF6TTQgMTNoMnYxaC0yek05IDEzaDJ2MWgtMnpNMTIgMTNoMnYxaC0yek0xNSAxM2gxdjFoLTF6TTE3IDEzaDF2MWgtMXpNMCAxNGgxdjFoLTF6TTMgMTRoMXYxaC0xek0xNCAxNGgxdjFoLTF6TTE5IDE0aDF2MWgtMXpNMjYgMTRoMXYxaC0xek0wIDE1aDN2MWgtM3pNNiAxNWgydjFoLTJ6TTEwIDE1aDF2MWgtMXpNMTIgMTVoMXYxaC0xek0xNSAxNWgxdjFoLTF6TTI3IDE1aDF2MWgtMXpNMCAxNmg2djFoLTZ6TTEzIDE2aDJ2MWgtMnpNMTcgMTZoMnYxaC0yek0wIDE3aDEydjFoLTEyek0xNiAxN2gxdjFoLTF6TTIxIDE3aDF2MWgtMXpNMjMgMTdoM3YxaC0zek0zMCAxN2gxdjFoLTF6TTAgMThoMTJ2MWgtMTJ6TTIyIDE4aDF2MWgtMXpNMjQgMThoMXYxaC0xek0zMCAxOGgxdjFoLTF6TTAgMTloMTJ2MWgtMTJ6TTIxIDE5aDZ2MWgtNnpNMCAyMGgxMHYxaC0xMHpNMTEgMjBoMXYxaC0xek0xNCAyMGgxdjFoLTF6TTIzIDIwaDJ2MWgtMnpNMCAyMWg5djFoLTl6TTEzIDIxaDF2MWgtMXpNMTUgMjFoMXYxaC0xek0wIDIyaDV2MWgtNXpNMTQgMjJoMXYxaC0xek0wIDIzaDJ2MWgtMnpNNCAyM2gxdjFoLTF6TTE1IDI0aDF2MWgtMXpNMjkgMjRoMXYxaC0xek0xNCAyNWgxdjFoLTF6TTI0IDI2aDF2MWgtMXpNMTQgMjdoMXYxaC0xek0xNyAyN2gydjFoLTJ6TTIwIDI3aDJ2MWgtMnpNMjQgMjdoMXYxaC0xek0yNiAyN2gxdjFoLTF6TTEwIDI4aDR2MWgtNHpNMTkgMjhoMXYxaC0xek02IDI5aDEydjFoLTEyek0yMiAyOWgxdjFoLTF6TTI5IDI5aDF2MWgtMXpNMSAzMGgxMHYxaC0xMHpNMTQgMzBoNnYxaC02ek0yNiAzMGgxdjFoLTF6TTMwIDMwaDF2MWgtMXpNMCAzMWgxOXYxaC0xOXpNMjAgMzFoMXYxaC0xek0yMiAzMWg0djFoLTR6IiAvPjxwYXRoIGNsYXNzPSJ2Y2gtZzIiIGQ9Ik0yMiAzaDF2MWgtMXpNMjMgNGgxdjFoLTF6TTIxIDVoMXYxaC0xek0xOSA2aDF2MWgtMXpNMjMgNmgxdjFoLTF6TTI1IDZoMXYxaC0xek0yNyA2aDF2MWgtMXpNMTQgN2gxdjFoLTF6TTE2IDdoMnYxaC0yek0yMiA3aDF2MWgtMXpNMjkgN2gydjFoLTJ6TTEyIDhoMnYxaC0yek0xNSA4aDJ2MWgtMnpNMTggOGgydjFoLTJ6TTIzIDhoMXYxaC0xek0yNSA4aDR2MWgtNHpNMzAgOGgxdjFoLTF6TTEwIDloMXYxaC0xek0yNSA5aDJ2MWgtMnpNMjggOWgydjFoLTJ6TTE4IDEwaDF2MWgtMXpNMjAgMTBoMXYxaC0xek0yMyAxMGgxdjFoLTF6TTI1IDEwaDN2MWgtM3pNMzAgMTBoMXYxaC0xek04IDExaDN2MWgtM3pNMTIgMTFoMnYxaC0yek0xOSAxMWgxdjFoLTF6TTIxIDExaDF2MWgtMXpNMjQgMTFoNXYxaC01ek0zIDEyaDJ2MWgtMnpNNiAxMmg1djFoLTV6TTE2IDEyaDF2MWgtMXpNMjMgMTJoM3YxaC0zek0xIDEzaDF2MWgtMXpNNyAxM2gydjFoLTJ6TTExIDEzaDF2MWgtMXpNMTggMTNoMXYxaC0xek0yMSAxM2gxdjFoLTF6TTIzIDEzaDJ2MWgtMnpNNyAxNGgxdjFoLTF6TTEwIDE0aDF2MWgtMXpNMTUgMTRoMXYxaC0xek0yMCAxNGgxdjFoLTF6TTIyIDE0aDN2MWgtM3pNMyAxNWgzdjFoLTN6TTExIDE1aDF2MWgtMXpNMTMgMTVoMXYxaC0xek0xNiAxNWgxdjFoLTF6TTE5IDE1aDF2MWgtMXpNMjEgMTVoNHYxaC00ek0yNiAxNWgxdjFoLTF6TTMwIDE1aDF2MWgtMXpNNiAxNmg0djFoLTR6TTIwIDE2aDR2MWgtNHpNMjcgMTZoMXYxaC0xek0xMiAxN2gydjFoLTJ6TTE4IDE3aDJ2MWgtMnpNMjIgMTdoMXYxaC0xek0yNyAxN2gydjFoLTJ6TTE2IDE4aDF2MWgtMXpNMjggMThoMXYxaC0xek0yOSAxOWgxdjFoLTF6TTEzIDIwaDF2MWgtMXpNMTUgMjBoMXYxaC0xek0yNiAyMGgxdjFoLTF6TTI3IDIxaDF2MWgtMXpNMTUgMjNoMXYxaC0xek0xNCAyNGgxdjFoLTF6TTI2IDI0aDJ2MWgtMnpNMjIgMjVoMnYxaC0yek0xNSAyNmgxdjFoLTF6TTE3IDI2aDJ2MWgtMnpNMTEgMjdoM3YxaC0zek02IDI4aDR2MWgtNHpNMTUgMjhoMnYxaC0yek0xOCAyOGgxdjFoLTF6TTMgMjloM3YxaC0zek0zMCAyOWgxdjFoLTF6TTAgMzBoMXYxaC0xek0xMSAzMGgydjFoLTJ6IiAvPjxwYXRoIGNsYXNzPSJ2Y2gtZzMiIGQ9Ik0wIDBoMzJ2MWgtMzJ6TTAgMWgzMnYxaC0zMnpNMSAyaDR2MWgtNHpNNiAyaDI2djFoLTI2ek0xMCAzaDJ2MWgtMnpNMTMgM2g4djFoLTh6TTI1IDNoN3YxaC03ek0xNSA0aDV2MWgtNXpNMjIgNGgxdjFoLTF6TTI0IDRoMXYxaC0xek0yNiA0aDZ2MWgtNnpNMTcgNWgydjFoLTJ6TTI2IDVoNnYxaC02ek0yMCA2aDF2MWgtMXpNMjQgNmgxdjFoLTF6TTI4IDZoNHYxaC00ek0yMyA3aDF2MWgtMXpNMjYgN2gxdjFoLTF6TTMxIDdoMXYxaC0xek0xNyA4aDF2MWgtMXpNMjAgOGgxdjFoLTF6TTI0IDhoMXYxaC0xek0zMSA4aDF2MWgtMXpNMTQgOWgydjFoLTJ6TTE4IDloMXYxaC0xek0yMSA5aDF2MWgtMXpNMjMgOWgxdjFoLTF6TTI3IDloMXYxaC0xek0zMCA5aDJ2MWgtMnpNOSAxMGgxdjFoLTF6TTEyIDEwaDF2MWgtMXpNMTUgMTBoMXYxaC0xek0yOCAxMGgydjFoLTJ6TTMxIDEwaDF2MWgtMXpNMTEgMTFoMXYxaC0xek0xNCAxMWgxdjFoLTF6TTIyIDExaDF2MWgtMXpNMjkgMTFoM3YxaC0zek01IDEyaDF2MWgtMXpNMTcgMTJoMXYxaC0xek0xOSAxMmgxdjFoLTF6TTI3IDEyaDV2MWgtNXpNMCAxM2gxdjFoLTF6TTIwIDEzaDF2MWgtMXpNMjIgMTNoMXYxaC0xek0yNSAxM2g3djFoLTd6TTEgMTRoMnYxaC0yek01IDE0aDJ2MWgtMnpNMTYgMTRoMXYxaC0xek0xOCAxNGgxdjFoLTF6TTI1IDE0aDF2MWgtMXpNMjcgMTRoNXYxaC01ek04IDE1aDJ2MWgtMnpNMTQgMTVoMXYxaC0xek0xNyAxNWgxdjFoLTF6TTI1IDE1aDF2MWgtMXpNMjggMTVoMnYxaC0yek0xMCAxNmgydjFoLTJ6TTI1IDE2aDF2MWgtMXpNMjggMTZoM3YxaC0zek0xNSAxN2gxdjFoLTF6TTI2IDE3aDF2MWgtMXpNMjkgMTdoMXYxaC0xek0zMSAxN2gxdjFoLTF6TTE0IDE4aDF2MWgtMXpNMTMgMTloMXYxaC0xek0xNSAxOWgxdjFoLTF6TTI1IDIwaDF2MWgtMXpNMTUgMjJoMXYxaC0xek0xNCAyM2gxdjFoLTF6TTMxIDIzaDF2MWgtMXpNMjggMjRoMXYxaC0xek0zMCAyNGgydjFoLTJ6TTE1IDI1aDF2MWgtMXpNMjQgMjVoOHYxaC04ek0xNCAyNmgxdjFoLTF6TTE2IDI2aDF2MWgtMXpNMTkgMjZoNXYxaC01ek0yNSAyNmg3djFoLTd6TTE2IDI3aDF2MWgtMXpNMTkgMjdoMXYxaC0xek0yMiAyN2gydjFoLTJ6TTI1IDI3aDF2MWgtMXpNMjcgMjdoNXYxaC01ek0xNCAyOGgxdjFoLTF6TTIwIDI4aDEydjFoLTEyek0xOCAyOWgxdjFoLTF6TTIwIDI5aDJ2MWgtMnpNMjMgMjloNnYxaC02ek0zMSAyOWgxdjFoLTF6TTEzIDMwaDF2MWgtMXpNMjAgMzBoNnYxaC02ek0yNyAzMGgzdjFoLTN6TTMxIDMwaDF2MWgtMXpNMTkgMzFoMXYxaC0xek0yMSAzMWgxdjFoLTF6TTI2IDMxaDZ2MWgtNnoiIC8+PHBhdGggY2xhc3M9InZjaC1lZGdlIiBkPSJNMSAydjFNMSAxM3YyTTEgMzB2MU0yIDEzdjFNMiAyM3YxTTMgMTJ2MU0zIDE0djJNMyAyOXYxTTQgMTN2Mk00IDIzdjFNNSAydjFNNSAxMnYxTTUgMTR2MU01IDIydjJNNiAydjFNNiAxMnYyTTYgMTV2Mk02IDI4djJNNyAxMXYxTTcgMTN2Mk04IDEwdjJNOCAxNHYyTTkgMTB2MU05IDEzdjFNOSAyMXYxTTEwIDN2MU0xMCA5djJNMTAgMTR2M00xMCAyMHYxTTEwIDI4djFNMTEgOXYxTTExIDExdjVNMTEgMjB2MU0xMSAyN3YxTTExIDMwdjFNMTIgM3YxTTEyIDh2MU0xMiAxMHYyTTEyIDEzdjFNMTIgMTV2Nk0xMyAzdjFNMTMgMTB2MU0xMyAxNXYyTTEzIDE5djNNMTMgMzB2MU0xNCA3djNNMTQgMTF2NU0xNCAxN3YxMk0xNCAzMHYxTTE1IDR2MU0xNSA3djJNMTUgMTB2Mk0xNSAxM3YxNk0xNiA3djFNMTYgOXYyTTE2IDEydjRNMTYgMTd2MTFNMTcgNXYyTTE3IDh2MU0xNyAxMnY3TTE3IDI2djNNMTggN3Y5TTE4IDE3djFNMTggMjh2Mk0xOSA1djJNMTkgOXY4TTE5IDI2djRNMTkgMzF2MU0yMCA0djE0TTIwIDI3djVNMjEgM3YxM00yMSAxN3YxTTIxIDE5djFNMjEgMzF2MU0yMiAzdjEyTTIyIDE3djJNMjIgMjV2MU0yMiAyN3YxTTIyIDI5djFNMjIgMzF2MU0yMyAzdjExTTIzIDE3djJNMjMgMjB2MU0yMyAyOXYxTTI0IDN2OU0yNCAxNnYxTTI0IDE4djFNMjQgMjV2M00yNSAzdjRNMjUgOHYzTTI1IDEzdjRNMjUgMTh2MU0yNSAyMHYxTTI1IDI2djJNMjYgNHY0TTI2IDEydjFNMjYgMTR2NE0yNiAyMHYxTTI2IDI0djFNMjYgMjd2MU0yNiAzMHYyTTI3IDZ2Mk0yNyA5djFNMjcgMTJ2MU0yNyAxNHY0TTI3IDE5djNNMjcgMjd2MU0yNyAzMHYxTTI4IDZ2Mk0yOCA5djJNMjggMTV2Mk0yOCAxOHYxTTI4IDIxdjFNMjggMjR2MU0yOSA3djJNMjkgMTF2MU0yOSAxN3YzTTI5IDI0djFNMjkgMjl2MU0zMCA4djNNMzAgMTV2MU0zMCAxN3YzTTMwIDI0djFNMzAgMjl2Mk0zMSA3djJNMzEgMTB2MU0zMSAxNXY0TTMxIDIzdjFNMzEgMjl2Mk0wIDJoMU01IDJoMU0xIDNoNE02IDNoNE0xMiAzaDFNMjEgM2g0TTEwIDRoMk0xMyA0aDJNMjAgNGg2TTE1IDVoMk0xOSA1aDdNMTcgNmgxMU0xNCA3aDE3TTEyIDhoNE0xNyA4aDEzTTEwIDloMTVNMjcgOWgxTTI5IDloMk04IDEwaDNNMTIgMTBoM00xNiAxMGg5TTI3IDEwaDRNNyAxMWg5TTE4IDExaDdNMjggMTFoMU0zMCAxMWgxTTMgMTJoNU0xMSAxMmgxM00yNiAxMmgzTTAgMTNoN005IDEzaDNNMTUgMTNoOE0yNSAxM2gyTTAgMTRoN004IDE0aDE1TTI2IDE0aDFNMSAxNWgyMU0yNiAxNWgyTTMwIDE1aDJNMyAxNmgxOE0yNCAxNmgxTTI2IDE2aDJNMzAgMTZoMU02IDE3aDE2TTIzIDE3aDRNMjggMTdoMU0zMCAxN2gyTTEyIDE4aDVNMTggMThoMk0yMSAxOGgzTTI1IDE4aDNNMjkgMThoMU0zMSAxOGgxTTEzIDE5aDRNMjEgMTloMU0yMyAxOWgxTTI1IDE5aDJNMjggMTloM00xMCAyMGgxTTEzIDIwaDNNMjEgMjBoMk0yNSAyMGgyTTI5IDIwaDFNOSAyMWgxTTExIDIxaDFNMTMgMjFoM00yMyAyMWg1TTUgMjJoNE0xMyAyMmgzTTI3IDIyaDFNMiAyM2gyTTE0IDIzaDJNMzEgMjNoMU0wIDI0aDJNNCAyNGgxTTE0IDI0aDJNMjYgMjRoNU0xNCAyNWgyTTIyIDI1aDZNMjkgMjVoMU0xNCAyNmgxMU0xMSAyN2g1TTE3IDI3aDJNMjAgMjdoMk0yNiAyN2gxTTYgMjhoMTZNMjQgMjhoMU0yNiAyOGgxTTMgMjloN00xNCAyOWg2TTIyIDI5aDFNMjkgMjloMk0wIDMwaDZNMTEgMzBoM00xOCAzMGgyTTIyIDMwaDFNMjYgMzBoMU0yOSAzMGgyTTAgMzFoMU0xMSAzMWgzTTE5IDMxaDJNMjIgMzFoNU0zMCAzMWgxIiAvPjxwYXRoIGNsYXNzPSJ2Y2gtaGwiIGQgLz48cGF0aCBjbGFzcz0idmNoLWhsLWVkZ2UiIGQgLz48L3N2Zz4=" class="vch-svg vch-soft" /><span class="vch-up">redshank</span>
</div>
<div class="flex min-w-0 flex-col gap-2">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0icmVkc2hhbmssIHNwbGl0IGludG8gMTc3IGxlYXJuZWQgY2h1bmtzIiB0YWJpbmRleD0iMCIgY2xhc3M9InZjaC1zdmcgdmNoLW1hcCI+PHJlY3QgY2xhc3M9InZjaC1tYXAtYmciIHg9IjAiIHk9IjAiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgLz48cGF0aCBjbGFzcz0idmNoLWcwIiBkPSJNMjEgM2gxdjFoLTF6TTI0IDNoMXYxaC0xek0yMCA0aDF2MWgtMXpNMjUgNGgxdjFoLTF6TTE5IDVoMXYxaC0xek0yMiA1aDF2MWgtMXpNMjQgNWgxdjFoLTF6TTE3IDZoMnYxaC0yek0yMSA2aDF2MWgtMXpNMTUgN2gxdjFoLTF6TTIwIDdoMXYxaC0xek0yNCA3aDJ2MWgtMnpNMjcgN2gxdjFoLTF6TTE0IDhoMXYxaC0xek0yMSA4aDF2MWgtMXpNMjkgOGgxdjFoLTF6TTExIDloM3YxaC0zek0xNiA5aDJ2MWgtMnpNMTkgOWgxdjFoLTF6TTIyIDloMXYxaC0xek04IDEwaDF2MWgtMXpNMTAgMTBoMnYxaC0yek0yMSAxMGgxdjFoLTF6TTI0IDEwaDF2MWgtMXpNNyAxMWgxdjFoLTF6TTE4IDExaDF2MWgtMXpNMTQgMTJoMnYxaC0yek0yMCAxMmgxdjFoLTF6TTIyIDEyaDF2MWgtMXpNMjYgMTJoMXYxaC0xek0yIDEzaDJ2MWgtMnpNNiAxM2gxdjFoLTF6TTE0IDEzaDF2MWgtMXpNMTYgMTNoMXYxaC0xek0xOSAxM2gxdjFoLTF6TTQgMTRoMXYxaC0xek04IDE0aDJ2MWgtMnpNMTEgMTRoM3YxaC0zek0xNyAxNGgxdjFoLTF6TTIxIDE0aDF2MWgtMXpNMTggMTVoMXYxaC0xek0yMCAxNWgxdjFoLTF6TTMxIDE1aDF2MWgtMXpNMTIgMTZoMXYxaC0xek0xNSAxNmgydjFoLTJ6TTE5IDE2aDF2MWgtMXpNMjQgMTZoMXYxaC0xek0yNiAxNmgxdjFoLTF6TTMxIDE2aDF2MWgtMXpNMTQgMTdoMXYxaC0xek0xNyAxN2gxdjFoLTF6TTIwIDE3aDF2MWgtMXpNMTIgMThoMnYxaC0yek0xNSAxOGgxdjFoLTF6TTE3IDE4aDV2MWgtNXpNMjMgMThoMXYxaC0xek0yNSAxOGgzdjFoLTN6TTI5IDE4aDF2MWgtMXpNMzEgMThoMXYxaC0xek0xMiAxOWgxdjFoLTF6TTE0IDE5aDF2MWgtMXpNMTYgMTloNXYxaC01ek0yNyAxOWgydjFoLTJ6TTMwIDE5aDJ2MWgtMnpNMTAgMjBoMXYxaC0xek0xMiAyMGgxdjFoLTF6TTE2IDIwaDd2MWgtN3pNMjcgMjBoNXYxaC01ek05IDIxaDR2MWgtNHpNMTQgMjFoMXYxaC0xek0xNiAyMWgxMXYxaC0xMXpNMjggMjFoNHYxaC00ek01IDIyaDl2MWgtOXpNMTYgMjJoMTZ2MWgtMTZ6TTIgMjNoMnYxaC0yek01IDIzaDl2MWgtOXpNMTYgMjNoMTV2MWgtMTV6TTAgMjRoMTR2MWgtMTR6TTE2IDI0aDEwdjFoLTEwek0wIDI1aDE0djFoLTE0ek0xNiAyNWg2djFoLTZ6TTAgMjZoMTR2MWgtMTR6TTAgMjdoMTF2MWgtMTF6TTE1IDI3aDF2MWgtMXpNMCAyOGg2djFoLTZ6TTE3IDI4aDF2MWgtMXpNMCAyOWgzdjFoLTN6TTE5IDI5aDF2MWgtMXoiIC8+PHBhdGggY2xhc3M9InZjaC1nMSIgZD0iTTAgMmgxdjFoLTF6TTUgMmgxdjFoLTF6TTAgM2gxMHYxaC0xMHpNMTIgM2gxdjFoLTF6TTIzIDNoMXYxaC0xek0wIDRoMTV2MWgtMTV6TTIxIDRoMXYxaC0xek0wIDVoMTd2MWgtMTd6TTIwIDVoMXYxaC0xek0yMyA1aDF2MWgtMXpNMjUgNWgxdjFoLTF6TTAgNmgxN3YxaC0xN3pNMjIgNmgxdjFoLTF6TTI2IDZoMXYxaC0xek0wIDdoMTR2MWgtMTR6TTE4IDdoMnYxaC0yek0yMSA3aDF2MWgtMXpNMjggN2gxdjFoLTF6TTAgOGgxMnYxaC0xMnpNMjIgOGgxdjFoLTF6TTAgOWgxMHYxaC0xMHpNMjAgOWgxdjFoLTF6TTI0IDloMXYxaC0xek0wIDEwaDh2MWgtOHpNMTMgMTBoMnYxaC0yek0xNiAxMGgydjFoLTJ6TTE5IDEwaDF2MWgtMXpNMjIgMTBoMXYxaC0xek0wIDExaDd2MWgtN3pNMTUgMTFoM3YxaC0zek0yMCAxMWgxdjFoLTF6TTIzIDExaDF2MWgtMXpNMCAxMmgzdjFoLTN6TTExIDEyaDN2MWgtM3pNMTggMTJoMXYxaC0xek0yMSAxMmgxdjFoLTF6TTQgMTNoMnYxaC0yek05IDEzaDJ2MWgtMnpNMTIgMTNoMnYxaC0yek0xNSAxM2gxdjFoLTF6TTE3IDEzaDF2MWgtMXpNMCAxNGgxdjFoLTF6TTMgMTRoMXYxaC0xek0xNCAxNGgxdjFoLTF6TTE5IDE0aDF2MWgtMXpNMjYgMTRoMXYxaC0xek0wIDE1aDN2MWgtM3pNNiAxNWgydjFoLTJ6TTEwIDE1aDF2MWgtMXpNMTIgMTVoMXYxaC0xek0xNSAxNWgxdjFoLTF6TTI3IDE1aDF2MWgtMXpNMCAxNmg2djFoLTZ6TTEzIDE2aDJ2MWgtMnpNMTcgMTZoMnYxaC0yek0wIDE3aDEydjFoLTEyek0xNiAxN2gxdjFoLTF6TTIxIDE3aDF2MWgtMXpNMjMgMTdoM3YxaC0zek0zMCAxN2gxdjFoLTF6TTAgMThoMTJ2MWgtMTJ6TTIyIDE4aDF2MWgtMXpNMjQgMThoMXYxaC0xek0zMCAxOGgxdjFoLTF6TTAgMTloMTJ2MWgtMTJ6TTIxIDE5aDZ2MWgtNnpNMCAyMGgxMHYxaC0xMHpNMTEgMjBoMXYxaC0xek0xNCAyMGgxdjFoLTF6TTIzIDIwaDJ2MWgtMnpNMCAyMWg5djFoLTl6TTEzIDIxaDF2MWgtMXpNMTUgMjFoMXYxaC0xek0wIDIyaDV2MWgtNXpNMTQgMjJoMXYxaC0xek0wIDIzaDJ2MWgtMnpNNCAyM2gxdjFoLTF6TTE1IDI0aDF2MWgtMXpNMjkgMjRoMXYxaC0xek0xNCAyNWgxdjFoLTF6TTI0IDI2aDF2MWgtMXpNMTQgMjdoMXYxaC0xek0xNyAyN2gydjFoLTJ6TTIwIDI3aDJ2MWgtMnpNMjQgMjdoMXYxaC0xek0yNiAyN2gxdjFoLTF6TTEwIDI4aDR2MWgtNHpNMTkgMjhoMXYxaC0xek02IDI5aDEydjFoLTEyek0yMiAyOWgxdjFoLTF6TTI5IDI5aDF2MWgtMXpNMSAzMGgxMHYxaC0xMHpNMTQgMzBoNnYxaC02ek0yNiAzMGgxdjFoLTF6TTMwIDMwaDF2MWgtMXpNMCAzMWgxOXYxaC0xOXpNMjAgMzFoMXYxaC0xek0yMiAzMWg0djFoLTR6IiAvPjxwYXRoIGNsYXNzPSJ2Y2gtZzIiIGQ9Ik0yMiAzaDF2MWgtMXpNMjMgNGgxdjFoLTF6TTIxIDVoMXYxaC0xek0xOSA2aDF2MWgtMXpNMjMgNmgxdjFoLTF6TTI1IDZoMXYxaC0xek0yNyA2aDF2MWgtMXpNMTQgN2gxdjFoLTF6TTE2IDdoMnYxaC0yek0yMiA3aDF2MWgtMXpNMjkgN2gydjFoLTJ6TTEyIDhoMnYxaC0yek0xNSA4aDJ2MWgtMnpNMTggOGgydjFoLTJ6TTIzIDhoMXYxaC0xek0yNSA4aDR2MWgtNHpNMzAgOGgxdjFoLTF6TTEwIDloMXYxaC0xek0yNSA5aDJ2MWgtMnpNMjggOWgydjFoLTJ6TTE4IDEwaDF2MWgtMXpNMjAgMTBoMXYxaC0xek0yMyAxMGgxdjFoLTF6TTI1IDEwaDN2MWgtM3pNMzAgMTBoMXYxaC0xek04IDExaDN2MWgtM3pNMTIgMTFoMnYxaC0yek0xOSAxMWgxdjFoLTF6TTIxIDExaDF2MWgtMXpNMjQgMTFoNXYxaC01ek0zIDEyaDJ2MWgtMnpNNiAxMmg1djFoLTV6TTE2IDEyaDF2MWgtMXpNMjMgMTJoM3YxaC0zek0xIDEzaDF2MWgtMXpNNyAxM2gydjFoLTJ6TTExIDEzaDF2MWgtMXpNMTggMTNoMXYxaC0xek0yMSAxM2gxdjFoLTF6TTIzIDEzaDJ2MWgtMnpNNyAxNGgxdjFoLTF6TTEwIDE0aDF2MWgtMXpNMTUgMTRoMXYxaC0xek0yMCAxNGgxdjFoLTF6TTIyIDE0aDN2MWgtM3pNMyAxNWgzdjFoLTN6TTExIDE1aDF2MWgtMXpNMTMgMTVoMXYxaC0xek0xNiAxNWgxdjFoLTF6TTE5IDE1aDF2MWgtMXpNMjEgMTVoNHYxaC00ek0yNiAxNWgxdjFoLTF6TTMwIDE1aDF2MWgtMXpNNiAxNmg0djFoLTR6TTIwIDE2aDR2MWgtNHpNMjcgMTZoMXYxaC0xek0xMiAxN2gydjFoLTJ6TTE4IDE3aDJ2MWgtMnpNMjIgMTdoMXYxaC0xek0yNyAxN2gydjFoLTJ6TTE2IDE4aDF2MWgtMXpNMjggMThoMXYxaC0xek0yOSAxOWgxdjFoLTF6TTEzIDIwaDF2MWgtMXpNMTUgMjBoMXYxaC0xek0yNiAyMGgxdjFoLTF6TTI3IDIxaDF2MWgtMXpNMTUgMjNoMXYxaC0xek0xNCAyNGgxdjFoLTF6TTI2IDI0aDJ2MWgtMnpNMjIgMjVoMnYxaC0yek0xNSAyNmgxdjFoLTF6TTE3IDI2aDJ2MWgtMnpNMTEgMjdoM3YxaC0zek02IDI4aDR2MWgtNHpNMTUgMjhoMnYxaC0yek0xOCAyOGgxdjFoLTF6TTMgMjloM3YxaC0zek0zMCAyOWgxdjFoLTF6TTAgMzBoMXYxaC0xek0xMSAzMGgydjFoLTJ6IiAvPjxwYXRoIGNsYXNzPSJ2Y2gtZzMiIGQ9Ik0wIDBoMzJ2MWgtMzJ6TTAgMWgzMnYxaC0zMnpNMSAyaDR2MWgtNHpNNiAyaDI2djFoLTI2ek0xMCAzaDJ2MWgtMnpNMTMgM2g4djFoLTh6TTI1IDNoN3YxaC03ek0xNSA0aDV2MWgtNXpNMjIgNGgxdjFoLTF6TTI0IDRoMXYxaC0xek0yNiA0aDZ2MWgtNnpNMTcgNWgydjFoLTJ6TTI2IDVoNnYxaC02ek0yMCA2aDF2MWgtMXpNMjQgNmgxdjFoLTF6TTI4IDZoNHYxaC00ek0yMyA3aDF2MWgtMXpNMjYgN2gxdjFoLTF6TTMxIDdoMXYxaC0xek0xNyA4aDF2MWgtMXpNMjAgOGgxdjFoLTF6TTI0IDhoMXYxaC0xek0zMSA4aDF2MWgtMXpNMTQgOWgydjFoLTJ6TTE4IDloMXYxaC0xek0yMSA5aDF2MWgtMXpNMjMgOWgxdjFoLTF6TTI3IDloMXYxaC0xek0zMCA5aDJ2MWgtMnpNOSAxMGgxdjFoLTF6TTEyIDEwaDF2MWgtMXpNMTUgMTBoMXYxaC0xek0yOCAxMGgydjFoLTJ6TTMxIDEwaDF2MWgtMXpNMTEgMTFoMXYxaC0xek0xNCAxMWgxdjFoLTF6TTIyIDExaDF2MWgtMXpNMjkgMTFoM3YxaC0zek01IDEyaDF2MWgtMXpNMTcgMTJoMXYxaC0xek0xOSAxMmgxdjFoLTF6TTI3IDEyaDV2MWgtNXpNMCAxM2gxdjFoLTF6TTIwIDEzaDF2MWgtMXpNMjIgMTNoMXYxaC0xek0yNSAxM2g3djFoLTd6TTEgMTRoMnYxaC0yek01IDE0aDJ2MWgtMnpNMTYgMTRoMXYxaC0xek0xOCAxNGgxdjFoLTF6TTI1IDE0aDF2MWgtMXpNMjcgMTRoNXYxaC01ek04IDE1aDJ2MWgtMnpNMTQgMTVoMXYxaC0xek0xNyAxNWgxdjFoLTF6TTI1IDE1aDF2MWgtMXpNMjggMTVoMnYxaC0yek0xMCAxNmgydjFoLTJ6TTI1IDE2aDF2MWgtMXpNMjggMTZoM3YxaC0zek0xNSAxN2gxdjFoLTF6TTI2IDE3aDF2MWgtMXpNMjkgMTdoMXYxaC0xek0zMSAxN2gxdjFoLTF6TTE0IDE4aDF2MWgtMXpNMTMgMTloMXYxaC0xek0xNSAxOWgxdjFoLTF6TTI1IDIwaDF2MWgtMXpNMTUgMjJoMXYxaC0xek0xNCAyM2gxdjFoLTF6TTMxIDIzaDF2MWgtMXpNMjggMjRoMXYxaC0xek0zMCAyNGgydjFoLTJ6TTE1IDI1aDF2MWgtMXpNMjQgMjVoOHYxaC04ek0xNCAyNmgxdjFoLTF6TTE2IDI2aDF2MWgtMXpNMTkgMjZoNXYxaC01ek0yNSAyNmg3djFoLTd6TTE2IDI3aDF2MWgtMXpNMTkgMjdoMXYxaC0xek0yMiAyN2gydjFoLTJ6TTI1IDI3aDF2MWgtMXpNMjcgMjdoNXYxaC01ek0xNCAyOGgxdjFoLTF6TTIwIDI4aDEydjFoLTEyek0xOCAyOWgxdjFoLTF6TTIwIDI5aDJ2MWgtMnpNMjMgMjloNnYxaC02ek0zMSAyOWgxdjFoLTF6TTEzIDMwaDF2MWgtMXpNMjAgMzBoNnYxaC02ek0yNyAzMGgzdjFoLTN6TTMxIDMwaDF2MWgtMXpNMTkgMzFoMXYxaC0xek0yMSAzMWgxdjFoLTF6TTI2IDMxaDZ2MWgtNnoiIC8+PHBhdGggY2xhc3M9InZjaC1lZGdlIiBkPSJNMSAydjFNMSAxM3YyTTEgMzB2MU0yIDEzdjFNMiAyM3YxTTMgMTJ2MU0zIDE0djJNMyAyOXYxTTQgMTN2Mk00IDIzdjFNNSAydjFNNSAxMnYxTTUgMTR2MU01IDIydjJNNiAydjFNNiAxMnYyTTYgMTV2Mk02IDI4djJNNyAxMXYxTTcgMTN2Mk04IDEwdjJNOCAxNHYyTTkgMTB2MU05IDEzdjFNOSAyMXYxTTEwIDN2MU0xMCA5djJNMTAgMTR2M00xMCAyMHYxTTEwIDI4djFNMTEgOXYxTTExIDExdjVNMTEgMjB2MU0xMSAyN3YxTTExIDMwdjFNMTIgM3YxTTEyIDh2MU0xMiAxMHYyTTEyIDEzdjFNMTIgMTV2Nk0xMyAzdjFNMTMgMTB2MU0xMyAxNXYyTTEzIDE5djNNMTMgMzB2MU0xNCA3djNNMTQgMTF2NU0xNCAxN3YxMk0xNCAzMHYxTTE1IDR2MU0xNSA3djJNMTUgMTB2Mk0xNSAxM3YxNk0xNiA3djFNMTYgOXYyTTE2IDEydjRNMTYgMTd2MTFNMTcgNXYyTTE3IDh2MU0xNyAxMnY3TTE3IDI2djNNMTggN3Y5TTE4IDE3djFNMTggMjh2Mk0xOSA1djJNMTkgOXY4TTE5IDI2djRNMTkgMzF2MU0yMCA0djE0TTIwIDI3djVNMjEgM3YxM00yMSAxN3YxTTIxIDE5djFNMjEgMzF2MU0yMiAzdjEyTTIyIDE3djJNMjIgMjV2MU0yMiAyN3YxTTIyIDI5djFNMjIgMzF2MU0yMyAzdjExTTIzIDE3djJNMjMgMjB2MU0yMyAyOXYxTTI0IDN2OU0yNCAxNnYxTTI0IDE4djFNMjQgMjV2M00yNSAzdjRNMjUgOHYzTTI1IDEzdjRNMjUgMTh2MU0yNSAyMHYxTTI1IDI2djJNMjYgNHY0TTI2IDEydjFNMjYgMTR2NE0yNiAyMHYxTTI2IDI0djFNMjYgMjd2MU0yNiAzMHYyTTI3IDZ2Mk0yNyA5djFNMjcgMTJ2MU0yNyAxNHY0TTI3IDE5djNNMjcgMjd2MU0yNyAzMHYxTTI4IDZ2Mk0yOCA5djJNMjggMTV2Mk0yOCAxOHYxTTI4IDIxdjFNMjggMjR2MU0yOSA3djJNMjkgMTF2MU0yOSAxN3YzTTI5IDI0djFNMjkgMjl2MU0zMCA4djNNMzAgMTV2MU0zMCAxN3YzTTMwIDI0djFNMzAgMjl2Mk0zMSA3djJNMzEgMTB2MU0zMSAxNXY0TTMxIDIzdjFNMzEgMjl2Mk0wIDJoMU01IDJoMU0xIDNoNE02IDNoNE0xMiAzaDFNMjEgM2g0TTEwIDRoMk0xMyA0aDJNMjAgNGg2TTE1IDVoMk0xOSA1aDdNMTcgNmgxMU0xNCA3aDE3TTEyIDhoNE0xNyA4aDEzTTEwIDloMTVNMjcgOWgxTTI5IDloMk04IDEwaDNNMTIgMTBoM00xNiAxMGg5TTI3IDEwaDRNNyAxMWg5TTE4IDExaDdNMjggMTFoMU0zMCAxMWgxTTMgMTJoNU0xMSAxMmgxM00yNiAxMmgzTTAgMTNoN005IDEzaDNNMTUgMTNoOE0yNSAxM2gyTTAgMTRoN004IDE0aDE1TTI2IDE0aDFNMSAxNWgyMU0yNiAxNWgyTTMwIDE1aDJNMyAxNmgxOE0yNCAxNmgxTTI2IDE2aDJNMzAgMTZoMU02IDE3aDE2TTIzIDE3aDRNMjggMTdoMU0zMCAxN2gyTTEyIDE4aDVNMTggMThoMk0yMSAxOGgzTTI1IDE4aDNNMjkgMThoMU0zMSAxOGgxTTEzIDE5aDRNMjEgMTloMU0yMyAxOWgxTTI1IDE5aDJNMjggMTloM00xMCAyMGgxTTEzIDIwaDNNMjEgMjBoMk0yNSAyMGgyTTI5IDIwaDFNOSAyMWgxTTExIDIxaDFNMTMgMjFoM00yMyAyMWg1TTUgMjJoNE0xMyAyMmgzTTI3IDIyaDFNMiAyM2gyTTE0IDIzaDJNMzEgMjNoMU0wIDI0aDJNNCAyNGgxTTE0IDI0aDJNMjYgMjRoNU0xNCAyNWgyTTIyIDI1aDZNMjkgMjVoMU0xNCAyNmgxMU0xMSAyN2g1TTE3IDI3aDJNMjAgMjdoMk0yNiAyN2gxTTYgMjhoMTZNMjQgMjhoMU0yNiAyOGgxTTMgMjloN00xNCAyOWg2TTIyIDI5aDFNMjkgMjloMk0wIDMwaDZNMTEgMzBoM00xOCAzMGgyTTIyIDMwaDFNMjYgMzBoMU0yOSAzMGgyTTAgMzFoMU0xMSAzMWgzTTE5IDMxaDJNMjIgMzFoNU0zMCAzMWgxIiAvPjxjbGlwcGF0aCBpZD0idmNoLXJldmVhbC1fcjU3Ul8wXyI+PHBhdGggZCAvPjwvY2xpcHBhdGg+PGltYWdlIGhyZWY9Ii9fYXN0cm8vcmVkc2hhbmsuRF9LYWRkeXIud2VicCIgeD0iMCIgeT0iMCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBwcmVzZXJ2ZWFzcGVjdHJhdGlvPSJub25lIiBjbGlwLXBhdGg9InVybCgjdmNoLXJldmVhbC1fcjU3Ul8wXykiPjwvaW1hZ2U+PHBhdGggY2xhc3M9InZjaC1oYWxvIiBkIC8+PHBhdGggY2xhc3M9InZjaC1obC1lZGdlIiBkIC8+PC9zdmc+" class="vch-svg vch-map" /><span class="vch-cnt">177 chunks</span>
</div>
</div>
<div class="mt-3.5 flex flex-wrap justify-center gap-2" role="group" aria-label="Choose an image">
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9yZWRzaGFuay5EX0thZGR5ci53ZWJwIiB4PSIwIiB5PSIwIiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHByZXNlcnZlYXNwZWN0cmF0aW89Im5vbmUiPjwvaW1hZ2U+PC9zdmc+" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9zcGFjZS1zaHV0dGxlLkJLdlI3NG9nLndlYnAiIHg9IjAiIHk9IjAiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSI+PC9pbWFnZT48L3N2Zz4=" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9yb3R0d2VpbGVyLkRrZ3dncEZkLndlYnAiIHg9IjAiIHk9IjAiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSI+PC9pbWFnZT48L3N2Zz4=" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9odW1taW5nYmlyZC5DS2phOGYxSS53ZWJwIiB4PSIwIiB5PSIwIiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHByZXNlcnZlYXNwZWN0cmF0aW89Im5vbmUiPjwvaW1hZ2U+PC9zdmc+" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9yb2NrLXB5dGhvbi5EMVBxS0hiZy53ZWJwIiB4PSIwIiB5PSIwIiB3aWR0aD0iMzIiIGhlaWdodD0iMzIiIHByZXNlcnZlYXNwZWN0cmF0aW89Im5vbmUiPjwvaW1hZ2U+PC9zdmc+" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby90cmVlLWZyb2cuQmxVeUg3SXkud2VicCIgeD0iMCIgeT0iMCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBwcmVzZXJ2ZWFzcGVjdHJhdGlvPSJub25lIj48L2ltYWdlPjwvc3ZnPg==" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9tYXJtb3QuN281Q1JSTEkud2VicCIgeD0iMCIgeT0iMCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBwcmVzZXJ2ZWFzcGVjdHJhdGlvPSJub25lIj48L2ltYWdlPjwvc3ZnPg==" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9qZWVwLkJPNjNxblFWLndlYnAiIHg9IjAiIHk9IjAiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgcHJlc2VydmVhc3BlY3RyYXRpbz0ibm9uZSI+PC9pbWFnZT48L3N2Zz4=" />
<img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMzIgMzIiIGFyaWEtaGlkZGVuPSJ0cnVlIj48aW1hZ2UgaHJlZj0iL19hc3Ryby9tYXJhY2EuQjZERVdCai0ud2VicCIgeD0iMCIgeT0iMCIgd2lkdGg9IjMyIiBoZWlnaHQ9IjMyIiBwcmVzZXJ2ZWFzcGVjdHJhdGlvPSJub25lIj48L2ltYWdlPjwvc3ZnPg==" />
</div>
</div>
<strong>Figure 15.</strong> Learned chunks from our multi-dimensional H-Net. Results are shown on noised images at t=0.7 (where t=0 is pure noise and t=1 is a clean image). Chunks need not be spatially contiguous or homogeneous at the pixel level.
</div>
</figure>

</div>

## Next: Post II

In the [next post](/blog/from-tokens-to-bytes-part-2), we dig into the compute efficiency results in much more detail. We study **loss-to-loss** scaling laws and find empirical evidence that H-Net’s improved performance really does come from its ability to learn from raw bytes end-to-end.

## Citation

Please cite this work as:

``` astro-code
Cartesia Research, "From Tokens to Bytes: Scaling Hierarchical Networks", Cartesia Blog, October 2026.
```

Or use the BibTeX citation:

``` astro-code
@article{cartesia2026hnet,
  author  = {{Cartesia Research}},
  title   = {From Tokens to Bytes: Scaling Hierarchical Networks},
  journal = {Cartesia Blog},
  year    = {2026},
  month   = {October},
  note    = {https://www.cartesia.ai/blog/from-tokens-to-bytes-part-1}
}
```

<div class="section footnotes" footnotes="">

## Footnotes

1.  <div id="user-content-fn-1">

    Since our focus is tokenization, other improvements (gated attention, MoE, hybrid state space model/linear attention layers) are orthogonal, and internally we’ve found that H-Nets synergize with them. <a href="#user-content-fnref-1" class="data-footnote-backref" data-footnote-backref="" aria-label="Back to reference 1">↩︎</a>

    </div>

2.  <div id="user-content-fn-2">

    This shares some similarities with BPE as well, which also implicitly looks ahead into the future. <a href="#user-content-fnref-2" class="data-footnote-backref" data-footnote-backref="" aria-label="Back to reference 2">↩︎</a>

    </div>

</div>

</div>

</div>

</div>

</div>

<div class="shrink-0 data-horizontal:h-px data-horizontal:w-full data-vertical:w-px data-vertical:self-stretch col-[full] h-px bg-border" orientation="horizontal" role="separator" aria-orientation="horizontal" data-slot="separator">

</div>

</div>

</div>
