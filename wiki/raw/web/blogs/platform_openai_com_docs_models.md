---
source_url: https://platform.openai.com/docs/models
ingested: 2026-12-28
kind: web-capture
sha256: caf98b6b0e9b4ef54e4bb4cea46af127875ecf28d3b6efe5bc688ee3d53c03fa
---
<div class="min-w-0 flex-1 lg:pl-[var(--docs-content-offset,240px)]" role="main">

<div class="relative mx-4 flex flex-col gap-4 overflow-hidden px-4 pt-8 pb-10 sm:mx-8 md:mx-auto md:w-full md:max-w-6xl md:px-12 xl:px-4">

<div class="flex flex-col gap-8">

<div class="flex flex-col gap-[60px]">

<div class="flex flex-col gap-12">

<div>

<div>

# <span catalogue-label="">Models</span>

</div>

</div>

<div class="flex flex-col gap-4">

## <span catalogue-label="">Choosing a model</span>

<span catalogue-template="If you're not sure where to start, use {main}, our flagship model for complex reasoning and coding. Choose {balanced} to balance intelligence and cost, or {cost} for cost-sensitive, high-volume workloads.">If you're not sure where to start, use <span catalogue-slot="main"><a href="/api/docs/models/gpt-6.3-astra" class="_TextLink_ssta1_1" data-underline="always">GPT-6.3 Astra</a></span>, our flagship model for complex reasoning and coding. Choose <span catalogue-slot="balanced"><a href="/api/docs/models/gpt-6.2-sol" class="_TextLink_ssta1_1" data-underline="always">GPT-6.2 Sol</a></span> to balance intelligence and cost, or <span catalogue-slot="cost"><a href="/api/docs/models/gpt-6-luna" class="_TextLink_ssta1_1" data-underline="always">GPT-6 Luna</a></span> for cost-sensitive, high-volume workloads.</span>

<a href="/api/docs/guides/model-selection" class="_TextLink_ssta1_1" data-underline="always"><span data-catalogue-label="">Learn more in our model selection guide</span></a>

<span catalogue-template="All latest OpenAI models support text and image input, text output, multilingual capabilities, and vision. Models are available via the {responses} and our {sdks}.">All latest OpenAI models support text and image input, text output, multilingual capabilities, and vision. Models are available via the <span catalogue-slot="responses"><a href="/api/reference/resources/responses/methods/create" class="_TextLink_ssta1_1" data-underline="always">Responses API</a></span> and our <span catalogue-slot="sdks"><a href="/api/docs/libraries" class="_TextLink_ssta1_1" data-underline="always"><span data-catalogue-label="">Client SDKs</span></a></span>.</span>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

<div class="mb-7 flex w-full flex-col gap-7">

<div class="flex flex-col gap-1 md:flex-row md:items-center md:justify-between">

<div class="flex max-w-[980px] flex-col gap-1 pr-2">

## <span catalogue-label="">Flagship models</span>

<div class="text-secondary text-sm">

<span catalogue-label="">Compare model capabilities and specifications.</span>

</div>

</div>

<div class="mt-2 md:mt-0">

<div class="flex items-center gap-2">

<a href="/api/docs/models/all" class="_Button_6dmow_1 not-prose" data-color="primary" data-variant="outline" data-pill="" data-size="xl"><span class="_ButtonInner_6dmow_4"><span data-catalogue-label="">View all</span></span></a><a href="/api/docs/models/compare" class="_Button_6dmow_1 not-prose" data-color="primary" data-variant="solid" data-pill="" data-size="xl"><span class="_ButtonInner_6dmow_4"><span data-catalogue-label="">Compare models</span></span></a>

</div>

</div>

</div>

<div class="grid grid-cols-1 gap-6 md:grid-cols-2 md:gap-x-8 xl:grid-cols-4">

<div class="flex flex-col text-emphasis">

<a href="/api/docs/models/gpt-6.3-astra" class="flex flex-col text-emphasis no-underline hover:text-emphasis hover:no-underline"></a>

<div class="h-[180px] w-full">

<div class="flex h-full w-full flex-1 flex-row items-center justify-center gap-4 rounded-lg [container-type:inline-size]" aria-hidden="true" style="background-image:url(/images/api/models/gpt-6.3-astra-block.webp);background-color:var(--color-background-primary-soft);background-size:cover;background-position:center">

<span class="w-full px-[9%] text-left leading-none font-semibold tracking-tight whitespace-nowrap text-white text-[clamp(2rem,18cqw,5rem)]" style="text-shadow:0 2px 12px rgb(0 0 0 / 60%)">Astra</span>

</div>

</div>

<div class="mt-5 flex flex-col gap-1">

<div class="flex items-center gap-1.5 text-base font-semibold text-emphasis">

GPT-6.3 Astra

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Our flagship model for your hardest projects</span>

</div>

</div>

<div class="mt-8">

<div class="flex flex-col gap-4">

<div class="_SectionContent_1tiej_1">

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Model ID</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<div class="flex items-center justify-end gap-1">

<span class="_ButtonInner_6dmow_4"><span class="block relative h-[var(--button-icon-size)] w-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">gpt-6.3-astra</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-nowrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/reasoning#reasoning-effort" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis max-w-[60%]">

<div class="flex max-w-[220px] flex-wrap justify-end gap-0.5">

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">low</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">medium</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">high</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">xhigh</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">max</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Input price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Input MTok"><span catalogue-slot="price">\$8</span> / Input MTok</span>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Output price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Output MTok"><span catalogue-slot="price">\$40</span> / Output MTok</span>

</div>

</div>

<div class="max-h-0 overflow-hidden opacity-0 transition-all duration-300 ease-in-out [&>*+*]:border-t [&>*+*]:border-default">

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Max output</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{count} tokens"><span catalogue-slot="count">128K</span> tokens</span>

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Context window</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

1.05M

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Knowledge cutoff</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

May 18, 2026

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/tools" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Tools</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-label="">Functions, Web search, File search, Computer use</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="flex flex-col text-emphasis">

<a href="/api/docs/models/gpt-6.2-sol" class="flex flex-col text-emphasis no-underline hover:text-emphasis hover:no-underline"></a>

<div class="h-[180px] w-full">

<div class="flex h-full w-full flex-1 flex-row items-center justify-center gap-4 rounded-lg [container-type:inline-size]" aria-hidden="true" style="background-image:url(/images/api/models/gpt-6.2-sol-block.webp);background-color:var(--color-background-primary-soft);background-size:cover;background-position:center">

<span class="w-full px-[9%] text-left leading-none font-semibold tracking-tight whitespace-nowrap text-white text-[clamp(2rem,18cqw,5rem)]" style="text-shadow:0 2px 12px rgb(0 0 0 / 60%)">Sol</span>

</div>

</div>

<div class="mt-5 flex flex-col gap-1">

<div class="flex items-center gap-1.5 text-base font-semibold text-emphasis">

GPT-6.2 Sol

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Our go-to model for everyday work, from coding to powering agents at scale.</span>

</div>

</div>

<div class="mt-8">

<div class="flex flex-col gap-4">

<div class="_SectionContent_1tiej_1">

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Model ID</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<div class="flex items-center justify-end gap-1">

<span class="_ButtonInner_6dmow_4"><span class="block relative h-[var(--button-icon-size)] w-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">gpt-6.2-sol</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-nowrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/reasoning#reasoning-effort" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis max-w-[60%]">

<div class="flex max-w-[220px] flex-wrap justify-end gap-0.5">

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">low</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">medium</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">high</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">xhigh</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">max</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Input price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Input MTok"><span catalogue-slot="price">\$2</span> / Input MTok</span>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Output price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Output MTok"><span catalogue-slot="price">\$10</span> / Output MTok</span>

</div>

</div>

<div class="max-h-0 overflow-hidden opacity-0 transition-all duration-300 ease-in-out [&>*+*]:border-t [&>*+*]:border-default">

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Max output</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{count} tokens"><span catalogue-slot="count">128K</span> tokens</span>

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Context window</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

1.05M

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Knowledge cutoff</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

Jun 1, 2026

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/tools" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Tools</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-label="">Functions, Web search, File search, Computer use</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="flex flex-col text-emphasis">

<a href="/api/docs/models/gpt-6.1-terra" class="flex flex-col text-emphasis no-underline hover:text-emphasis hover:no-underline"></a>

<div class="h-[180px] w-full">

<div class="flex h-full w-full flex-1 flex-row items-center justify-center gap-4 rounded-lg [container-type:inline-size]" aria-hidden="true" style="background-image:url(/images/api/models/gpt-6.1-terra-block.webp);background-color:var(--color-background-primary-soft);background-size:cover;background-position:center">

<span class="w-full px-[9%] text-left leading-none font-semibold tracking-tight whitespace-nowrap text-white text-[clamp(2rem,18cqw,5rem)]" style="text-shadow:0 2px 12px rgb(0 0 0 / 60%)">Terra</span>

</div>

</div>

<div class="mt-5 flex flex-col gap-1">

<div class="flex items-center gap-1.5 text-base font-semibold text-emphasis">

GPT-6.1 Terra

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">A fast, efficient model for visual reasoning, precise computer use, and clear, natural writing.</span>

</div>

</div>

<div class="mt-8">

<div class="flex flex-col gap-4">

<div class="_SectionContent_1tiej_1">

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Model ID</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<div class="flex items-center justify-end gap-1">

<span class="_ButtonInner_6dmow_4"><span class="block relative h-[var(--button-icon-size)] w-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">gpt-6.1-terra</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-nowrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/reasoning#reasoning-effort" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis max-w-[60%]">

<div class="flex max-w-[220px] flex-wrap justify-end gap-0.5">

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">none</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">low</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">medium</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">high</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">xhigh</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">max</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Input price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Input MTok"><span catalogue-slot="price">\$1</span> / Input MTok</span>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Output price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Output MTok"><span catalogue-slot="price">\$5</span> / Output MTok</span>

</div>

</div>

<div class="max-h-0 overflow-hidden opacity-0 transition-all duration-300 ease-in-out [&>*+*]:border-t [&>*+*]:border-default">

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Max output</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{count} tokens"><span catalogue-slot="count">128K</span> tokens</span>

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Context window</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

1.05M

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Knowledge cutoff</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

Jun 1, 2026

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/tools" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Tools</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-label="">Functions, Web search, File search, Computer use</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="flex flex-col text-emphasis">

<a href="/api/docs/models/gpt-6-luna" class="flex flex-col text-emphasis no-underline hover:text-emphasis hover:no-underline"></a>

<div class="h-[180px] w-full">

<div class="flex h-full w-full flex-1 flex-row items-center justify-center gap-4 rounded-lg [container-type:inline-size]" aria-hidden="true" style="background-image:url(/images/api/models/gpt-6-luna-texture.webp);background-color:var(--color-background-primary-soft);background-size:cover;background-position:center">

<span class="w-full px-[9%] text-left leading-none font-semibold tracking-tight whitespace-nowrap text-white text-[clamp(2rem,18cqw,5rem)]" style="text-shadow:0 2px 12px rgb(0 0 0 / 60%)">Luna</span>

</div>

</div>

<div class="mt-5 flex flex-col gap-1">

<div class="flex items-center gap-1.5 text-base font-semibold text-emphasis">

GPT-6 Luna

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Our most efficient model for focused, high-volume tasks.</span>

</div>

</div>

<div class="mt-8">

<div class="flex flex-col gap-4">

<div class="_SectionContent_1tiej_1">

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Model ID</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<div class="flex items-center justify-end gap-1">

<span class="_ButtonInner_6dmow_4"><span class="block relative h-[var(--button-icon-size)] w-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">gpt-6-luna</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-nowrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/reasoning#reasoning-effort" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis max-w-[60%]">

<div class="flex max-w-[220px] flex-wrap justify-end gap-0.5">

<span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">none</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">low</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">medium</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">high</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">xhigh</span><span class="rounded-sm bg-primary-outline-active px-2 py-0.5 font-mono text-sm font-normal text-emphasis shadow-[inset_0_0_0_1px_var(--color-background-primary-soft-alpha)]">max</span>

</div>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Input price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Input MTok"><span catalogue-slot="price">\$0.1</span> / Input MTok</span>

</div>

</div>

<div class="flex min-h-12 items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis flex-wrap">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Output price</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{price} / Output MTok"><span catalogue-slot="price">\$0.5</span> / Output MTok</span>

</div>

</div>

<div class="max-h-0 overflow-hidden opacity-0 transition-all duration-300 ease-in-out [&>*+*]:border-t [&>*+*]:border-default">

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Max output</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-template="{count} tokens"><span catalogue-slot="count">128K</span> tokens</span>

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Context window</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

1.05M

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<span catalogue-label="">Knowledge cutoff</span>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

May 18, 2026

</div>

</div>

<div class="flex min-h-12 flex-wrap items-start justify-between gap-x-4 gap-y-2 py-3 text-sm text-emphasis">

<div class="shrink-0 whitespace-nowrap text-emphasis">

<a href="/api/docs/guides/tools" class="_TextLink_ssta1_1" rel="noopener noreferrer" data-underline="always"><span class="inline-flex items-center gap-1 whitespace-nowrap"><span data-catalogue-label="">Tools</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtZXh0ZXJuYWwtbGluay1pbmRpY2F0b3I9InRydWUiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTYuMjQzIDYuNzU3YTEgMSAwIDAgMSAxIDF2Ny4wNzJhMSAxIDAgMCAxLTIgMHYtNC42NTdMOC40NjQgMTYuOTVhMSAxIDAgMCAxLTEuNDE0LTEuNDE0bDYuNzc4LTYuNzc5SDkuMTcyYTEgMSAwIDAgMSAwLTJoNy4wN1oiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3.5 w-3.5" /></span></a>

</div>

<div class="ml-auto min-w-0 text-right font-semibold text-emphasis">

<span catalogue-label="">Functions, Web search, File search, Computer use</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="flex justify-center pt-1">

<span class="_ButtonInner_6dmow_4"><span catalogue-label="" catalogue-alternate="View less">View more</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMgdy0zIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjI5MyA4LjI5M2ExIDEgMCAwIDEgMS40MTQgMEwxMiAxNC41ODZsNi4yOTMtNi4yOTNhMSAxIDAgMSAxIDEuNDE0IDEuNDE0bC03IDdhMSAxIDAgMCAxLTEuNDE0IDBsLTctN2ExIDEgMCAwIDEgMC0xLjQxNFoiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48L3N2Zz4=" class="h-3 w-3" /></span>

</div>

</div>

</div>

<div class="-mt-4 mb-5">

<div class="flex w-full flex-col gap-6">

<div class="flex flex-col gap-1">

## <span catalogue-label="">Specialized models</span>

<span catalogue-label="">Purpose-built for specific tasks.</span>

</div>

<div class="flex flex-col">

<div class="h-px w-full bg-primary-soft">

</div>

<div>

<div id="daybreak" class="flex scroll-mt-24 flex-col gap-4 py-4 md:flex-row md:items-start md:justify-between">

<div class="flex min-w-[220px] max-w-[320px] flex-col gap-1 md:w-[320px] md:min-w-[320px] md:max-w-[320px] md:flex-none md:pr-6">

<div class="text-base font-semibold text-emphasis">

OpenAI Daybreak

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Advanced cyber models for defenders</span>

</div>

</div>

<div class="-mx-2 grid min-w-0 flex-1 grid-cols-1 gap-2 md:grid-cols-2">

<a href="/api/docs/models/gpt-6.2-cyber" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-6.2-cyber.png" class="h-full w-full object-cover" loading="eager" alt="gpt-6.2-cyber" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-6.2 Cyber

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Investigate vulnerabilities in code and binaries, then verify fixes.</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-6-cyber" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-6-cyber.png" class="h-full w-full object-cover" loading="eager" alt="gpt-6-cyber" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-6 Cyber

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Investigate a vulnerability, reproduce it in an authorized test environment, or verify a fix.</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-5.6-cyber" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-5.6-cyber.png" class="h-full w-full object-cover" loading="eager" alt="gpt-5.6-cyber" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-5.6 Cyber

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Cybersecurity model for authorized vulnerability research and security testing.</span>

</div>

</div>

</div>

</div>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

</div>

<div>

<div id="life-sciences" class="flex scroll-mt-24 flex-col gap-4 py-4 md:flex-row md:items-start md:justify-between">

<div class="flex min-w-[220px] max-w-[320px] flex-col gap-1 md:w-[320px] md:min-w-[320px] md:max-w-[320px] md:flex-none md:pr-6">

<div class="text-base font-semibold text-emphasis">

<span catalogue-label="">Life sciences</span>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Models for life sciences research</span>

</div>

</div>

<div class="-mx-2 grid min-w-0 flex-1 grid-cols-1 gap-2 md:grid-cols-2">

<a href="/api/docs/pricing#specialized-models" class="flex items-start gap-4 rounded-lg p-2 text-emphasis hover:bg-primary-soft hover:text-emphasis"></a>

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-rosalind-research.webp" class="h-full w-full object-cover" loading="eager" alt="gpt-rosalind-research" />

</div>

<div class="flex min-w-0 flex-col items-start gap-1">

<span class="font-semibold">GPT-Rosalind</span><span class="text-sm text-secondary"><span catalogue-label="">Life sciences reasoning for approved organizations</span></span>

</div>

</div>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

</div>

<div>

<div id="image" class="flex scroll-mt-24 flex-col gap-4 py-4 md:flex-row md:items-start md:justify-between">

<div class="flex min-w-[220px] max-w-[320px] flex-col gap-1 md:w-[320px] md:min-w-[320px] md:max-w-[320px] md:flex-none md:pr-6">

<div class="text-base font-semibold text-emphasis">

<span catalogue-label="">Image</span>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Models for image generation and editing</span>

</div>

</div>

<div class="-mx-2 grid min-w-0 flex-1 grid-cols-1 gap-2 md:grid-cols-2">

<a href="/api/docs/models/gpt-image-2.6-sunburst" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-image-2.6-sunburst.png" class="h-full w-full object-cover" loading="eager" alt="gpt-image-2.6-sunburst" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Image-2.6 Sunburst

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Image generation and editing for detailed visual work</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-image-2.6-flare" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-image-2.6-flare.png" class="h-full w-full object-cover" loading="eager" alt="gpt-image-2.6-flare" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Image-2.6 Flare

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Image generation and editing for fast iteration</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-image-2.5-sunburst" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-image-2.5-sunburst.png" class="h-full w-full object-cover" loading="eager" alt="gpt-image-2.5-sunburst" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Image-2.5 Sunburst

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Our most capable model for image generation and editing</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-image-2.5-flare" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-image-2.5-flare.png" class="h-full w-full object-cover" loading="eager" alt="gpt-image-2.5-flare" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Image-2.5 Flare

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Fast, high-quality everyday image generation</span>

</div>

</div>

</div>

</div>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

</div>

<div>

<div id="realtime" class="flex scroll-mt-24 flex-col gap-4 py-4 md:flex-row md:items-start md:justify-between">

<div class="flex min-w-[220px] max-w-[320px] flex-col gap-1 md:w-[320px] md:min-w-[320px] md:max-w-[320px] md:flex-none md:pr-6">

<div class="text-base font-semibold text-emphasis">

<span catalogue-label="">Voice and speech</span>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Models for realtime speech and translation</span>

</div>

</div>

<div class="-mx-2 grid min-w-0 flex-1 grid-cols-1 gap-2 md:grid-cols-2">

<a href="/api/docs/models/gpt-live-1.2" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-live-1.2.png" class="h-full w-full object-cover" loading="eager" alt="gpt-live-1.2" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Live-1.2

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Full-duplex voice model with live video input.</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-realtime-2.1" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-realtime-2.1.png" class="h-full w-full object-cover" loading="eager" alt="gpt-realtime-2.1" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Realtime-2.1

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Reasoning model with tool use</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-realtime-2.1-mini" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-realtime-2.1-mini.png" class="h-full w-full object-cover" loading="eager" alt="gpt-realtime-2.1-mini" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Realtime-2.1 mini

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Reasoning model with tool use</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-realtime-translate" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-realtime-translate.png" class="h-full w-full object-cover" loading="eager" alt="gpt-realtime-translate" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Realtime-Translate

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Streaming speech-to-speech translation model</span>

</div>

</div>

</div>

</div>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

</div>

<div>

<div id="transcription" class="flex scroll-mt-24 flex-col gap-4 py-4 md:flex-row md:items-start md:justify-between">

<div class="flex min-w-[220px] max-w-[320px] flex-col gap-1 md:w-[320px] md:min-w-[320px] md:max-w-[320px] md:flex-none md:pr-6">

<div class="text-base font-semibold text-emphasis">

<span catalogue-label="">Transcription</span>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Models for transcribing speech into text</span>

</div>

</div>

<div class="-mx-2 grid min-w-0 flex-1 grid-cols-1 gap-2 md:grid-cols-2">

<a href="/api/docs/models/gpt-transcribe" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-transcribe.png" class="h-full w-full object-cover" loading="eager" alt="gpt-transcribe" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Transcribe

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">High-accuracy speech-to-text model for file and Realtime input transcription</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-live-transcribe" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-live-transcribe.png" class="h-full w-full object-cover" loading="eager" alt="gpt-live-transcribe" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Live-Transcribe

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Low-latency speech-to-text model for realtime transcription</span>

</div>

</div>

</div>

<a href="/api/docs/models/gpt-realtime-whisper" class="flex h-full flex-col gap-4 text-emphasis hover:text-emphasis"></a>

<div class="group flex h-full w-full cursor-pointer flex-row items-start gap-4 rounded-lg p-2 hover:bg-primary-soft">

<div class="flex shrink-0 overflow-hidden rounded-lg w-12 h-12">

<img src="/images/api/models/icons/gpt-realtime-whisper.png" class="h-full w-full object-cover" loading="eager" alt="gpt-realtime-whisper" />

</div>

<div class="flex flex-col">

<div class="flex items-center gap-2">

<div class="font-semibold">

GPT-Realtime-Whisper

</div>

</div>

<div class="text-sm text-secondary">

<span catalogue-label="">Streaming speech-to-text model for realtime transcription</span>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div class="pt-0">

<div class="h-px w-full bg-primary-soft">

</div>

<div class="pt-[70px] pb-20">

<div class="w-full">

<div class="flex max-w-[560px] flex-col gap-8">

<div class="flex flex-col gap-2">

## <span catalogue-label="">Browse our full catalog of models</span>

<span catalogue-label="">Diverse models for a variety of tasks</span>

</div>

<div class="flex flex-wrap gap-3">

<a href="/api/docs/models/all" class="_Button_6dmow_1 not-prose" data-color="primary" data-variant="solid" data-pill="" data-size="xl"><span class="_ButtonInner_6dmow_4"><span data-catalogue-label="">View all models</span></span></a><a href="/api/docs/models/compare" class="_Button_6dmow_1 not-prose" data-color="primary" data-variant="outline" data-pill="" data-size="xl"><span class="_ButtonInner_6dmow_4"><span data-catalogue-label="">Compare models</span></span></a>

</div>

</div>

</div>

</div>

<div class="h-px w-full bg-primary-soft">

</div>

<div class="pt-6">

<a href="/api/docs/guides/your-data" class="_TextLink_ssta1_1" color="secondary" data-underline="always"><span data-catalogue-label="">How we use your data</span></a><span class="mx-2">·</span><a href="/api/docs/deprecations" class="_TextLink_ssta1_1" color="secondary" data-underline="always"><span data-catalogue-label="">Deprecated models</span></a>

</div>

</div>

</div>

</div>

</div>

<div page-next-prev="">

</div>

</div>
