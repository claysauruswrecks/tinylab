---
source_url: https://www.alphaxiv.org/abs/2608.13545
ingested: 2026-12-28
kind: web-capture
sha256: 787f720700c95e1e90746a4cfa417236fe805db4df504f5741dd6baf2a25ba49
---
<div class="min-h-0 w-full flex-auto flex-col pt-(--bar-height) [--audio-player-room:0px] has-[[data-audio-player]]:[--audio-player-room:4rem] sm:w-0 pr-(--workspace-room-right) pl-(--workspace-room-left)" role="main">

<div class="relative min-h-dvh bg-bg sm:h-dvh xl:pr-(--docked-info-room) xl:[--workspace-corner-right:8px]" style="--docked-info-room:488px">

<div class="relative sm:h-full">

<div class="grid grid-cols-1">

<div class="hidden h-11 grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] gap-4 sm:grid px-4 pointer-events-none absolute z-30 [&_:is(a,button)]:pointer-events-auto top-[9px] right-[9px] left-px">

<div class="relative h-full min-w-0 flex-1">

<div class="scrollbar-hide flex h-full items-center overflow-x-auto whitespace-nowrap">

<div class="flex shrink-0 items-center gap-2 text-text">

</div>

</div>

</div>

<div class="relative flex shrink-0 items-center w-max rounded-full p-1 bg-surface self-center transition-shadow" role="tablist" aria-label="Paper">

<a href="/abs/2608.13545" class="bg-bg relative shrink-0 cursor-pointer rounded-full transition-[color] data-highlighted:bg-overlay/10 data-highlighted:outline-hidden px-3 py-0.5 text-sm/6 font-normal text-custom-red active" data-active="true" data-status="active" aria-current="page">Abstract</a><a href="/pdf/2608.13545" class="relative shrink-0 cursor-pointer rounded-full transition-[color] data-highlighted:bg-overlay/10 data-highlighted:outline-hidden px-3 py-0.5 text-sm/6 font-normal text-text hover:text-custom-red" data-active="false">Paper</a>

</div>

<div class="flex items-center gap-2">

<div class="relative h-full min-w-0 flex-1">

<div class="scrollbar-hide flex h-full items-center overflow-x-auto whitespace-nowrap justify-end-safe">

<div class="flex shrink-0 items-center gap-2 text-text">

</div>

</div>

</div>

</div>

</div>

<div class="relative scrollbar-subtle px-4 outline-hidden sm:absolute sm:inset-0 sm:overflow-y-auto sm:px-6 sm:pt-[53px]" tabindex="-1" overlay-page="" scroll-restoration-id="paper-preview" page-scroller="true">

<div class="flex flex-col gap-5">

<div class="relative z-40 flex flex-wrap items-center gap-3 text-sm text-subtext pointer-events-none [&>*]:pointer-events-auto sm:-mt-20 sm:mb-2 sm:min-h-12">

<div class="flex flex-col">

Submitted 14 Dec 2026

</div>

</div>

# LittleLearner: Language Models Under Pedagogically Controlled Knowledge Exposure

<div class="-mt-3 flex flex-wrap gap-2">

<span class="flex w-fit items-center gap-1.5 rounded-full bg-amber-soft px-2.5 py-1 text-xs font-medium text-amber-hard" tabindex="0" state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXRyb3BoeSBzaXplLTMuNSIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0xMCAxNC42NlYxN2ExIDEgMCAwIDEtMSAxIDIgMiAwIDAgMC0yIDJ2MiIgLz48cGF0aCBkPSJNMTQgMTQuNjZWMTdhMSAxIDAgMCAwIDEgMSAyIDIgMCAwIDEgMiAydjIiIC8+PHBhdGggZD0iTTE3LjkxNiAxMEgxOS41QTIuNSAyLjUgMCAwIDAgMjIgNy41VjVhMSAxIDAgMCAwLTEtMWgtMyIgLz48cGF0aCBkPSJNNCAyMmgxNiIgLz48cGF0aCBkPSJNNiA5YTYgNiAwIDAgMCAxMiAwVjNhMSAxIDAgMCAwLTEtMUg3YTEgMSAwIDAgMC0xIDF6IiAvPjxwYXRoIGQ9Ik02LjA4NCAxMEg0LjVBMi41IDIuNSAwIDAgMSAyIDcuNVY1YTEgMSAwIDAgMSAxLTFoMyIgLz48L3N2Zz4=" class="lucide lucide-trophy size-3.5" />\#17 in Computation and language · August</span><a href="/conferences/neurips/2026/oral" class="flex w-fit items-center gap-1.5 rounded-full bg-highlight px-2.5 py-1 text-xs font-medium text-custom-red transition-colors hover:bg-custom-red hover:text-active-item-fg"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWF3YXJkIHNpemUtMy41IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0ibTE1LjQ3NyAxMi44OSAxLjUxNSA4LjUyNmEuNS41IDAgMCAxLS44MS40N2wtMy41OC0yLjY4N2ExIDEgMCAwIDAtMS4xOTcgMGwtMy41ODYgMi42ODZhLjUuNSAwIDAgMS0uODEtLjQ2OWwxLjUxNC04LjUyNiIgLz48Y2lyY2xlIGN4PSIxMiIgY3k9IjgiIHI9IjYiPjwvY2lyY2xlPjwvc3ZnPg==" class="lucide lucide-award size-3.5" />Oral at NeurIPS 2026</a>

</div>

<div class="group/byline flex flex-wrap items-center gap-2">

<a href="/organizations/max-planck-institute-for-intelligent-systems" class="flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" data-state="closed"><img src="https://user.assets.alphaxiv.org/organization-icons/019ff1ea-c328-7d49-9ffe-ff6cde2f2c09/13d6c821-a48f-4c21-a4bd-581384b16fe1/icon.webp" class="rounded-md bg-white object-contain size-6 shrink-0" />Max Planck Institute for Intelligent Systems</a>

<div class="hidden group-has-[details[open]]/byline:contents">

</div>

<a href="/@fanfei-li" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"></a>

<div class="flex items-center justify-center bg-active-item/10 font-semibold text-active-item shrink-0 rounded-full text-[9px] size-6" aria-label="Fanfei Li">

FL

</div>

Fanfei Li<a href="/@jana-zeller" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9R1VGS0YzOEFBQUFKJmNpdHBpZD0x" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Jana Zeller" /><span>Jana Zeller</span></a><a href="/@manuel-prada-corral" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"></a>

<div class="flex items-center justify-center bg-active-item/10 font-semibold text-active-item shrink-0 rounded-full text-[9px] size-6" aria-label="Manuel Prada-Corral">

MP

</div>

Manuel Prada-Corral<a href="/@thaddaus-wiedemer" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9YWVDaVJTWUFBQUFKJmNpdHBpZD0x" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Thaddäus Wiedemer" /><span>Thaddäus Wiedemer</span></a><a href="/@prasanna-mayilvahanan" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9M3hxMVljWUFBQUFKJmNpdHBpZD0y" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Prasanna Mayilvahanan" /><span>Prasanna Mayilvahanan</span></a><a href="/@ryan-cotterell" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9RGV4T3F0b0FBQUFKJmNpdHBpZD0z" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Ryan Cotterell" /><span>Ryan Cotterell</span></a><a href="/@wieland-brendel" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9di1KTC1oc0FBQUFKJmNpdHBpZD0x" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Wieland Brendel" /><span>Wieland Brendel</span></a>

<div class="hidden group-has-[details[open]]/byline:contents">

</div>

</div>

</div>

<div class="section flex flex-col gap-3">

## Abstract

<div class="prose-selection-surface" tabindex="-1" lang="en" dir="ltr" style="--prose-selection-color:#FFD70040">

Modern language models are trained on heterogeneous web-scale text corpora. Consequently, studying knowledge and skill acquisition is difficult, as prior exposure to related content is hard to characterize. To address this challenge, we introduce LittleCurriculum, a curated 88B-token pretraining corpus tailored to U.S. elementary school material, explicitly excluding concepts, facts, and vocabulary taught above Grade 5. Training a 5B-parameter LLM from scratch on LittleCurriculum yields LittleLearner, a model with sufficient language competence for open-ended evaluation, yet with clear knowledge and capability boundaries mapped to interpretable curriculum guidelines. We release LittleCurriculum and LittleLearner as a developmentally restricted sandbox to study how models acquire, represent, and use data under a well-defined training scope. We illustrate the sandbox's utility in a first suite of experiments on injecting new knowledge through post-training and in-context learning. These methods let LittleLearner better utilize existing knowledge, but do not raise out-of-scope capabilities. Our findings underscore the value of this controlled environment for future investigations.

</div>

Show more

</div>

<div class="flex flex-wrap items-center gap-3 [&+#overview]:pt-8 [&+#article]:pt-8">

<div class="grid basis-full grid-cols-4 items-center gap-3 sm:contents">

<a href="/pdf/2608.13545" class="shrink-0 cursor-pointer text-sm/5 whitespace-nowrap transition-colors duration-150 disabled:pointer-events-none bg-custom-red text-active-item-fg hover:bg-custom-red/90 disabled:bg-custom-red-muted disabled:opacity-100 flex h-10 items-center justify-center gap-2 rounded-full px-4 font-medium max-sm:col-span-4 max-sm:w-full"></a>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWZpbGUtdGV4dCBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNiAyMmEyIDIgMCAwIDEtMi0yVjRhMiAyIDAgMCAxIDItMmg4YTIuNCAyLjQgMCAwIDEgMS43MDQuNzA2bDMuNTg4IDMuNTg4QTIuNCAyLjQgMCAwIDEgMjAgOHYxMmEyIDIgMCAwIDEtMiAyeiIgLz48cGF0aCBkPSJNMTQgMnY1YTEgMSAwIDAgMCAxIDFoNSIgLz48cGF0aCBkPSJNMTAgOUg4IiAvPjxwYXRoIGQ9Ik0xNiAxM0g4IiAvPjxwYXRoIGQ9Ik0xNiAxN0g4IiAvPjwvc3ZnPg==" class="lucide lucide-file-text size-4" />View Paper

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXRodW1icy11cCBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMTUgNS44OCAxNCAxMGg1LjgzYTIgMiAwIDAgMSAxLjkyIDIuNTZsLTIuMzMgOEEyIDIgMCAwIDEgMTcuNSAyMkg0YTIgMiAwIDAgMS0yLTJ2LThhMiAyIDAgMCAxIDItMmgyLjc2YTIgMiAwIDAgMCAxLjc5LTEuMTFMMTIgMmEzLjEzIDMuMTMgMCAwIDEgMyAzLjg4WiIgLz48cGF0aCBkPSJNNyAxMHYxMiIgLz48L3N2Zz4=" class="lucide lucide-thumbs-up size-4" /><span class="inline-block">99</span>

<div class="relative shrink-0">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWJvb2ttYXJrIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0xNyAzYTIgMiAwIDAgMSAyIDJ2MTVhMSAxIDAgMCAxLTEuNDk2Ljg2OGwtNC41MTItMi41NzhhMiAyIDAgMCAwLTEuOTg0IDBsLTQuNTEyIDIuNTc4QTEgMSAwIDAgMSA1IDIwVjVhMiAyIDAgMCAxIDItMnoiIC8+PC9zdmc+" class="lucide lucide-bookmark size-4" />

Save

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgdGV4dC10ZXh0IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0ibTYgOSA2IDYgNi02IiAvPjwvc3ZnPg==" class="lucide lucide-chevron-down size-4 text-text" />

</div>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXNoYXJlLTIgc2l6ZS00IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PGNpcmNsZSBjeD0iMTgiIGN5PSI1IiByPSIzIj48L2NpcmNsZT48Y2lyY2xlIGN4PSI2IiBjeT0iMTIiIHI9IjMiPjwvY2lyY2xlPjxjaXJjbGUgY3g9IjE4IiBjeT0iMTkiIHI9IjMiPjwvY2lyY2xlPjxsaW5lIHgxPSI4LjU5IiB4Mj0iMTUuNDIiIHkxPSIxMy41MSIgeTI9IjE3LjQ5Ij48L2xpbmU+PGxpbmUgeDE9IjE1LjQxIiB4Mj0iOC41OSIgeTE9IjYuNTEiIHkyPSIxMC40OSI+PC9saW5lPjwvc3ZnPg==" class="lucide lucide-share-2 size-4" />

<a href="#discussion" class="inline-flex shrink-0 cursor-pointer items-center justify-center rounded-full whitespace-nowrap transition-colors duration-150 disabled:pointer-events-none disabled:opacity-50 bg-surface text-text hover:bg-surface-alt h-10 gap-2 px-4 text-base font-medium max-sm:w-full max-sm:justify-center max-sm:gap-1.5 max-sm:px-3" aria-label="Comments" data-state="closed"></a>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLW1lc3NhZ2UtY2lyY2xlIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0yLjk5MiAxNi4zNDJhMiAyIDAgMCAxIC4wOTQgMS4xNjdsLTEuMDY1IDMuMjlhMSAxIDAgMCAwIDEuMjM2IDEuMTY4bDMuNDEzLS45OThhMiAyIDAgMCAxIDEuMDk5LjA5MiAxMCAxMCAwIDEgMC00Ljc3Ny00LjcxOSIgLz48L3N2Zz4=" class="lucide lucide-message-circle size-4" />

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXF1b3RlIHNpemUtNCBzaHJpbmstMCB0ZXh0LXN1YnRleHQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMTYgM2EyIDIgMCAwIDAtMiAydjZhMiAyIDAgMCAwIDIgMiAxIDEgMCAwIDEgMSAxdjFhMiAyIDAgMCAxLTIgMiAxIDEgMCAwIDAtMSAxdjJhMSAxIDAgMCAwIDEgMSA2IDYgMCAwIDAgNi02VjVhMiAyIDAgMCAwLTItMnoiIC8+PHBhdGggZD0iTTUgM2EyIDIgMCAwIDAtMiAydjZhMiAyIDAgMCAwIDIgMiAxIDEgMCAwIDEgMSAxdjFhMiAyIDAgMCAxLTIgMiAxIDEgMCAwIDAtMSAxdjJhMSAxIDAgMCAwIDEgMSA2IDYgMCAwIDAgNi02VjVhMiAyIDAgMCAwLTItMnoiIC8+PC9zdmc+" class="lucide lucide-quote size-4 shrink-0 text-subtext" />Cite

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWVsbGlwc2lzIGx1Y2lkZS1tb3JlLWhvcml6b250YWwgc2l6ZS00IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iMTkiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iNSIgY3k9IjEyIiByPSIxIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-ellipsis lucide-more-horizontal size-4" />

</div>

</div>

<div id="overview" class="section flex scroll-mt-10 sm:scroll-mt-22 flex-col gap-5 pb-[30vh]">

<div class="flex items-center gap-1">

<div class="flex min-w-0 grow items-center gap-2 pr-3">

## AI Overview

</div>

</div>

<div class="flex flex-col items-center gap-4 rounded-2xl border border-border p-8 text-center">

No overview yet. Generate one to research the paper and explain its contribution.

<div class="interactable-overlay bg-overlay">

</div>

Generate overview

</div>

</div>

<div id="audio" class="section flex scroll-mt-10 sm:scroll-mt-22 flex-col gap-5 border-t border-border pt-8">

## Audio

<div class="flex flex-col gap-3">

<div class="flex flex-wrap items-center gap-x-6 gap-y-4 rounded-2xl border border-border bg-surface p-5">

<div class="flex min-w-0 flex-[1_1_16rem] items-start gap-3">

<span class="grid size-10 shrink-0 place-items-center rounded-full bg-red-soft text-custom-red"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWhlYWRwaG9uZXMgc2l6ZS00LjUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMyAxNGgzYTIgMiAwIDAgMSAyIDJ2M2EyIDIgMCAwIDEtMiAySDVhMiAyIDAgMCAxLTItMnYtN2E5IDkgMCAwIDEgMTggMHY3YTIgMiAwIDAgMS0yIDJoLTFhMiAyIDAgMCAxLTItMnYtM2EyIDIgMCAwIDEgMi0yaDMiIC8+PC9zdmc+" class="lucide lucide-headphones size-4.5" /></span>

<div class="flex min-w-0 flex-col gap-1">

Audio summary

Re-generate the summary with our new system for an improved script, citations within the audio, and more.

</div>

</div>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWxvYWRlci1jaXJjbGUgbHVjaWRlLWxvYWRlci0yIHNpemUtNCBhbmltYXRlLXNwaW4iIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMjEgMTJhOSA5IDAgMSAxLTYuMjE5LTguNTYiIC8+PC9zdmc+" class="lucide lucide-loader-circle lucide-loader-2 size-4 animate-spin" />Sign up to generate

</div>

<div class="@container flex flex-col rounded-4xl border-[0.5px] border-border bg-bg" queue-player="" style="opacity:1;transform:none">

<div class="flex flex-wrap items-center gap-1 p-2">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXJvdGF0ZS1jY3cgc2l6ZS01IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTMgMTJhOSA5IDAgMSAwIDktOSA5Ljc1IDkuNzUgMCAwIDAtNi43NCAyLjc0TDMgOCIgLz48cGF0aCBkPSJNMyAzdjVoNSIgLz48L3N2Zz4=" class="lucide lucide-rotate-ccw size-5" />

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXBsYXkgc2l6ZS00LjUgZmlsbC1jdXJyZW50IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTUgNWEyIDIgMCAwIDEgMy4wMDgtMS43MjhsMTEuOTk3IDYuOTk4YTIgMiAwIDAgMSAuMDAzIDMuNDU4bC0xMiA3QTIgMiAwIDAgMSA1IDE5eiIgLz48L3N2Zz4=" class="lucide lucide-play size-4.5 fill-current" />

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXJvdGF0ZS1jdyBzaXplLTUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMjEgMTJhOSA5IDAgMSAxLTktOWMyLjUyIDAgNC45MyAxIDYuNzQgMi43NEwyMSA4IiAvPjxwYXRoIGQ9Ik0yMSAzdjVoLTUiIC8+PC9zdmc+" class="lucide lucide-rotate-cw size-5" />

<div class="flex min-w-0 flex-col px-2 @max-xl:order-first @max-xl:basis-full @max-xl:pb-1 @xl:flex-1">

<div class="flex min-w-0 flex-wrap items-center sm:flex-nowrap sm:gap-2.5">

<span class="order-1 min-w-8 text-xs text-subtext tabular-nums sm:order-none">0:00</span><span class="relative flex w-full touch-none items-center select-none group h-5 basis-full cursor-pointer data-disabled:cursor-default sm:flex-1 sm:basis-auto" dir="ltr" orientation="horizontal" aria-disabled="true" data-disabled="" aria-label="Seek" style="--radix-slider-thumb-transform:translateX(-50%)"><span class="relative w-full grow overflow-hidden rounded-full h-1 bg-border-alt" data-disabled="" orientation="horizontal"><span class="absolute h-full bg-custom-red group-data-disabled:hidden" orientation="horizontal" data-disabled="" style="left:NaN%;right:NaN%"></span></span><span style="transform:var(--radix-slider-thumb-transform);position:absolute;left:calc(0% + 0px)"><span class="block rounded-full border-text disabled:pointer-events-none disabled:opacity-50 size-3 border-0 bg-custom-red transition-transform group-hover:scale-125 group-data-disabled:hidden" role="slider" aria-valuemin="0" aria-valuemax="0" aria-orientation="horizontal" orientation="horizontal" data-disabled="" style="display:none" radix-collection-item=""></span></span></span><span class="order-1 ml-auto min-w-8 text-right text-xs text-subtext tabular-nums sm:order-none sm:ml-0">--:--</span>

</div>

</div>

<div class="ml-auto flex items-center gap-1">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWxpc3QtcGx1cyBzaXplLTUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMTYgNUgzIiAvPjxwYXRoIGQ9Ik0xMSAxMkgzIiAvPjxwYXRoIGQ9Ik0xNiAxOUgzIiAvPjxwYXRoIGQ9Ik0xOCA5djYiIC8+PHBhdGggZD0iTTIxIDEyaC02IiAvPjwvc3ZnPg==" class="lucide lucide-list-plus size-5" />

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWVsbGlwc2lzIGx1Y2lkZS1tb3JlLWhvcml6b250YWwgc2l6ZS01IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iMTkiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iNSIgY3k9IjEyIiByPSIxIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-ellipsis lucide-more-horizontal size-5" />

</div>

</div>

<div class="flex flex-col overflow-clip rounded-b-4xl border-t border-border">

<div class="overflow-hidden px-5 pt-4 mask-t-from-[calc(100%-1rem)] mask-b-from-70%" style="height:240px">

<div class="animate-pulse space-y-2">

<div class="h-4 rounded-sm bg-surface-alt" style="width:90%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:95%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:85%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:92%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:75%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:88%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:80%">

</div>

<div class="h-4 rounded-sm bg-surface-alt" style="width:93%">

</div>

</div>

</div>

<div class="flex justify-center gap-2 px-5 pt-2 pb-3">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTMiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtNiA5IDYgNiA2LTYiIC8+PC9zdmc+" class="lucide lucide-chevron-down size-3" />Show full transcript

</div>

</div>

</div>

</div>

</div>

<div class="section flex flex-col gap-3 overflow-hidden xl:hidden">

## Similar papers

<div class="-mx-4 flex gap-4 px-4 pb-1 sm:-mx-6 sm:px-6" aria-hidden="true">

<div class="flex w-[150px] shrink-0 flex-col gap-2">

<div class="animate-pulse bg-skeleton h-[195px] w-[150px] rounded-lg">

</div>

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

<div class="flex w-[150px] shrink-0 flex-col gap-2">

<div class="animate-pulse bg-skeleton h-[195px] w-[150px] rounded-lg">

</div>

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

<div class="flex w-[150px] shrink-0 flex-col gap-2">

<div class="animate-pulse bg-skeleton h-[195px] w-[150px] rounded-lg">

</div>

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

<div class="flex w-[150px] shrink-0 flex-col gap-2">

<div class="animate-pulse bg-skeleton h-[195px] w-[150px] rounded-lg">

</div>

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

<div class="flex w-[150px] shrink-0 flex-col gap-2">

<div class="animate-pulse bg-skeleton h-[195px] w-[150px] rounded-lg">

</div>

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

</div>

</div>

<div id="discussion" class="section flex scroll-mt-10 sm:scroll-mt-22 flex-col gap-6 border-t border-border pt-8">

<div class="flex items-center gap-2">

## Discussion

</div>

<div class="flex items-start gap-3">

<div class="flex flex-col gap-2 rounded-xl border-[0.5px] border-border py-2 shadow-(--shadow-chat) [&_.cm-editor]:text-sm [&_.cm-editor]:bg-transparent! min-w-0 flex-1 bg-bg [--editor-min-h:4.5rem]">

<div class="relative min-h-[var(--editor-min-h,2.25rem)] flex-1 overflow-auto">

</div>

<div class="flex items-center justify-end gap-2 px-[var(--editor-pad-x,12px)]">

<div class="interactable-overlay bg-overlay">

</div>

Comment<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWFycm93LXVwIHNpemUtMy41IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0ibTUgMTIgNy03IDcgNyIgLz48cGF0aCBkPSJNMTIgMTlWNSIgLz48L3N2Zz4=" class="lucide lucide-arrow-up size-3.5" />

</div>

</div>

</div>

</div>

</div>

<div id="docked-paper-info" class="section follows-bar fixed z-40 hidden overflow-clip rounded-3xl border border-border bg-bg text-text xl:block" aria-label="Paper workspace" style="top:calc(var(--site-top) + 8px);right:8px;bottom:8px;width:480px">

<div class="absolute top-0 left-0 flex h-[calc(100%+2px)] w-[calc(100%+2px)] flex-col">

<div class="relative flex h-11 shrink-0 items-center gap-2 pr-2 pl-4 select-none border-b border-border">

<div class="flex min-w-0 flex-1 touch-none items-center gap-2">

## Paper info

</div>

<div class="flex items-center gap-0.5">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWVsbGlwc2lzLXZlcnRpY2FsIGx1Y2lkZS1tb3JlLXZlcnRpY2FsIHNpemUtNSIgYXJpYS1oaWRkZW49InRydWUiPjxjaXJjbGUgY3g9IjEyIiBjeT0iMTIiIHI9IjEiPjwvY2lyY2xlPjxjaXJjbGUgY3g9IjEyIiBjeT0iNSIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iMTIiIGN5PSIxOSIgcj0iMSI+PC9jaXJjbGU+PC9zdmc+" class="lucide lucide-ellipsis-vertical lucide-more-vertical size-5" />

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXggc2l6ZS01IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTE4IDYgNiAxOCIgLz48cGF0aCBkPSJtNiA2IDEyIDEyIiAvPjwvc3ZnPg==" class="lucide lucide-x size-5" />

</div>

</div>

<div class="flex min-h-0 flex-1 flex-col">

<div class="scrollbar-subtle min-h-0 flex-1 overflow-y-auto overscroll-contain pb-44">

<div class="flex flex-col divide-y divide-border">

<div class="sticky top-0 z-10 bg-bg">

<div class="flex flex-col gap-3 px-5 py-5">

<a href="#audio" class="flex min-w-0 items-center gap-2 text-sm text-text hover:text-custom-red"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWhlYWRwaG9uZXMgc2l6ZS00IHNocmluay0wIHRleHQtc3VidGV4dCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0zIDE0aDNhMiAyIDAgMCAxIDIgMnYzYTIgMiAwIDAgMS0yIDJINWEyIDIgMCAwIDEtMi0ydi03YTkgOSAwIDAgMSAxOCAwdjdhMiAyIDAgMCAxLTIgMmgtMWEyIDIgMCAwIDEtMi0ydi0zYTIgMiAwIDAgMSAyLTJoMyIgLz48L3N2Zz4=" class="lucide lucide-headphones size-4 shrink-0 text-subtext" /><span class="truncate">Audio</span></a>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLW1lc3NhZ2UtY2lyY2xlLXBsdXMgc2l6ZS00IHNocmluay0wIiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTIuOTkyIDE2LjM0MmEyIDIgMCAwIDEgLjA5NCAxLjE2N2wtMS4wNjUgMy4yOWExIDEgMCAwIDAgMS4yMzYgMS4xNjhsMy40MTMtLjk5OGEyIDIgMCAwIDEgMS4wOTkuMDkyIDEwIDEwIDAgMSAwLTQuNzc3LTQuNzE5IiAvPjxwYXRoIGQ9Ik04IDEyaDgiIC8+PHBhdGggZD0iTTEyIDh2OCIgLz48L3N2Zz4=" class="lucide lucide-message-circle-plus size-4 shrink-0" />Request community note

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXZpZGVvIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im0xNiAxMyA1LjIyMyAzLjQ4MmEuNS41IDAgMCAwIC43NzctLjQxNlY3Ljg3YS41LjUgMCAwIDAtLjc1Mi0uNDMyTDE2IDEwLjUiIC8+PHJlY3QgeD0iMiIgeT0iNiIgd2lkdGg9IjE0IiBoZWlnaHQ9IjEyIiByeD0iMiIgLz48L3N2Zz4=" class="lucide lucide-video size-4" />Request video

<div class="group flex items-center gap-2">

<a href="https://openresearch.sh/abs/2608.13545?paper=LittleLearner%3A+Language+Models+Under+Pedagogically+Controlled+Knowledge+Exposure" class="flex min-w-0 items-center gap-2 text-sm text-text hover:text-custom-red flex-1" target="_blank" rel="noreferrer"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNwdSBzaXplLTQgc2hyaW5rLTAgdGV4dC1zdWJ0ZXh0IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTEyIDIwdjIiIC8+PHBhdGggZD0iTTEyIDJ2MiIgLz48cGF0aCBkPSJNMTcgMjB2MiIgLz48cGF0aCBkPSJNMTcgMnYyIiAvPjxwYXRoIGQ9Ik0yIDEyaDIiIC8+PHBhdGggZD0iTTIgMTdoMiIgLz48cGF0aCBkPSJNMiA3aDIiIC8+PHBhdGggZD0iTTIwIDEyaDIiIC8+PHBhdGggZD0iTTIwIDE3aDIiIC8+PHBhdGggZD0iTTIwIDdoMiIgLz48cGF0aCBkPSJNNyAyMHYyIiAvPjxwYXRoIGQ9Ik03IDJ2MiIgLz48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIHJ4PSIyIiAvPjxyZWN0IHg9IjgiIHk9IjgiIHdpZHRoPSI4IiBoZWlnaHQ9IjgiIHJ4PSIxIiAvPjwvc3ZnPg==" class="lucide lucide-cpu size-4 shrink-0 text-subtext" /><span class="truncate">Autoresearch</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWFycm93LXVwLXJpZ2h0IHNpemUtMy41IHNocmluay0wIHRleHQtbXV0ZWQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNyA3aDEwdjEwIiAvPjxwYXRoIGQ9Ik03IDE3IDE3IDciIC8+PC9zdmc+" class="lucide lucide-arrow-up-right size-3.5 shrink-0 text-muted" /></a>

</div>

</div>

</div>

<div class="flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-4">

<span class="flex cursor-default items-center gap-1.5 text-sm text-subtext" state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWV5ZSBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMi4wNjIgMTIuMzQ4YTEgMSAwIDAgMSAwLS42OTYgMTAuNzUgMTAuNzUgMCAwIDEgMTkuODc2IDAgMSAxIDAgMCAxIDAgLjY5NiAxMC43NSAxMC43NSAwIDAgMS0xOS44NzYgMCIgLz48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIzIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-eye size-4" />2k views</span>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXF1b3RlIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0xNiAzYTIgMiAwIDAgMC0yIDJ2NmEyIDIgMCAwIDAgMiAyIDEgMSAwIDAgMSAxIDF2MWEyIDIgMCAwIDEtMiAyIDEgMSAwIDAgMC0xIDF2MmExIDEgMCAwIDAgMSAxIDYgNiAwIDAgMCA2LTZWNWEyIDIgMCAwIDAtMi0yeiIgLz48cGF0aCBkPSJNNSAzYTIgMiAwIDAgMC0yIDJ2NmEyIDIgMCAwIDAgMiAyIDEgMSAwIDAgMSAxIDF2MWEyIDIgMCAwIDEtMiAyIDEgMSAwIDAgMC0xIDF2MmExIDEgMCAwIDAgMSAxIDYgNiAwIDAgMCA2LTZWNWEyIDIgMCAwIDAtMi0yeiIgLz48L3N2Zz4=" class="lucide lucide-quote size-4" />2 citations

<div class="ml-auto">

<div class="interactable-overlay bg-overlay">

</div>

<span class="truncate">v4</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgb3BhY2l0eS01MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 opacity-50" />

</div>

</div>

<div class="flex flex-col gap-3 px-5 py-5">

<div class="flex items-center justify-between gap-2">

## BibTeX

<div class="flex items-center gap-1">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNvcHkgc2l6ZS0zLjUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cmVjdCB3aWR0aD0iMTQiIGhlaWdodD0iMTQiIHg9IjgiIHk9IjgiIHJ4PSIyIiByeT0iMiIgLz48cGF0aCBkPSJNNCAxNmMtMS4xIDAtMi0uOS0yLTJWNGMwLTEuMS45LTIgMi0yaDEwYzEuMSAwIDIgLjkgMiAyIiAvPjwvc3ZnPg==" class="lucide lucide-copy size-3.5" />Copy

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb25zLXVwLWRvd24gc2l6ZS0zLjUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtNyAxNSA1IDUgNS01IiAvPjxwYXRoIGQ9Im03IDkgNS01IDUgNSIgLz48L3N2Zz4=" class="lucide lucide-chevrons-up-down size-3.5" />

</div>

</div>

<span class="block"><span class="text-custom-red">@misc</span>{li2026littlelearnerlanguagemodelspedagogically, <span class="text-custom-red">title</span>={<span class="text-syntax-value">LittleLearner: Language Models Under Pedagogically Controlled Knowledge Exposure</span>}, <span class="text-custom-red">author</span>={<span class="text-syntax-value">Fanfei Li and Jana Zeller and Manuel Prada-Corral and Thaddäus Wiedemer and Prasanna Mayilvahanan and Ryan Cotterell and Wieland Brendel</span>}, <span class="text-custom-red">year</span>={<span class="text-syntax-value">2026</span>}, <span class="text-custom-red">eprint</span>={<span class="text-syntax-value">2608.13545</span>}, <span class="text-custom-red">archivePrefix</span>={<span class="text-syntax-value">arXiv</span>}, <span class="text-custom-red">primaryClass</span>={<span class="text-syntax-value">cs.CL</span>}, <span class="text-custom-red">url</span>={<span class="text-syntax-value">https://arxiv.org/abs/2608.13545</span>}, }</span>

</div>

<div class="flex items-center justify-between gap-2 px-5 py-4">

## AI detection

<div class="interactable-overlay bg-overlay">

</div>

Analyze

</div>

<div class="flex flex-col gap-3 px-5 py-5">

<div class="flex items-center justify-between gap-2">

## Related papers

</div>

<div class="flex flex-col gap-3" aria-hidden="true">

<div class="flex gap-3">

<div class="animate-pulse bg-skeleton h-[57px] w-11 shrink-0 rounded">

</div>

<div class="flex min-w-0 flex-1 flex-col gap-1">

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

</div>

<div class="flex gap-3">

<div class="animate-pulse bg-skeleton h-[57px] w-11 shrink-0 rounded">

</div>

<div class="flex min-w-0 flex-1 flex-col gap-1">

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

</div>

</div>

</div>

<div class="flex gap-3">

<div class="animate-pulse bg-skeleton h-[57px] w-11 shrink-0 rounded">

</div>

<div class="flex min-w-0 flex-1 flex-col gap-1">

<div class="text-sm">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

</div>

</div>

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-2/3">

</div>

</div>

</div>

<div class="w-20 text-xs">

<div class="flex h-lh items-center">

<div class="animate-pulse rounded-md bg-skeleton h-[1em] w-full">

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

</div>

<div class="flex min-h-0 flex-1 flex-col sm:overflow-y-auto pointer-events-none invisible absolute inset-x-0 top-12 h-[calc(100dvh-48px)] w-auto sm:top-[53px] sm:right-[9px] sm:left-px sm:h-[calc(100dvh-62px)]" style="content-visibility:hidden" aria-hidden="true" inert="">

</div>

</div>

</div>

</div>

<div class="sticky bottom-(--page-card-gap) z-40 h-0">

</div>

</div>
