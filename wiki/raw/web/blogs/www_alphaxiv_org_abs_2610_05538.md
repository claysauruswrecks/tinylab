---
source_url: https://www.alphaxiv.org/abs/2610.05538
ingested: 2026-12-28
kind: web-capture
sha256: 5328ff18db600a24127709db97e3f0b54bb4d1b435fa8503f01b59927fa7f253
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

<a href="/abs/2610.05538" class="bg-bg relative shrink-0 cursor-pointer rounded-full transition-[color] data-highlighted:bg-overlay/10 data-highlighted:outline-hidden px-3 py-0.5 text-sm/6 font-normal text-custom-red active" data-active="true" data-status="active" aria-current="page">Abstract</a><a href="/pdf/2610.05538" class="relative shrink-0 cursor-pointer rounded-full transition-[color] data-highlighted:bg-overlay/10 data-highlighted:outline-hidden px-3 py-0.5 text-sm/6 font-normal text-text hover:text-custom-red" data-active="false">Paper</a>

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

Submitted 04 Oct 2026

</div>

<div class="flex items-center gap-3 ml-auto">

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWdsb2JlIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxjaXJjbGUgY3g9IjEyIiBjeT0iMTIiIHI9IjEwIj48L2NpcmNsZT48cGF0aCBkPSJNMTIgMmExNC41IDE0LjUgMCAwIDAgMCAyMCAxNC41IDE0LjUgMCAwIDAgMC0yMCIgLz48cGF0aCBkPSJNMiAxMmgyMCIgLz48L3N2Zz4=" class="lucide lucide-globe size-4" /><span class="uppercase">en</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTMiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtNiA5IDYgNiA2LTYiIC8+PC9zdmc+" class="lucide lucide-chevron-down size-3" />

</div>

</div>

# LiFT: Loop Flow Transformers

<div class="-mt-3 flex flex-wrap gap-2">

<span class="flex w-fit items-center gap-1.5 rounded-full bg-amber-soft px-2.5 py-1 text-xs font-medium text-amber-hard" tabindex="0" state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXRyb3BoeSBzaXplLTMuNSIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0xMCAxNC42NlYxN2ExIDEgMCAwIDEtMSAxIDIgMiAwIDAgMC0yIDJ2MiIgLz48cGF0aCBkPSJNMTQgMTQuNjZWMTdhMSAxIDAgMCAwIDEgMSAyIDIgMCAwIDEgMiAydjIiIC8+PHBhdGggZD0iTTE3LjkxNiAxMEgxOS41QTIuNSAyLjUgMCAwIDAgMjIgNy41VjVhMSAxIDAgMCAwLTEtMWgtMyIgLz48cGF0aCBkPSJNNCAyMmgxNiIgLz48cGF0aCBkPSJNNiA5YTYgNiAwIDAgMCAxMiAwVjNhMSAxIDAgMCAwLTEtMUg3YTEgMSAwIDAgMC0xIDF6IiAvPjxwYXRoIGQ9Ik02LjA4NCAxMEg0LjVBMi41IDIuNSAwIDAgMSAyIDcuNVY1YTEgMSAwIDAgMSAxLTFoMyIgLz48L3N2Zz4=" class="lucide lucide-trophy size-3.5" />\#20 in October</span>

</div>

<div class="group/byline flex flex-wrap items-center gap-2">

<a href="/organizations/university-of-amsterdam" class="flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" data-state="closed"><img src="https://user.assets.alphaxiv.org/organization-icons/019ffd90-1509-7bad-bd68-4590fbc981a0/48387995-72a5-49d7-9046-382ba4146f23/icon.webp" class="rounded-md bg-white object-contain size-6 shrink-0" />University of Amsterdam</a>

<div class="hidden group-has-[details[open]]/byline:contents">

</div>

<a href="/@mohammad-mahdi-derakhshani" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9bjdHbk9Kb0FBQUFKJmNpdHBpZD0xMg" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Mohammad Mahdi Derakhshani" /><span>Mohammad Mahdi <span class="inline-flex items-center gap-[0.15em]"><span class="[text-box:trim-both_cap_alphabetic]">Derakhshani</span><span class="relative inline-flex cursor-pointer rounded-full outline-offset-2 focus-visible:outline-2 focus-visible:outline-active-item" role="button" tabindex="0" aria-label="About researcher verification" type="button" aria-haspopup="dialog" aria-expanded="false" data-state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iVmVyaWZpZWQiIGNsYXNzPSJzaXplLTQgc2hyaW5rLTAiPjxwYXRoIGNsYXNzPSJmaWxsLWN1c3RvbS1yZWQiIGQ9Ik0zLjg1IDguNjJhNCA0IDAgMCAxIDQuNzgtNC43NyA0IDQgMCAwIDEgNi43NCAwIDQgNCAwIDAgMSA0Ljc4IDQuNzggNCA0IDAgMCAxIDAgNi43NCA0IDQgMCAwIDEtNC43NyA0Ljc4IDQgNCAwIDAgMS02Ljc1IDAgNCA0IDAgMCAxLTQuNzgtNC43NyA0IDQgMCAwIDEgMC02Ljc2WiIgLz48cGF0aCBjbGFzcz0iZmlsbC1hY3RpdmUtaXRlbS1mZyIgZD0ibTEwLjU0IDE2LjItMy43NC0zLjc0IDEuNDEtMS40MiAyLjI2IDIuMjYgNC44LTUuMjMgMS40NyAxLjM2eiIgLz48L3N2Zz4=" class="size-4 shrink-0" /></span></span></span></a><a href="/@pedro-curvo" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9YmZSYVhJNEFBQUFKJmNpdHBpZD0x" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Pedro M. P. Curvo" /><span>Pedro M. P. <span class="inline-flex items-center gap-[0.15em]"><span class="[text-box:trim-both_cap_alphabetic]">Curvo</span><span class="relative inline-flex cursor-pointer rounded-full outline-offset-2 focus-visible:outline-2 focus-visible:outline-active-item" role="button" tabindex="0" aria-label="About researcher verification" type="button" aria-haspopup="dialog" aria-expanded="false" data-state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iVmVyaWZpZWQiIGNsYXNzPSJzaXplLTQgc2hyaW5rLTAiPjxwYXRoIGNsYXNzPSJmaWxsLWN1c3RvbS1yZWQiIGQ9Ik0zLjg1IDguNjJhNCA0IDAgMCAxIDQuNzgtNC43NyA0IDQgMCAwIDEgNi43NCAwIDQgNCAwIDAgMSA0Ljc4IDQuNzggNCA0IDAgMCAxIDAgNi43NCA0IDQgMCAwIDEtNC43NyA0Ljc4IDQgNCAwIDAgMS02Ljc1IDAgNCA0IDAgMCAxLTQuNzgtNC43NyA0IDQgMCAwIDEgMC02Ljc2WiIgLz48cGF0aCBjbGFzcz0iZmlsbC1hY3RpdmUtaXRlbS1mZyIgZD0ibTEwLjU0IDE2LjItMy43NC0zLjc0IDEuNDEtMS40MiAyLjI2IDIuMjYgNC44LTUuMjMgMS40NyAxLjM2eiIgLz48L3N2Zz4=" class="size-4 shrink-0" /></span></span></span></a><a href="/@gertjan-burghouts" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9ek42YWZ3d0FBQUFKJmNpdHBpZD05" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Gertjan J. Burghouts" /><span>Gertjan J. <span class="inline-flex items-center gap-[0.15em]"><span class="[text-box:trim-both_cap_alphabetic]">Burghouts</span><span class="relative inline-flex cursor-pointer rounded-full outline-offset-2 focus-visible:outline-2 focus-visible:outline-active-item" role="button" tabindex="0" aria-label="About researcher verification" type="button" aria-haspopup="dialog" aria-expanded="false" data-state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iVmVyaWZpZWQiIGNsYXNzPSJzaXplLTQgc2hyaW5rLTAiPjxwYXRoIGNsYXNzPSJmaWxsLWN1c3RvbS1yZWQiIGQ9Ik0zLjg1IDguNjJhNCA0IDAgMCAxIDQuNzgtNC43NyA0IDQgMCAwIDEgNi43NCAwIDQgNCAwIDAgMSA0Ljc4IDQuNzggNCA0IDAgMCAxIDAgNi43NCA0IDQgMCAwIDEtNC43NyA0Ljc4IDQgNCAwIDAgMS02Ljc1IDAgNCA0IDAgMCAxLTQuNzgtNC43NyA0IDQgMCAwIDEgMC02Ljc2WiIgLz48cGF0aCBjbGFzcz0iZmlsbC1hY3RpdmUtaXRlbS1mZyIgZD0ibTEwLjU0IDE2LjItMy43NC0zLjc0IDEuNDEtMS40MiAyLjI2IDIuMjYgNC44LTUuMjMgMS40NyAxLjM2eiIgLz48L3N2Zz4=" class="size-4 shrink-0" /></span></span></span></a><a href="/@jan-willem-van-de-meent" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9YUNHc2ZVQUFBQUFKJmNpdHBpZD0z" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Jan-Willem van de Meent" /><span>Jan-Willem van de <span class="inline-flex items-center gap-[0.15em]"><span class="[text-box:trim-both_cap_alphabetic]">Meent</span><span class="relative inline-flex cursor-pointer rounded-full outline-offset-2 focus-visible:outline-2 focus-visible:outline-active-item" role="button" tabindex="0" aria-label="About researcher verification" type="button" aria-haspopup="dialog" aria-expanded="false" data-state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iVmVyaWZpZWQiIGNsYXNzPSJzaXplLTQgc2hyaW5rLTAiPjxwYXRoIGNsYXNzPSJmaWxsLWN1c3RvbS1yZWQiIGQ9Ik0zLjg1IDguNjJhNCA0IDAgMCAxIDQuNzgtNC43NyA0IDQgMCAwIDEgNi43NCAwIDQgNCAwIDAgMSA0Ljc4IDQuNzggNCA0IDAgMCAxIDAgNi43NCA0IDQgMCAwIDEtNC43NyA0Ljc4IDQgNCAwIDAgMS02Ljc1IDAgNCA0IDAgMCAxLTQuNzgtNC43NyA0IDQgMCAwIDEgMC02Ljc2WiIgLz48cGF0aCBjbGFzcz0iZmlsbC1hY3RpdmUtaXRlbS1mZyIgZD0ibTEwLjU0IDE2LjItMy43NC0zLjc0IDEuNDEtMS40MiAyLjI2IDIuMjYgNC44LTUuMjMgMS40NyAxLjM2eiIgLz48L3N2Zz4=" class="size-4 shrink-0" /></span></span></span></a><a href="/@cees-g-m-snoek" class="min-w-0 align-middle flex h-9 items-center gap-2 rounded-full bg-surface px-4 text-sm text-text pl-1.5 hover:text-custom-red" rel="author" data-state="closed"><img src="https://proxy.assets.alphaxiv.org/aHR0cHM6Ly9zY2hvbGFyLmdvb2dsZXVzZXJjb250ZW50LmNvbS9jaXRhdGlvbnM_dmlld19vcD12aWV3X3Bob3RvJnVzZXI9MHVLZGJzY0FBQUFKJmNpdHBpZD0xMg" class="object-cover shrink-0 rounded-full text-[9px] size-6" loading="lazy" alt="Cees G. M. Snoek" /><span>Cees G. M. <span class="inline-flex items-center gap-[0.15em]"><span class="[text-box:trim-both_cap_alphabetic]">Snoek</span><span class="relative inline-flex cursor-pointer rounded-full outline-offset-2 focus-visible:outline-2 focus-visible:outline-active-item" role="button" tabindex="0" aria-label="About researcher verification" type="button" aria-haspopup="dialog" aria-expanded="false" data-state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iVmVyaWZpZWQiIGNsYXNzPSJzaXplLTQgc2hyaW5rLTAiPjxwYXRoIGNsYXNzPSJmaWxsLWN1c3RvbS1yZWQiIGQ9Ik0zLjg1IDguNjJhNCA0IDAgMCAxIDQuNzgtNC43NyA0IDQgMCAwIDEgNi43NCAwIDQgNCAwIDAgMSA0Ljc4IDQuNzggNCA0IDAgMCAxIDAgNi43NCA0IDQgMCAwIDEtNC43NyA0Ljc4IDQgNCAwIDAgMS02Ljc1IDAgNCA0IDAgMCAxLTQuNzgtNC43NyA0IDQgMCAwIDEgMC02Ljc2WiIgLz48cGF0aCBjbGFzcz0iZmlsbC1hY3RpdmUtaXRlbS1mZyIgZD0ibTEwLjU0IDE2LjItMy43NC0zLjc0IDEuNDEtMS40MiAyLjI2IDIuMjYgNC44LTUuMjMgMS40NyAxLjM2eiIgLz48L3N2Zz4=" class="size-4 shrink-0" /></span></span></span></a>

<div class="hidden group-has-[details[open]]/byline:contents">

</div>

</div>

</div>

<div class="section flex flex-col gap-3">

## Abstract

<div class="prose-selection-surface" tabindex="-1" lang="en" dir="ltr" style="--prose-selection-color:#FFD70040">

We introduce Loop Flow Transformers (LiFT), a family of looped generative models that scales computation by repeatedly applying a shared Diffusion Transformer (DiT) core, with only light changes to the standard architecture. Rather than asking every recurrent step for the final prediction, LiFT trains each step with a single regression target: a point on a straight path from the model's initial estimate to the flow-matching target. Because we index these targets by a continuous depth coordinate, a trained model can loop far beyond its training depth with no retraining, early exits, or other modifications. In our experiments, these longer rollouts improve generation,<sup>\[p8\]</sup> so inference computation can grow without adding parameters. On ImageNet at 256x256, LiFT-L/2 achieves an FID 3.34 points lower than our dense DiT-XL/2 baseline while using approximately 60% fewer parameters, 32% fewer training FLOPs, and 52% fewer inference FLOPs.

</div>

Show more

</div>

<div class="flex flex-wrap items-center gap-3 [&+#overview]:pt-8 [&+#article]:pt-8">

<div class="grid basis-full grid-cols-4 items-center gap-3 sm:contents">

<a href="/pdf/2610.05538" class="shrink-0 cursor-pointer text-sm/5 whitespace-nowrap transition-colors duration-150 disabled:pointer-events-none bg-custom-red text-active-item-fg hover:bg-custom-red/90 disabled:bg-custom-red-muted disabled:opacity-100 flex h-10 items-center justify-center gap-2 rounded-full px-4 font-medium max-sm:col-span-4 max-sm:w-full"></a>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWZpbGUtdGV4dCBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNiAyMmEyIDIgMCAwIDEtMi0yVjRhMiAyIDAgMCAxIDItMmg4YTIuNCAyLjQgMCAwIDEgMS43MDQuNzA2bDMuNTg4IDMuNTg4QTIuNCAyLjQgMCAwIDEgMjAgOHYxMmEyIDIgMCAwIDEtMiAyeiIgLz48cGF0aCBkPSJNMTQgMnY1YTEgMSAwIDAgMCAxIDFoNSIgLz48cGF0aCBkPSJNMTAgOUg4IiAvPjxwYXRoIGQ9Ik0xNiAxM0g4IiAvPjxwYXRoIGQ9Ik0xNiAxN0g4IiAvPjwvc3ZnPg==" class="lucide lucide-file-text size-4" />View Paper

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXRodW1icy11cCBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMTUgNS44OCAxNCAxMGg1LjgzYTIgMiAwIDAgMSAxLjkyIDIuNTZsLTIuMzMgOEEyIDIgMCAwIDEgMTcuNSAyMkg0YTIgMiAwIDAgMS0yLTJ2LThhMiAyIDAgMCAxIDItMmgyLjc2YTIgMiAwIDAgMCAxLjc5LTEuMTFMMTIgMmEzLjEzIDMuMTMgMCAwIDEgMyAzLjg4WiIgLz48cGF0aCBkPSJNNyAxMHYxMiIgLz48L3N2Zz4=" class="lucide lucide-thumbs-up size-4" /><span class="inline-block">222</span>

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

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLW1lc3NhZ2UtY2lyY2xlIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0yLjk5MiAxNi4zNDJhMiAyIDAgMCAxIC4wOTQgMS4xNjdsLTEuMDY1IDMuMjlhMSAxIDAgMCAwIDEuMjM2IDEuMTY4bDMuNDEzLS45OThhMiAyIDAgMCAxIDEuMDk5LjA5MiAxMCAxMCAwIDEgMC00Ljc3Ny00LjcxOSIgLz48L3N2Zz4=" class="lucide lucide-message-circle size-4" /><a href="https://pedrocurvo-lift.hf.space/" class="inline-flex shrink-0 cursor-pointer items-center justify-center rounded-full font-medium whitespace-nowrap transition-colors duration-150 disabled:pointer-events-none disabled:opacity-50 bg-surface text-text hover:bg-surface-alt h-10 gap-2 px-4 text-base max-sm:w-full max-sm:justify-center max-sm:px-0 xl:hidden max-w-full max-md:hidden" target="_blank" rel="noreferrer" title="HF (Demo)"></a>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWdsb2JlIHNpemUtNCBzaHJpbmstMCB0ZXh0LXN1YnRleHQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCI+PC9jaXJjbGU+PHBhdGggZD0iTTEyIDJhMTQuNSAxNC41IDAgMCAwIDAgMjAgMTQuNSAxNC41IDAgMCAwIDAtMjAiIC8+PHBhdGggZD0iTTIgMTJoMjAiIC8+PC9zdmc+" class="lucide lucide-globe size-4 shrink-0 text-subtext" /><span class="truncate">HF (Demo)</span>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXF1b3RlIHNpemUtNCBzaHJpbmstMCB0ZXh0LXN1YnRleHQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMTYgM2EyIDIgMCAwIDAtMiAydjZhMiAyIDAgMCAwIDIgMiAxIDEgMCAwIDEgMSAxdjFhMiAyIDAgMCAxLTIgMiAxIDEgMCAwIDAtMSAxdjJhMSAxIDAgMCAwIDEgMSA2IDYgMCAwIDAgNi02VjVhMiAyIDAgMCAwLTItMnoiIC8+PHBhdGggZD0iTTUgM2EyIDIgMCAwIDAtMiAydjZhMiAyIDAgMCAwIDIgMiAxIDEgMCAwIDEgMSAxdjFhMiAyIDAgMCAxLTIgMiAxIDEgMCAwIDAtMSAxdjJhMSAxIDAgMCAwIDEgMSA2IDYgMCAwIDAgNi02VjVhMiAyIDAgMCAwLTItMnoiIC8+PC9zdmc+" class="lucide lucide-quote size-4 shrink-0 text-subtext" />Cite

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWVsbGlwc2lzIGx1Y2lkZS1tb3JlLWhvcml6b250YWwgc2l6ZS00IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iMTkiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iNSIgY3k9IjEyIiByPSIxIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-ellipsis lucide-more-horizontal size-4" />

</div>

</div>

<div class="flex flex-col gap-3">

<div class="section flex flex-col gap-3">

<div class="flex items-center justify-between gap-4">

## From the authors

<a href="https://x.com/pmpcurvo/status/2107441435020575049" class="flex items-center gap-1.5 text-sm text-custom-red hover:underline" target="_blank" rel="noreferrer"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSIwIDAgMjQgMjQiIGFyaWEtaGlkZGVuPSJ0cnVlIiBmaWxsPSJjdXJyZW50Q29sb3IiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgY2xhc3M9InNpemUtNCB0ZXh0LXRleHQiPjxwYXRoIGQ9Ik0xOC4yNDQgMi4yNWgzLjMwOGwtNy4yMjcgOC4yNiA4LjUwMiAxMS4yNEgxNi4xN2wtNS4yMTQtNi44MTdMNC45OSAyMS43NUgxLjY4bDcuNzMtOC44MzVMMS4yNTQgMi4yNUg4LjA4bDQuNzEzIDYuMjMxem0tMS4xNjEgMTcuNTJoMS44MzNMNy4wODQgNC4xMjZINS4xMTd6IiAvPjwvc3ZnPg==" class="size-4 text-text" />View full on X<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tcmlnaHQgc2l6ZS00IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0ibTkgMTggNi02LTYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-right size-4" /></a>

</div>

<div class="relative flex flex-col rounded-2xl border border-border bg-panel-alt px-6 py-6">

<div class="flex flex-col">

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<a href="https://x.com/pmpcurvo" class="flex w-fit flex-col leading-tight" target="_blank" rel="noreferrer"><span class="font-medium text-text hover:underline">Pedro</span><span class="text-sm text-subtext">@pmpcurvo</span></a>

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

♾️ LiFT: Loop Flow Transformers 🧵👇

Diffusion models usually spend more inference compute by taking more sampling steps. What if we could also spend compute inside each step?

LiFT turns part of a DiT into a recurrent core, letting us scale depth at inference with only a small architectural change. On ImageNet, it beats dense DiT-XL/2 with 3.34 lower FID, while using 60% fewer parameters, 32% fewer training FLOPs, and 52% fewer inference FLOPs.

Jointly led with Mohammad Mahdi Derakhshani 👑(<a href="https://x.com/mmderakhshani" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@mmderakhshani</a>)

And amazing supervisors Cees Snoek (<a href="https://x.com/cgmsnoek" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@cgmsnoek</a>), Jan-Willem van de Meent (<a href="https://x.com/jwvdm" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@jwvdm</a>) and Gertjan J. Burghouts (<a href="https://x.com/gjburghouts" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@gjburghouts</a>)

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[1/9 🧵\]

♾️ Diffusion Transformers can scale in two ways: by making the network larger, or by evaluating it more times during sampling (= more integration steps).

Looped transformers suggest a third possibility: reuse the same parameters repeatedly, increasing executed depth without increasing model size.

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[2/9 🧵\]

⏱️ In flow matching, this gives us two different ways to spend inference compute:

More integration steps improve how accurately we follow the learned flow through generative time.

More loops improve the velocity estimate produced within each step.

One axis is time; the other is depth.

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

</div>

<span class="flex h-9 items-center gap-1.5 rounded-full border border-border bg-panel px-4 text-sm font-medium text-text shadow-sm transition-colors hover:text-custom-red"><span class="group-open:hidden">Show full thread</span><span class="hidden group-open:inline">Show less</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgZ3JvdXAtb3BlbjpoaWRkZW4iIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtNiA5IDYgNiA2LTYiIC8+PC9zdmc+" class="lucide lucide-chevron-down size-4 group-open:hidden" /><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tdXAgaGlkZGVuIHNpemUtNCBncm91cC1vcGVuOmJsb2NrIiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0ibTE4IDE1LTYtNi02IDYiIC8+PC9zdmc+" class="lucide lucide-chevron-up hidden size-4 group-open:block" /></span>

<div class="order-1 flex flex-col">

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[3/9 🧵\]

🔁 The catch, however, is that simply looping a generative transformer does not mean we can keep adding loops at inference.

Some existing approaches ask each intermediate prediction in the loop to recover the final output. But beyond the depth seen during training, additional recurrence quickly stops helping, or can even hurt.

</div>

<div class="@container flex gap-2 overflow-x-auto">

<img src="https://tweet-media.assets.alphaxiv.org/01a11127-b8a3-7055-b5e0-50ceefbe8677" class="w-auto max-w-none shrink-0 rounded-xl border border-border bg-bg object-contain" style="height:clamp(0px, (100cqw - 0 * 0.5rem) / 1, 420px);aspect-ratio:1080 / 1080;cursor:pointer" loading="lazy" decoding="async" width="1080" height="1080" />

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[4/9 🧵\]

🛗 LiFT does this differently: we give each loop a different task.

We start from the model’s initial velocity estimate and connect it to the flow-matching target. Then, instead of asking every loop to predict the target, each loop (k) predicts its own point along that path.

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[5/9 🧵\]

📍 The important detail is that (s) is continuous.

During training, we randomly sample intermediate depth coordinates. At inference, we can choose a new grid with however many loops we want.

So the model does not learn “loop 1,” “loop 2,” or “loop 3.” It learns where it is along a continuous correction trajectory.

This makes depth extrapolation possible.

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[6/9 🧵\]

📉 For example, our LiFT-XL/2 R12 model is trained with only 2 loops.

At 2 loops: FID 17.07

At 16 loops: FID 9.31

That is an 8× increase in recurrent depth at inference, with no retraining.

We observe the same behavior across several models.

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[7/9 🧵\]

🚀 More recurrence is also not simply buying quality by spending more inference compute.

At L/2 and XL/2 scale, smaller recurrent models can surpass much larger dense DiTs.

LiFT-L/2 reaches FID 10.95, versus 14.30 for our dense DiT-XL/2, while using roughly 60% fewer parameters, 32% less training compute, and 52% less inference compute.

</div>

<div class="@container flex gap-2 overflow-x-auto">

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[8/9 🧵\]

⚖️ Now, loops do not replace integration steps, and integration steps do not replace loops.

They are complementary: the best allocation of inference compute balances depth and time.

</div>

<div class="@container flex gap-2 overflow-x-auto">

<img src="https://tweet-media.assets.alphaxiv.org/01a11127-c1ff-71c8-975f-345060896f18" class="w-auto max-w-none shrink-0 rounded-xl border border-border bg-bg object-contain" style="height:clamp(0px, (100cqw - 0 * 0.5rem) / 1, 420px);aspect-ratio:1080 / 1080;cursor:pointer" loading="lazy" decoding="async" width="1080" height="1080" />

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

\[9/9 🧵\]

🧠 What we find most interesting is that recurrence makes computational depth adjustable at inference.

A single checkpoint can run shallow when compute is scarce and much deeper when more compute is available, without changing its parameters or retraining.

This lets a smaller recurrent model reach (and even surpass) the quality of a much larger dense one. And since s is continuous, this opens doors to a bunch of developments

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

LiFT: Loop in Depth, Flow in Time. ♾️

📃 <a href="/pdf/2610.05538" class="text-custom-red hover:underline">Read PDF</a>

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

<div class="w-px flex-1 bg-border">

</div>

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5 pb-8">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

We also have a small HF demo:

<a href="https://huggingface.co/spaces/pedrocurvo/LiFT" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">huggingface.co/spaces/pedrocu…</a>

</div>

</div>

</div>

<div class="flex gap-3">

<div class="flex flex-col items-center gap-2">

[<img src="https://tweet-media.assets.alphaxiv.org/01a11127-a9cc-7fd7-96c5-2cb57a823707" class="object-cover size-9 shrink-0 rounded-full text-xs" loading="lazy" alt="Pedro" />](/@pedro-curvo)

</div>

<div class="flex min-w-0 flex-1 flex-col gap-3 pt-0.5">

<div class="wrap-break-word text-text [&_p:not(:last-child)]:mb-3">

tagging people who might be interested: <a href="https://x.com/FEijkelboom" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@FEijkelboom</a> <a href="https://x.com/ValentinDeBort1" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@ValentinDeBort1</a> <a href="https://x.com/sedielem" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@sedielem</a> <a href="https://x.com/jw9730" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@jw9730</a> <a href="https://x.com/wenhaocha1" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@wenhaocha1</a> <a href="https://x.com/AlexiGlad" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@AlexiGlad</a> <a href="https://x.com/zhihanyang_" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@zhihanyang_</a> <a href="https://x.com/huskydogewoof" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@huskydogewoof</a> <a href="https://x.com/onloglogn" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@onloglogn</a> <a href="https://x.com/osclsd" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@osclsd</a> <a href="https://x.com/LucaAmb" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@LucaAmb</a> <a href="https://x.com/robrombach" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@robrombach</a> <a href="https://x.com/msalbergo" class="text-custom-red hover:underline" target="_blank" rel="noreferrer">@msalbergo</a>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div id="overview" class="section flex scroll-mt-10 sm:scroll-mt-22 flex-col gap-5">

<div class="flex flex-col gap-4">

<div class="flex items-center gap-1 h-11">

<div class="flex min-w-0 grow items-center gap-2 pr-3">

## AI Overview

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNpcmNsZS1xdWVzdGlvbi1tYXJrIGx1Y2lkZS1oZWxwLWNpcmNsZSBsdWNpZGUtY2lyY2xlLWhlbHAgc2l6ZS0zLjUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCI+PC9jaXJjbGU+PHBhdGggZD0iTTkuMDkgOWEzIDMgMCAwIDEgNS44MyAxYzAgMi0zIDMtMyAzIiAvPjxwYXRoIGQ9Ik0xMiAxN2guMDEiIC8+PC9zdmc+" class="lucide lucide-circle-question-mark lucide-help-circle lucide-circle-help size-3.5" />

</div>

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNvcHkgc2l6ZS0zLjUiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cmVjdCB3aWR0aD0iMTQiIGhlaWdodD0iMTQiIHg9IjgiIHk9IjgiIHJ4PSIyIiByeT0iMiIgLz48cGF0aCBkPSJNNCAxNmMtMS4xIDAtMi0uOS0yLTJWNGMwLTEuMS45LTIgMi0yaDEwYzEuMSAwIDIgLjkgMiAyIiAvPjwvc3ZnPg==" class="lucide lucide-copy size-3.5" />Copy

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXBlbmNpbCBzaXplLTMuNSIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0yMS4xNzQgNi44MTJhMSAxIDAgMCAwLTMuOTg2LTMuOTg3TDMuODQyIDE2LjE3NGEyIDIgMCAwIDAtLjUuODNsLTEuMzIxIDQuMzUyYS41LjUgMCAwIDAgLjYyMy42MjJsNC4zNTMtMS4zMmEyIDIgMCAwIDAgLjgzLS40OTd6IiAvPjxwYXRoIGQ9Im0xNSA1IDQgNCIgLz48L3N2Zz4=" class="lucide lucide-pencil size-3.5" />Edit

<div class="interactable-overlay bg-overlay">

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWVsbGlwc2lzIGx1Y2lkZS1tb3JlLWhvcml6b250YWwgc2l6ZS00IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iMTkiIGN5PSIxMiIgcj0iMSI+PC9jaXJjbGU+PGNpcmNsZSBjeD0iNSIgY3k9IjEyIiByPSIxIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-ellipsis lucide-more-horizontal size-4" />

</div>

<div class="relative grid grid-cols-1">

<div class="col-start-1 row-start-2">

<div class="prose-selection-surface [&_img]:mx-auto [&_img]:block [&_img]:h-auto [&_img]:max-h-[500px] [&_img]:rounded-none [&_img]:object-contain [&_figure>img]:min-w-[min(100%,520px)] [&_video]:object-contain" tabindex="-1" lang="en" dir="ltr" style="--prose-selection-color:#FFD70040">

<div class="markdown-content blog-post mx-auto w-full max-w-[1000px]">

A class-conditional image generator starts from noise and produces an image for a requested ImageNet category. A Diffusion Transformer (DiT) normally follows a learned flow from noise toward an image, using repeated integration steps. There are two familiar ways to spend more compute. A larger dense model costs more parameters to store. Taking more flow steps can stop helping once the velocity estimate, rather than integration error, limits quality.

LiFT tries a third option. Within each step, it lets a shared transformer core revisit the same noisy estimate. Each pass refines the model's velocity estimate, instead of every pass being asked for the final answer. The authors call the distinction “loop in depth, flow in time.”<sup>\[p2\]</sup> In selected examples and in aggregate evaluation, a LiFT checkpoint run with more loops can outperform a larger dense DiT at lower inference cost.

<figure class="mt-4 mb-8">
<img src="https://paper-assets.alphaxiv.org/paper-figures/01a10fce-9158-7161-a0dd-6ddd9f330a2c/01a11058-eb4b-7bf5-b9c1-09e800107920.png" title="Grid of generated animal images comparing LiFT and dense model columns" class="mx-auto block h-auto max-w-full rounded-lg" style="cursor:pointer" data-paper-page="13" width="524" height="625" alt="Grid of generated animal images comparing LiFT and dense model columns" />
<figcaption>LiFT-L/2 R10 at 50 integration steps with 2, 8, and 16 loops (8.07, 28.24, 55.14 inference TFLOPs per image), beside dense L/2 at 50, 100, and 250 steps (8.07, 16.14, 40.35 TFLOPs). Within each row, class and initial noise are paired across columns. These are selected examples, not a statistical test; the paper's FID comparison is an aggregate measure.
<sup>[p13]</sup></figcaption>
</figure>

## <span class="relative block pr-8 sm:pr-9 pl-7 sm:pl-0"><a href="#a-correction-path-for-each-loop" class="absolute top-1/2 left-0 flex size-5 -translate-y-1/2 items-center justify-center rounded-sm text-subtext/50 transition-[color,opacity] duration-150 hover:text-custom-red focus-visible:text-custom-red sm:-left-7 sm:opacity-0 sm:group-hover/heading:text-custom-red sm:group-hover/heading:opacity-100 sm:focus-visible:opacity-100" data-heading-control="true" aria-label="Jump to section" title="Jump to section"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWxpbmstMiBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNOSAxN0g3QTUgNSAwIDAgMSA3IDdoMiIgLz48cGF0aCBkPSJNMTUgN2gyYTUgNSAwIDEgMSAwIDEwaC0yIiAvPjxsaW5lIHgxPSI4IiB4Mj0iMTYiIHkxPSIxMiIgeTI9IjEyIj48L2xpbmU+PC9zdmc+" class="lucide lucide-link-2 size-4" /></a><span class="shrink cursor-copy" state="closed">A correction path for each loop</span></span>

LiFT nests two processes. Flow integration advances the noisy image toward data in outer time. Recurrent loops repeatedly process the same input within one velocity evaluation.

At each outer step, LiFT starts a fresh prelude state and then reuses its shared core. The prelude representation is reinjected at each core pass, and the current depth coordinate conditions the core.<sup>\[p6\]</sup> A shared readout produces velocity estimates along the way.

The training target gives each loop a distinct job. The initial estimate is detached as an anchor, and a straight path runs from that anchor to the flow-matching velocity target. Each loop is supervised to predict the point on that path matching its depth coordinate. The final loop has coordinate 1 and is therefore trained on the full flow-matching target.<sup>\[p4\]\[p5\]</sup>

During training, randomly sampled, sorted interior coordinates vary. Inference uses a uniform grid from 0 to 1. The number of inference loops can therefore change without retraining, while retaining the endpoint.<sup>\[p6\]</sup> Additional loops are not guaranteed to improve every checkpoint or setting.

<figure class="mt-4 mb-8">
<img src="https://paper-assets.alphaxiv.org/paper-figures/01a10fce-9158-7161-a0dd-6ddd9f330a2c/01a11058-e0fc-7d38-ac9d-62d7c2d0d22a.png" title="Four-panel diagram of LiFT&#39;s outer flow steps and inner recurrent loops" class="mx-auto block h-auto max-w-full rounded-lg" style="cursor:pointer" data-paper-page="5" width="512" height="352" alt="Four-panel diagram of LiFT&#39;s outer flow steps and inner recurrent loops" />
<figcaption>(a) The outer sampler moves from noise <span class="katex"><span class="katex-mathml"><span class="math inline"><em>x</em><sub>0</sub></span></span></span> through <span class="katex"><span class="katex-mathml"><span class="math inline"><em>x</em><sub><em>t</em></sub></span></span></span> to data <span class="katex"><span class="katex-mathml"><span class="math inline"><em>x</em><sub>1</sub></span></span></span>. (b) One velocity call expands into a prelude, shared-core blocks at coordinates <span class="katex"><span class="katex-mathml"><span class="math inline"><em>s</em><sub>1</sub>, <em>s</em><sub>2</sub>, …, <em>s</em><sub><em>K</em></sub> = 1</span></span></span>, and readouts <span class="katex"><span class="katex-mathml"><span class="math inline"><em>u</em><sub>0</sub></span></span></span> through <span class="katex"><span class="katex-mathml"><span class="math inline"><em>u</em><sub><em>K</em></sub></span></span></span>. (c) A prediction-space path runs from the detached initial estimate <span class="katex"><span class="katex-mathml"><span class="math inline"><em>b</em></span></span></span> to target <span class="katex"><span class="katex-mathml"><span class="math inline"><em>u</em><sup>⋆</sup></span></span></span>. (d) Randomly sampled, sorted training coordinates (<span class="katex"><span class="katex-mathml"><span class="math inline"><em>K</em><sub>train</sub> = 3</span></span></span>) contrast with a uniform inference grid (<span class="katex"><span class="katex-mathml"><span class="math inline"><em>K</em><sub>inf</sub> = 4</span></span></span>). Normalization and first reinjection of <span class="katex"><span class="katex-mathml"><span class="math inline"><em>h</em><sub>0</sub></span></span></span> are omitted for clarity.
<sup>[p5]</sup></figcaption>
</figure>

## <span class="relative block pr-8 sm:pr-9 pl-7 sm:pl-0"><a href="#what-the-compute-comparisons-establish" class="absolute top-1/2 left-0 flex size-5 -translate-y-1/2 items-center justify-center rounded-sm text-subtext/50 transition-[color,opacity] duration-150 hover:text-custom-red focus-visible:text-custom-red sm:-left-7 sm:opacity-0 sm:group-hover/heading:text-custom-red sm:group-hover/heading:opacity-100 sm:focus-visible:opacity-100" data-heading-control="true" aria-label="Jump to section" title="Jump to section"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWxpbmstMiBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNOSAxN0g3QTUgNSAwIDAgMSA3IDdoMiIgLz48cGF0aCBkPSJNMTUgN2gyYTUgNSAwIDEgMSAwIDEwaC0yIiAvPjxsaW5lIHgxPSI4IiB4Mj0iMTYiIHkxPSIxMiIgeTI9IjEyIj48L2xpbmU+PC9zdmc+" class="lucide lucide-link-2 size-4" /></a><span class="shrink cursor-copy" state="closed">What the compute comparisons establish</span></span>

The comparisons use three settings:

- <span class="katex"><span class="katex-mathml">$`K_{\text{train}}`$</span></span>: loops used in training.
- <span class="katex"><span class="katex-mathml">$`K_{\text{inf}}`$</span></span>: loops used at inference.
- <span class="katex"><span class="katex-mathml">$`T`$</span></span>: outer integration steps.

The metric is FID (Fréchet Inception Distance), which compares generated and reference image-feature distributions; lower is better. Each setting's FID was computed on 50,000 generated images with the official ADM evaluator, without classifier-free guidance.<sup>\[p7\]</sup>

**Beyond training depth.** XL/2 R12 was trained with two loops. With <span class="katex"><span class="katex-mathml">$`T`$</span></span> held at 50, it improves from FID 17.07 at its training depth to FID 9.31 at 16 inference loops.<sup>\[p9\]</sup> This holds for that checkpoint and tested sweep. Single-block cores plateau, and the strongest improvements are associated with larger cores.<sup>\[p8\]</sup>

**Against a larger dense model.** The headline task is class-conditional ImageNet-1k at 256×256:

- LiFT-L/2 R10, trained with two loops and run at eight loops with 50 Euler integration steps, attains FID 10.95 at 28.24 TFLOPs per image.
- Dense DiT-XL/2 at 250 integration steps attains FID 14.30 at 59.31 TFLOPs per image.

This comparison is across backbone scales. Both models use the same training-token budget, but their training computation differs. LiFT uses 270.24M parameters and 61.98 EFLOPs of training compute; dense XL/2 uses 674.82M parameters and 91.10 EFLOPs. The reported advantage is 3.34 FID points, approximately 60% fewer parameters, 52% fewer inference FLOPs, and 32% fewer training FLOPs. It is not a measured speedup or lower latency.<sup>\[p10\]</sup>

Two qualifications apply. At training depth, LiFT still trails a same-scale dense model with comparable executed depth. The dense model also remains stronger at B/2.<sup>\[p9\]</sup>

<figure class="mt-4 mb-8">
<img src="https://paper-assets.alphaxiv.org/paper-figures/01a10fce-9158-7161-a0dd-6ddd9f330a2c/01a11058-e09a-7dfc-be49-a2dc895870ca.png" title="Three panels plotting FID against inference TFLOPs for B/2, L/2, and XL/2" class="mx-auto block h-auto max-w-full rounded-lg" style="cursor:pointer" data-paper-page="10" width="486" height="238" alt="Three panels plotting FID against inference TFLOPs for B/2, L/2, and XL/2" />
<figcaption>FID (lower is better) against inference TFLOPs per image, log scale, for B/2, L/2, and XL/2. Solid LiFT curves hold <span class="katex"><span class="katex-mathml"><span class="math inline"><em>T</em> = 50</span></span></span> while varying <span class="katex"><span class="katex-mathml"><span class="math inline"><em>K</em><sub>inf</sub></span></span></span>; dotted dense curves vary <span class="katex"><span class="katex-mathml"><span class="math inline"><em>T</em></span></span></span>. Rings mark training depth. Training FLOPs are matched within each model scale only.
<sup>[p10]</sup></figcaption>
</figure>

## <span class="relative block pr-8 sm:pr-9 pl-7 sm:pl-0"><a href="#contribution-and-boundaries" class="absolute top-1/2 left-0 flex size-5 -translate-y-1/2 items-center justify-center rounded-sm text-subtext/50 transition-[color,opacity] duration-150 hover:text-custom-red focus-visible:text-custom-red sm:-left-7 sm:opacity-0 sm:group-hover/heading:text-custom-red sm:group-hover/heading:opacity-100 sm:focus-visible:opacity-100" data-heading-control="true" aria-label="Jump to section" title="Jump to section"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWxpbmstMiBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNOSAxN0g3QTUgNSAwIDAgMSA3IDdoMiIgLz48cGF0aCBkPSJNMTUgN2gyYTUgNSAwIDEgMSAwIDEwaC0yIiAvPjxsaW5lIHgxPSI4IiB4Mj0iMTYiIHkxPSIxMiIgeTI9IjEyIj48L2xpbmU+PC9zdmc+" class="lucide lucide-link-2 size-4" /></a><span class="shrink cursor-copy" state="closed">Contribution and boundaries</span></span>

LiFT shows that assigning each loop its own target along a correction path can turn extra recurrent depth into a useful compute knob. With L/2 and XL/2 cores, this can beat dense models at lower inference cost.

More loops are not a universal allocation rule. For LiFT-L/2 R10, <span class="katex"><span class="katex-mathml">$`T=10`$</span></span> with <span class="katex"><span class="katex-mathml">$`K_{\text{inf}}=16`$</span></span> was both more expensive and worse than <span class="katex"><span class="katex-mathml">$`T=25`$</span></span> with <span class="katex"><span class="katex-mathml">$`K_{\text{inf}}=4`$</span></span>. The best setting balances inner depth and outer integration steps.<sup>\[p10\]</sup>

The evidence covers class-conditional 256×256 image generation without classifier-free guidance. It does not establish hardware latency, energy, or memory savings, or transfer to other modalities or guided sampling.<sup>\[p14\]</sup> Each result comes from one training run and one sample set, and small FID differences were not tested for statistical significance.<sup>\[p19\]</sup>

</div>

</div>

</div>

</div>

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

<div class="section flex flex-col gap-3 xl:hidden">

## Similar papers

<div class="-mx-4 scrollbar-hide flex gap-4 overflow-x-auto px-4 pb-1 sm:-mx-6 sm:px-6">

<img src="https://thumbnails.assets.alphaxiv.org/512/019ed363-f919-7b95-9a04-f847291af6d3.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019ed363-f919-7b95-9a04-f847291af6d3.png 64w, https://thumbnails.assets.alphaxiv.org/256/019ed363-f919-7b95-9a04-f847291af6d3.png 256w, https://thumbnails.assets.alphaxiv.org/512/019ed363-f919-7b95-9a04-f847291af6d3.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Looped World Models</span><span class="text-xs text-subtext">16 Jun 2026</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/0186a193-0f98-79c1-9751-23b2f4a45095.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/0186a193-0f98-79c1-9751-23b2f4a45095.png 64w, https://thumbnails.assets.alphaxiv.org/256/0186a193-0f98-79c1-9751-23b2f4a45095.png 256w, https://thumbnails.assets.alphaxiv.org/512/0186a193-0f98-79c1-9751-23b2f4a45095.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Scalable Diffusion Models with Transformers</span><span class="text-xs text-subtext">02 Mar 2023</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/018631b4-9a48-783b-b187-47c49ceee298.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/018631b4-9a48-783b-b187-47c49ceee298.png 64w, https://thumbnails.assets.alphaxiv.org/256/018631b4-9a48-783b-b187-47c49ceee298.png 256w, https://thumbnails.assets.alphaxiv.org/512/018631b4-9a48-783b-b187-47c49ceee298.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Flow Matching for Generative Modeling</span><span class="text-xs text-subtext">08 Feb 2023</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a0f56b-179e-7502-80bb-078cb666b5c7.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a0f56b-179e-7502-80bb-078cb666b5c7.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a0f56b-179e-7502-80bb-078cb666b5c7.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a0f56b-179e-7502-80bb-078cb666b5c7.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Looped Diffusion Transformer</span><span class="text-xs text-subtext">30 Sep 2026</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/01991774-5c90-7e52-b4b0-a665827e5482.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01991774-5c90-7e52-b4b0-a665827e5482.png 64w, https://thumbnails.assets.alphaxiv.org/256/01991774-5c90-7e52-b4b0-a665827e5482.png 256w, https://thumbnails.assets.alphaxiv.org/512/01991774-5c90-7e52-b4b0-a665827e5482.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Deeply Supervised Flow-Based Generative Models</span><span class="text-xs text-subtext">02 Sep 2025</span>

</div>

<span class="group-open/more:hidden">Show more</span><span class="hidden group-open/more:inline">Show less</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgZ3JvdXAtb3Blbi9tb3JlOmhpZGRlbiIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 group-open/more:hidden" /><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tdXAgaGlkZGVuIHNpemUtNCBncm91cC1vcGVuL21vcmU6YmxvY2siIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtMTggMTUtNi02LTYgNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-up hidden size-4 group-open/more:block" />

<div class="-mx-4 scrollbar-hide order-1 flex gap-4 overflow-x-auto px-4 pb-3 sm:-mx-6 sm:px-6">

<img src="https://thumbnails.assets.alphaxiv.org/512/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">SMELT: Scaling Laws for Compute-Matched MoE Looped Transformers</span><span class="text-xs text-subtext">11 Sep 2026</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/019e5d4a-1450-76b5-83bd-86d9776907d1.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019e5d4a-1450-76b5-83bd-86d9776907d1.png 64w, https://thumbnails.assets.alphaxiv.org/256/019e5d4a-1450-76b5-83bd-86d9776907d1.png 256w, https://thumbnails.assets.alphaxiv.org/512/019e5d4a-1450-76b5-83bd-86d9776907d1.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Training-Free Looped Transformers</span><span class="text-xs text-subtext">22 May 2026</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 64w, https://thumbnails.assets.alphaxiv.org/256/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 256w, https://thumbnails.assets.alphaxiv.org/512/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Inference-Time Scaling for Flow Models via Stochastic Generation and Rollover Budget Forcing</span><span class="text-xs text-subtext">24 Oct 2025</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">Unlocking the Power of Loops in Pretrained LLMs with Loop Residuals</span><span class="text-xs text-subtext">03 Dec 2026</span>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png" class="dark:paper-invert h-[195px] w-[150px] rounded-lg border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 512w" sizes="150px" loading="lazy" decoding="async" width="150" height="195" /><span class="line-clamp-3 text-sm font-medium text-text group-hover:text-custom-red">How Model Growth, Recursion, and Boundary Operators Influence Scaling Exponents</span><span class="text-xs text-subtext">17 Sep 2026</span>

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

<a href="https://openresearch.sh/abs/2610.05538?paper=LiFT%3A+Loop+Flow+Transformers" class="flex min-w-0 items-center gap-2 text-sm text-text hover:text-custom-red flex-1" target="_blank" rel="noreferrer"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNwdSBzaXplLTQgc2hyaW5rLTAgdGV4dC1zdWJ0ZXh0IiBhcmlhLWhpZGRlbj0idHJ1ZSI+PHBhdGggZD0iTTEyIDIwdjIiIC8+PHBhdGggZD0iTTEyIDJ2MiIgLz48cGF0aCBkPSJNMTcgMjB2MiIgLz48cGF0aCBkPSJNMTcgMnYyIiAvPjxwYXRoIGQ9Ik0yIDEyaDIiIC8+PHBhdGggZD0iTTIgMTdoMiIgLz48cGF0aCBkPSJNMiA3aDIiIC8+PHBhdGggZD0iTTIwIDEyaDIiIC8+PHBhdGggZD0iTTIwIDE3aDIiIC8+PHBhdGggZD0iTTIwIDdoMiIgLz48cGF0aCBkPSJNNyAyMHYyIiAvPjxwYXRoIGQ9Ik03IDJ2MiIgLz48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIHJ4PSIyIiAvPjxyZWN0IHg9IjgiIHk9IjgiIHdpZHRoPSI4IiBoZWlnaHQ9IjgiIHJ4PSIxIiAvPjwvc3ZnPg==" class="lucide lucide-cpu size-4 shrink-0 text-subtext" /><span class="truncate">Autoresearch</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWFycm93LXVwLXJpZ2h0IHNpemUtMy41IHNocmluay0wIHRleHQtbXV0ZWQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNyA3aDEwdjEwIiAvPjxwYXRoIGQ9Ik03IDE3IDE3IDciIC8+PC9zdmc+" class="lucide lucide-arrow-up-right size-3.5 shrink-0 text-muted" /></a>

</div>

<div class="group flex items-center gap-2">

<a href="https://pedrocurvo-lift.hf.space/" class="flex min-w-0 items-center gap-2 text-sm text-text hover:text-custom-red flex-1" target="_blank" rel="noreferrer"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWdsb2JlIHNpemUtNCBzaHJpbmstMCB0ZXh0LXN1YnRleHQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCI+PC9jaXJjbGU+PHBhdGggZD0iTTEyIDJhMTQuNSAxNC41IDAgMCAwIDAgMjAgMTQuNSAxNC41IDAgMCAwIDAtMjAiIC8+PHBhdGggZD0iTTIgMTJoMjAiIC8+PC9zdmc+" class="lucide lucide-globe size-4 shrink-0 text-subtext" /><span class="truncate">HF (Demo)</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWFycm93LXVwLXJpZ2h0IHNpemUtMy41IHNocmluay0wIHRleHQtbXV0ZWQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNNyA3aDEwdjEwIiAvPjxwYXRoIGQ9Ik03IDE3IDE3IDciIC8+PC9zdmc+" class="lucide lucide-arrow-up-right size-3.5 shrink-0 text-muted" /></a>

</div>

</div>

</div>

<div class="flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-4">

<span class="flex cursor-default items-center gap-1.5 text-sm text-subtext" state="closed"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWV5ZSBzaXplLTQiIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJNMi4wNjIgMTIuMzQ4YTEgMSAwIDAgMSAwLS42OTYgMTAuNzUgMTAuNzUgMCAwIDEgMTkuODc2IDAgMSAxIDAgMCAxIDAgLjY5NiAxMC43NSAxMC43NSAwIDAgMS0xOS44NzYgMCIgLz48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIzIj48L2NpcmNsZT48L3N2Zz4=" class="lucide lucide-eye size-4" />3k views</span>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLXF1b3RlIHNpemUtNCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Ik0xNiAzYTIgMiAwIDAgMC0yIDJ2NmEyIDIgMCAwIDAgMiAyIDEgMSAwIDAgMSAxIDF2MWEyIDIgMCAwIDEtMiAyIDEgMSAwIDAgMC0xIDF2MmExIDEgMCAwIDAgMSAxIDYgNiAwIDAgMCA2LTZWNWEyIDIgMCAwIDAtMi0yeiIgLz48cGF0aCBkPSJNNSAzYTIgMiAwIDAgMC0yIDJ2NmEyIDIgMCAwIDAgMiAyIDEgMSAwIDAgMSAxIDF2MWEyIDIgMCAwIDEtMiAyIDEgMSAwIDAgMC0xIDF2MmExIDEgMCAwIDAgMSAxIDYgNiAwIDAgMCA2LTZWNWEyIDIgMCAwIDAtMi0yeiIgLz48L3N2Zz4=" class="lucide lucide-quote size-4" />11 citations

<div class="ml-auto">

<div class="interactable-overlay bg-overlay">

</div>

<span class="truncate">v1</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgc2hyaW5rLTAgb3BhY2l0eS01MCIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 shrink-0 opacity-50" />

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

<span class="block"><span class="text-custom-red">@misc</span>{derakhshani2026liftloopflowtransformers, <span class="text-custom-red">title</span>={<span class="text-syntax-value">LiFT: Loop Flow Transformers</span>}, <span class="text-custom-red">author</span>={<span class="text-syntax-value">Mohammad Mahdi Derakhshani and Pedro M. P. Curvo and Gertjan J. Burghouts and Jan-Willem van de Meent and Cees G. M. Snoek</span>}, <span class="text-custom-red">year</span>={<span class="text-syntax-value">2026</span>}, <span class="text-custom-red">eprint</span>={<span class="text-syntax-value">2610.05538</span>}, <span class="text-custom-red">archivePrefix</span>={<span class="text-syntax-value">arXiv</span>}, <span class="text-custom-red">primaryClass</span>={<span class="text-syntax-value">cs.LG</span>}, <span class="text-custom-red">url</span>={<span class="text-syntax-value">https://arxiv.org/abs/2610.05538</span>}, }</span>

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

<img src="https://thumbnails.assets.alphaxiv.org/512/019ed363-f919-7b95-9a04-f847291af6d3.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019ed363-f919-7b95-9a04-f847291af6d3.png 64w, https://thumbnails.assets.alphaxiv.org/256/019ed363-f919-7b95-9a04-f847291af6d3.png 256w, https://thumbnails.assets.alphaxiv.org/512/019ed363-f919-7b95-9a04-f847291af6d3.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Looped World Models</span><span class="text-xs text-subtext">16 Jun 2026</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/0186a193-0f98-79c1-9751-23b2f4a45095.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/0186a193-0f98-79c1-9751-23b2f4a45095.png 64w, https://thumbnails.assets.alphaxiv.org/256/0186a193-0f98-79c1-9751-23b2f4a45095.png 256w, https://thumbnails.assets.alphaxiv.org/512/0186a193-0f98-79c1-9751-23b2f4a45095.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Scalable Diffusion Models with Transformers</span><span class="text-xs text-subtext">02 Mar 2023</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/018631b4-9a48-783b-b187-47c49ceee298.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/018631b4-9a48-783b-b187-47c49ceee298.png 64w, https://thumbnails.assets.alphaxiv.org/256/018631b4-9a48-783b-b187-47c49ceee298.png 256w, https://thumbnails.assets.alphaxiv.org/512/018631b4-9a48-783b-b187-47c49ceee298.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Flow Matching for Generative Modeling</span><span class="text-xs text-subtext">08 Feb 2023</span>

</div>

<span class="group-open/more:hidden">Show more</span><span class="hidden group-open/more:inline">Show less</span><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tZG93biBzaXplLTQgZ3JvdXAtb3Blbi9tb3JlOmhpZGRlbiIgYXJpYS1oaWRkZW49InRydWUiPjxwYXRoIGQ9Im02IDkgNiA2IDYtNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-down size-4 group-open/more:hidden" /><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGNsYXNzPSJsdWNpZGUgbHVjaWRlLWNoZXZyb24tdXAgaGlkZGVuIHNpemUtNCBncm91cC1vcGVuL21vcmU6YmxvY2siIGFyaWEtaGlkZGVuPSJ0cnVlIj48cGF0aCBkPSJtMTggMTUtNi02LTYgNiIgLz48L3N2Zz4=" class="lucide lucide-chevron-up hidden size-4 group-open/more:block" />

<div class="order-1 flex flex-col gap-3 pb-3">

<img src="https://thumbnails.assets.alphaxiv.org/512/01a0f56b-179e-7502-80bb-078cb666b5c7.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a0f56b-179e-7502-80bb-078cb666b5c7.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a0f56b-179e-7502-80bb-078cb666b5c7.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a0f56b-179e-7502-80bb-078cb666b5c7.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Looped Diffusion Transformer</span><span class="text-xs text-subtext">30 Sep 2026</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/01991774-5c90-7e52-b4b0-a665827e5482.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01991774-5c90-7e52-b4b0-a665827e5482.png 64w, https://thumbnails.assets.alphaxiv.org/256/01991774-5c90-7e52-b4b0-a665827e5482.png 256w, https://thumbnails.assets.alphaxiv.org/512/01991774-5c90-7e52-b4b0-a665827e5482.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Deeply Supervised Flow-Based Generative Models</span><span class="text-xs text-subtext">02 Sep 2025</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a09dbc-ecb4-7199-8538-f6c89a50b1e5.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">SMELT: Scaling Laws for Compute-Matched MoE Looped Transformers</span><span class="text-xs text-subtext">11 Sep 2026</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/019e5d4a-1450-76b5-83bd-86d9776907d1.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019e5d4a-1450-76b5-83bd-86d9776907d1.png 64w, https://thumbnails.assets.alphaxiv.org/256/019e5d4a-1450-76b5-83bd-86d9776907d1.png 256w, https://thumbnails.assets.alphaxiv.org/512/019e5d4a-1450-76b5-83bd-86d9776907d1.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Training-Free Looped Transformers</span><span class="text-xs text-subtext">22 May 2026</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 64w, https://thumbnails.assets.alphaxiv.org/256/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 256w, https://thumbnails.assets.alphaxiv.org/512/019a6ce3-3c22-7e1e-8a5b-2d550cfdff72.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Inference-Time Scaling for Flow Models via Stochastic Generation and Rollover Budget Forcing</span><span class="text-xs text-subtext">24 Oct 2025</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a23f9c-5b85-70ce-97dd-e86bb320a8a3.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">Unlocking the Power of Loops in Pretrained LLMs with Loop Residuals</span><span class="text-xs text-subtext">03 Dec 2026</span>

</div>

<img src="https://thumbnails.assets.alphaxiv.org/512/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png" class="dark:paper-invert h-[57px] w-11 shrink-0 rounded border border-border object-cover" srcset="https://thumbnails.assets.alphaxiv.org/64/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 64w, https://thumbnails.assets.alphaxiv.org/256/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 256w, https://thumbnails.assets.alphaxiv.org/512/01a0b22f-ec7a-72c0-b0f3-52de6f880926.png 512w" sizes="44px" loading="lazy" decoding="async" width="44" height="57" />

<div class="flex min-w-0 flex-col gap-1">

<span class="line-clamp-2 text-sm font-medium text-text group-hover:text-custom-red">How Model Growth, Recursion, and Boundary Operators Influence Scaling Exponents</span><span class="text-xs text-subtext">17 Sep 2026</span>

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
