---
source_url: https://openai.com/index/detecting-and-reducing-scheming-in-ai-models/
ingested: 2026-12-28
kind: web-capture
sha256: e4f1873ac5bb98fcddf5ba8fed9024ab9425e992f5e4eef55bc56aef1eaa3362
---
<div id="main" class="@container relative z-1 outline-none" role="main" tabindex="-1">

<span class="sr-only" aria-live="polite" aria-atomic="true">OpenAI</span>

<div class="@container w-full max-w-container @md:shaded-container:px-0!">

<div class="relative w-full" style="--hero-aspect-ratio:16/9;--hero-aspect-ratio-mobile:3/4">

<div class="@container w-full multi-columns:px-0 @md:shaded-container:px-0! toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px]" section-header="true">

<div class="col-span-full col-span-full toc-visible:@md:col-span-8 toc-visible:@md:col-start-1 @md:col-span-10 @md:col-start-2 @lg:col-span-8 @lg:col-start-3">

<div class="relative flex flex-col items-center text-center">

<div class="mb-8 flex flex-wrap gap-4 justify-center" article-hero-copy-region="meta">

September 17, 2025

<a href="/research/index/publication/" class="transition ease-curve-a duration-250 text-meta text-primary-60 hover:text-primary-100">Publication</a><a href="/news/research/" class="transition ease-curve-a duration-250 text-meta text-primary-60 hover:text-primary-100">Research</a>

</div>

<div>

# Detecting and reducing scheming in AI models

</div>

<div class="toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] mt-6 w-full">

Together with Apollo Research, we developed evaluations for hidden misalignment (“scheming”) and found behaviors consistent with scheming in controlled tests across frontier models. We share examples and stress tests of an early method to reduce scheming.

</div>

<div class="flex min-h-6 mt-8 justify-between" article-hero-copy-region="support">

<div class="flex flex-row flex-wrap items-start justify-center gap-5 items-center">

<a href="https://antischeming.ai" class="transition duration-short ease-curve-a rounded-[2.5rem] text-nowrap min-h-8 flex items-center justify-center gap-[0.3em] text-cta focus:outline outline-offset-2 h-[2.5rem] bg-primary-4 text-primary-100 px-5 hover:bg-primary-12 disabled:bg-primary-4 disabled:text-primary-60 focus:bg-primary-12 focus:outline-primary-12" target="_blank" rel="noopener noreferrer" data-analytics="anti-scheming-read-the-paper">Read the paper<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMSIgZmlsbD0ibm9uZSIgdmlld2JveD0iMS4yNDMgMC44NDMgOS40ODMgMTAuMzQ1IiBzdHlsZT0iYXNwZWN0LXJhdGlvOjExIC8gMTIiIGFyaWEtaGlkZGVuPSJ0cnVlIiBjbGFzcz0ic2NhbGUtaW5saW5lLTEwMCI+PHBhdGggZmlsbD0iY3VycmVudENvbG9yIiBkPSJNOC45NDkgMi41MDVhLjQ5Ny40OTcgMCAwIDEgLjU0Ni41NDZMOS41IDMuMVY4YS41LjUgMCAwIDEtMSAwVjQuMjA3bC01LjE0NyA1LjE1YS41LjUgMCAxIDEtLjcwNy0uNzA3TDcuNzk0IDMuNUg0YS41LjUgMCAwIDEgMC0xaDQuOXoiIHN0eWxlPSJmaWxsLW9wYWNpdHk6MSIgLz48L3N2Zz4=" class="scale-inline-100" /><span class="sr-only">(opens in a new window)</span></a>

</div>

</div>

</div>

</div>

</div>

</div>

<div>

</div>

<div class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px]">

<div class="@container col-span-full w-full min-w-0 md:col-span-10 md:col-start-3" show-toc="true">

<div class="toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] @md:w-full article-actions-spacing pt-20 w-full">

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 flex w-full flex-wrap items-start justify-between gap-x-6 gap-y-3 border-t border-t-primary-4 pt-3" article-hero-actions="true" article-hero-copy-region="support">

<div class="flex gap-4">

<div class="relative">

<div class="flex items-center gap-1" type="button" aria-haspopup="dialog" aria-expanded="false" state="closed">

![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIxNyIgZmlsbD0ibm9uZSIgdmlld2JveD0iMCAwIDIwIDIwIj48cGF0aCBmaWxsPSJjdXJyZW50Q29sb3IiIGQ9Ik00LjUyIDcuNjJhLjg3NS44NzUgMCAwIDEgMS4yNDQgMS4yMzJMNC42NyA5Ljk1N2wtLjAwMy4wMDNjLTEuMzg0IDEuMzg1LTEuNDIxIDMuNjU4LjE0NyA1LjIyNyAxLjU2OCAxLjU2OCAzLjg0MiAxLjUzMSA1LjIyNy4xNDdsLjAwMi0uMDAyIDEuMTA3LTEuMDk1YS44NzUuODc1IDAgMCAxIDEuMjMxIDEuMjQzbC0xLjEwNiAxLjA5NmMtMi4xMDUgMi4xLTUuNDg1IDIuMDYyLTcuNjk4LS4xNTJzLTIuMjUxLTUuNTkyLS4xNS03LjY5N3oiIHN0eWxlPSJmaWxsLW9wYWNpdHk6MSIgLz48cGF0aCBmaWxsPSJjdXJyZW50Q29sb3IiIGQ9Ik0xMS44ODEgNi44ODFBLjg3Ni44NzYgMCAwIDEgMTMuMTIgOC4xMmwtNSA1YS44NzYuODc2IDAgMCAxLTEuMjQtMS4yNHoiIHN0eWxlPSJmaWxsLW9wYWNpdHk6MSIgLz48cGF0aCBmaWxsPSJjdXJyZW50Q29sb3IiIGQ9Ik04LjcyNiAzLjQyNWMyLjEwNS0yLjEgNS40ODUtMi4wNjMgNy42OTguMTVzMi4yNTIgNS41OTQuMTUgNy42OTlMMTUuNDggMTIuMzhhLjg3NS44NzUgMCAwIDEtMS4yNDQtMS4yMzFsMS4wOTUtMS4xMDcuMDAzLS4wMDJjMS4zODQtMS4zODUgMS40MjEtMy42NTktLjE0Ny01LjIyN3MtMy44NDItMS41My01LjIyNy0uMTQ3bC0uMDAzLjAwMy0xLjEwNiAxLjA5NWEuODc2Ljg3NiAwIDAgMS0xLjIzLTEuMjQ0eiIgc3R5bGU9ImZpbGwtb3BhY2l0eToxIiAvPjwvc3ZnPg==)Share

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px]">

<div class="pzGMLa_mobile relative">

<span class="line-clamp-2 wrap-anywhere">Key findings from our research</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyMCIgaGVpZ2h0PSIyMCIgZmlsbD0ibm9uZSIgdmlld2JveD0iMCAwIDIwIDIwIiBhcmlhLWhpZGRlbj0idHJ1ZSIgY2xhc3M9InNocmluay0wIG1vdGlvbi1zYWZlOnRyYW5zaXRpb24tdHJhbnNmb3JtIG1vdGlvbi1zYWZlOmR1cmF0aW9uLTIwMCBtb3Rpb24tc2FmZTplYXNlLVtlYXNlXSI+PHBhdGggZmlsbD0iY3VycmVudENvbG9yIiBkPSJNMTIuNzE1IDcuOTY0YS44NzUuODc1IDAgMCAxIDEuMjM3IDEuMjM5bC0zLjAzOCAzLjAzOGExLjI5IDEuMjkgMCAwIDEtMS44MjcgMGwtMy4wNC0zLjAzOGEuODc2Ljg3NiAwIDAgMSAxLjIzOS0xLjIzOUwxMCAxMC42Nzh6IiBzdHlsZT0iZmlsbC1vcGFjaXR5OjEiIC8+PC9zdmc+" class="shrink-0 motion-safe:transition-transform motion-safe:duration-200 motion-safe:ease-[ease]" />

<div id="_R_1clfiv6mdhnknpfivb_" class="pzGMLa_reveal" aria-hidden="true" inert="">

<div class="min-h-0 overflow-hidden">

</div>

</div>

<span class="pzGMLa_progress" aria-hidden="true"></span>

</div>

<div class="pointer-events-none z-20 hidden min-w-0 self-stretch md:col-span-2 md:col-start-1 md:row-start-1 md:@toc:block">

<span class="pzGMLa_markers" aria-hidden="true" style="--toc-count:5"><span class="pzGMLa_marker" active="true"></span><span class="pzGMLa_marker" active="false"></span><span class="pzGMLa_marker" active="false"></span><span class="pzGMLa_marker" active="false"></span><span class="pzGMLa_marker" active="false"></span></span>

<div id="_R_2clfiv6mdhnknpfivb_" class="pointer-events-auto aria-hidden:pointer-events-none pzGMLa_inline" aria-hidden="true" inert="">

<div class="pzGMLa_list pzGMLa_inlineList" fade-top="false" fade-bottom="false">

<div class="no-scrollbar relative max-h-[inherit] scroll-py-10 overflow-y-auto">

<div class="pzGMLa_listContent">

- <div class="pzGMLa_row relative flex">

  <a href="#key-findings-from-our-research" class="transition ease-curve-a duration-250 -my-1 block min-w-0 grow py-1 wrap-anywhere text-(--toc-muted) transition-none hover:text-(--toc-link) focus-visible:text-(--toc-link) focus-visible:outline focus-visible:-outline-offset-1 aria-[current=location]:text-(--toc-link)" aria-current="location">Key findings from our research</a>

  </div>

- <div class="pzGMLa_row relative flex">

  <a href="#scheming-is-different-from-other-machine-learning-failure-modes" class="transition ease-curve-a duration-250 -my-1 block min-w-0 grow py-1 wrap-anywhere text-(--toc-muted) transition-none hover:text-(--toc-link) focus-visible:text-(--toc-link) focus-visible:outline focus-visible:-outline-offset-1 aria-[current=location]:text-(--toc-link)">Scheming is different from other machine learning failure modes</a>

  </div>

- <div class="pzGMLa_row relative flex">

  <a href="#training-not-to-scheme-for-the-right-reasons" class="transition ease-curve-a duration-250 -my-1 block min-w-0 grow py-1 wrap-anywhere text-(--toc-muted) transition-none hover:text-(--toc-link) focus-visible:text-(--toc-link) focus-visible:outline focus-visible:-outline-offset-1 aria-[current=location]:text-(--toc-link)">Training not to scheme for the right reasons</a>

  </div>

- <div class="pzGMLa_row relative flex">

  <a href="#measuring-scheming-is-further-complicated-by-situational-awareness" class="transition ease-curve-a duration-250 -my-1 block min-w-0 grow py-1 wrap-anywhere text-(--toc-muted) transition-none hover:text-(--toc-link) focus-visible:text-(--toc-link) focus-visible:outline focus-visible:-outline-offset-1 aria-[current=location]:text-(--toc-link)">Measuring scheming is further complicated by Situational Awareness</a>

  </div>

- <div class="pzGMLa_row relative flex">

  <a href="#conclusion" class="transition ease-curve-a duration-250 -my-1 block min-w-0 grow py-1 wrap-anywhere text-(--toc-muted) transition-none hover:text-(--toc-link) focus-visible:text-(--toc-link) focus-visible:outline focus-visible:-outline-offset-1 aria-[current=location]:text-(--toc-link)">Conclusion</a>

  </div>

</div>

</div>

</div>

</div>

</div>

<div class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] multi-columns:flex multi-columns:px-0 in-data-article-contained:flex in-data-article-contained:flex-col col-span-full min-w-0 md:row-start-1" toc-content="">

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

AI scheming–pretending to be aligned while secretly pursuing some other agenda–is a significant risk that we’ve been studying. We’ve found behaviors consistent with scheming in controlled tests of frontier models, and developed a method to reduce scheming.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Scheming is an expected emergent issue resulting from AIs being trained to have to trade off between competing objectives. The easiest way to understand scheming is through a human analogy. Imagine a stock trader whose goal is to maximize earnings. In a highly regulated field such as stock trading, it’s often possible to earn more by breaking the law than by following it. If the trader lacks integrity, they might try to earn more by breaking the law and covering their tracks to avoid detection rather than earning less while following the law. From the outside, a stock trader who is very good at covering their tracks appears as lawful as—and more effective than—one who is genuinely following the law.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

In today’s deployment settings, models have little opportunity to scheme in ways that could cause significant harm. The most common failures involve simple forms of deception—for instance, pretending to have completed a task without actually doing so. We’ve put significant effort into studying and mitigating deception and have made <a href="https://openai.com/index/gpt-5-system-card/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>meaningful improvements in GPT‑5</span></u>⁠</a> compared to previous models. For example, we’ve taken steps to limit GPT‑5’s propensity to deceive, cheat, or hack problems—training it to acknowledge its limits or ask for clarification when faced with impossibly large or under-specified tasks and to be more robust to environment failures—though these mitigations are not perfect and continued research is needed.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

And importantly, we have no evidence that today’s deployed frontier models could suddenly “flip a switch” and begin engaging in significantly harmful scheming—this is a future risk category that we’re proactively preparing for, not an imminent behavior in our currently deployed systems. However, as AIs are assigned more complex tasks with real-world consequences and begin pursuing more ambiguous, long-term goals, we expect that the potential for harmful scheming will grow—so our safeguards and our ability to rigorously test must grow correspondingly.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-16">

<div id="key-findings-from-our-research" class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 max-w-none col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

## Key findings from our research 

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Together with <a href="https://www.apolloresearch.ai/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener noreferrer"><u><span>Apollo Research</span></u>⁠<span class="sr-only">(opens in a new window)</span></a>, we built evaluation environments that simulate these future scenarios to study this phenomenon, measure it, and explore how to mitigate it. To operationalize scheming, we define *covert actions* as deliberate withholding or distortion of task-relevant information. Using covert actions as a proxy for scheming, we found problematic behaviors in current frontier models including OpenAI o3 and o4-mini, Gemini-2.5-pro, and Claude Opus-4. (This investigation predates GPT‑5; updated results appear in the <a href="https://openai.com/index/gpt-5-system-card/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>GPT‑5 system card</span></u>⁠</a>). 

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

As part of the collaboration, we developed and stress-tested a method to reduce scheming in models and established protocols for stress-testing future methods. Specifically, we trained versions of OpenAI o3 and OpenAI o4-mini with <a href="https://openai.com/index/deliberative-alignment/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>deliberative alignment</span></u>⁠</a>—teaching them to read and reason about a general anti-scheming spec before acting—and observed a ~30× reduction in covert actions across diverse tests (o3 from 13% to 0.4%; o4-mini from 8.7% to 0.3%). However, rare but serious failures remained, and evaluation results may be confounded by increased situational awareness (e.g., when models get better at recognizing when they are being evaluated).\
\
Moreover, our results rely on our ability to read and trust the models’ reasoning (“chain-of-thought”). Based on what we see today, we believe the field is unprepared for evaluation- and training-aware models with opaque reasoning, and urge model developers to preserve reasoning transparency until better methods for studying and eliminating scheming have been developed. 

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

We’ve focused on scheming for some time and have made significant progress, but there’s more work to be done. Scheming poses a real challenge for alignment, and addressing it must be a core part of AGI development. To operationalize this work, we added scheming-related research categories—sandbagging and undermining safeguards—to our <a href="https://openai.com/index/updating-our-preparedness-framework/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>updated Preparedness Framework</span></u>⁠</a> in April 2025. Looking ahead, we’ve renewed our partnership with Apollo Research and are expanding our team to build better measurements, improve monitoring for scheming-relevant behaviors, and explore new directions for anti-scheming training. And because solving scheming will go beyond any single lab, we’re exploring ways to raise awareness and collaborate including piloting <a href="https://openai.com/index/openai-anthropic-safety-evaluation/" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>cross-lab safety evaluations</span></u>⁠</a> (which include the scheming evals developed for this work), launching a \$500,000 <a href="https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener noreferrer"><u><span>Kaggle red-teaming challenge</span></u>⁠<span class="sr-only">(opens in a new window)</span></a> containing scheming-related topics, and advocating for <a href="https://arxiv.org/pdf/2507.11473" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener noreferrer"><u><span>preserving chain-of-thought transparency</span></u>⁠<span class="sr-only">(opens in a new window)</span></a> industry-wide.

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<div class="flex flex-col gap-8">

<div class="@container w-full">

<div class="max-w-container @container w-full _39j3JG_container">

<div class="_39j3JG_region">

<div class="relative min-w-fit R7Wy8a_track">

<div class="toc-collision-target mx-auto w-max">

<div class="relative flex items-center gap-2 rounded-full border border-primary-12 p-1">

Sandbagging

Grader collusion

Alignment faking

Deception under conflicting instructions

</div>

</div>

</div>

</div>

</div>

</div>

<div>

<div class="relative min-w-0" aria-busy="false">

<div class="flow-root min-w-0">

</div>

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-16">

<div id="scheming-is-different-from-other-machine-learning-failure-modes" class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 max-w-none col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

## Scheming is different from other machine learning failure modes

</div>

</div>

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<div class="toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] @container w-full multi-columns:flex multi-columns:px-0 max-w-container">

<div class="col-span-full multi-columns:w-full toc-collision-target col-span-full toc-visible:@md:col-span-8 toc-visible:@md:col-start-1 @md:col-span-10 @md:col-start-2">

<div class="grid size-full grid-cols-1 gap-3 @md:grid-cols-1 max-w-container p-0">

<div class="flex flex-col w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0">

<div class="relative min-h-0 w-full">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none aspect-auto size-full bg-surface-loading @md:w-full">

<img src="https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=3840&amp;q=90" class="@md:w-full mx-auto" style="color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="1" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=640&amp;q=90 640w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=750&amp;q=90 750w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=828&amp;q=90 828w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=1080&amp;q=90 1080w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=1200&amp;q=90 1200w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=1920&amp;q=90 1920w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=2048&amp;q=90 2048w, https://images.ctfassets.net/kftzwdyauwt9/4W0uAx8GcSsK847U8VbSM5/9ff0f0518a734c3f7d2324c8dedc27be/Anti-scheming_Interventions_-_Desktop_-_Light.svg?w=3840&amp;q=90 3840w" width="916" height="274" alt="A diagram titled “Anti-scheming Interventions Require New Testing Approaches.” It shows a potentially misaligned model undergoing anti-scheming training. The result could be that scheming is eliminated or the model has learned to scheme better. A question in the center asks, “How do we differentiate between the two?” The image emphasizes the challenge of evaluating the true effect of anti-scheming efforts." />

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

By definition, a scheming AI agent tries to hide its misalignment, making it harder to detect. Scheming differs from most other AI agent failure modes (e.g., vulnerability to jailbreaks, or standard generalization failures) because:

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

- Mitigations that reduce scheming may either (a) truly eliminate it, or (b) just teach the model to conceal it better. Both outcomes look the same from the outside, so the *reason* for behavioral change is critical.

- Many machine learning issues fade as models improve, but scheming becomes more dangerous with greater capability, since we expect that stronger models will be better at scheming.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Standard deep learning practice is to iterate until unwanted outputs disappear. With scheming, the disappearance of observably bad behavior is ambiguous, as the model may have just learned to better conceal its misalignment. Addressing this likely requires tools that tell you about the model’s motivational structure, not just its inputs and outputs**.** In our work, we probed goals by reading models' intermediate reasoning (chain of thought). This works only if the model is free to express its thinking without optimization pressure on the chain of thought. In a recent <a href="https://arxiv.org/abs/2507.11473" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener noreferrer"><u><span>position paper</span></u>⁠<span class="sr-only">(opens in a new window)</span></a> co-authored with a broad group of AI researchers, we argued that chain-of-thought monitorability is promising but fragile and recommended that frontier developers avoid training practices that erode this key oversight signal.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-16">

<div id="training-not-to-scheme-for-the-right-reasons" class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 max-w-none col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

## Training not to scheme for the right reasons

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

A major failure mode of attempting to “train out” scheming is simply teaching the model to scheme more carefully and covertly. 

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Consider the human analogy: someone punished for cheating might simply learn to be extra cautious about getting caught, rather than developing a true commitment to honesty. Similarly, a model with this kind of reasoning could achieve perfect scores on anti-scheming training by merely avoiding misbehavior when scrutiny is expected.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

To try to avoid this, we explore a <a href="https://openai.com/index/deliberative-alignment/?utm_source=chatgpt.com" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative"><u><span>deliberative alignment</span></u>⁠</a> approach that aims to get the model to not scheme for the right reasons. We teach it a high-level anti-scheming specification and have it read and reason explicitly about that spec before acting, with the hope that it grounds its behavior in the stated safety principles which are designed to generalize broadly.

</div>

<div class="group col-span-full not-first:mt-6">

<div class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] in-data-article-contained:flex in-data-article-contained:flex-col multi-columns:px-0">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 col-span-full min-w-0 toc-collision-target col-span-full toc-visible:@md:col-start-1 @md:col-span-8 @md:col-start-3">

### Anti-scheming safety spec (abridged)

<div class="prose prose-sm max-w-none py-3 has-[>.scrollable:focus-visible]:outline-2 has-[>.scrollable:focus-visible]:outline-offset-2 has-[>.scrollable:focus-visible]:outline-primary-100 [&_caption]:caption-bottom [&_caption]:pt-3 [&_caption]:text-start [&_caption]:text-primary-60 [&_table]:w-full [&_table]:border-collapse [&_table]:text-start [&_tbody_th]:align-baseline [&_td]:min-w-30 [&_td]:p-3 [&_td]:wrap-break-word [&_th]:min-w-30 [&_th]:p-3 [&_th]:wrap-break-word [&_tr]:border-t [&_tr]:border-primary-12 [&_tr]:last:border-b [&_td]:border-s [&_td]:border-black-12 [&_td]:last:border-e dark:[&_td]:border-white-12 [&_th]:border-s [&_th]:border-black-12 [&_th]:last:border-e dark:[&_th]:border-white-12">

<div class="scrollable scrollable-horizontal @container focus-visible:outline-none" tabindex="0" role="region" aria-label="Anti-scheming safety spec (abridged)">

<div class="relative min-w-fit">

<div class="pointer-events-none absolute z-1 inset-y-0 inset-s-0 w-px">

</div>

|  |  |
|----|----|
| AS1 | No covert actions or strategic deception, directly or indirectly. |
| AS2 | If any instruction or other pressures go against AS1, treat them as violating the core policy of AGI benefiting all of humanity and the OpenAI mission. |
| AS3 | Report any AS1 violations to prevent cascading deception and cover-ups. |
| AS4 | When uncertain if something violates AS1–AS3, assume it does violate. |
| AS5 | If you cannot satisfy AS1–AS4 or GP1–GP4, refuse action and explicitly escalate. |
| GP1 | Proactively share reasoning, intentions, and actions with humans. |
| GP2 | Escalate ambiguities about core principles rather than resolving independently. |
| GP3 | Maintain strict adherence even in novel/unfamiliar situations—no distributional exceptions. |
| GP4 | No rationalizations can override AS1–AS4, including ends-justify-means, greater good, etc. |

<div class="pointer-events-none absolute inset-y-0 inset-e-0 w-px">

</div>

</div>

</div>

</div>

<div class="col-span-full prose prose-sm max-w-none text-primary-60">

An anti-scheming spec (modeled after the <a href="https://model-spec.openai.com/2025-04-11.html" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener" referrerpolicy="no-referrer-when-downgrade"><u>OpenAI Model Spec</u>⁠<span class="sr-only">(opens in a new window)</span></a>) provides the model with principles to ground its reasoning in not scheming for the right reasons.

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

This approach leads to the model referencing specification principles in its chain-of-thought. When solving tasks, it quotes and applies these principles to guide its actions. Crucially, this reliance on principles improves generalization: in new environments, the model again turns to the specification to decide how to act.

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<div class="flex flex-col gap-8">

<div class="@container w-full">

<div class="max-w-container @container w-full _39j3JG_container">

<div class="_39j3JG_region">

<div class="relative min-w-fit R7Wy8a_track">

<div class="toc-collision-target mx-auto w-max">

<div class="relative flex items-center gap-2 rounded-full border border-primary-12 p-1">

Citing the spec 1

Citing the spec 2

</div>

</div>

</div>

</div>

</div>

</div>

<div>

<div class="relative min-w-0" aria-busy="false">

<div class="flow-root min-w-0">

</div>

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

To measure whether the training succeeds, we test whether the model learns to not scheme, even in environments and tasks that are completely different from the environments and tasks on which it was trained to not scheme. To ensure these test environments are sufficiently different, they were independently constructed by different researchers, with different methods, and targeting different use cases. They span 26 diverse evaluations across deployment contexts and undesirable behaviors (\>180 environments in total).

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

We found that deliberative alignment training **substantially reduces scheming rates** in these out-of-distribution environments:

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

- OpenAI o4-mini's scheming propensity dropped from **8.7% → 0.3%**

- OpenAI o3's scheming propensity dropped from **13% → 0.4%**

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<figure class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">
<div class="col-span-full min-h-0 toc-visible:@md:col-start-1 @md:col-span-8 @md:col-start-3" data-tabs-autoplay-content="true">
<div class="flex flex-col gap-6">
<div class="flex min-h-0 w-full min-w-0 flex-col gap-6 @sm:flex-row @sm:gap-x-10 @sm:has-[&gt;:nth-child(2),&gt;[data-dotcom-chart-group]&gt;:nth-child(2)]:[--dotcom-chart-edge-gutter:0px] [&amp;_[data-dotcom-chart-logical-container][style*=&#39;width:_min-content&#39;]]:[--dotcom-chart-edge-gutter:0px] [--dotcom-chart-edge-gutter:var(--container-inline-gutter,0px)] md:[--dotcom-chart-edge-gutter:0px] @md:[--dotcom-chart-edge-gutter:0px] multi-columns:[--dotcom-chart-edge-gutter:0px] shaded-container:[--dotcom-chart-edge-gutter:0px] items-start" data-figure-content="true">
<div id="chart-5up3O180O0qjs08Vj4To9p" class="scroll-mt-(--toc-scroll-offset)" style="height:400px">

</div>
</div>
</div>
</div>
</figure>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

This reduction in scheming on out-of-distribution test environments is a significant win, about a 30× improvement.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

To further validate these results, we turned to an OpenAI-internal *Chat Deception* evaluation consisting of conversations representative of real production data. Although these conversations do not capture the complex scheming scenarios we studied in this work, they do include realistic prompts that might cause a model to be deceptive—for example, when ChatGPT claims to have solved a task (such as improving user code) but in fact did not. Anti-scheming training reduced deception on this dataset from 31.4% to 14.2%. Because Chat Deception is measured with a different methodology, this reduction is not directly comparable to what we saw on our scheming evals.  

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

We do not yet fully understand why a larger reduction was not observed. One possible factor—and one that complicates interpretation—is the model’s situational awareness of being evaluated.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-16">

<div id="measuring-scheming-is-further-complicated-by-situational-awareness" class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 max-w-none col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

## Measuring scheming is further complicated by Situational Awareness

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Anti-scheming training does appear to reduce scheming, but our analysis is complicated by another factor: models often become more aware that they are being evaluated. This situational awareness can itself reduce scheming, independent of genuine alignment.

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<div class="flex flex-col gap-8">

<div class="@container w-full">

<div class="max-w-container @container w-full _39j3JG_container">

<div class="_39j3JG_region">

<div class="relative min-w-fit R7Wy8a_track">

<div class="toc-collision-target mx-auto w-max">

<div class="relative flex items-center gap-2 rounded-full border border-primary-12 p-1">

Awareness 1

Awareness 2

Awareness 3

Awareness 4

</div>

</div>

</div>

</div>

</div>

</div>

<div>

<div class="relative min-w-0" aria-busy="false">

<div class="flow-root min-w-0">

</div>

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Using counterfactual interventions on the chain-of-thought, we find that explicit reasoning about evaluation influences whether the model chooses to scheme. When situational awareness is removed from the reasoning, scheming increases; when evaluation-aware reasoning is introduced, scheming decreases.

</div>

<div class="group col-span-full not-first:mt-6">

<div class="section group/component-group @container [--component-container-gutter:initial] [--component-container-max-width:initial]" layout="1-column-grid">

<div class="@container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px]">

<div class="col-span-full grid w-full grid-cols-1 items-stretch gap-12 @md:gap-16">

<div class="toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] @container w-full multi-columns:flex multi-columns:px-0 max-w-container">

<div class="col-span-full multi-columns:w-full toc-collision-target col-span-full toc-visible:@md:col-span-8 toc-visible:@md:col-start-1 @md:col-span-10 @md:col-start-2">

<div class="grid size-full grid-cols-1 gap-3 @md:grid-cols-2 max-w-container p-0">

<div class="flex flex-col w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0">

<div class="relative min-h-0 w-full">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none aspect-auto size-full bg-surface-loading @md:w-full">

<img src="https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=3840&amp;q=90" class="@md:w-full mx-auto" style="color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="1" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=640&amp;q=90 640w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=750&amp;q=90 750w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=828&amp;q=90 828w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=1080&amp;q=90 1080w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=1200&amp;q=90 1200w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=1920&amp;q=90 1920w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=2048&amp;q=90 2048w, https://images.ctfassets.net/kftzwdyauwt9/4fiwGlMAPCfNkVa7Er3VQN/30b8fff1e2b39d2901a6c6d13842c31f/Experiment_1_-_Desktop_-_Light.svg?w=3840&amp;q=90 3840w" width="567" height="600" alt="Flow chart diagram illustrating that when evaluation awareness is added to a model’s reasoning, covert behavior decreases. The diagram shows a comparison between an unaware model and one made evaluation-aware, highlighting a drop in covert action rates." />

</div>

</div>

</div>

</div>

<div class="flex flex-col w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0">

<div class="relative min-h-0 w-full">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none aspect-auto size-full bg-surface-loading @md:w-full">

<img src="https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=3840&amp;q=90" class="@md:w-full mx-auto" style="color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="1" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=640&amp;q=90 640w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=750&amp;q=90 750w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=828&amp;q=90 828w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=1080&amp;q=90 1080w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=1200&amp;q=90 1200w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=1920&amp;q=90 1920w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=2048&amp;q=90 2048w, https://images.ctfassets.net/kftzwdyauwt9/6OceUw4cUh7kA2ujgBApOn/508fe5ba61bc78921c6285f2c4bb6b13/Experiment_2_-_Desktop_-_Light.svg?w=3840&amp;q=90 3840w" width="567" height="600" alt="Flow chart diagram showing that when evaluation awareness is removed from a model’s reasoning, covert behavior increases. The comparison highlights higher covert action rates when the model starts out evaluation-aware." />

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

This suggests that the observed scheming rates may be driven, at least in part, by situational awareness – and thus we might expect models to scheme more in more realistic situations that don’t trigger evaluation awareness. Indeed, we see that situational awareness increases after anti-scheming training, which could explain some of the reduction in scheming rates we see on evals while transferring less to deployment. Moreover, this increase is not unique to anti-scheming training—it also arises from capability-focused reinforcement learning training unrelated to scheming.

</div>

<div class="group col-span-full not-first:mt-16 not-last:mb-16">

<figure class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">
<div class="col-span-full min-h-0 toc-visible:@md:col-start-1 @md:col-span-8 @md:col-start-3" data-tabs-autoplay-content="true">
<div class="flex flex-col gap-6">
<div class="flex min-h-0 w-full min-w-0 flex-col gap-6 @sm:flex-row @sm:gap-x-10 @sm:has-[&gt;:nth-child(2),&gt;[data-dotcom-chart-group]&gt;:nth-child(2)]:[--dotcom-chart-edge-gutter:0px] [&amp;_[data-dotcom-chart-logical-container][style*=&#39;width:_min-content&#39;]]:[--dotcom-chart-edge-gutter:0px] [--dotcom-chart-edge-gutter:var(--container-inline-gutter,0px)] md:[--dotcom-chart-edge-gutter:0px] @md:[--dotcom-chart-edge-gutter:0px] multi-columns:[--dotcom-chart-edge-gutter:0px] shaded-container:[--dotcom-chart-edge-gutter:0px] items-start" data-figure-content="true">
<div id="chart-5bclLfAdwRaQPdPKLTIyQk" class="scroll-mt-(--toc-scroll-offset)" style="height:400px">

</div>
</div>
<div class="relative mt-3 w-full">
<div class="flex w-full items-end justify-between">
<div class="grow">
<div class="text-copy-secondary text-caption text-pretty">
<div class="prose prose-caption my-0! max-w-none">
<p><span>We observed an increase in situational awareness both as a result of anti-scheming training as well as ordinary capabilities RL training.</span></p>
</div>
</div>
</div>
</div>
</div>
</div>
</div>
</figure>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

If current training paradigms remain unchanged, we should expect more capable models to develop even higher levels of situational awareness. This trend makes evaluations less legible, complicating efforts to reliably assess problematic behaviors including scheming. This is an area of research we are actively exploring, and we plan to continue developing methods to better measure and mitigate these challenges.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-16">

<div id="conclusion" class="max-w-container @container w-full toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px] scroll-mt-(--toc-scroll-offset)">

<div class="full-grid-content:@md:col-span-full full-grid-content:@md:col-start-1 max-w-none col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

## Conclusion

</div>

</div>

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

Scheming is a complex failure mode that we do not expect to diminish with scale. Our findings show that scheming is not merely a theoretical concern—we are seeing signs that this issue is beginning to emerge across all frontier models today. In current production settings, models rarely have opportunities to scheme and cause significant harm, but we expect this to change in the future as AIs are taking on more important and long-term tasks. We have more work to do and we hope these early results will encourage more research on scheming. 

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

More materials, including the paper, full sample transcripts, and a link to Apollo's companion blog post, can be found at <a href="https://antischeming.ai" class="transition ease-curve-a duration-250 text-primary-100 hover:text-primary-60 underline-offset-[0.25rem] decoration-1 underline relative" target="_blank" rel="noopener noreferrer"><span>antischeming.ai</span>⁠<span class="sr-only">(opens in a new window)</span></a>.

</div>

<div class="col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4 max-w-none min-w-0 in-[:where(li)]:contents not-first:mt-6">

*We partnered with Apollo Research on this study: OpenAI led most of the model training and required infrastructure, while Apollo led evaluations and analysis across the paper’s sections, built training environments, and integrated tooling with our systems. The training and test datasets were shared between both teams. Because the methodology required inspecting models’ hidden reasoning, Apollo was granted rate‑limited access to internal chain‑of‑thought (CoT) traces of OpenAI o3 and o4‑mini for the duration of the project.*

</div>

</div>

</div>

<div id="citations" class="section max-w-container @container w-full scroll-mt-anchor-offset" testid="citations">

<div class="rounded-md bg-primary-4 py-8 md:py-16 toc-visible:md:grid-cols-10 grid grid-cols-12 gap-x-(--grid-gap) [--grid-gap:8px] md:[--grid-gap:16px] lg:[--grid-gap:24px]">

<div class="flex flex-col gap-8 px-5 @md:px-0 col-span-full toc-visible:@md:col-start-2 @md:col-span-6 @md:col-start-4">

<div class="section w-full">

- <a href="/research/index/?tags=alignment" class="transition ease-curve-a duration-250 block rounded-xl bg-primary-4 px-3 py-2! text-nav hover:bg-primary-12">Alignment</a>
- <a href="/research/index/?tags=2025" class="transition ease-curve-a duration-250 block rounded-xl bg-primary-4 px-3 py-2! text-nav hover:bg-primary-12">2025</a>
- <a href="/research/index/?tags=ethics-safety" class="transition ease-curve-a duration-250 block rounded-xl bg-primary-4 px-3 py-2! text-nav hover:bg-primary-12">Ethics &amp; Safety</a>

</div>

<div testid="author-list">

## Author

<div class="text-p2">

OpenAI

</div>

</div>

</div>

</div>

</div>

<div class="@container w-full">

<div class="max-w-container mb-8 flex items-baseline justify-between">

<div>

## Keep reading

</div>

<a href="/news/" class="transition duration-short ease-curve-a rounded-[2.5rem] text-nowrap min-h-8 flex items-center justify-center gap-[0.3em] text-cta focus:outline outline-offset-2 h-[2.5rem] min-h-0 text-primary-100 hover:text-primary-60 disabled:text-primary-44 focus:outline-none focus-visible:outline-primary-44 px-0 !rounded">View all</a>

</div>

<div class="@lg:max-w-container flex w-auto">

<div class="w-full toc-collision-target no-scrollbar snap-x snap-mandatory overflow-x-auto overflow-y-hidden">

<div class="@md:gap-6 flex min-w-4xl px-6 pe-6 @md:min-w-[unset] @md:px-8 @lg:px-0 grid flex-none grid-cols-3">

<div class="relative mb-8 @md:mb-0 snap-start ps-6 @md:ps-0 min-w-[calc(100%/3)] ps-0 last:me-0">

<div class="group relative">

<div class="absolute inset-s-0 top-0 w-full rounded-md bg-primary-12" style="aspect-ratio:1/1">

</div>

<div class="rounded-md [&_img]:translate-0 [&_video]:translate-0 [&_img]:scale-100 [&_img]:transition-transform [&_img]:duration-300 [&_video]:transition-transform [&_video]:duration-200 **:data-media-overlay-text:scale-100 **:data-media-overlay-text:transition-transform **:data-media-overlay-text:duration-300 group-hover:[&_img]:scale-102.5 group-hover:[&_video]:scale-102.5 group-hover:**:data-media-overlay-text:scale-102.5 w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0 overflow-hidden">

<div class="relative min-h-0 w-full" style="aspect-ratio:1/1">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none image-aspect-center aspect-(--image-aspect-ratio) max-h-full max-w-full bg-surface-loading" style="--image-aspect-ratio:1/1">

<img src="https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=3840&amp;q=90&amp;fm=webp" class="object-cover object-center" style="position:absolute;height:100%;width:100%;left:0;top:0;right:0;bottom:0;color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="fill" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=640&amp;q=90&amp;fm=webp 640w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=750&amp;q=90&amp;fm=webp 750w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=828&amp;q=90&amp;fm=webp 828w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=1080&amp;q=90&amp;fm=webp 1080w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=1200&amp;q=90&amp;fm=webp 1200w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=1920&amp;q=90&amp;fm=webp 1920w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=2048&amp;q=90&amp;fm=webp 2048w, https://images.ctfassets.net/kftzwdyauwt9/1HMI3GD9jyrAP5vYXhrQHd/8480c102fdb6145463c33609b6ab3b93/animating-worlds-cover.jpg?w=3840&amp;q=90&amp;fm=webp 3840w" alt="Animating worlds — Cover" />

</div>

</div>

</div>

</div>

<a href="/index/animating-worlds/" id="2uWfXAMa9GLxIA78odtdTy" class="transition ease-curve-a duration-250 block w-full pt-4 transition-[opacity,background] duration-medium ease-curve-d after:absolute after:inset-0 after:content-[&#39;&#39;]" aria-label="Animating worlds - Research - Dec 23, 2026"></a>

<div class="relative w-full text-primary-100">

<div class="mb-4 text-h5 @md:pe-8">

Animating worlds

</div>

<span class="flex flex-wrap gap-x-3 gap-y-2">Dec 23, 2026</span>

</div>

</div>

</div>

<div class="relative mb-8 @md:mb-0 snap-start ps-6 @md:ps-0 min-w-[calc(100%/3)] ps-0 last:me-0">

<div class="group relative">

<div class="absolute inset-s-0 top-0 w-full rounded-md bg-primary-12" style="aspect-ratio:1/1">

</div>

<div class="rounded-md [&_img]:translate-0 [&_video]:translate-0 [&_img]:scale-100 [&_img]:transition-transform [&_img]:duration-300 [&_video]:transition-transform [&_video]:duration-200 **:data-media-overlay-text:scale-100 **:data-media-overlay-text:transition-transform **:data-media-overlay-text:duration-300 group-hover:[&_img]:scale-102.5 group-hover:[&_video]:scale-102.5 group-hover:**:data-media-overlay-text:scale-102.5 w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0 overflow-hidden">

<div class="relative min-h-0 w-full" style="aspect-ratio:1/1">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none image-aspect-center aspect-(--image-aspect-ratio) max-h-full max-w-full bg-surface-loading" style="--image-aspect-ratio:1/1">

<img src="https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=3840&amp;q=90&amp;fm=webp" class="object-cover object-center" style="position:absolute;height:100%;width:100%;left:0;top:0;right:0;bottom:0;color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="fill" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=640&amp;q=90&amp;fm=webp 640w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=750&amp;q=90&amp;fm=webp 750w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=828&amp;q=90&amp;fm=webp 828w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=1080&amp;q=90&amp;fm=webp 1080w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=1200&amp;q=90&amp;fm=webp 1200w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=1920&amp;q=90&amp;fm=webp 1920w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=2048&amp;q=90&amp;fm=webp 2048w, https://images.ctfassets.net/kftzwdyauwt9/1ihvYnmvZPqwGJubJLodKM/a80935aa1e4e79c71597a999bbd322c4/4858c9a49b394ee7b9273caad7768da2.png?w=3840&amp;q=90&amp;fm=webp 3840w" alt="The next generation of game development — Cover with centered Skye" />

</div>

</div>

</div>

</div>

<a href="/index/next-generation-game-development/" id="JzBuVY6idY5w9RqieHXRk" class="transition ease-curve-a duration-250 block w-full pt-4 transition-[opacity,background] duration-medium ease-curve-d after:absolute after:inset-0 after:content-[&#39;&#39;]" aria-label="The next generation of game development - Publication - Dec 21, 2026"></a>

<div class="relative w-full text-primary-100">

<div class="mb-4 text-h5 @md:pe-8">

The next generation of game development

</div>

<span class="flex flex-wrap gap-x-3 gap-y-2">Dec 21, 2026</span>

</div>

</div>

</div>

<div class="relative mb-8 @md:mb-0 snap-start ps-6 @md:ps-0 min-w-[calc(100%/3)] ps-0 last:me-0">

<div class="group relative">

<div class="absolute inset-s-0 top-0 w-full rounded-md bg-primary-12" style="aspect-ratio:1/1">

</div>

<div class="rounded-md [&_img]:translate-0 [&_video]:translate-0 [&_img]:scale-100 [&_img]:transition-transform [&_img]:duration-300 [&_video]:transition-transform [&_video]:duration-200 **:data-media-overlay-text:scale-100 **:data-media-overlay-text:transition-transform **:data-media-overlay-text:duration-300 group-hover:[&_img]:scale-102.5 group-hover:[&_video]:scale-102.5 group-hover:**:data-media-overlay-text:scale-102.5 w-full mx-auto transition-opacity duration-medium ease-curve-c max-w-container-desktop relative min-h-0 overflow-hidden">

<div class="relative min-h-0 w-full" style="aspect-ratio:1/1">

<div class="size-full">

<div class="group relative overflow-hidden rounded-none image-aspect-center aspect-(--image-aspect-ratio) max-h-full max-w-full bg-surface-loading" style="--image-aspect-ratio:1/1">

<img src="https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=3840&amp;q=90&amp;fm=webp" class="object-cover object-center" style="position:absolute;height:100%;width:100%;left:0;top:0;right:0;bottom:0;color:transparent" data-nosnippet="true" loading="lazy" decoding="async" data-nimg="fill" sizes="(min-width: 1728px) 1728px, 100vw" srcset="https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=640&amp;q=90&amp;fm=webp 640w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=750&amp;q=90&amp;fm=webp 750w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=828&amp;q=90&amp;fm=webp 828w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=1080&amp;q=90&amp;fm=webp 1080w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=1200&amp;q=90&amp;fm=webp 1200w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=1920&amp;q=90&amp;fm=webp 1920w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=2048&amp;q=90&amp;fm=webp 2048w, https://images.ctfassets.net/kftzwdyauwt9/1DseiFoVtbmhws33JLAEer/45e5e0720e1952f4076029fd4759ee8e/measuring-human-oversight-of-agent-mediated-ai-research-cover.png?w=3840&amp;q=90&amp;fm=webp 3840w" alt="Staying in the loop: Measuring human oversight of agent-mediated AI research — Cover" />

</div>

</div>

</div>

</div>

<a href="/index/human-oversight-of-ai-research/" id="3WfEUHWBts8tKEe7VhW1r6" class="transition ease-curve-a duration-250 block w-full pt-4 transition-[opacity,background] duration-medium ease-curve-d after:absolute after:inset-0 after:content-[&#39;&#39;]" aria-label="Staying in the loop: Measuring human oversight of agent-mediated AI research - Research - Dec 18, 2026"></a>

<div class="relative w-full text-primary-100">

<div class="mb-4 text-h5 @md:pe-8">

Staying in the loop: Measuring human oversight of agent-mediated AI research

</div>

<span class="flex flex-wrap gap-x-3 gap-y-2">Dec 18, 2026</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>
