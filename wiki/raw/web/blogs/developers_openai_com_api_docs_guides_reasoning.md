---
source_url: https://developers.openai.com/api/docs/guides/reasoning
ingested: 2026-12-28
kind: web-capture
sha256: a5de8438fdb1e195457491be04871706bc5a66cff1090f139ddf44849b02d10e
---
<div class="min-w-0 flex-1 lg:pl-[var(--docs-content-offset,240px)]" role="main">

<div class="page-container md:max-w-6xl pb-12 pt-0" content-page-container="">

<div class="mx-auto md:w-full grid grid-cols-1 gap-12 max-w-7xl xl:grid-cols-[minmax(0,1fr)_200px]">

<div class="sticky z-30 hidden min-h-0 w-full self-start pb-6 xl:col-start-2 xl:row-start-1 xl:flex xl:flex-col" content-page-toc-rail="" style="top: var(--docs-toc-offset); height: fit-content; max-height: calc(100vh - var(--docs-toc-offset))">

<div class="mb-4 shrink-0">

<div class="w-fit xl:w-full">

<div class="flex flex-col gap-2 xl:min-w-[200px]">

<div state="closed">

<span id="select-trigger-_r1R_7_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="soft" block="" data-size="md" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r1R_1n_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r1R_7n_">Responses<span class="sr-only"> (default)</span></span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

</div>

</div>

</div>

<div class="relative">

<div class="absolute left-0 top-0 bottom-0 w-[2.15px] bg-primary-soft">

</div>

<div class="absolute left-0 w-[2.15px] bg-primary-solid transition-transform duration-200 ease-out" style="transform:translateY(0);height:0px">

</div>

</div>

<div class="mt-4 shrink-0">

<span class="page-copy-action__icon page-copy-action__icon--copy" aria-hidden="true" astro-cid-zl22b5wc=""> ![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtYXN0cm8tY2lkLXpsMjJiNXdjPSJ0cnVlIj48cGF0aCBkPSJNMTIuNzU4NyAySDE2LjI0MTNDMTcuMDQ2MyAxLjk5OTk5IDE3LjcxMDYgMS45OTk5OCAxOC4yNTE4IDIuMDQ0MTlDMTguODEzOSAyLjA5MDEyIDE5LjMzMDYgMi4xODg2OCAxOS44MTYgMi40MzU5N0MyMC41Njg2IDIuODE5NDcgMjEuMTgwNSAzLjQzMTM5IDIxLjU2NCA0LjE4NDA0QzIxLjgxMTMgNC42NjkzNyAyMS45MDk5IDUuMTg2MDggMjEuOTU1OCA1Ljc0ODE3QzIyIDYuMjg5MzYgMjIgNi45NTM3MiAyMiA3Ljc1ODY4VjExLjI0MTNDMjIgMTIuMDQ2MyAyMiAxMi43MTA2IDIxLjk1NTggMTMuMjUxOEMyMS45MDk5IDEzLjgxMzkgMjEuODExMyAxNC4zMzA2IDIxLjU2NCAxNC44MTZDMjEuMTgwNSAxNS41Njg2IDIwLjU2ODYgMTYuMTgwNSAxOS44MTYgMTYuNTY0QzE5LjMzMDYgMTYuODExMyAxOC44MTM5IDE2LjkwOTkgMTguMjUxOCAxNi45NTU4QzE3Ljg5MDYgMTYuOTg1MyAxNy40NzQ1IDE2Ljk5NTEgMTYuOTk4NCAxNi45OTg0QzE2Ljk5NTEgMTcuNDc0NSAxNi45ODUzIDE3Ljg5MDYgMTYuOTU1OCAxOC4yNTE4QzE2LjkwOTkgMTguODEzOSAxNi44MTEzIDE5LjMzMDYgMTYuNTY0IDE5LjgxNkMxNi4xODA1IDIwLjU2ODYgMTUuNTY4NiAyMS4xODA1IDE0LjgxNiAyMS41NjRDMTQuMzMwNiAyMS44MTEzIDEzLjgxMzkgMjEuOTA5OSAxMy4yNTE4IDIxLjk1NThDMTIuNzEwNiAyMiAxMi4wNDYzIDIyIDExLjI0MTMgMjJINy43NTg2OEM2Ljk1MzcyIDIyIDYuMjg5MzYgMjIgNS43NDgxOCAyMS45NTU4QzUuMTg2MDggMjEuOTA5OSA0LjY2OTM3IDIxLjgxMTMgNC4xODQwNCAyMS41NjRDMy40MzEzOSAyMS4xODA1IDIuODE5NDcgMjAuNTY4NiAyLjQzNTk3IDE5LjgxNkMyLjE4ODY4IDE5LjMzMDYgMi4wOTAxMiAxOC44MTM5IDIuMDQ0MTkgMTguMjUxOEMxLjk5OTk4IDE3LjcxMDYgMS45OTk5OSAxNy4wNDYzIDIgMTYuMjQxM1YxMi43NTg3QzEuOTk5OTkgMTEuOTUzNyAxLjk5OTk4IDExLjI4OTQgMi4wNDQxOSAxMC43NDgyQzIuMDkwMTIgMTAuMTg2MSAyLjE4ODY4IDkuNjY5MzcgMi40MzU5NyA5LjE4NDA0QzIuODE5NDcgOC40MzEzOSAzLjQzMTM5IDcuODE5NDcgNC4xODQwNCA3LjQzNTk4QzQuNjY5MzcgNy4xODg2OCA1LjE4NjA4IDcuMDkwMTIgNS43NDgxNyA3LjA0NDE5QzYuMTA5MzkgNy4wMTQ2OCA2LjUyNTQ4IDcuMDA0ODcgNy4wMDE2MiA3LjAwMTYyQzcuMDA0ODcgNi41MjU0OCA3LjAxNDY4IDYuMTA5MzkgNy4wNDQxOSA1Ljc0ODE3QzcuMDkwMTIgNS4xODYwOCA3LjE4ODY4IDQuNjY5MzcgNy40MzU5OCA0LjE4NDA0QzcuODE5NDcgMy40MzEzOSA4LjQzMTM5IDIuODE5NDcgOS4xODQwNCAyLjQzNTk3QzkuNjY5MzcgMi4xODg2OCAxMC4xODYxIDIuMDkwMTIgMTAuNzQ4MiAyLjA0NDE5QzExLjI4OTQgMS45OTk5OCAxMS45NTM3IDEuOTk5OTkgMTIuNzU4NyAyWk05LjAwMTc2IDdMMTEuMjQxMyA3QzEyLjA0NjMgNi45OTk5OSAxMi43MTA2IDYuOTk5OTggMTMuMjUxOCA3LjA0NDE5QzEzLjgxMzkgNy4wOTAxMiAxNC4zMzA2IDcuMTg4NjggMTQuODE2IDcuNDM1OThDMTUuNTY4NiA3LjgxOTQ3IDE2LjE4MDUgOC40MzEzOSAxNi41NjQgOS4xODQwNEMxNi44MTEzIDkuNjY5MzcgMTYuOTA5OSAxMC4xODYxIDE2Ljk1NTggMTAuNzQ4MkMxNyAxMS4yODk0IDE3IDExLjk1MzcgMTcgMTIuNzU4N1YxNC45OTgyQzE3LjQ0NTUgMTQuOTk1MSAxNy43OTU0IDE0Ljk4NjQgMTguMDg5IDE0Ljk2MjRDMTguNTI3NCAxNC45MjY2IDE4Ljc1MTYgMTQuODYxNyAxOC45MDggMTQuNzgyQzE5LjI4NDMgMTQuNTkwMyAxOS41OTAzIDE0LjI4NDMgMTkuNzgyIDEzLjkwOEMxOS44NjE3IDEzLjc1MTYgMTkuOTI2NiAxMy41Mjc0IDE5Ljk2MjQgMTMuMDg5QzE5Ljk5OTIgMTIuNjM4OSAyMCAxMi4wNTY2IDIwIDExLjJWNy44QzIwIDYuOTQzNDIgMTkuOTk5MiA2LjM2MTEzIDE5Ljk2MjQgNS45MTEwNEMxOS45MjY2IDUuNDcyNjIgMTkuODYxNyA1LjI0ODQyIDE5Ljc4MiA1LjA5MjAyQzE5LjU5MDMgNC43MTU3IDE5LjI4NDMgNC40MDk3MyAxOC45MDggNC4yMTc5OUMxOC43NTE2IDQuMTM4MyAxOC41Mjc0IDQuMDczMzcgMTguMDg5IDQuMDM3NTVDMTcuNjM4OSA0LjAwMDc4IDE3LjA1NjYgNCAxNi4yIDRIMTIuOEMxMS45NDM0IDQgMTEuMzYxMSA0LjAwMDc4IDEwLjkxMSA0LjAzNzU1QzEwLjQ3MjYgNC4wNzMzNyAxMC4yNDg0IDQuMTM4MyAxMC4wOTIgNC4yMTc5OUM5LjcxNTcgNC40MDk3MyA5LjQwOTczIDQuNzE1NyA5LjIxNzk5IDUuMDkyMDJDOS4xMzgzIDUuMjQ4NDIgOS4wNzMzNyA1LjQ3MjYyIDkuMDM3NTUgNS45MTEwNEM5LjAxMzU3IDYuMjA0NjMgOS4wMDQ4OSA2LjU1NDQ3IDkuMDAxNzYgN1pNNS45MTEwNCA5LjAzNzU1QzUuNDcyNjIgOS4wNzMzNyA1LjI0ODQyIDkuMTM4MyA1LjA5MjAyIDkuMjE3OTlDNC43MTU3IDkuNDA5NzMgNC40MDk3MyA5LjcxNTcgNC4yMTc5OSAxMC4wOTJDNC4xMzgzIDEwLjI0ODQgNC4wNzMzNyAxMC40NzI2IDQuMDM3NTUgMTAuOTExQzQuMDAwNzggMTEuMzYxMSA0IDExLjk0MzQgNCAxMi44VjE2LjJDNCAxNy4wNTY2IDQuMDAwNzggMTcuNjM4OSA0LjAzNzU1IDE4LjA4OUM0LjA3MzM3IDE4LjUyNzQgNC4xMzgzIDE4Ljc1MTYgNC4yMTc5OSAxOC45MDhDNC40MDk3MyAxOS4yODQzIDQuNzE1NyAxOS41OTAzIDUuMDkyMDIgMTkuNzgyQzUuMjQ4NDIgMTkuODYxNyA1LjQ3MjYyIDE5LjkyNjYgNS45MTEwNCAxOS45NjI0QzYuMzYxMTMgMTkuOTk5MiA2Ljk0MzQyIDIwIDcuOCAyMEgxMS4yQzEyLjA1NjYgMjAgMTIuNjM4OSAxOS45OTkyIDEzLjA4OSAxOS45NjI0QzEzLjUyNzQgMTkuOTI2NiAxMy43NTE2IDE5Ljg2MTcgMTMuOTA4IDE5Ljc4MkMxNC4yODQzIDE5LjU5MDMgMTQuNTkwMyAxOS4yODQzIDE0Ljc4MiAxOC45MDhDMTQuODYxNyAxOC43NTE2IDE0LjkyNjYgMTguNTI3NCAxNC45NjI0IDE4LjA4OUMxNC45OTkyIDE3LjYzODkgMTUgMTcuMDU2NiAxNSAxNi4yVjEyLjhDMTUgMTEuOTQzNCAxNC45OTkyIDExLjM2MTEgMTQuOTYyNCAxMC45MTFDMTQuOTI2NiAxMC40NzI2IDE0Ljg2MTcgMTAuMjQ4NCAxNC43ODIgMTAuMDkyQzE0LjU5MDMgOS43MTU3IDE0LjI4NDMgOS40MDk3MyAxMy45MDggOS4yMTc5OUMxMy43NTE2IDkuMTM4MyAxMy41Mjc0IDkuMDczMzcgMTMuMDg5IDkuMDM3NTVDMTIuNjM4OSA5LjAwMDc4IDEyLjA1NjYgOSAxMS4yIDlINy44QzYuOTQzNDIgOSA2LjM2MTEzIDkuMDAwNzggNS45MTEwNCA5LjAzNzU1WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==) </span> <span class="page-copy-action__icon page-copy-action__icon--check" aria-hidden="true" astro-cid-zl22b5wc=""> ![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtYXN0cm8tY2lkLXpsMjJiNXdjPSJ0cnVlIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik0xOC4wNjMgNS42NzRhMSAxIDAgMCAxIC4yNjMgMS4zOWwtNy41IDExYTEgMSAwIDAgMS0xLjUzMy4xNDNsLTQuNS00LjVhMSAxIDAgMSAxIDEuNDE0LTEuNDE0bDMuNjQ3IDMuNjQ3IDYuODItMTAuMDAzYTEgMSAwIDAgMSAxLjM5LS4yNjNaIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIC8+PC9zdmc+) </span> <span page-copy-label="" astro-cid-zl22b5wc="">Copy Page</span>

</div>

</div>

<div class="relative flex flex-col xl:col-start-1 xl:row-start-1">

<div class="flex flex-col gap-8 mb-2">

<div class="flex flex-col not-prose gap-1 pt-10 lg:pt-8 items-start text-left">

<div class="flex w-full items-start justify-between gap-4 max-md:contents">

<div class="flex min-w-0 flex-wrap items-center gap-3 flex-1">

# Reasoning models

</div>

<div class="shrink-0 pt-1 flex max-w-full flex-wrap items-center gap-2 max-md:order-last xl:hidden">

<div class="w-fit xl:w-full">

<div class="flex flex-col gap-2 xl:min-w-[200px]">

<div state="closed">

<span id="select-trigger-_r267R_7_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="soft" block="" data-size="md" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r267R_1n_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r267R_7n_">Responses<span class="sr-only"> (default)</span></span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

</div>

</div>

<span class="page-copy-action__icon page-copy-action__icon--copy" aria-hidden="true" astro-cid-zl22b5wc=""> ![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtYXN0cm8tY2lkLXpsMjJiNXdjPSJ0cnVlIj48cGF0aCBkPSJNMTIuNzU4NyAySDE2LjI0MTNDMTcuMDQ2MyAxLjk5OTk5IDE3LjcxMDYgMS45OTk5OCAxOC4yNTE4IDIuMDQ0MTlDMTguODEzOSAyLjA5MDEyIDE5LjMzMDYgMi4xODg2OCAxOS44MTYgMi40MzU5N0MyMC41Njg2IDIuODE5NDcgMjEuMTgwNSAzLjQzMTM5IDIxLjU2NCA0LjE4NDA0QzIxLjgxMTMgNC42NjkzNyAyMS45MDk5IDUuMTg2MDggMjEuOTU1OCA1Ljc0ODE3QzIyIDYuMjg5MzYgMjIgNi45NTM3MiAyMiA3Ljc1ODY4VjExLjI0MTNDMjIgMTIuMDQ2MyAyMiAxMi43MTA2IDIxLjk1NTggMTMuMjUxOEMyMS45MDk5IDEzLjgxMzkgMjEuODExMyAxNC4zMzA2IDIxLjU2NCAxNC44MTZDMjEuMTgwNSAxNS41Njg2IDIwLjU2ODYgMTYuMTgwNSAxOS44MTYgMTYuNTY0QzE5LjMzMDYgMTYuODExMyAxOC44MTM5IDE2LjkwOTkgMTguMjUxOCAxNi45NTU4QzE3Ljg5MDYgMTYuOTg1MyAxNy40NzQ1IDE2Ljk5NTEgMTYuOTk4NCAxNi45OTg0QzE2Ljk5NTEgMTcuNDc0NSAxNi45ODUzIDE3Ljg5MDYgMTYuOTU1OCAxOC4yNTE4QzE2LjkwOTkgMTguODEzOSAxNi44MTEzIDE5LjMzMDYgMTYuNTY0IDE5LjgxNkMxNi4xODA1IDIwLjU2ODYgMTUuNTY4NiAyMS4xODA1IDE0LjgxNiAyMS41NjRDMTQuMzMwNiAyMS44MTEzIDEzLjgxMzkgMjEuOTA5OSAxMy4yNTE4IDIxLjk1NThDMTIuNzEwNiAyMiAxMi4wNDYzIDIyIDExLjI0MTMgMjJINy43NTg2OEM2Ljk1MzcyIDIyIDYuMjg5MzYgMjIgNS43NDgxOCAyMS45NTU4QzUuMTg2MDggMjEuOTA5OSA0LjY2OTM3IDIxLjgxMTMgNC4xODQwNCAyMS41NjRDMy40MzEzOSAyMS4xODA1IDIuODE5NDcgMjAuNTY4NiAyLjQzNTk3IDE5LjgxNkMyLjE4ODY4IDE5LjMzMDYgMi4wOTAxMiAxOC44MTM5IDIuMDQ0MTkgMTguMjUxOEMxLjk5OTk4IDE3LjcxMDYgMS45OTk5OSAxNy4wNDYzIDIgMTYuMjQxM1YxMi43NTg3QzEuOTk5OTkgMTEuOTUzNyAxLjk5OTk4IDExLjI4OTQgMi4wNDQxOSAxMC43NDgyQzIuMDkwMTIgMTAuMTg2MSAyLjE4ODY4IDkuNjY5MzcgMi40MzU5NyA5LjE4NDA0QzIuODE5NDcgOC40MzEzOSAzLjQzMTM5IDcuODE5NDcgNC4xODQwNCA3LjQzNTk4QzQuNjY5MzcgNy4xODg2OCA1LjE4NjA4IDcuMDkwMTIgNS43NDgxNyA3LjA0NDE5QzYuMTA5MzkgNy4wMTQ2OCA2LjUyNTQ4IDcuMDA0ODcgNy4wMDE2MiA3LjAwMTYyQzcuMDA0ODcgNi41MjU0OCA3LjAxNDY4IDYuMTA5MzkgNy4wNDQxOSA1Ljc0ODE3QzcuMDkwMTIgNS4xODYwOCA3LjE4ODY4IDQuNjY5MzcgNy40MzU5OCA0LjE4NDA0QzcuODE5NDcgMy40MzEzOSA4LjQzMTM5IDIuODE5NDcgOS4xODQwNCAyLjQzNTk3QzkuNjY5MzcgMi4xODg2OCAxMC4xODYxIDIuMDkwMTIgMTAuNzQ4MiAyLjA0NDE5QzExLjI4OTQgMS45OTk5OCAxMS45NTM3IDEuOTk5OTkgMTIuNzU4NyAyWk05LjAwMTc2IDdMMTEuMjQxMyA3QzEyLjA0NjMgNi45OTk5OSAxMi43MTA2IDYuOTk5OTggMTMuMjUxOCA3LjA0NDE5QzEzLjgxMzkgNy4wOTAxMiAxNC4zMzA2IDcuMTg4NjggMTQuODE2IDcuNDM1OThDMTUuNTY4NiA3LjgxOTQ3IDE2LjE4MDUgOC40MzEzOSAxNi41NjQgOS4xODQwNEMxNi44MTEzIDkuNjY5MzcgMTYuOTA5OSAxMC4xODYxIDE2Ljk1NTggMTAuNzQ4MkMxNyAxMS4yODk0IDE3IDExLjk1MzcgMTcgMTIuNzU4N1YxNC45OTgyQzE3LjQ0NTUgMTQuOTk1MSAxNy43OTU0IDE0Ljk4NjQgMTguMDg5IDE0Ljk2MjRDMTguNTI3NCAxNC45MjY2IDE4Ljc1MTYgMTQuODYxNyAxOC45MDggMTQuNzgyQzE5LjI4NDMgMTQuNTkwMyAxOS41OTAzIDE0LjI4NDMgMTkuNzgyIDEzLjkwOEMxOS44NjE3IDEzLjc1MTYgMTkuOTI2NiAxMy41Mjc0IDE5Ljk2MjQgMTMuMDg5QzE5Ljk5OTIgMTIuNjM4OSAyMCAxMi4wNTY2IDIwIDExLjJWNy44QzIwIDYuOTQzNDIgMTkuOTk5MiA2LjM2MTEzIDE5Ljk2MjQgNS45MTEwNEMxOS45MjY2IDUuNDcyNjIgMTkuODYxNyA1LjI0ODQyIDE5Ljc4MiA1LjA5MjAyQzE5LjU5MDMgNC43MTU3IDE5LjI4NDMgNC40MDk3MyAxOC45MDggNC4yMTc5OUMxOC43NTE2IDQuMTM4MyAxOC41Mjc0IDQuMDczMzcgMTguMDg5IDQuMDM3NTVDMTcuNjM4OSA0LjAwMDc4IDE3LjA1NjYgNCAxNi4yIDRIMTIuOEMxMS45NDM0IDQgMTEuMzYxMSA0LjAwMDc4IDEwLjkxMSA0LjAzNzU1QzEwLjQ3MjYgNC4wNzMzNyAxMC4yNDg0IDQuMTM4MyAxMC4wOTIgNC4yMTc5OUM5LjcxNTcgNC40MDk3MyA5LjQwOTczIDQuNzE1NyA5LjIxNzk5IDUuMDkyMDJDOS4xMzgzIDUuMjQ4NDIgOS4wNzMzNyA1LjQ3MjYyIDkuMDM3NTUgNS45MTEwNEM5LjAxMzU3IDYuMjA0NjMgOS4wMDQ4OSA2LjU1NDQ3IDkuMDAxNzYgN1pNNS45MTEwNCA5LjAzNzU1QzUuNDcyNjIgOS4wNzMzNyA1LjI0ODQyIDkuMTM4MyA1LjA5MjAyIDkuMjE3OTlDNC43MTU3IDkuNDA5NzMgNC40MDk3MyA5LjcxNTcgNC4yMTc5OSAxMC4wOTJDNC4xMzgzIDEwLjI0ODQgNC4wNzMzNyAxMC40NzI2IDQuMDM3NTUgMTAuOTExQzQuMDAwNzggMTEuMzYxMSA0IDExLjk0MzQgNCAxMi44VjE2LjJDNCAxNy4wNTY2IDQuMDAwNzggMTcuNjM4OSA0LjAzNzU1IDE4LjA4OUM0LjA3MzM3IDE4LjUyNzQgNC4xMzgzIDE4Ljc1MTYgNC4yMTc5OSAxOC45MDhDNC40MDk3MyAxOS4yODQzIDQuNzE1NyAxOS41OTAzIDUuMDkyMDIgMTkuNzgyQzUuMjQ4NDIgMTkuODYxNyA1LjQ3MjYyIDE5LjkyNjYgNS45MTEwNCAxOS45NjI0QzYuMzYxMTMgMTkuOTk5MiA2Ljk0MzQyIDIwIDcuOCAyMEgxMS4yQzEyLjA1NjYgMjAgMTIuNjM4OSAxOS45OTkyIDEzLjA4OSAxOS45NjI0QzEzLjUyNzQgMTkuOTI2NiAxMy43NTE2IDE5Ljg2MTcgMTMuOTA4IDE5Ljc4MkMxNC4yODQzIDE5LjU5MDMgMTQuNTkwMyAxOS4yODQzIDE0Ljc4MiAxOC45MDhDMTQuODYxNyAxOC43NTE2IDE0LjkyNjYgMTguNTI3NCAxNC45NjI0IDE4LjA4OUMxNC45OTkyIDE3LjYzODkgMTUgMTcuMDU2NiAxNSAxNi4yVjEyLjhDMTUgMTEuOTQzNCAxNC45OTkyIDExLjM2MTEgMTQuOTYyNCAxMC45MTFDMTQuOTI2NiAxMC40NzI2IDE0Ljg2MTcgMTAuMjQ4NCAxNC43ODIgMTAuMDkyQzE0LjU5MDMgOS43MTU3IDE0LjI4NDMgOS40MDk3MyAxMy45MDggOS4yMTc5OUMxMy43NTE2IDkuMTM4MyAxMy41Mjc0IDkuMDczMzcgMTMuMDg5IDkuMDM3NTVDMTIuNjM4OSA5LjAwMDc4IDEyLjA1NjYgOSAxMS4yIDlINy44QzYuOTQzNDIgOSA2LjM2MTEzIDkuMDAwNzggNS45MTEwNCA5LjAzNzU1WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==) </span> <span class="page-copy-action__icon page-copy-action__icon--check" aria-hidden="true" astro-cid-zl22b5wc=""> ![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGRhdGEtYXN0cm8tY2lkLXpsMjJiNXdjPSJ0cnVlIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik0xOC4wNjMgNS42NzRhMSAxIDAgMCAxIC4yNjMgMS4zOWwtNy41IDExYTEgMSAwIDAgMS0xLjUzMy4xNDNsLTQuNS00LjVhMSAxIDAgMSAxIDEuNDE0LTEuNDE0bDMuNjQ3IDMuNjQ3IDYuODItMTAuMDAzYTEgMSAwIDAgMSAxLjM5LS4yNjNaIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIC8+PC9zdmc+) </span> <span page-copy-label="" astro-cid-zl22b5wc="">Copy Page</span>

</div>

</div>

Learn how reasoning models work and how to use them well.

</div>

</div>

**Reasoning models** use internal reasoning tokens before producing a response. This helps the model plan, use tools effectively, inspect alternatives, recover from ambiguity, and solve harder multi-step tasks. Reasoning models work especially well for complex problem solving, coding, scientific reasoning, and multi-step agentic workflows. They’re also the best models for [Codex CLI](https://github.com/openai/codex), our lightweight coding agent.

Start with `gpt-6.3-astra` for most reasoning workloads. For lower cost, consider [`gpt-6.1-terra`](/api/docs/models/gpt-6.1-terra), or [`gpt-6-luna`](/api/docs/models/gpt-6-luna) for the lowest cost and latency. See [reasoning mode](#reasoning-mode) for models that support `pro`.

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

**Reasoning models work better with the [Responses API](/api/docs/guides/migrate-to-responses)**. While the Chat Completions API is still supported, you’ll get improved model intelligence and performance by using Responses.

</div>

</div>

</div>

</div>

</div>

## <span class="min-w-0">Get started with reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Call the [Responses API](/api/docs/api-reference/responses/create) and specify your reasoning model and reasoning effort:

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Using a reasoning model in the Responses API

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r35R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r35R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r35R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
"""

response = client.responses.create(
    model="gpt-6.3-astra",
    reasoning={"effort": "low"},
    input=[{"role": "user", "content": prompt}],
)

print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
`;

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  reasoning: { effort: "low" },
  input: [
    {
      role: "user",
      content: prompt,
    },
  ],
});

console.log(response.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 prompt := `Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.`

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Reasoning: responses.ReasoningParam{
         Effort: responses.ReasoningEffortLow,
     },
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.Reasoning;
import com.openai.models.ReasoningEffort;
import com.openai.models.responses.ResponseCreateParams;

String prompt =
    """
    Write a bash script that takes a matrix represented as a string with format
    '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
    """
        .strip();

ResponseCreateParams params =
    ResponseCreateParams.builder()
        .model("gpt-6.3-astra")
        .input(prompt)
        .reasoning(Reasoning.builder().effort(ReasoningEffort.LOW).build())
        .build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

string prompt =
    """
    Write a bash script that takes a matrix represented as a string with format
    '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
    """;
CreateResponseOptions options = new()
{
    Model = "gpt-6.3-astra",
    ReasoningOptions = new ResponseReasoningOptions
    {
        ReasoningEffortLevel = ResponseReasoningEffortLevel.Low,
    },
};
options.InputItems.Add(ResponseItem.CreateUserMessageItem(prompt));

ResponseResult response = await client.CreateResponseAsync(options);

Console.WriteLine(response.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  Write a bash script that takes a matrix represented as a string with format
  '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
PROMPT

response = client.responses.create(
  model: "gpt-6.3-astra",
  reasoning: { effort: :low },
  input: prompt
)

puts(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">curl</span>

``` shiki
curl https://api.openai.com/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{
    "model": "gpt-6.3-astra",
    "reasoning": {"effort": "low"},
    "input": [
      {
        "role": "user",
        "content": "Write a bash script that takes a matrix represented as a string with format \"[1,2],[3,4],[5,6]\" and prints the transpose in the same format."
      }
    ]
  }'
```

</div>

</div>

</div>

## <span class="min-w-0">Reasoning effort</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

The `reasoning.effort` parameter guides the model on how much to think when performing a task.

Supported values depend on the model and API and can include `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max`. Lower effort favors speed and lower token usage, while at higher effort the model thinks more completely to provide higher quality responses. The models also reason adaptively across reasoning efforts, using fewer tokens for simpler tasks and thinking harder for complex tasks.

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

For a text request without tools using [`gpt-6.3-astra`](/api/docs/models/gpt-6.3-astra), set `reasoning_effort` in Chat Completions to `low`, `medium`, `high`, or `xhigh`. If Chat Completions rejects `max` with HTTP 400 (`unsupported_value`), try `xhigh`. The Responses API accepts those four values and `max` for `reasoning.effort`. When you omit effort in either API, the model defaults to `medium`.

[GPT-6 Astra](/api/docs/models/gpt-6-astra) does not support `none` reasoning effort. Setting `reasoning.effort` (Responses) or `reasoning_effort` (Chat Completions) to `none` returns HTTP 400. [GPT-6.1 Sol](/api/docs/guides/latest-model?model=gpt-6-astra#gpt-61-sol) does not support `none` or `minimal` and defaults to `medium`.

[GPT-6.2 Astra](/api/docs/models/gpt-6.2-astra) and [GPT-6.2 Sol](/api/docs/models/gpt-6.2-sol) reject requests that set `reasoning.effort` (Responses) or `reasoning_effort` (Chat Completions) to `none`.

Use the [Responses API](/api/docs/guides/migrate-to-responses) for function calling. Chat Completions does not support function calling with GPT-6 Astra or GPT-6.1 Sol.

</div>

</div>

</div>

</div>

</div>

For a text request without tools using `gpt-5.4`, both APIs reject `minimal`. Choose `low` to keep reasoning enabled. If you also set `temperature` to `0.5` and `top_p` to `0.8`, remove both sampling fields. Keeping either can cause another HTTP 400 error. In the Responses API, setting `top_p` to `1` can fail even when the same request succeeds without it.

Defaults are also model-dependent rather than universal. `gpt-5.5` defaults to `medium` reasoning effort. This is the best starting point for `gpt-5.5`’s full balance of quality, reliability and performance.

<div class="table-wrapper md:max-w-5xl mx-auto overflow-x-auto">

<table class="w-full">
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<thead>
<tr>
<th>Effort</th>
<th>Best for</th>
</tr>
</thead>
<tbody>
<tr>
<td><code>none</code></td>
<td>Latency-critical tasks that do not benefit from any reasoning or multi-chained tool calls. For latency-sensitive use cases with <code>gpt-5.5</code>, we recommend trying <code>low</code> to begin with and then moving to <code>none</code> if required.<br />
<br />
Common use cases include voice, fast information retrieval, and classification.</td>
</tr>
<tr>
<td><code>low</code></td>
<td>Efficient reasoning with a modest latency increase. Ideal for use cases requiring tool-use, planning, search, or multi-step decision making, while optimizing for speed and cost.<br />
<br />
Common use cases include data analysis, drafting, execution-oriented coding, and customer support / chat assistant workflows.</td>
</tr>
<tr>
<td><code>medium</code></td>
<td>When quality and reliability matter, and the task involves planning, complex reasoning, and judgement. Default configuration for most workloads, and a well-balanced point on the pareto curve of latency, performance and cost.<br />
<br />
Common use cases include agentic coding, research, working with spreadsheets &amp; slides, and delegating long-horizon work.</td>
</tr>
<tr>
<td><code>high</code></td>
<td>Hard reasoning, complex debugging, deep planning, and high-value tasks where quality and intelligence matters more than latency. Recommended for complex workflows and agentic tasks.<br />
<br />
Common use cases include agentic coding, long-horizon research, and knowledge work. Depending on the complexity of the task, evaluate both <code>medium</code> and <code>high</code>.</td>
</tr>
<tr>
<td><code>xhigh</code></td>
<td>Deep research, asynchronous workflows and agentic tasks that require long runs. Only use when your evals show a clear benefit that justifies the extra latency and cost.<br />
<br />
Common use cases include security and code review, enterprise productivity, deeper research tasks, and challenging coding workflows.</td>
</tr>
<tr>
<td><code>max</code></td>
<td>Maximum reasoning for your most complex tasks. If you are currently using <code>xhigh</code>, evaluate if <code>max</code> results in stronger performance</td>
</tr>
</tbody>
</table>

</div>

For faster time to first visible token in latency-sensitive applications, ask the model to generate a short preamble before continuing with deeper reasoning.

Some models support only a subset of these values, so check the relevant [model page](/api/docs/models) before choosing a setting.

## <span class="min-w-0">Reasoning mode</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

In the Responses API, `standard` is the default reasoning mode. GPT-6.3 Astra doesn’t support `pro` mode.

On supported GPT-5.6 and GPT-6 models, set `reasoning.mode` to `pro` for difficult tasks that need more model work and can tolerate higher latency and token usage.

Reasoning mode and reasoning effort are independent. Mode selects standard or pro execution, while `reasoning.effort` controls how much reasoning the model applies within that mode. If you omit `reasoning.effort`, GPT-5.6 defaults to `medium` in both modes. GPT-6.1 Sol, GPT-6 Sol, and GPT-6 Luna also default to `medium` reasoning effort.

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Using pro reasoning mode

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

``` shiki
curl https://api.openai.com/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{
    "model": "gpt-6.2-sol",
    "reasoning": {
      "mode": "pro",
      "effort": "medium"
    },
    "input": "Review this database migration plan and identify potential failure modes."
  }'
```

</div>

</div>

Pro mode aggregates the model work performed to produce the final answer and bills those tokens at the selected model’s standard [token rates](/api/docs/pricing). Pro mode performs more model work than standard mode, increasing token usage and cost. Existing Pro model IDs keep their current behavior and pricing.

## <span class="min-w-0">How reasoning works</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Reasoning models introduce **reasoning tokens** in addition to input and output tokens. The models use these reasoning tokens to “think,” breaking down the prompt and considering multiple approaches to generating a response. Our reasoning models like `gpt-5.5` and `gpt-5.4` support interleaved thinking, where the model is able to generate visible output tokens before and in between thinking, and is able to think in between tool calls.

For models released before GPT-5.6, the default behavior in a multi-step conversation is to carry over input and output tokens from each step without rendering reasoning from earlier turns into the next sample. GPT-5.6 models instead default to rendering available reasoning from earlier turns. Use `reasoning.context` to select either behavior on supported models.

![Reasoning tokens with current-turn context](https://cdn.openai.com/API/docs/images/context-window.png)

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

While reasoning tokens are not visible via the API, they still occupy space in the model’s context window and are billed as [output tokens](https://openai.com/api/pricing).

</div>

</div>

</div>

</div>

</div>

## <span class="min-w-0">Controlling costs</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

To manage costs with reasoning models, you can limit the total number of tokens the model generates, including reasoning tokens, visible output tokens, and non-visible formatting tokens, by using the [`max_output_tokens`](/api/reference/resources/responses/methods/create#%28resource%29%20responses%20%3E%20%28method%29%20create%20%3E%20%28params%29%200.non_streaming%20%3E%20%28param%29%20max_output_tokens%20%3E%20%28schema%29) parameter. See [output token counts](/api/docs/guides/token-counting#understand-output-token-counts) for details about how generated tokens are reflected in usage and output limits.

### <span class="min-w-0">Managing the context window</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

It’s important to ensure there’s enough space in the context window for reasoning tokens when creating responses. Depending on the problem’s complexity, the models may generate anywhere from a few hundred to tens of thousands of reasoning tokens. The exact number of reasoning tokens used is visible in the [usage object of the response object](/api/reference/resources/responses/methods/create#%28resource%29%20responses%20%3E%20%28model%29%20response%20%3E%20%28schema%29%20%3E%20%28property%29%20usage), under `output_tokens_details`:

``` astro-code
{
  "usage": {
    "input_tokens": 75,
    "input_tokens_details": {
      "cached_tokens": 0,
      "cache_write_tokens": 0
    },
    "output_tokens": 1186,
    "output_tokens_details": {
      "reasoning_tokens": 1024
    },
    "total_tokens": 1261
  }
}
```

Context window lengths are found on the [model reference page](/api/docs/models), and will differ across model snapshots.

### <span class="min-w-0">Allocating space for reasoning</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

If the generated tokens reach the context window limit or the `max_output_tokens` value you’ve set, you’ll receive a response with a `status` of `incomplete` and `incomplete_details` with `reason` set to `max_output_tokens`. This might occur before any visible output tokens are produced, meaning you could incur costs for input and reasoning tokens without receiving a visible response.

To prevent this, ensure there’s sufficient space in the context window or adjust the `max_output_tokens` value to a higher number. OpenAI recommends reserving at least 25,000 tokens for reasoning and outputs when you start experimenting with these models. As you become familiar with the number of reasoning tokens your prompts require, you can adjust this buffer accordingly.

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Handling incomplete responses

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r37R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r37R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r37R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
"""

response = client.responses.create(
    model="gpt-6.3-astra",
    reasoning={"effort": "medium"},
    input=[{"role": "user", "content": prompt}],
    max_output_tokens=300,
)

if (
    response.status == "incomplete"
    and response.incomplete_details.reason == "max_output_tokens"
):
    print("Ran out of tokens")
    if response.output_text:
        print("Partial output:", response.output_text)
    else:
        print("Ran out of tokens during reasoning")
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
`;

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  reasoning: { effort: "medium" },
  input: [
    {
      role: "user",
      content: prompt,
    },
  ],
  max_output_tokens: 300,
});

if (
  response.status === "incomplete" &&
  response.incomplete_details?.reason === "max_output_tokens"
) {
  console.log("Ran out of tokens");
  if (response.output_text?.length > 0) {
    console.log("Partial output:", response.output_text);
  } else {
    console.log("Ran out of tokens during reasoning");
  }
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 prompt := `Write a bash script that takes a matrix represented as a string with
format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.`

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model:           "gpt-6.3-astra",
     MaxOutputTokens: openai.Int(300),
     Reasoning: responses.ReasoningParam{
         Effort: responses.ReasoningEffortMedium,
     },
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 if response.Status == responses.ResponseStatusIncomplete {
     fmt.Println("Ran out of tokens")
     if text := response.OutputText(); text != "" {
         fmt.Println("Partial output:", text)
     }
 }
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.Reasoning;
import com.openai.models.ReasoningEffort;
import com.openai.models.responses.Response;
import com.openai.models.responses.ResponseCreateParams;
import com.openai.models.responses.ResponseStatus;

ResponseCreateParams params =
    ResponseCreateParams.builder()
        .model("gpt-6.3-astra")
        .input(
            "Write a bash script that takes a matrix represented as a string with format "
                + "'[1,2],[3,4],[5,6]' and prints the transpose in the same format.")
        .maxOutputTokens(300)
        .reasoning(Reasoning.builder().effort(ReasoningEffort.MEDIUM).build())
        .build();

var response = client.responses().create(params);
if (response.status().filter(ResponseStatus.INCOMPLETE::equals).isPresent()
    && response
        .incompleteDetails()
        .flatMap(Response.IncompleteDetails::reason)
        .filter(Response.IncompleteDetails.Reason.MAX_OUTPUT_TOKENS::equals)
        .isPresent()) {
  System.out.println("Ran out of tokens");
  response.output().stream()
      .flatMap(item -> item.message().stream())
      .flatMap(message -> message.content().stream())
      .flatMap(content -> content.outputText().stream())
      .forEach(text -> System.out.println("Partial output: " + text.text()));
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

CreateResponseOptions options = new()
{
    Model = "gpt-6.3-astra",
    MaxOutputTokenCount = 300,
    ReasoningOptions = new ResponseReasoningOptions
    {
        ReasoningEffortLevel = ResponseReasoningEffortLevel.Medium,
    },
};
options.InputItems.Add(
    ResponseItem.CreateUserMessageItem(
        "Write a bash script that takes a matrix represented as a string with "
        + "format '[1,2],[3,4],[5,6]' and prints the transpose in the same format.")
);

ResponseResult response = await client.CreateResponseAsync(options);
if (
    response.Status == ResponseStatus.Incomplete
    && response.IncompleteStatusDetails?.Reason == ResponseIncompleteStatusReason.MaxOutputTokens
)
{
    Console.WriteLine("The response ended before all output tokens were generated.");
    string partialOutput = response.GetOutputText();
    Console.WriteLine(
        string.IsNullOrWhiteSpace(partialOutput)
            ? "Ran out of tokens during reasoning."
            : $"Partial output: {partialOutput}"
    );
}
else if (
    response.Status == ResponseStatus.Incomplete
    && response.IncompleteStatusDetails?.Reason == ResponseIncompleteStatusReason.ContentFilter
)
{
    Console.WriteLine("The response was interrupted by the content filter.");
}
else if (response.Status == ResponseStatus.Completed)
{
    Console.WriteLine(response.GetOutputText());
}
else
{
    throw new InvalidOperationException($"The response ended with status: {response.Status}");
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  Write a bash script that takes a matrix represented as a string with format
  '[1,2],[3,4],[5,6]' and prints the transpose in the same format.
PROMPT

response = client.responses.create(
  model: "gpt-6.3-astra",
  max_output_tokens: 300,
  reasoning: { effort: :medium },
  input: prompt
)

if response.status == OpenAI::Responses::ResponseStatus::INCOMPLETE
  puts("Ran out of tokens")
  puts("Partial output: #{response.output_text}") unless response.output_text.empty?
end
```

</div>

</div>

</div>

## <span class="min-w-0">Preserve reasoning across calls</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Conversation state and reasoning state serve different purposes. Passing messages across calls gives the model the visible conversation history. On supported models, persisted reasoning also lets the model render compatible reasoning items from earlier turns into its next context.

Persisted reasoning provides continuity; it does not expose the model’s raw reasoning. The reasoning items remain opaque, and the API does not return their reasoning text. Set `reasoning.context` to control which available reasoning items the model can use:

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

The [GPT-5.6 model family](/api/docs/guides/latest-model?model=gpt-5.6) supports `all_turns` and uses it by default. Earlier models default to `current_turn`. [GPT-6.1 Sol](/api/docs/models/gpt-6.1-sol) also supports `all_turns`. Omit `reasoning.context` or set it to `auto` to use the selected model’s default.

</div>

</div>

</div>

</div>

</div>

<div class="table-wrapper md:max-w-5xl mx-auto overflow-x-auto">

| Value | Behavior |
|----|----|
| `auto` | Uses the selected model’s default. Omitting `reasoning.context` has the same effect as `auto`. |
| `current_turn` | Makes reasoning from the active turn available, but does not render reasoning from earlier turns into the next sample. |
| `all_turns` | Renders available, compatible reasoning items from earlier turns into the next sample. GPT-5.6 models and GPT-6.1 Sol support this value. |

</div>

The response’s `reasoning.context` field contains the effective mode, either `current_turn` or `all_turns`. Check this field on each response to confirm which mode the model used. The setting does not create reasoning items that are not already available.

`all_turns` has an effect only when the request has access to earlier response items. Use `previous_response_id`, attach the response to a conversation, or manually replay the complete response history. On the first request, `current_turn` and `all_turns` behave the same because no earlier reasoning exists.

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

Persisted reasoning can be reused only within the same model family. For example, `gpt-5.6-sol`, `gpt-5.6-terra`, and `gpt-5.6-luna` can reuse each other’s reasoning, but reasoning does not carry between the GPT-5.6 and GPT-5.5 families.

When you switch model families, the API omits incompatible reasoning from the model’s context, even when `reasoning.context` is `all_turns`.

</div>

</div>

</div>

</div>

</div>

### <span class="min-w-0">Continue reasoning with stored responses</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

Use `previous_response_id` for the shortest stateful integration:

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Preserve reasoning with a previous response

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r38R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r38R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r38R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()
model = "gpt-6.1-sol"

first = client.responses.create(
    model=model,
    input="Inspect this repository and identify the likely bug.",
    reasoning={"context": "current_turn"},
)

second = client.responses.create(
    model=model,
    previous_response_id=first.id,
    input="Now patch the bug and explain the change.",
    reasoning={"context": "all_turns"},
)

print(second.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";

const client = new OpenAI();

const first = await client.responses.create({
  model: "gpt-6.1-sol",
  input: "Inspect this repository and identify the likely bug.",
  reasoning: { context: "current_turn" },
});

const second = await client.responses.create({
  model: "gpt-6.1-sol",
  previous_response_id: first.id,
  input: "Now patch the bug and explain the change.",
  reasoning: { context: "all_turns" },
});

console.log(second.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 model := "gpt-6.1-sol"

 first, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: model,
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String("Inspect this repository and identify the likely bug."),
     },
     Reasoning: responses.ReasoningParam{
         Context: responses.ReasoningContextCurrentTurn,
     },
 })
 if err != nil {
     panic(err)
 }

 second, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model:              model,
     PreviousResponseID: openai.String(first.ID),
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String("Now patch the bug and explain the change."),
     },
     Reasoning: responses.ReasoningParam{
         Context: responses.ReasoningContextAllTurns,
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(second.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.JsonValue;
import com.openai.models.Reasoning;
import com.openai.models.responses.ResponseCreateParams;

var first =
    client
        .responses()
        .create(
            ResponseCreateParams.builder()
                .model("gpt-6.1-sol")
                .input("Inspect this repository and identify the likely bug.")
                .reasoning(
                    Reasoning.builder()
                        .putAdditionalProperty("context", JsonValue.from("current_turn"))
                        .build())
                .build());

var second =
    client
        .responses()
        .create(
            ResponseCreateParams.builder()
                .model("gpt-6.1-sol")
                .input("Now patch the bug and explain the change.")
                .previousResponseId(first.id())
                .reasoning(
                    Reasoning.builder()
                        .putAdditionalProperty("context", JsonValue.from("all_turns"))
                        .build())
                .build());
second.output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

List<ResponseItem> history = [ResponseItem.CreateUserMessageItem("Inspect this repository and identify the likely bug.")];
ResponseResult first = await client.CreateResponseAsync(new CreateResponseOptions("gpt-6.1-sol", history)
{
    ReasoningOptions = new ResponseReasoningOptions { Context = ResponseReasoningContext.CurrentTurn },
});

ResponseResult second = await client.CreateResponseAsync(new CreateResponseOptions(
    "gpt-6.1-sol", [ResponseItem.CreateUserMessageItem("Now patch the bug and explain the change.")])
{
    PreviousResponseId = first.Id,
    ReasoningOptions = new ResponseReasoningOptions { Context = ResponseReasoningContext.AllTurns },
});
Console.WriteLine(second.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new

first = client.responses.create(
  model: "gpt-6.1-sol",
  input: "Inspect this repository and identify the likely bug.",
  reasoning: { context: :current_turn }
)

second = client.responses.create(
  model: "gpt-6.1-sol",
  previous_response_id: first.id,
  input: "Now patch the bug and explain the change.",
  reasoning: { context: :all_turns }
)

puts(second.output_text)
```

</div>

</div>

</div>

Use `current_turn` when replaying older response items that the model no longer needs. Those reasoning items can remain in the API payload for continuity, but the service does not render them into the new sample. This can reduce the rendered context for long-running workflows.

### <span class="min-w-0">Preserve reasoning without stored responses</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

When you create a response in stateless mode, reasoning items in the response’s `output` array include an `encrypted_content` property by default. Stateless mode applies when `store` is `false` or when your organization uses Zero Data Retention (ZDR). The API still accepts the legacy `reasoning.encrypted_content` value in `include` for compatibility, but doesn’t require it.

The following request returns encrypted reasoning content without specifying `include`:

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithCopyFloat_1czwd_145">

<div class="_copyFloat_1czwd_157">

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

``` shiki
curl https://api.openai.com/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{
    "model": "gpt-6.3-astra",
    "store": false,
    "reasoning": {"effort": "medium"},
    "input": "What is the weather like today?",
    "tools": [ ... function config here ... ]
  }'
```

</div>

</div>

Reasoning items in the `output` array will include an `encrypted_content` property containing encrypted reasoning tokens that you can pass to future calls.

To use `all_turns` with `store: false`, preserve every output item, append the next user message, and replay the complete history:

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Preserve reasoning without storing responses

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r40R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r40R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r40R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()
model = "gpt-6.1-sol"

history = [
    {
        "role": "user",
        "content": "Inspect this repository and identify the likely bug.",
    }
]

first = client.responses.create(
    model=model,
    store=False,
    input=history,
    reasoning={"context": "current_turn"},
)

# Keep every output item, including encrypted reasoning and assistant phase.
history.extend(item.to_dict() for item in first.output)
history.append(
    {
        "role": "user",
        "content": "Now patch the bug and explain the change.",
    }
)

second = client.responses.create(
    model=model,
    store=False,
    input=history,
    reasoning={"context": "all_turns"},
)

print(second.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";
import { toResponseInputItems } from "openai/lib/responses/ResponseInputItems";

const client = new OpenAI();

const history: OpenAI.Responses.ResponseInput = [
  {
    role: "user",
    content: "Inspect this repository and identify the likely bug.",
  },
];

const first = await client.responses.create({
  model: "gpt-6.1-sol",
  store: false,
  input: history,
  reasoning: { context: "current_turn" },
});

// Keep replayable output, including encrypted reasoning and assistant phase.
history.push(...toResponseInputItems(first.output));
history.push({
  role: "user",
  content: "Now patch the bug and explain the change.",
});

const second = await client.responses.create({
  model: "gpt-6.1-sol",
  store: false,
  input: history,
  reasoning: { context: "all_turns" },
});

console.log(second.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "encoding/json"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
 "github.com/openai/openai-go/v3/shared"
)

func main() {
 client := openai.NewClient()
 history := []responses.ResponseInputItemUnionParam{
     responses.ResponseInputItemParamOfMessage("Inspect this repository and identify the likely bug.", responses.EasyInputMessageRoleUser),
 }
 first, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model:     "gpt-6.1-sol",
     Store:     openai.Bool(false),
     Input:     responses.ResponseNewParamsInputUnion{OfInputItemList: history},
     Reasoning: shared.ReasoningParam{Context: shared.ReasoningContextCurrentTurn},
 })
 if err != nil {
     panic(err)
 }
 history = append(history, outputAsInput(first.Output)...)
 history = append(history, responses.ResponseInputItemParamOfMessage(
     "Now patch the bug and explain the change.",
     responses.EasyInputMessageRoleUser,
 ))
 second, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model:     "gpt-6.1-sol",
     Store:     openai.Bool(false),
     Input:     responses.ResponseNewParamsInputUnion{OfInputItemList: history},
     Reasoning: shared.ReasoningParam{Context: shared.ReasoningContextAllTurns},
 })
 if err != nil {
     panic(err)
 }
 fmt.Println(second.OutputText())
}

func outputAsInput(output []responses.ResponseOutputItemUnion) []responses.ResponseInputItemUnionParam {
 input := make([]responses.ResponseInputItemUnionParam, 0, len(output))
 for _, item := range output {
     var converted responses.ResponseInputItemUnion
     if err := json.Unmarshal([]byte(item.RawJSON()), &converted); err != nil {
         panic(err)
     }
     input = append(input, converted.ToParam())
 }
 return input
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.JsonValue;
import com.openai.models.Reasoning;
import com.openai.models.responses.EasyInputMessage;
import com.openai.models.responses.ResponseCreateParams;
import com.openai.models.responses.ResponseInputItem;
import java.util.ArrayList;

var history = new ArrayList<ResponseInputItem>();
history.add(
    ResponseInputItem.ofEasyInputMessage(
        EasyInputMessage.builder()
            .role(EasyInputMessage.Role.USER)
            .content("Inspect this repository and identify the likely bug.")
            .build()));

var first =
    client
        .responses()
        .create(
            ResponseCreateParams.builder()
                .model("gpt-6.1-sol")
                .inputOfResponse(history)
                .store(false)
                .reasoning(
                    Reasoning.builder()
                        .putAdditionalProperty("context", JsonValue.from("current_turn"))
                        .build())
                .build());
first.output().stream()
    .map(item -> JsonValue.from(item).convert(ResponseInputItem.class))
    .forEach(history::add);
history.add(
    ResponseInputItem.ofEasyInputMessage(
        EasyInputMessage.builder()
            .role(EasyInputMessage.Role.USER)
            .content("Now patch the bug and explain the change.")
            .build()));

client
    .responses()
    .create(
        ResponseCreateParams.builder()
            .model("gpt-6.1-sol")
            .inputOfResponse(history)
            .store(false)
            .reasoning(
                Reasoning.builder()
                    .putAdditionalProperty("context", JsonValue.from("all_turns"))
                    .build())
            .build())
    .output()
    .stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

List<ResponseItem> history = [ResponseItem.CreateUserMessageItem("Inspect this repository and identify the likely bug.")];
ResponseResult first = await client.CreateResponseAsync(new CreateResponseOptions("gpt-6.1-sol", history)
{
    ReasoningOptions = new ResponseReasoningOptions { Context = ResponseReasoningContext.CurrentTurn },
    StoredOutputEnabled = false,
});

// Preserve every output item, including encrypted reasoning.
history.AddRange(first.OutputItems);
history.Add(ResponseItem.CreateUserMessageItem("Now patch the bug and explain the change."));
ResponseResult second = await client.CreateResponseAsync(new CreateResponseOptions("gpt-6.1-sol", history)
{
    StoredOutputEnabled = false,
    ReasoningOptions = new ResponseReasoningOptions { Context = ResponseReasoningContext.AllTurns },
});
Console.WriteLine(second.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
history = [
  {
    role: :user,
    content: "Inspect this repository and identify the likely bug."
  }
]

first = client.responses.create(
  model: "gpt-6.1-sol",
  store: false,
  input: history,
  reasoning: { context: :current_turn }
)
history.concat(first.output)
history << {
  role: :user,
  content: "Now patch the bug and explain the change."
}

second = client.responses.create(
  model: "gpt-6.1-sol",
  store: false,
  input: history,
  reasoning: { context: :all_turns }
)

puts(second.output_text)
```

</div>

</div>

</div>

### <span class="min-w-0">Keeping reasoning items in context</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

When doing [function calling](/api/docs/guides/function-calling) with a reasoning model in the [Responses API](/api/reference/resources/responses/methods/create), pass back the reasoning items returned with the function calls along with the tool outputs. This lets the model continue reasoning after a tool call.

You can carry reasoning items forward using `previous_response_id`. If you manage conversation history yourself, include the original input and all [output](/api/reference/resources/responses/methods/create#%28resource%29%20responses%20%3E%20%28model%29%20response%20%3E%20%28schema%29%20%3E%20%28property%29%20output) items from each response in the [input](/api/reference/resources/responses/methods/create#%28resource%29%20responses%20%3E%20%28method%29%20create%20%3E%20%28params%29%200.non_streaming%20%3E%20%28param%29%20input%20%3E%20%28schema%29) of the next request. Keep those items in their original order and append new items.

For newer frontier models, changes to the history preceding a reasoning item can cause the API to drop that reasoning. See [Keep the prefix unchanged](/api/docs/guides/keep-prefix-unchanged) for guidance on changing instructions and tool outputs, and managing long conversations.

## <span class="min-w-0">Change reasoning mid-conversation</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Use `configuration_update` to increase reasoning effort for difficult work or reduce it for routine follow-ups. Add the update between responses while leaving the request-level `reasoning.effort` unchanged. This preserves the original prompt prefix for [prompt caching](/api/docs/guides/prompt-caching).

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

On supported GPT-6 and later models, you can update reasoning effort and response format in standard, single-agent mode.

</div>

</div>

</div>

</div>

</div>

Add the following item before the next user message in the `input` array of an HTTP Responses request or a WebSocket `response.create` request:

``` astro-code
{
  "type": "configuration_update",
  "reasoning": {
    "effort": "high"
  }
}
```

For example, if the conversation starts with request-level effort `low`, this update selects `high` for the next response and subsequent responses until another update overrides it.

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Increase reasoning effort for a follow-up

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r41R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r41R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r41R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()
model = "gpt-6-astra"

response = client.responses.create(
    model=model,
    reasoning={"effort": "low"},
    input="Draft a database migration plan.",
    store=True,
)
print(response.output_text)

response = client.responses.create(
    model=model,
    previous_response_id=response.id,
    reasoning={"effort": "low"},
    input=[
        {
            "type": "configuration_update",
            "reasoning": {"effort": "high"},
        },
        {
            "role": "user",
            "content": "Analyze the failure modes and propose rollback steps.",
        },
    ],
    store=True,
)
print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";

const client = new OpenAI();
const model = "gpt-6-astra";

const first = await client.responses.create({
  model,
  reasoning: { effort: "low" },
  input: "Draft a database migration plan.",
});

const next = await client.responses.create({
  model,
  reasoning: { effort: "low" },
  previous_response_id: first.id,
  input: [
    { type: "configuration_update", reasoning: { effort: "high" } },
    {
      role: "user",
      content: "Analyze the failure modes and propose rollback steps.",
    },
  ],
});
console.log(next.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
 "github.com/openai/openai-go/v3/shared"
)

func main() {
 client := openai.NewClient()
 ctx := context.Background()
 first, err := client.Responses.New(ctx, responses.ResponseNewParams{
     Store:     openai.Bool(true),
     Model:     "gpt-6-astra",
     Reasoning: shared.ReasoningParam{Effort: shared.ReasoningEffortLow},
     Input:     responses.ResponseNewParamsInputUnion{OfString: openai.String("Draft a database migration plan.")},
 })
 if err != nil {
     panic(err)
 }
 fmt.Println(first.OutputText())
 response, err := client.Responses.New(ctx, responses.ResponseNewParams{
     Model:              "gpt-6-astra",
     PreviousResponseID: openai.String(first.ID),
     // Keep the original request-level setting; the item updates the conversation.
     Reasoning: shared.ReasoningParam{Effort: shared.ReasoningEffortLow},
     Input: responses.ResponseNewParamsInputUnion{OfInputItemList: responses.ResponseInputParam{
         {OfConfigurationUpdate: &responses.ResponseConfigurationUpdateItemParam{
             Reasoning: responses.ResponseConfigurationUpdateItemParamReasoning{Effort: shared.ReasoningEffortHigh},
         }},
         responses.ResponseInputItemParamOfMessage("Analyze the failure modes and propose rollback steps.", responses.EasyInputMessageRoleUser),
     }},
 })
 if err != nil {
     panic(err)
 }
 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.models.Reasoning;
import com.openai.models.ReasoningEffort;
import com.openai.models.responses.EasyInputMessage;
import com.openai.models.responses.Response;
import com.openai.models.responses.ResponseConfigurationUpdateItemParam;
import com.openai.models.responses.ResponseCreateParams;
import com.openai.models.responses.ResponseInputItem;
import java.util.List;

Response first =
    client
        .responses()
        .create(
            ResponseCreateParams.builder()
                .model("gpt-6-astra")
                .store(true)
                .reasoning(Reasoning.builder().effort(ReasoningEffort.LOW).build())
                .input("Draft a database migration plan.")
                .build());
Response response =
    client
        .responses()
        .create(
            ResponseCreateParams.builder()
                .model("gpt-6-astra")
                .previousResponseId(first.id())
                // Keep the original request-level setting; the item updates the conversation.
                .reasoning(Reasoning.builder().effort(ReasoningEffort.LOW).build())
                .inputOfResponse(
                    List.of(
                        ResponseInputItem.ofConfigurationUpdate(
                            ResponseConfigurationUpdateItemParam.builder()
                                .reasoning(
                                    ResponseConfigurationUpdateItemParam.Reasoning.builder()
                                        .effort(ReasoningEffort.HIGH)
                                        .build())
                                .build()),
                        ResponseInputItem.ofEasyInputMessage(
                            EasyInputMessage.builder()
                                .role(EasyInputMessage.Role.USER)
                                .content(
                                    "Analyze the failure modes and propose rollback steps.")
                                .build())))
                .build());
response.output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
first = client.responses.create(
  model: "gpt-6-astra",
  store: true,
  reasoning: OpenAI::Models::Reasoning.new(effort: :low),
  input: "Draft a database migration plan."
)
puts(first.output_text)
response = client.responses.create(
  model: "gpt-6-astra",
  previous_response_id: first.id,
  # Keep the original request-level setting; the item updates the conversation.
  reasoning: OpenAI::Models::Reasoning.new(effort: :low),
  input: [
    OpenAI::Models::Responses::ResponseConfigurationUpdateItemParam.new(
      reasoning: OpenAI::Models::Responses::ResponseConfigurationUpdateItemParam::Reasoning.new(
        effort: :high
      )
    ),
    OpenAI::Models::Responses::EasyInputMessage.new(
      role: :user,
      content: "Analyze the failure modes and propose rollback steps."
    )
  ]
)
puts(response.output_text)
```

</div>

</div>

</div>

Preserve updates with `previous_response_id`, or replay them in their original positions when [managing conversation history manually](/api/docs/guides/conversation-state#manually-manage-conversation-state). The response’s `reasoning.effort` continues to report the request-level setting, not the effort selected by the update.

You can set `reasoning.effort` and [`text.format`](/api/docs/guides/structured-outputs?api-mode=responses#change-the-response-format-mid-conversation) in the same `configuration_update` item. An update to either setting alone preserves the other.

You can combine configuration updates with automatic compaction through `context_management`. If earlier updates exist, the API emits a fresh update after the compaction item with the latest effort and output format. Automatic truncation and the standalone `/responses/compact` endpoint still reject histories containing updates. See the [Compaction guide](/api/docs/guides/compaction#continue-with-configuration-updates-and-tools) for how to prepare a standalone request.

You can still explicitly compact history by including a `compaction_trigger` item in a `/responses` request. After compaction, add a fresh `configuration_update` before the next user message. Restate each setting you changed, including the format if you changed it.

Normal prompt caching requirements still apply. To send user instructions while a response is running, use [Mid-turn steering](/api/docs/guides/steering).

## <span class="min-w-0">Reasoning item removal across requests</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

The API removes reasoning items if you switch model families, downgrade to a less capable model, or switch organizations or users mid-conversation as one of our safeguards against distillation. Starting with 6.2, reasoning items with a `safety_identifier` change or a modified conversation history (the prefix) will also be removed.

You can use `input_transformations` in the response to diagnose unintended removal:

<div class="table-wrapper md:max-w-5xl mx-auto overflow-x-auto">

| Reason | When the API removes the item |
|----|----|
| `prefix_mismatch` | On GPT-6.2 and later, you change the history before the reasoning item. For example, rewriting an earlier tool result or deleting a user message changes the prefix, but appending new items after the reasoning item does not by itself trigger this reason. |
| `end_user_mismatch` | On GPT-6.2 and later, the `safety_identifier` on the request that created the item differs from the one on the request that reuses it. This includes supplying an identifier on only one of the two requests. Using the same identifier on both requests, or omitting it from both, passes this check. |
| `model_mismatch` | You switch model families or move to a less capable model within the same family. Moving to a more capable model within the same family preserves compatible reasoning if the other checks pass. |
| `organization_mismatch` | You reuse an item from another organization, or from a different workspace under a different user. |
| `turn_boundary` | The item comes from an earlier turn and the model uses only current-turn reasoning. Models released before GPT-5.6 use current-turn reasoning by default. On supported models, `reasoning.context` controls whether earlier turns are eligible. |

</div>

## <span class="min-w-0">Reasoning summaries</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

While we don’t expose the raw reasoning tokens emitted by the model, you can view a summary of the model’s reasoning using the `summary` parameter. See our [model documentation](/api/docs/models) to check which reasoning models support summaries.

Different models support different reasoning summary settings. For example, our computer use model supports the `concise` summarizer, while o4-mini supports `detailed`. To access the most detailed summarizer available for a model, set the value of this parameter to `auto`. `auto` will be equivalent to `detailed` for most reasoning models today, but there may be more granular settings in the future.

Reasoning summary output is part of the [`summary` array](/api/reference/resources/responses/methods/create#%28resource%29%20responses%20%3E%20%28model%29%20response_output_item%20%3E%20%28schema%29%20%3E%20%28variant%29%207%20%3E%20%28property%29%20summary) in the `reasoning` output item. This output will not be included unless you explicitly opt in to including reasoning summaries.

The example below shows how to make an API request that includes a reasoning summary.

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Include a reasoning summary with the API response

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r42R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r42R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r42R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-6.3-astra",
    input="What is the capital of France?",
    reasoning={"effort": "low", "summary": "auto"},
)

print(response.output)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";
const openai = new OpenAI();

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  input: "What is the capital of France?",
  reasoning: {
    effort: "low",
    summary: "auto",
  },
});

console.log(response.output);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String("What is the capital of France?"),
     },
     Reasoning: responses.ReasoningParam{
         Effort:  responses.ReasoningEffortLow,
         Summary: responses.ReasoningSummaryAuto,
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(response.Output)
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.Reasoning;
import com.openai.models.ReasoningEffort;
import com.openai.models.responses.ResponseCreateParams;

ResponseCreateParams params =
    ResponseCreateParams.builder()
        .model("gpt-6.3-astra")
        .input("What is the capital of France?")
        .reasoning(
            Reasoning.builder()
                .effort(ReasoningEffort.LOW)
                .summary(Reasoning.Summary.AUTO)
                .build())
        .build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.reasoning().stream())
    .flatMap(reasoning -> reasoning.summary().stream())
    .forEach(summary -> System.out.println(summary.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

CreateResponseOptions options = new()
{
    Model = "gpt-6.3-astra",
    ReasoningOptions = new ResponseReasoningOptions
    {
        ReasoningEffortLevel = ResponseReasoningEffortLevel.Low,
        ReasoningSummaryVerbosity = ResponseReasoningSummaryVerbosity.Auto,
    },
};
options.InputItems.Add(ResponseItem.CreateUserMessageItem("What is the capital of France?"));

ResponseResult response = await client.CreateResponseAsync(options);
foreach (ReasoningResponseItem reasoning in response.OutputItems.OfType<ReasoningResponseItem>())
{
    Console.WriteLine(reasoning.GetSummaryText());
}
Console.WriteLine(response.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new

response = client.responses.create(
  model: "gpt-6.3-astra",
  input: "What is the capital of France?",
  reasoning: {
    effort: :low,
    summary: :auto
  }
)

puts(response.output)
```

</div>

<div class="code-block hidden">

<span class="sr-only">curl</span>

``` shiki
curl https://api.openai.com/v1/responses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -d '{
    "model": "gpt-6.3-astra",
    "input": "What is the capital of France?",
    "reasoning": {
        "effort": "low",
        "summary": "auto"
    }
  }'
```

</div>

</div>

</div>

This API request will return an output array with both an assistant message and a summary of the model’s reasoning in generating that response.

``` astro-code
[
  {
    "id": "rs_6876cf02e0bc8192b74af0fb64b715ff06fa2fcced15a5ac",
    "type": "reasoning",
    "summary": [
      {
        "type": "summary_text",
        "text": "**Answering a simple question**\n\nI\u2019m looking at a straightforward question: the capital of France is Paris. It\u2019s a well-known fact, and I want to keep it brief and to the point. Paris is known for its history, art, and culture, so it might be nice to add just a hint of that charm. But mostly, I\u2019ll aim to focus on delivering a clear and direct answer, ensuring the user gets what they\u2019re looking for without any extra fluff."
      }
    ]
  },
  {
    "id": "msg_6876cf054f58819284ecc1058131305506fa2fcced15a5ac",
    "type": "message",
    "status": "completed",
    "content": [
      {
        "type": "output_text",
        "annotations": [],
        "logprobs": [],
        "text": "The capital of France is Paris."
      }
    ],
    "role": "assistant"
  }
]
```

<div class="_Notice_d6ijw_1">

<div class="_Alert_1bpiz_1" variant="outline" data-color="primary" actions-placement="end">

<div class="_Indicator_1bpiz_159">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMyAxMmExIDEgMCAxIDAtMiAwdjRhMSAxIDAgMSAwIDIgMHYtNFptLTEtMi41QTEuMjUgMS4yNSAwIDEgMCAxMiA3YTEuMjUgMS4yNSAwIDAgMCAwIDIuNVoiIC8+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBkPSJNMTIgMkM2LjQ3NyAyIDIgNi40NzcgMiAxMnM0LjQ3NyAxMCAxMCAxMCAxMC00LjQ3NyAxMC0xMFMxNy41MjMgMiAxMiAyWk00IDEyYTggOCAwIDEgMSAxNiAwIDggOCAwIDAgMS0xNiAwWiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

<div class="_Content_1bpiz_147">

<div class="_Message_1bpiz_166">

<div class="_Description_1bpiz_176">

Before using summarizers with our latest reasoning models, you may need to complete [organization verification](https://help.openai.com/en/articles/10910291-api-organization-verification) to ensure safe deployment. Get started with verification on the [platform settings page](https://platform.openai.com/settings/organization/general).

</div>

</div>

</div>

</div>

</div>

## <span class="min-w-0">`phase` parameter</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

For long-running or tool-heavy flows with GPT-5.5 and GPT-5.4 in the Responses API, use the assistant message `phase` field to avoid early stopping and other misbehavior. `phase` is optional at the API level, but OpenAI recommends using it. Use `phase: "commentary"` for intermediate assistant updates, such as preambles before tool calls, and `phase: "final_answer"` for the completed answer. Don’t add `phase` to user messages. Using `previous_response_id` is usually the simplest path because prior assistant state is preserved. If you replay assistant history manually, preserve each original `phase` value. Missing or dropped `phase` can cause preambles to be treated as final answers in those workflows. For model-specific prompt guidance, see [Prompting GPT-5.5](/api/docs/guides/latest-model?model=gpt-5.5#prompting-best-practices).

### <span class="min-w-0">Round-trip assistant phase values</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Round-trip assistant phase values

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r43R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r43R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r43R_7p_">Python</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-6.3-astra",
    input=[
        {
            "role": "assistant",
            "phase": "commentary",
            "content": "I’ll inspect the logs and then summarize root cause and remediation.",
        },
        {
            "role": "assistant",
            "phase": "final_answer",
            "content": "Root cause: cache invalidation race.",
        },
        {
            "role": "user",
            "content": "Great—now give me a rollout-safe fix plan.",
        },
    ],
)

print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">TypeScript</span>

``` shiki
import OpenAI from "openai";
const client = new OpenAI();

const response = await client.responses.create({
  model: "gpt-6.3-astra",
  input: [
    {
      role: "assistant",
      phase: "commentary",
      content:
        "I’ll inspect the logs and then summarize root cause and remediation.",
    },
    {
      role: "assistant",
      phase: "final_answer",
      content: "Root cause: cache invalidation race.",
    },
    {
      role: "user",
      content: "Great—now give me a rollout-safe fix plan.",
    },
  ],
});

console.log(response.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 commentary := responses.ResponseInputItemParamOfMessage(
     "I’ll inspect the logs and then summarize root cause and remediation.",
     responses.EasyInputMessageRoleAssistant,
 )
 commentary.OfMessage.Phase = responses.EasyInputMessagePhaseCommentary
 finalAnswer := responses.ResponseInputItemParamOfMessage(
     "Root cause: cache invalidation race.",
     responses.EasyInputMessageRoleAssistant,
 )
 finalAnswer.OfMessage.Phase = responses.EasyInputMessagePhaseFinalAnswer
 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Input: responses.ResponseNewParamsInputUnion{OfInputItemList: responses.ResponseInputParam{
         commentary,
         finalAnswer,
         responses.ResponseInputItemParamOfMessage("Great—now give me a rollout-safe fix plan.", responses.EasyInputMessageRoleUser),
     }},
 })
 if err != nil {
     panic(err)
 }
 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.responses.EasyInputMessage;
import com.openai.models.responses.ResponseCreateParams;
import com.openai.models.responses.ResponseInputItem;
import java.util.List;

ResponseCreateParams params =
    ResponseCreateParams.builder()
        .model("gpt-6.3-astra")
        .inputOfResponse(
            List.of(
                ResponseInputItem.ofEasyInputMessage(
                    EasyInputMessage.builder()
                        .role(EasyInputMessage.Role.ASSISTANT)
                        .phase(EasyInputMessage.Phase.COMMENTARY)
                        .content(
                            "I'll inspect the logs and then summarize root cause and remediation.")
                        .build()),
                ResponseInputItem.ofEasyInputMessage(
                    EasyInputMessage.builder()
                        .role(EasyInputMessage.Role.ASSISTANT)
                        .phase(EasyInputMessage.Phase.FINAL_ANSWER)
                        .content("Root cause: cache invalidation race.")
                        .build()),
                ResponseInputItem.ofEasyInputMessage(
                    EasyInputMessage.builder()
                        .role(EasyInputMessage.Role.USER)
                        .content("Great—now give me a rollout-safe fix plan.")
                        .build())))
        .build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new

response = client.responses.create(
  model: "gpt-6.3-astra",
  input: [
    {
      role: :assistant,
      phase: :commentary,
      content: "I'll inspect the logs and then summarize root cause and remediation."
    },
    {
      role: :assistant,
      phase: :final_answer,
      content: "Root cause: cache invalidation race."
    },
    {
      role: :user,
      content: "Great—now give me a rollout-safe fix plan."
    }
  ]
)

puts(response.output_text)
```

</div>

</div>

</div>

## <span class="min-w-0">Advice on prompting</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Consider these differences when prompting a reasoning model. Reasoning-capable GPT-5 models usually work best when you give them a clear goal, strong constraints, and an explicit output contract without prescribing every intermediate step.

- Give the model the task, constraints, and desired output format.
- Treat `reasoning.effort` as a tuning knob, not the primary way to recover quality.
- For agentic or research-heavy workflows, define what counts as done and how the model should verify its work.

For more information on best practices when using reasoning models, [refer to this guide](/api/docs/guides/reasoning-best-practices).

### <span class="min-w-0">Prompt examples</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTMuNSB3LTMuNSI+PHBhdGggZD0iTTE4LjI5MjkgNS43MDcxQzE2LjQ3NDMgMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTEuNzA3MSA1LjcwNzFMMTAuNzA3MSA2LjcwNzFDMTAuMzE2NiA3LjA5NzYzIDkuNjgzNDEgNy4wOTc2MyA5LjI5Mjg5IDYuNzA3MUM4LjkwMjM2IDYuMzE2NTggOC45MDIzNiA1LjY4MzQxIDkuMjkyODkgNS4yOTI4OUwxMC4yOTI5IDQuMjkyODlDMTIuODkyNiAxLjY5MzIyIDE3LjEwNzQgMS42OTMyMiAxOS43MDcxIDQuMjkyODlDMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggMTEuMTA3NCAxOS43MDcxIDEzLjcwNzFMMTguNzA3MSAxNC43MDcxQzE4LjMxNjYgMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTcuMjkyOSAxNC43MDcxQzE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDEzLjY4MzQgMTcuMjkyOSAxMy4yOTI5TDE4LjI5MjkgMTIuMjkyOUMyMC4xMTE1IDEwLjQ3NDMgMjAuMTExNSA3LjUyNTcyIDE4LjI5MjkgNS43MDcxWk0xNS43MDcxIDguMjkyODlDMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOS4zMTY1OCAxNS43MDcxIDkuNzA3MUw5LjcwNzEgMTUuNzA3MUM5LjMxNjU4IDE2LjA5NzYgOC42ODM0MSAxNi4wOTc2IDguMjkyODkgMTUuNzA3MUM3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNC42ODM0IDguMjkyODkgMTQuMjkyOUwxNC4yOTI5IDguMjkyODlDMTQuNjgzNCA3LjkwMjM2IDE1LjMxNjYgNy45MDIzNiAxNS43MDcxIDguMjkyODlaTTYuNzA3MSA5LjI5Mjg5QzcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDEwLjMxNjYgNi43MDcxIDEwLjcwNzFMNS43MDcxIDExLjcwNzFDMy44ODg0OSAxMy41MjU3IDMuODg4NDkgMTYuNDc0MyA1LjcwNzEgMTguMjkyOUM3LjUyNTcyIDIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDEyLjI5MjkgMTguMjkyOUwxMy4yOTI5IDE3LjI5MjlDMTMuNjgzNCAxNi45MDI0IDE0LjMxNjYgMTYuOTAyNCAxNC43MDcxIDE3LjI5MjlDMTUuMDk3NiAxNy42ODM0IDE1LjA5NzYgMTguMzE2NiAxNC43MDcxIDE4LjcwNzFMMTMuNzA3MSAxOS43MDcxQzExLjEwNzQgMjIuMzA2OCA2Ljg5MjU1IDIyLjMwNjggNC4yOTI4OSAxOS43MDcxQzEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDEyLjg5MjYgNC4yOTI4OSAxMC4yOTI5TDUuMjkyODkgOS4yOTI4OUM1LjY4MzQxIDguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDYuNzA3MSA5LjI5Mjg5WiIgZmlsbD0iY3VycmVudENvbG9yIiAvPjwvc3ZnPg==" class="h-3.5 w-3.5" />

<div id="content-switcher-example" class="content-switcher-root mt-6" content-switcher-root="" content-switcher-id="example" content-switcher-initial="refactoring" content-switcher-value="refactoring" content-switcher-preserve-hash="true" content-switcher-navigation-mode="history" content-switcher-query-value-aliases="{}" astro-cid-65kqsdkt="">

<div class="content-switcher-selector mb-6" astro-cid-65kqsdkt="">

<style>astro-island,astro-slot,astro-static-slot{display:contents}</style>

<div class="_SegmentedControl_16x8u_1" role="group" dir="ltr" data-size="md" aria-label="Content switcher" content-switcher-control="true" tabindex="-1" style="outline:none">

<div class="_SegmentedControlThumb_16x8u_226">

</div>

<span class="relative">Coding (refactoring)</span>

<span class="relative">Coding (planning)</span>

<span class="relative">STEM Research</span>

</div>

</div>

<div class="content-switcher-panes" astro-cid-65kqsdkt="">

<div content-switcher-pane="true" data-value="refactoring">

<div class="hidden">

Coding (refactoring)

</div>

Reasoning models can implement complex algorithms and produce code. This prompt asks the model to refactor a React component based on specific criteria.

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="responses" ids="[&quot;responses&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode">

<div class="sr-only" markdown-ignore="">

Responses

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Refactor code

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r83R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r83R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r83R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
Instructions:
- Given the React component below, change it so that nonfiction books have red
  text.
- Return only the code in your reply
- Do not include any additional formatting, such as markdown code blocks
- For formatting, use four space tabs, and do not allow any lines of code to
  exceed 80 columns

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];

export default function BookList() {
  const listItems = books.map(book =>
    <li>
      {book.title}
    </li>
  );

  return (
    <ul>{listItems}</ul>
  );
}
`.trim();

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  input: [
    {
      role: "user",
      content: prompt,
    },
  ],
});

console.log(response.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
Instructions:
- Given the React component below, change it so that nonfiction books have red
  text.
- Return only the code in your reply
- Do not include any additional formatting, such as markdown code blocks
- For formatting, use four space tabs, and do not allow any lines of code to
  exceed 80 columns

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];

export default function BookList() {
  const listItems = books.map(book =>
    <li>
      {book.title}
    </li>
  );

  return (
    <ul>{listItems}</ul>
  );
}
"""

response = client.responses.create(
    model="gpt-6.3-astra",
    input=[
        {
            "role": "user",
            "content": prompt,
        }
    ],
)

print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 prompt := `Instructions:
- Given the React component below, change it so that nonfiction books have red text.
- Return only the code in your reply.
- Do not include any additional formatting, such as markdown code blocks.

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];`

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.responses.ResponseCreateParams;

String prompt =
    """
    Instructions:
    - Given the React component below, change it so that nonfiction books have red text.
    - Return only the code in your reply.
    - Do not include any additional formatting, such as markdown code blocks.

    const books = [
    { title: 'Dune', category: 'fiction', id: 1 },
    { title: 'Frankenstein', category: 'fiction', id: 2 },
    { title: 'Moneyball', category: 'nonfiction', id: 3 },
    ];
    """
        .strip();

ResponseCreateParams params =
    ResponseCreateParams.builder().model("gpt-6.3-astra").input(prompt).build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

string prompt =
    """
    Instructions:
    - Given the React component below, make nonfiction book titles red.
    - Return only the updated component code in your reply.
    - Do not include any additional formatting, such as markdown code blocks.
    - For formatting, use four space tabs, and do not allow any lines of code to
      exceed 80 columns.

    const books = [
      { title: 'Dune', category: 'fiction', id: 1 },
      { title: 'Frankenstein', category: 'fiction', id: 2 },
      { title: 'Moneyball', category: 'nonfiction', id: 3 },
    ];

    export default function BookList() {
      const listItems = books.map(book =>
        <li>
          {book.title}
        </li>
      );

      return (
        <ul>{listItems}</ul>
      );
    }
    """;
ResponseResult response = await client.CreateResponseAsync(
    "gpt-6.3-astra",
    [ResponseItem.CreateUserMessageItem(prompt)]
);
Console.WriteLine(response.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  Instructions:
  - Given the React component below, change it so that nonfiction books have red text.
  - Return only the code in your reply.
  - Do not include any additional formatting, such as markdown code blocks.

  const books = [
    { title: 'Dune', category: 'fiction', id: 1 },
    { title: 'Frankenstein', category: 'fiction', id: 2 },
    { title: 'Moneyball', category: 'nonfiction', id: 3 },
  ];
PROMPT

response = client.responses.create(
  model: "gpt-6.3-astra",
  input: prompt
)

puts(response.output_text)
```

</div>

</div>

</div>

</div>

</div>

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="chat" ids="[&quot;chat&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode" markdown-ignore="" hidden="">

<div class="sr-only" markdown-ignore="">

Chat Completions

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Refactor code

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r84R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r84R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r84R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
Instructions:
- Given the React component below, change it so that nonfiction books have red
  text.
- Return only the code in your reply
- Do not include any additional formatting, such as markdown code blocks
- For formatting, use four space tabs, and do not allow any lines of code to
  exceed 80 columns

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];

export default function BookList() {
  const listItems = books.map(book =>
    <li>
      {book.title}
    </li>
  );

  return (
    <ul>{listItems}</ul>
  );
}
`.trim();

const completion = await openai.chat.completions.create({
  model: "gpt-6.3-astra",
  messages: [
    {
      role: "user",
      content: prompt,
    },
  ],
  store: true,
});

console.log(completion.choices[0].message.content);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
Instructions:
- Given the React component below, change it so that nonfiction books have red
  text.
- Return only the code in your reply
- Do not include any additional formatting, such as markdown code blocks
- For formatting, use four space tabs, and do not allow any lines of code to
  exceed 80 columns

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];

export default function BookList() {
  const listItems = books.map(book =>
    <li>
      {book.title}
    </li>
  );

  return (
    <ul>{listItems}</ul>
  );
}
"""

response = client.chat.completions.create(
    model="gpt-6.3-astra",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
            ],
        }
    ],
)

print(response.choices[0].message.content)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
)

func main() {
 client := openai.NewClient()
 prompt := `Instructions:
- Given the React component below, change it so that nonfiction books have red text.
- Return only the code in your reply.
- Do not include any additional formatting, such as markdown code blocks.

const books = [
  { title: 'Dune', category: 'fiction', id: 1 },
  { title: 'Frankenstein', category: 'fiction', id: 2 },
  { title: 'Moneyball', category: 'nonfiction', id: 3 },
];`

 completion, err := client.Chat.Completions.New(context.Background(), openai.ChatCompletionNewParams{
     Model: "gpt-6.3-astra",
     Messages: []openai.ChatCompletionMessageParamUnion{
         openai.UserMessage(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(completion.Choices[0].Message.Content)
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.chat.completions.ChatCompletionCreateParams;

String prompt =
    """
    Instructions:
    - Given the React component below, change it so that nonfiction books have red text.
    - Return only the code in your reply.
    - Do not include any additional formatting, such as markdown code blocks.

    const books = [
    { title: 'Dune', category: 'fiction', id: 1 },
    { title: 'Frankenstein', category: 'fiction', id: 2 },
    { title: 'Moneyball', category: 'nonfiction', id: 3 },
    ];
    """
        .strip();

ChatCompletionCreateParams params =
    ChatCompletionCreateParams.builder().model("gpt-6.3-astra").addUserMessage(prompt).build();

client.chat().completions().create(params).choices().stream()
    .flatMap(choice -> choice.message().content().stream())
    .forEach(System.out::println);
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Chat;

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
string model = "gpt-6.3-astra";
ChatClient client = new(model, key);

string prompt =
    """
    Instructions:
    - Given the React component below, make nonfiction book titles red.
    - Return only the updated component code in your reply.
    - Do not include any additional formatting, such as markdown code blocks.
    - For formatting, use four space tabs, and do not allow any lines of code to
      exceed 80 columns.

    const books = [
      { title: 'Dune', category: 'fiction', id: 1 },
      { title: 'Frankenstein', category: 'fiction', id: 2 },
      { title: 'Moneyball', category: 'nonfiction', id: 3 },
    ];

    export default function BookList() {
      const listItems = books.map(book =>
        <li>
          {book.title}
        </li>
      );

      return (
        <ul>{listItems}</ul>
      );
    }
    """;
ChatCompletion completion = await client.CompleteChatAsync(new UserChatMessage(prompt));
Console.WriteLine(completion.Content[0].Text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  Instructions:
  - Given the React component below, change it so that nonfiction books have red text.
  - Return only the code in your reply.
  - Do not include any additional formatting, such as markdown code blocks.

  const books = [
    { title: 'Dune', category: 'fiction', id: 1 },
    { title: 'Frankenstein', category: 'fiction', id: 2 },
    { title: 'Moneyball', category: 'nonfiction', id: 3 },
  ];
PROMPT

completion = client.chat.completions.create(
  model: "gpt-6.3-astra",
  messages: [
    {
      role: :user,
      content: prompt
    }
  ]
)

puts(completion.choices.fetch(0).message.content)
```

</div>

</div>

</div>

</div>

</div>

</div>

<div content-switcher-pane="true" data-value="planning" hidden="">

<div class="hidden">

Coding (planning)

</div>

Reasoning models can also create multi-step plans. This example prompt asks the model to create a filesystem structure for a full solution, along with Python code that implements the desired use case.

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="responses" ids="[&quot;responses&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode">

<div class="sr-only" markdown-ignore="">

Responses

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Plan and create a Python project

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r85R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r85R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r85R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
I want to build a Python app that takes user questions and looks
them up in a database where they are mapped to answers. If there
is close match, it retrieves the matched answer. If there isn't,
it asks the user to provide an answer and stores the
question/answer pair in the database. Make a plan for the directory
structure you'll need, then return each file in full. Only supply
your reasoning at the beginning and end, not throughout the code.
`.trim();

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  input: [
    {
      role: "user",
      content: prompt,
    },
  ],
});

console.log(response.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
I want to build a Python app that takes user questions and looks
them up in a database where they are mapped to answers. If there
is close match, it retrieves the matched answer. If there isn't,
it asks the user to provide an answer and stores the
question/answer pair in the database. Make a plan for the directory
structure you'll need, then return each file in full. Only supply
your reasoning at the beginning and end, not throughout the code.
"""

response = client.responses.create(
    model="gpt-6.3-astra",
    input=[
        {
            "role": "user",
            "content": prompt,
        }
    ],
)

print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 prompt := `I want to build a Python app that takes user questions and looks them up
in a database where they are mapped to answers. If there is a close match, it
retrieves the matched answer. If there is not, it asks the user to provide an
answer and stores the question/answer pair in the database. Make a plan for the
directory structure you will need, then return each file in full.`

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.responses.ResponseCreateParams;

String prompt =
    """
    I want to build a Python app that looks up user questions in a database where
    they are mapped to answers. If there is a close match, it retrieves the answer.
    Otherwise, it asks the user for an answer and stores the question and answer.
    Plan the directory structure, then return each file in full.
    """
        .strip();

ResponseCreateParams params =
    ResponseCreateParams.builder().model("gpt-6.3-astra").input(prompt).build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

string prompt =
    """
    I want to build a Python app that looks up user questions in a database where
    they are mapped to answers. If there is a close match, it retrieves the answer.
    Otherwise, it asks the user for an answer and stores the question and answer.
    Plan the directory structure, then return each file in full.
    Only supply your reasoning at the beginning and end, not throughout the code.
    """;
ResponseResult response = await client.CreateResponseAsync("gpt-6.3-astra", prompt);

Console.WriteLine(response.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  I want to build a Python app that looks up user questions in a database where
  they are mapped to answers. If there is a close match, it retrieves the answer.
  Otherwise, it asks the user for an answer and stores the question and answer.
  Plan the directory structure, then return each file in full.
PROMPT

response = client.responses.create(
  model: "gpt-6.3-astra",
  input: prompt
)

puts(response.output_text)
```

</div>

</div>

</div>

</div>

</div>

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="chat" ids="[&quot;chat&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode" markdown-ignore="" hidden="">

<div class="sr-only" markdown-ignore="">

Chat Completions

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Plan and create a Python project

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r86R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r86R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r86R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
I want to build a Python app that takes user questions and looks
them up in a database where they are mapped to answers. If there
is close match, it retrieves the matched answer. If there isn't,
it asks the user to provide an answer and stores the
question/answer pair in the database. Make a plan for the directory
structure you'll need, then return each file in full. Only supply
your reasoning at the beginning and end, not throughout the code.
`.trim();

const completion = await openai.chat.completions.create({
  model: "gpt-6.3-astra",
  messages: [
    {
      role: "user",
      content: prompt,
    },
  ],
  store: true,
});

console.log(completion.choices[0].message.content);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
I want to build a Python app that takes user questions and looks
them up in a database where they are mapped to answers. If there
is close match, it retrieves the matched answer. If there isn't,
it asks the user to provide an answer and stores the
question/answer pair in the database. Make a plan for the directory
structure you'll need, then return each file in full. Only supply
your reasoning at the beginning and end, not throughout the code.
"""

response = client.chat.completions.create(
    model="gpt-6.3-astra",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
            ],
        }
    ],
)

print(response.choices[0].message.content)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
)

func main() {
 client := openai.NewClient()
 prompt := `I want to build a Python app that takes user questions and looks them up
in a database where they are mapped to answers. If there is a close match, it
retrieves the matched answer. If there is not, it asks the user to provide an
answer and stores the question/answer pair in the database. Make a plan for the
directory structure you will need, then return each file in full.`

 completion, err := client.Chat.Completions.New(context.Background(), openai.ChatCompletionNewParams{
     Model: "gpt-6.3-astra",
     Messages: []openai.ChatCompletionMessageParamUnion{
         openai.UserMessage(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(completion.Choices[0].Message.Content)
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.chat.completions.ChatCompletionCreateParams;

String prompt =
    """
    I want to build a Python app that looks up user questions in a database where
    they are mapped to answers. If there is a close match, it retrieves the answer.
    Otherwise, it asks the user for an answer and stores the question and answer.
    Plan the directory structure, then return each file in full.
    """
        .strip();

ChatCompletionCreateParams params =
    ChatCompletionCreateParams.builder().model("gpt-6.3-astra").addUserMessage(prompt).build();

client.chat().completions().create(params).choices().stream()
    .flatMap(choice -> choice.message().content().stream())
    .forEach(System.out::println);
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Chat;

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
string model = "gpt-6.3-astra";
ChatClient client = new(model, key);

string prompt =
    """
    I want to build a Python app that looks up user questions in a database where
    they are mapped to answers. If there is a close match, it retrieves the answer.
    Otherwise, it asks the user for an answer and stores the question and answer.
    Plan the directory structure, then return each file in full.
    Only supply your reasoning at the beginning and end, not throughout the code.
    """;
ChatCompletion completion = await client.CompleteChatAsync(
    new UserChatMessage(prompt)
);

Console.WriteLine(completion.Content[0].Text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  I want to build a Python app that looks up user questions in a database where
  they are mapped to answers. If there is a close match, it retrieves the answer.
  Otherwise, it asks the user for an answer and stores the question and answer.
  Plan the directory structure, then return each file in full.
PROMPT

completion = client.chat.completions.create(
  model: "gpt-6.3-astra",
  messages: [
    {
      role: :user,
      content: prompt
    }
  ]
)

puts(completion.choices.fetch(0).message.content)
```

</div>

</div>

</div>

</div>

</div>

</div>

<div content-switcher-pane="true" data-value="research" hidden="">

<div class="hidden">

STEM Research

</div>

OpenAI o-series models have shown excellent performance in STEM research. Prompts asking for support of basic research tasks should show strong results.

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="responses" ids="[&quot;responses&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode">

<div class="sr-only" markdown-ignore="">

Responses

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Ask questions related to basic scientific research

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r87R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r87R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r87R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
What are three compounds we should consider investigating to
advance research into new antibiotics? Why should we consider
them?
`;

const response = await openai.responses.create({
  model: "gpt-6.3-astra",
  input: [
    {
      role: "user",
      content: prompt,
    },
  ],
});

console.log(response.output_text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
What are three compounds we should consider investigating to
advance research into new antibiotics? Why should we consider
them?
"""

response = client.responses.create(
    model="gpt-6.3-astra", input=[{"role": "user", "content": prompt}]
)

print(response.output_text)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
 "github.com/openai/openai-go/v3/responses"
)

func main() {
 client := openai.NewClient()
 prompt := `What are three compounds we should consider investigating to advance
research into new antibiotics? Why should we consider them?`

 response, err := client.Responses.New(context.Background(), responses.ResponseNewParams{
     Model: "gpt-6.3-astra",
     Input: responses.ResponseNewParamsInputUnion{
         OfString: openai.String(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(response.OutputText())
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.responses.ResponseCreateParams;

String prompt =
    """
    What are three compounds we should consider investigating to advance research
    into new antibiotics? Why should we consider them?
    """
        .strip();

ResponseCreateParams params =
    ResponseCreateParams.builder().model("gpt-6.3-astra").input(prompt).build();

client.responses().create(params).output().stream()
    .flatMap(item -> item.message().stream())
    .flatMap(message -> message.content().stream())
    .flatMap(content -> content.outputText().stream())
    .forEach(text -> System.out.println(text.text()));
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Responses;
#pragma warning disable OPENAI001

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
ResponsesClient client = new(key);

string prompt =
    """
    What are three compounds we should investigate to advance research into
    new antibiotics? Why should we consider them?
    """;
ResponseResult response = await client.CreateResponseAsync(
    "gpt-6.3-astra",
    [ResponseItem.CreateUserMessageItem(prompt)]
);
Console.WriteLine(response.GetOutputText());
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  What are three compounds we should consider investigating to advance research
  into new antibiotics? Why should we consider them?
PROMPT

response = client.responses.create(
  model: "gpt-6.3-astra",
  input: prompt
)

puts(response.output_text)
```

</div>

</div>

</div>

</div>

</div>

<div class="content-mode-switch" content-mode-switch="" group="api-mode" data-id="chat" ids="[&quot;chat&quot;]" data-default="responses" choices="[&quot;responses&quot;,&quot;chat&quot;]" query-param="api-mode" markdown-ignore="" hidden="">

<div class="sr-only" markdown-ignore="">

Chat Completions

</div>

<div class="contents">

<div class="code-sample not-prose _root_1czwd_2 light-mode">

<div class="_header_1czwd_34">

<div class="_title_1czwd_42 body-small">

Ask questions related to basic scientific research

</div>

<div class="exclude-from-copy">

<span id="select-trigger-_r88R_9_" class="_SelectControl_x887o_1" role="button" tabindex="0" variant="ghost" data-size="sm" data-selected="true" aria-disabled="false" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="radix-_r88R_1p_" state="closed"><span class="_TriggerText_x887o_510"><span id="_r88R_7p_">TypeScript</span></span></span>

<div class="_IndicatorWrapper_x887o_520">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDEwIDE2IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJfRHJvcGRvd25JY29uX3g4ODdvXzQ3NSI+PHBhdGggZmlsbC1ydWxlPSJldmVub2RkIiBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik00LjM0MTUxIDAuNzQ3NDIzQzQuNzE4NTQgMC40MTc1MjYgNS4yODE0OSAwLjQxNzUyNiA1LjY1ODUyIDAuNzQ3NDIzTDkuNjU4NTIgNC4yNDc0MkMxMC4wNzQyIDQuNjExMTEgMTAuMTE2MyA1LjI0Mjg3IDkuNzUyNTkgNS42NTg1QzkuMzg4OTEgNi4wNzQxNCA4Ljc1NzE1IDYuMTE2MjYgOC4zNDE1MSA1Ljc1MjU4TDUuMDAwMDEgMi44Mjg3N0wxLjY1ODUyIDUuNzUyNThDMS4yNDI4OCA2LjExNjI2IDAuNjExMTIgNi4wNzQxNCAwLjI0NzQzOCA1LjY1ODVDLTAuMTE2MjQ0IDUuMjQyODcgLTAuMDc0MTI2NyA0LjYxMTExIDAuMzQxNTEgNC4yNDc0Mkw0LjM0MTUxIDAuNzQ3NDIzWk0wLjI0NjA2NSAxMC4zNTc4QzAuNjA4ODc5IDkuOTQxMzkgMS4yNDA1NSA5Ljg5Nzk1IDEuNjU2OTUgMTAuMjYwOEw1LjAwMDAxIDEzLjE3MzdMOC4zNDMwOCAxMC4yNjA4QzguNzU5NDggOS44OTc5NSA5LjM5MTE1IDkuOTQxMzkgOS43NTM5NiAxMC4zNTc4QzEwLjExNjggMTAuNzc0MiAxMC4wNzMzIDExLjQwNTggOS42NTY5NSAxMS43Njg3TDUuNjU2OTUgMTUuMjUzOUM1LjI4MDQzIDE1LjU4MiA0LjcxOTYgMTUuNTgyIDQuMzQzMDggMTUuMjUzOUwwLjM0MzA4MiAxMS43Njg3Qy0wLjA3MzMxMjggMTEuNDA1OCAtMC4xMTY3NDkgMTAuNzc0MiAwLjI0NjA2NSAxMC4zNTc4WiIgLz48L3N2Zz4=" class="_DropdownIcon_x887o_475" />

</div>

</div>

<span class="_ButtonInner_6dmow_4"><span class="block relative w-[var(--button-icon-size)] h-[var(--button-icon-size)]" transition-position="absolute" style="--tg-will-change:transform, opacity;--tg-enter-opacity:1;--tg-enter-transform:scale(1);--tg-enter-filter:none;--tg-enter-duration:300ms;--tg-enter-delay:150ms;--tg-enter-timing-function:var(--cubic-enter);--tg-exit-opacity:0;--tg-exit-transform:scale(0.6);--tg-exit-filter:none;--tg-exit-duration:150ms;--tg-exit-delay:0ms;--tg-exit-timing-function:var(--cubic-exit);--tg-initial-opacity:0;--tg-initial-transform:scale(0.6);--tg-initial-filter:none"><span class="_TransitionItem_1lpir_1 _TransitionGroupChild_1d6a5_1">![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik0xMi43NTg3IDJIMTYuMjQxM0MxNy4wNDYzIDEuOTk5OTkgMTcuNzEwNiAxLjk5OTk4IDE4LjI1MTggMi4wNDQxOUMxOC44MTM5IDIuMDkwMTIgMTkuMzMwNiAyLjE4ODY4IDE5LjgxNiAyLjQzNTk3QzIwLjU2ODYgMi44MTk0NyAyMS4xODA1IDMuNDMxMzkgMjEuNTY0IDQuMTg0MDRDMjEuODExMyA0LjY2OTM3IDIxLjkwOTkgNS4xODYwOCAyMS45NTU4IDUuNzQ4MTdDMjIgNi4yODkzNiAyMiA2Ljk1MzcyIDIyIDcuNzU4NjhWMTEuMjQxM0MyMiAxMi4wNDYzIDIyIDEyLjcxMDYgMjEuOTU1OCAxMy4yNTE4QzIxLjkwOTkgMTMuODEzOSAyMS44MTEzIDE0LjMzMDYgMjEuNTY0IDE0LjgxNkMyMS4xODA1IDE1LjU2ODYgMjAuNTY4NiAxNi4xODA1IDE5LjgxNiAxNi41NjRDMTkuMzMwNiAxNi44MTEzIDE4LjgxMzkgMTYuOTA5OSAxOC4yNTE4IDE2Ljk1NThDMTcuODkwNiAxNi45ODUzIDE3LjQ3NDUgMTYuOTk1MSAxNi45OTg0IDE2Ljk5ODRDMTYuOTk1MSAxNy40NzQ1IDE2Ljk4NTMgMTcuODkwNiAxNi45NTU4IDE4LjI1MThDMTYuOTA5OSAxOC44MTM5IDE2LjgxMTMgMTkuMzMwNiAxNi41NjQgMTkuODE2QzE2LjE4MDUgMjAuNTY4NiAxNS41Njg2IDIxLjE4MDUgMTQuODE2IDIxLjU2NEMxNC4zMzA2IDIxLjgxMTMgMTMuODEzOSAyMS45MDk5IDEzLjI1MTggMjEuOTU1OEMxMi43MTA2IDIyIDEyLjA0NjMgMjIgMTEuMjQxMyAyMkg3Ljc1ODY4QzYuOTUzNzIgMjIgNi4yODkzNiAyMiA1Ljc0ODE4IDIxLjk1NThDNS4xODYwOCAyMS45MDk5IDQuNjY5MzcgMjEuODExMyA0LjE4NDA0IDIxLjU2NEMzLjQzMTM5IDIxLjE4MDUgMi44MTk0NyAyMC41Njg2IDIuNDM1OTcgMTkuODE2QzIuMTg4NjggMTkuMzMwNiAyLjA5MDEyIDE4LjgxMzkgMi4wNDQxOSAxOC4yNTE4QzEuOTk5OTggMTcuNzEwNiAxLjk5OTk5IDE3LjA0NjMgMiAxNi4yNDEzVjEyLjc1ODdDMS45OTk5OSAxMS45NTM3IDEuOTk5OTggMTEuMjg5NCAyLjA0NDE5IDEwLjc0ODJDMi4wOTAxMiAxMC4xODYxIDIuMTg4NjggOS42NjkzNyAyLjQzNTk3IDkuMTg0MDRDMi44MTk0NyA4LjQzMTM5IDMuNDMxMzkgNy44MTk0NyA0LjE4NDA0IDcuNDM1OThDNC42NjkzNyA3LjE4ODY4IDUuMTg2MDggNy4wOTAxMiA1Ljc0ODE3IDcuMDQ0MTlDNi4xMDkzOSA3LjAxNDY4IDYuNTI1NDggNy4wMDQ4NyA3LjAwMTYyIDcuMDAxNjJDNy4wMDQ4NyA2LjUyNTQ4IDcuMDE0NjggNi4xMDkzOSA3LjA0NDE5IDUuNzQ4MTdDNy4wOTAxMiA1LjE4NjA4IDcuMTg4NjggNC42NjkzNyA3LjQzNTk4IDQuMTg0MDRDNy44MTk0NyAzLjQzMTM5IDguNDMxMzkgMi44MTk0NyA5LjE4NDA0IDIuNDM1OTdDOS42NjkzNyAyLjE4ODY4IDEwLjE4NjEgMi4wOTAxMiAxMC43NDgyIDIuMDQ0MTlDMTEuMjg5NCAxLjk5OTk4IDExLjk1MzcgMS45OTk5OSAxMi43NTg3IDJaTTkuMDAxNzYgN0wxMS4yNDEzIDdDMTIuMDQ2MyA2Ljk5OTk5IDEyLjcxMDYgNi45OTk5OCAxMy4yNTE4IDcuMDQ0MTlDMTMuODEzOSA3LjA5MDEyIDE0LjMzMDYgNy4xODg2OCAxNC44MTYgNy40MzU5OEMxNS41Njg2IDcuODE5NDcgMTYuMTgwNSA4LjQzMTM5IDE2LjU2NCA5LjE4NDA0QzE2LjgxMTMgOS42NjkzNyAxNi45MDk5IDEwLjE4NjEgMTYuOTU1OCAxMC43NDgyQzE3IDExLjI4OTQgMTcgMTEuOTUzNyAxNyAxMi43NTg3VjE0Ljk5ODJDMTcuNDQ1NSAxNC45OTUxIDE3Ljc5NTQgMTQuOTg2NCAxOC4wODkgMTQuOTYyNEMxOC41Mjc0IDE0LjkyNjYgMTguNzUxNiAxNC44NjE3IDE4LjkwOCAxNC43ODJDMTkuMjg0MyAxNC41OTAzIDE5LjU5MDMgMTQuMjg0MyAxOS43ODIgMTMuOTA4QzE5Ljg2MTcgMTMuNzUxNiAxOS45MjY2IDEzLjUyNzQgMTkuOTYyNCAxMy4wODlDMTkuOTk5MiAxMi42Mzg5IDIwIDEyLjA1NjYgMjAgMTEuMlY3LjhDMjAgNi45NDM0MiAxOS45OTkyIDYuMzYxMTMgMTkuOTYyNCA1LjkxMTA0QzE5LjkyNjYgNS40NzI2MiAxOS44NjE3IDUuMjQ4NDIgMTkuNzgyIDUuMDkyMDJDMTkuNTkwMyA0LjcxNTcgMTkuMjg0MyA0LjQwOTczIDE4LjkwOCA0LjIxNzk5QzE4Ljc1MTYgNC4xMzgzIDE4LjUyNzQgNC4wNzMzNyAxOC4wODkgNC4wMzc1NUMxNy42Mzg5IDQuMDAwNzggMTcuMDU2NiA0IDE2LjIgNEgxMi44QzExLjk0MzQgNCAxMS4zNjExIDQuMDAwNzggMTAuOTExIDQuMDM3NTVDMTAuNDcyNiA0LjA3MzM3IDEwLjI0ODQgNC4xMzgzIDEwLjA5MiA0LjIxNzk5QzkuNzE1NyA0LjQwOTczIDkuNDA5NzMgNC43MTU3IDkuMjE3OTkgNS4wOTIwMkM5LjEzODMgNS4yNDg0MiA5LjA3MzM3IDUuNDcyNjIgOS4wMzc1NSA1LjkxMTA0QzkuMDEzNTcgNi4yMDQ2MyA5LjAwNDg5IDYuNTU0NDcgOS4wMDE3NiA3Wk01LjkxMTA0IDkuMDM3NTVDNS40NzI2MiA5LjA3MzM3IDUuMjQ4NDIgOS4xMzgzIDUuMDkyMDIgOS4yMTc5OUM0LjcxNTcgOS40MDk3MyA0LjQwOTczIDkuNzE1NyA0LjIxNzk5IDEwLjA5MkM0LjEzODMgMTAuMjQ4NCA0LjA3MzM3IDEwLjQ3MjYgNC4wMzc1NSAxMC45MTFDNC4wMDA3OCAxMS4zNjExIDQgMTEuOTQzNCA0IDEyLjhWMTYuMkM0IDE3LjA1NjYgNC4wMDA3OCAxNy42Mzg5IDQuMDM3NTUgMTguMDg5QzQuMDczMzcgMTguNTI3NCA0LjEzODMgMTguNzUxNiA0LjIxNzk5IDE4LjkwOEM0LjQwOTczIDE5LjI4NDMgNC43MTU3IDE5LjU5MDMgNS4wOTIwMiAxOS43ODJDNS4yNDg0MiAxOS44NjE3IDUuNDcyNjIgMTkuOTI2NiA1LjkxMTA0IDE5Ljk2MjRDNi4zNjExMyAxOS45OTkyIDYuOTQzNDIgMjAgNy44IDIwSDExLjJDMTIuMDU2NiAyMCAxMi42Mzg5IDE5Ljk5OTIgMTMuMDg5IDE5Ljk2MjRDMTMuNTI3NCAxOS45MjY2IDEzLjc1MTYgMTkuODYxNyAxMy45MDggMTkuNzgyQzE0LjI4NDMgMTkuNTkwMyAxNC41OTAzIDE5LjI4NDMgMTQuNzgyIDE4LjkwOEMxNC44NjE3IDE4Ljc1MTYgMTQuOTI2NiAxOC41Mjc0IDE0Ljk2MjQgMTguMDg5QzE0Ljk5OTIgMTcuNjM4OSAxNSAxNy4wNTY2IDE1IDE2LjJWMTIuOEMxNSAxMS45NDM0IDE0Ljk5OTIgMTEuMzYxMSAxNC45NjI0IDEwLjkxMUMxNC45MjY2IDEwLjQ3MjYgMTQuODYxNyAxMC4yNDg0IDE0Ljc4MiAxMC4wOTJDMTQuNTkwMyA5LjcxNTcgMTQuMjg0MyA5LjQwOTczIDEzLjkwOCA5LjIxNzk5QzEzLjc1MTYgOS4xMzgzIDEzLjUyNzQgOS4wNzMzNyAxMy4wODkgOS4wMzc1NUMxMi42Mzg5IDkuMDAwNzggMTIuMDU2NiA5IDExLjIgOUg3LjhDNi45NDM0MiA5IDYuMzYxMTMgOS4wMDA3OCA1LjkxMTA0IDkuMDM3NTVaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+)</span></span></span>

<span class="sr-only" aria-live="polite"></span>

</div>

<div class="_body_1czwd_59 _bodySmall_1czwd_151 _bodyWithHeader_1czwd_139">

<div class="code-block">

``` shiki
import OpenAI from "openai";

const openai = new OpenAI();

const prompt = `
What are three compounds we should consider investigating to
advance research into new antibiotics? Why should we consider
them?
`;

const completion = await openai.chat.completions.create({
  model: "gpt-6.3-astra",
  messages: [
    {
      role: "user",
      content: prompt,
    },
  ],
  store: true,
});

console.log(completion.choices[0].message.content);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Python</span>

``` shiki
from openai import OpenAI

client = OpenAI()

prompt = """
What are three compounds we should consider investigating to
advance research into new antibiotics? Why should we consider
them?
"""

response = client.chat.completions.create(
    model="gpt-6.3-astra", messages=[{"role": "user", "content": prompt}]
)

print(response.choices[0].message.content)
```

</div>

<div class="code-block hidden">

<span class="sr-only">Go</span>

``` shiki
package main

import (
 "context"
 "fmt"

 "github.com/openai/openai-go/v3"
)

func main() {
 client := openai.NewClient()
 prompt := `What are three compounds we should consider investigating to advance
research into new antibiotics? Why should we consider them?`

 completion, err := client.Chat.Completions.New(context.Background(), openai.ChatCompletionNewParams{
     Model: "gpt-6.3-astra",
     Messages: []openai.ChatCompletionMessageParamUnion{
         openai.UserMessage(prompt),
     },
 })
 if err != nil {
     panic(err)
 }

 fmt.Println(completion.Choices[0].Message.Content)
}
```

</div>

<div class="code-block hidden">

<span class="sr-only">Java</span>

``` shiki
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.chat.completions.ChatCompletionCreateParams;

String prompt =
    """
    What are three compounds we should consider investigating to advance research
    into new antibiotics? Why should we consider them?
    """
        .strip();

ChatCompletionCreateParams params =
    ChatCompletionCreateParams.builder().model("gpt-6.3-astra").addUserMessage(prompt).build();

client.chat().completions().create(params).choices().stream()
    .flatMap(choice -> choice.message().content().stream())
    .forEach(System.out::println);
```

</div>

<div class="code-block hidden">

<span class="sr-only">C#</span>

``` shiki
using OpenAI.Chat;

string key = Environment.GetEnvironmentVariable("OPENAI_API_KEY")!;
string model = "gpt-6.3-astra";
ChatClient client = new(model, key);

string prompt =
    """
    What are three compounds we should investigate to advance research into
    new antibiotics? Why should we consider them?
    """;
ChatCompletion completion = await client.CompleteChatAsync(new UserChatMessage(prompt));
Console.WriteLine(completion.Content[0].Text);
```

</div>

<div class="code-block hidden">

<span class="sr-only">Ruby</span>

``` shiki
require "openai"

client = OpenAI::Client.new
prompt = <<~PROMPT
  What are three compounds we should consider investigating to advance research
  into new antibiotics? Why should we consider them?
PROMPT

completion = client.chat.completions.create(
  model: "gpt-6.3-astra",
  messages: [
    {
      role: :user,
      content: prompt
    }
  ]
)

puts(completion.choices.fetch(0).message.content)
```

</div>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

## <span class="min-w-0">Use case examples</span><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJoLTQgdy00Ij48cGF0aCBkPSJNMTguMjkyOSA1LjcwNzFDMTYuNDc0MyAzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxMS43MDcxIDUuNzA3MUwxMC43MDcxIDYuNzA3MUMxMC4zMTY2IDcuMDk3NjMgOS42ODM0MSA3LjA5NzYzIDkuMjkyODkgNi43MDcxQzguOTAyMzYgNi4zMTY1OCA4LjkwMjM2IDUuNjgzNDEgOS4yOTI4OSA1LjI5Mjg5TDEwLjI5MjkgNC4yOTI4OUMxMi44OTI2IDEuNjkzMjIgMTcuMTA3NCAxLjY5MzIyIDE5LjcwNzEgNC4yOTI4OUMyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCAxMS4xMDc0IDE5LjcwNzEgMTMuNzA3MUwxOC43MDcxIDE0LjcwNzFDMTguMzE2NiAxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxNy4yOTI5IDE0LjcwNzFDMTYuOTAyNCAxNC4zMTY2IDE2LjkwMjQgMTMuNjgzNCAxNy4yOTI5IDEzLjI5MjlMMTguMjkyOSAxMi4yOTI5QzIwLjExMTUgMTAuNDc0MyAyMC4xMTE1IDcuNTI1NzIgMTguMjkyOSA1LjcwNzFaTTE1LjcwNzEgOC4yOTI4OUMxNi4wOTc2IDguNjgzNDEgMTYuMDk3NiA5LjMxNjU4IDE1LjcwNzEgOS43MDcxTDkuNzA3MSAxNS43MDcxQzkuMzE2NTggMTYuMDk3NiA4LjY4MzQxIDE2LjA5NzYgOC4yOTI4OSAxNS43MDcxQzcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE0LjY4MzQgOC4yOTI4OSAxNC4yOTI5TDE0LjI5MjkgOC4yOTI4OUMxNC42ODM0IDcuOTAyMzYgMTUuMzE2NiA3LjkwMjM2IDE1LjcwNzEgOC4yOTI4OVpNNi43MDcxIDkuMjkyODlDNy4wOTc2MyA5LjY4MzQxIDcuMDk3NjMgMTAuMzE2NiA2LjcwNzEgMTAuNzA3MUw1LjcwNzEgMTEuNzA3MUMzLjg4ODQ5IDEzLjUyNTcgMy44ODg0OSAxNi40NzQzIDUuNzA3MSAxOC4yOTI5QzcuNTI1NzIgMjAuMTExNSAxMC40NzQzIDIwLjExMTUgMTIuMjkyOSAxOC4yOTI5TDEzLjI5MjkgMTcuMjkyOUMxMy42ODM0IDE2LjkwMjQgMTQuMzE2NiAxNi45MDI0IDE0LjcwNzEgMTcuMjkyOUMxNS4wOTc2IDE3LjY4MzQgMTUuMDk3NiAxOC4zMTY2IDE0LjcwNzEgMTguNzA3MUwxMy43MDcxIDE5LjcwNzFDMTEuMTA3NCAyMi4zMDY4IDYuODkyNTUgMjIuMzA2OCA0LjI5Mjg5IDE5LjcwNzFDMS42OTMyMiAxNy4xMDc0IDEuNjkzMjIgMTIuODkyNiA0LjI5Mjg5IDEwLjI5MjlMNS4yOTI4OSA5LjI5Mjg5QzUuNjgzNDEgOC45MDIzNiA2LjMxNjU4IDguOTAyMzYgNi43MDcxIDkuMjkyODlaIiBmaWxsPSJjdXJyZW50Q29sb3IiIC8+PC9zdmc+" class="h-4 w-4" />

Find current examples in the [OpenAI Cookbook](/cookbook). These archived notebooks show how `o1-preview` handled two tasks.

[](/cookbook/examples/o1/using_reasoning_for_data_validation)

<div class="icon-item mt-6">

<div class="icon-item-icon">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGQ9Ik02LjAwNjMzIDUuNUM2LjAyMzIxIDUuNTMzMTkgNi4wNzA0MiA1LjYwMzY2IDYuMTk1MjUgNS43MDkwNkM2LjQyNDU4IDUuOTAyNyA2LjgxNTczIDYuMTIyMTUgNy4zODY1OSA2LjMyNjAzQzguNTE5NiA2LjczMDY3IDEwLjE1MDYgNyAxMiA3QzEzLjg0OTQgNyAxNS40ODA0IDYuNzMwNjcgMTYuNjEzNCA2LjMyNjAzQzE3LjE4NDMgNi4xMjIxNSAxNy41NzU0IDUuOTAyNyAxNy44MDQ4IDUuNzA5MDZDMTcuOTI5NiA1LjYwMzY2IDE3Ljk3NjggNS41MzMxOSAxNy45OTM3IDUuNUMxNy45NzY4IDUuNDY2ODEgMTcuOTI5NiA1LjM5NjM0IDE3LjgwNDggNS4yOTA5NEMxNy41NzU0IDUuMDk3MyAxNy4xODQzIDQuODc3ODUgMTYuNjEzNCA0LjY3Mzk3QzE1LjQ4MDQgNC4yNjkzMyAxMy44NDk0IDQgMTIgNEMxMC4xNTA2IDQgOC41MTk2IDQuMjY5MzMgNy4zODY1OSA0LjY3Mzk3QzYuODE1NzMgNC44Nzc4NSA2LjQyNDU4IDUuMDk3MyA2LjE5NTI1IDUuMjkwOTRDNi4wNzA0MiA1LjM5NjM0IDYuMDIzMjEgNS40NjY4MSA2LjAwNjMzIDUuNVpNMTggNy45MTcyNkMxNy43NzI2IDguMDI0MDMgMTcuNTMzMyA4LjEyMTIzIDE3LjI4NjEgOC4yMDk1MUMxNS44ODU2IDguNzA5NjggMTQuMDE2NiA5IDEyIDlDOS45ODM0MSA5IDguMTE0NCA4LjcwOTY4IDYuNzEzOTIgOC4yMDk1MUM2LjQ2Njc0IDguMTIxMjMgNi4yMjczOCA4LjAyNDAzIDYgNy45MTcyNlYxMS45ODZDNi4wMDkwNiAxMi4wMDk2IDYuMDQ4NTYgMTIuMDg1MiA2LjE5NTI1IDEyLjIwOTFDNi40MjQ1OCAxMi40MDI3IDYuODE1NzMgMTIuNjIyMSA3LjM4NjU5IDEyLjgyNkM4LjUxOTYgMTMuMjMwNyAxMC4xNTA2IDEzLjUgMTIgMTMuNUMxMy44NDk0IDEzLjUgMTUuNDgwNCAxMy4yMzA3IDE2LjYxMzQgMTIuODI2QzE3LjE4NDMgMTIuNjIyMSAxNy41NzU0IDEyLjQwMjcgMTcuODA0OCAxMi4yMDkxQzE3Ljk1MTQgMTIuMDg1MiAxNy45OTA5IDEyLjAwOTYgMTggMTEuOTg2VjcuOTE3MjZaTTE4IDE0LjQxNzNDMTcuNzcyNiAxNC41MjQgMTcuNTMzMyAxNC42MjEyIDE3LjI4NjEgMTQuNzA5NUMxNS44ODU2IDE1LjIwOTcgMTQuMDE2NiAxNS41IDEyIDE1LjVDOS45ODM0MSAxNS41IDguMTE0NCAxNS4yMDk3IDYuNzEzOTIgMTQuNzA5NUM2LjQ2Njc0IDE0LjYyMTIgNi4yMjczOCAxNC41MjQgNiAxNC40MTczVjE4LjQ4NkM2LjAwOTA2IDE4LjUwOTYgNi4wNDg1NiAxOC41ODUyIDYuMTk1MjUgMTguNzA5MUM2LjQyNDU4IDE4LjkwMjcgNi44MTU3MyAxOS4xMjIxIDcuMzg2NTkgMTkuMzI2QzguNTE5NiAxOS43MzA3IDEwLjE1MDYgMjAgMTIgMjBDMTMuODQ5NCAyMCAxNS40ODA0IDE5LjczMDcgMTYuNjEzNCAxOS4zMjZDMTcuMTg0MyAxOS4xMjIxIDE3LjU3NTQgMTguOTAyNyAxNy44MDQ4IDE4LjcwOTFDMTcuOTUxNCAxOC41ODUyIDE3Ljk5MDkgMTguNTA5NiAxOCAxOC40ODZWMTQuNDE3M1pNNCA1LjVDNCA0Ljc0NjMxIDQuNDMwNDggNC4xNjM0NiA0LjkwNDk0IDMuNzYyODNDNS4zODQwNSAzLjM1ODI5IDYuMDE4MDMgMy4wMzkwMiA2LjcxMzkyIDIuNzkwNDlDOC4xMTQ0IDIuMjkwMzIgOS45ODM0MSAyIDEyIDJDMTQuMDE2NiAyIDE1Ljg4NTYgMi4yOTAzMiAxNy4yODYxIDIuNzkwNDlDMTcuOTgyIDMuMDM5MDIgMTguNjE2IDMuMzU4MjkgMTkuMDk1MSAzLjc2MjgzQzE5LjU2OTUgNC4xNjM0NiAyMCA0Ljc0NjMxIDIwIDUuNVYxOC41QzIwIDE5LjI1MzcgMTkuNTY5NSAxOS44MzY1IDE5LjA5NTEgMjAuMjM3MkMxOC42MTYgMjAuNjQxNyAxNy45ODIgMjAuOTYxIDE3LjI4NjEgMjEuMjA5NUMxNS44ODU2IDIxLjcwOTcgMTQuMDE2NiAyMiAxMiAyMkM5Ljk4MzQxIDIyIDguMTE0NCAyMS43MDk3IDYuNzEzOTIgMjEuMjA5NUM2LjAxODAzIDIwLjk2MSA1LjM4NDA1IDIwLjY0MTcgNC45MDQ5NCAyMC4yMzcyQzQuNDMwNDggMTkuODM2NSA0IDE5LjI1MzcgNCAxOC41VjUuNVoiIGZpbGw9ImN1cnJlbnRDb2xvciIgLz48L3N2Zz4=)

</div>

<div class="icon-item-right">

<div class="icon-item-title not-prose">

<div class="icon-item-title body-large not-prose">

Check data with a reasoning model (archived)

</div>

<div class="pointer">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdib3g9IjAgMCAyNCAyNCIgZmlsbD0iY3VycmVudENvbG9yIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik05LjI5MyA3LjI5M2ExIDEgMCAwIDEgMS40MTQgMGw0IDRhMSAxIDAgMCAxIDAgMS40MTRsLTQgNGExIDEgMCAwIDEtMS40MTQtMS40MTRMMTIuNTg2IDEyIDkuMjkzIDguNzA3YTEgMSAwIDAgMSAwLTEuNDE0WiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

</div>

<div class="icon-item-desc body-small not-prose">

See how the model found inconsistencies in synthetic medical records.

</div>

</div>

</div>

[](/cookbook/examples/o1/using_reasoning_for_routine_generation)

<div class="icon-item mt-6">

<div class="icon-item-icon">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiPjxwYXRoIGZpbGwtcnVsZT0iZXZlbm9kZCIgZD0iTTEyIDRhOCA4IDAgMSAwIDAgMTYgOCA4IDAgMCAwIDAtMTZaTTIgMTJDMiA2LjQ3NyA2LjQ3NyAyIDEyIDJzMTAgNC40NzcgMTAgMTAtNC40NzcgMTAtMTAgMTBTMiAxNy41MjMgMiAxMloiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik0xMiA5YTEgMSAwIDAgMC0uODc5LjUyMiAxIDEgMCAwIDEtMS43NTQtLjk2QTMgMyAwIDAgMSAxMiA3YzEuNTE1IDAgMi41NjcgMS4wMDYgMi44NjYgMi4xODkuMzAyIDEuMTg5LS4xNTYgMi41NzQtMS41MjQgMy4yNThBLjYxOC42MTggMCAwIDAgMTMgMTNhMSAxIDAgMSAxLTIgMGMwLS45OTIuNTYtMS44OTggMS40NDctMi4zNDIuNDU1LS4yMjcuNTcyLS42MTguNDgtLjk3OEMxMi44MzYgOS4zMTQgMTIuNTI5IDkgMTIgOVoiIGNsaXAtcnVsZT0iZXZlbm9kZCIgLz48cGF0aCBkPSJNMTMuMSAxNmExLjEgMS4xIDAgMSAxLTIuMiAwIDEuMSAxLjEgMCAwIDEgMi4yIDBaIiAvPjwvc3ZnPg==)

</div>

<div class="icon-item-right">

<div class="icon-item-title not-prose">

<div class="icon-item-title body-large not-prose">

Generate agent routines from help center articles (archived)

</div>

<div class="pointer">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdib3g9IjAgMCAyNCAyNCIgZmlsbD0iY3VycmVudENvbG9yIj48cGF0aCBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik05LjI5MyA3LjI5M2ExIDEgMCAwIDEgMS40MTQgMGw0IDRhMSAxIDAgMCAxIDAgMS40MTRsLTQgNGExIDEgMCAwIDEtMS40MTQtMS40MTRMMTIuNTg2IDEyIDkuMjkzIDguNzA3YTEgMSAwIDAgMSAwLTEuNDE0WiIgY2xpcC1ydWxlPSJldmVub2RkIiAvPjwvc3ZnPg==)

</div>

</div>

<div class="icon-item-desc body-small not-prose">

See how the model turned support instructions into steps for an agent.

</div>

</div>

</div>

</div>

</div>

</div>

<div page-next-prev="">

<div class="mx-4 sm:mx-8 md:mx-auto md:w-full md:max-w-6xl px-4 md:px-12 xl:px-4">

<div class="grid grid-cols-1 gap-12 xl:grid-cols-[minmax(0,1fr)_200px]">

<div class="flex justify-between items-center">

<a href="/api/docs/guides/reasoning-best-practices" class="group flex items-end gap-2 rounded-sm focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary-outline"></a>

<div class="flex flex-col">

<div class="text-xs font-bold text-secondary">

Next

</div>

<div class="text-sm text-default group-hover:underline underline-offset-4">

Reasoning best practices

</div>

</div>

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMWVtIiBoZWlnaHQ9IjFlbSIgdmlld2JveD0iMCAwIDI0IDI0IiBmaWxsPSJjdXJyZW50Q29sb3IiIGNsYXNzPSJ3LTMgaC0zIHRleHQtc2Vjb25kYXJ5IG1iLTEgZ3JvdXAtaG92ZXI6dGV4dC1kZWZhdWx0Ij48cGF0aCBkPSJNMjEgMTJDMjEgMTIuMjY1MiAyMC44OTQ2IDEyLjUxOTYgMjAuNzA3MSAxMi43MDcxTDEzLjcwNzEgMTkuNzA3MUMxMy4zMTY2IDIwLjA5NzYgMTIuNjgzNCAyMC4wOTc2IDEyLjI5MjkgMTkuNzA3MUMxMS45MDI0IDE5LjMxNjYgMTEuOTAyNCAxOC42ODM0IDEyLjI5MjkgMTguMjkyOUwxNy41ODU4IDEzSDRDMy40NDc3MiAxMyAzIDEyLjU1MjMgMyAxMkMzIDExLjQ0NzcgMy40NDc3MiAxMSA0IDExTDE3LjU4NTggMTFMMTIuMjkyOSA1LjcwNzExQzExLjkwMjQgNS4zMTY1OCAxMS45MDI0IDQuNjgzNDIgMTIuMjkyOSA0LjI5Mjg5QzEyLjY4MzQgMy45MDIzNyAxMy4zMTY2IDMuOTAyMzcgMTMuNzA3MSA0LjI5Mjg5TDIwLjcwNzEgMTEuMjkyOUMyMC44OTQ2IDExLjQ4MDQgMjEgMTEuNzM0OCAyMSAxMloiIGZpbGw9ImN1cnJlbnRDb2xvciIgLz48L3N2Zz4=" class="w-3 h-3 text-secondary mb-1 group-hover:text-default" />

</div>

<div class="hidden xl:block">

</div>

</div>

</div>

</div>

</div>
