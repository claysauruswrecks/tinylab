---
source_url: https://www.emergentmind.com/topics/reasoning-tokens
ingested: 2026-12-28
kind: web-capture
sha256: 547312e29277317d17f4d8aebff91c5124aff74fc28811d25549fae817fd6a92
---
<div class="flex-grow relative" role="main">

<div class="w-full">

<div id="flash">

</div>

<div class="container mx-auto px-3">

<div class="mb-4 mt-4 md:mt-5">

<div class="max-w-[var(--chat-bubble-container-width)] mx-auto mb-2">

<div class="search-form-outer-container" x-data="assistant({ query: 'Reasoning Tokens', name: 'main-search', userSignedIn: false })" @click.away="focused = false; clicked = false" @search-mode-change.window="selected_search_mode = $event.detail.selected_search_mode">

<div class="search-form-inner-container flex-col">

<div class="flex-1">

<div class="hidden sm:block absolute left-4 top-3.5 -translate-y-px pointer-events-none">

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAyOCAyOCIgc3Ryb2tlLXdpZHRoPSIxLjUiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMjgiIGNsYXNzPSJ0ZXh0LVsjNjc2MTVCXSI+CiAgPHBhdGggZD0iTTMuNSAxMS42NjY3QzMuNSAxMi43MzkxIDMuNzExMjQgMTMuODAxMSA0LjEyMTY1IDE0Ljc5MTlDNC41MzIwNiAxNS43ODI3IDUuMTMzNjIgMTYuNjgzIDUuODkxOTYgMTcuNDQxNEM2LjY1MDMxIDE4LjE5OTcgNy41NTA1OSAxOC44MDEzIDguNTQxNDIgMTkuMjExN0M5LjUzMjI0IDE5LjYyMjEgMTAuNTk0MiAxOS44MzMzIDExLjY2NjcgMTkuODMzM0MxMi43MzkxIDE5LjgzMzMgMTMuODAxMSAxOS42MjIxIDE0Ljc5MTkgMTkuMjExN0MxNS43ODI3IDE4LjgwMTMgMTYuNjgzIDE4LjE5OTcgMTcuNDQxNCAxNy40NDE0QzE4LjE5OTcgMTYuNjgzIDE4LjgwMTMgMTUuNzgyNyAxOS4yMTE3IDE0Ljc5MTlDMTkuNjIyMSAxMy44MDExIDE5LjgzMzMgMTIuNzM5MSAxOS44MzMzIDExLjY2NjdDMTkuODMzMyAxMC41OTQyIDE5LjYyMjEgOS41MzIyNCAxOS4yMTE3IDguNTQxNDJDMTguODAxMyA3LjU1MDU5IDE4LjE5OTcgNi42NTAzMSAxNy40NDE0IDUuODkxOTZDMTYuNjgzIDUuMTMzNjIgMTUuNzgyNyA0LjUzMjA2IDE0Ljc5MTkgNC4xMjE2NUMxMy44MDExIDMuNzExMjQgMTIuNzM5MSAzLjUgMTEuNjY2NyAzLjVDMTAuNTk0MiAzLjUgOS41MzIyNCAzLjcxMTI0IDguNTQxNDIgNC4xMjE2NUM3LjU1MDU5IDQuNTMyMDYgNi42NTAzMSA1LjEzMzYyIDUuODkxOTYgNS44OTE5NkM1LjEzMzYyIDYuNjUwMzEgNC41MzIwNiA3LjU1MDU5IDQuMTIxNjUgOC41NDE0MkMzLjcxMTI0IDkuNTMyMjQgMy41IDEwLjU5NDIgMy41IDExLjY2NjdaIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+CiAgPHBhdGggZD0iTTI0LjUgMjQuNUwxNy41IDE3LjUiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgLz4KPC9zdmc+" class="text-[#67615B]" />

</div>

<div class="bg-white absolute left-0 top-full shadow-lg rounded-lg border-1 border-stone-200 -ml-[1px] w-[calc(100%+2px)] z-40 font-charter pb-2" x-show="isAutocompleteVisible()" x-cloak="">

<div class="autocomplete-section-title" x-show="autocomplete_results.papers?.length &gt; 0">

Papers

</div>

<div class="autocomplete-result-container" @click="setQueryAndSubmit(result.text)" :class="(index == autocomplete_results.papers.length - 1 &amp;&amp; (autocomplete_results.authors.length === 0 &amp;&amp; autocomplete_results.topics.length === 0)) &amp;&amp; 'rounded-b-lg'">

<div class="autocomplete-icon-and-text">

<div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjYyNSAtMC42MjUgMTcuNTQgMTcuNTQiIHN0cm9rZS13aWR0aD0iMC44NzciIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMjAiIGNsYXNzPSItdHJhbnNsYXRlLXktWzJweF0gdGV4dC1ncmF5LTQwMC83MCAtbXItMC41Ij4KICA8cGF0aCBkPSJNMTQuOTU2IDEzLjQ1NGE4MS42NjIgODEuNjYyIDAgMCAwIC4xNTgtNi43ODYgNC4yMzMgNC4yMzMgMCAwIDAtLjg2OC0yLjUyM2MtLjk2LTEuMjM5LTEuODE1LTIuMDkyLTMuMTM3LTMuMUEyLjE5NyAyLjE5NyAwIDAgMCA5LjgyNi42IDczLjY3MyA3My42NzMgMCAwIDAgOC4xNDUuNTgyYy0xLjc5MyAwLTMuMjI0LjA1Ni00LjcyNi4xNjJhMi4yNDUgMi4yNDUgMCAwIDAtMi4wODUgMi4wOTIgODEuNjMgODEuNjMgMCAwIDAtLjE3IDUuMzA5YzAgMS44MjIuMDU4IDMuNTk4LjE3IDUuMzFhMi4yNDUgMi4yNDUgMCAwIDAgMi4wODUgMi4wOTFjMS41MDIuMTA2IDIuOTMzLjE2MiA0LjcyNi4xNjIgMS43OTMgMCAzLjIyNC0uMDU2IDQuNzI2LS4xNjJhMi4yNDUgMi4yNDUgMCAwIDAgMi4wODUtMi4wOTJaIiAvPgogIDxwYXRoIGQ9Ik01LjMyNCA2Ljc2OHMuNjE5LTEuOTI3IDEuNjM2LTIuMDUxYzEuMTM0LS4xMzguOTQ2IDIuMTIgMi4wODggMi4wNTEgMS4yMy0uMDczIDEuNzQtMi42MzMgMS43NC0yLjYzM001LjI1NCA5LjUzMmg1Ljc4Mk01LjI1NCAxMi4yMjNoNS43ODIiIC8+Cjwvc3ZnPg==" class="-translate-y-[2px] text-gray-400/70 -mr-0.5" />

</div>

<div class="autocomplete-result-text" x-text="result.highlighted" :title="result.text">

</div>

</div>

<div class="autocomplete-result-metric" x-show="result.metric &gt; 0" x-text="`${addCommas(result.metric)} ${result.metric === 1 ? 'citation' : 'citations'}`">

</div>

</div>

<div class="autocomplete-section-title" x-show="autocomplete_results.topics?.length &gt; 0">

Topics

</div>

<div class="autocomplete-result-container" @click="setQueryAndSubmit(result.text)" :class="(index == autocomplete_results.topics.length - 1 &amp;&amp; autocomplete_results.authors.length === 0) &amp;&amp; 'rounded-b-lg'">

<div class="autocomplete-icon-and-text">

<div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjYyNSAtMC42MjUgMTcuNTQgMTcuNTQiIHN0cm9rZS13aWR0aD0iMS4yNSIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxNy41NCIgY2xhc3M9Ii10cmFuc2xhdGUteS1bMnB4XSB0ZXh0LWdyYXktNDAwLzcwIC1tci0wLjUiPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTQuNjg5MzIwODUwMDAwMDAwNSAxMC4zOTA5NzIxMTQyODU3MTVjLTAuMzc1MjUxNzg1NzE0Mjg1NzUgLTAuNTc1NDMyNjE0Mjg1NzE0NCAtMC42MDk2OTk3OTI4NTcxNDI4IC0xLjQwMzQ3NjU4NTcxNDI4NiAtMC42NDA5NjQ5NTcxNDI4NTczIC0yLjA4OTcyNzc0Mjg1NzE0MzIgMCAtMi40NzMzMjIzMzU3MTQyODYgMS4zOTEyMzU4MTQyODU3MTQ0IC0zLjg2NDU1ODE1IDQuMTU1NDUxMDA3MTQyODU3IC0zLjg2NDU1ODE1IDIuNDczMzEwNzAwMDAwMDAwMyAwIDQuMTU1NDE2MTAwMDAwMDAxIDEuMzkxMjM1ODE0Mjg1NzE0NCA0LjE1NTQxNjEwMDAwMDAwMSAzLjg2NDU1ODE1IC0wLjAzMTE4MzcxNDI4NTcxNDI5IDAuNjg2MjUxMTU3MTQyODU3MiAtMC4yNjU2NDMzNTcxNDI4NTcyIDEuNTE0Mjk1MTI4NTcxNDI4OCAtMC42NDA4OTUxNDI4NTcxNDI5IDIuMDg5NzI3NzQyODU3MTQzMiAtMC42NzAxMzU2OTI4NTcxNDMgMS4wMjc1MzgyOTI4NTcxNDMgLTEuNTEzMTA4Mjg1NzE0Mjg2IDEuODMyOTI3NTI4NTcxNDI4OCAtMS41MTMxMDgyODU3MTQyODYgMy4wNTU3MjQ3NDI4NTcxNDM1IC0wLjU4ODQ0MTM0Mjg1NzE0MjkgLTAuMTI1MzE2NjQyODU3MTQyODYgLTAuOTI2MzY1NzU3MTQyODU3MiAtMC4xODc5MTY3ODU3MTQyODU3NCAtMi4wMDE0MTI2NzE0Mjg1NzE2IC0wLjE4NzkxNjc4NTcxNDI4NTc0IC0wLjc4NDE2NTY5Mjg1NzE0MyAwIC0xLjQxMjk4Mjk2NDI4NTcxNDYgMC4wNjI2MDAxNDI4NTcxNDI4NyAtMi4wMDE0MTI2NzE0Mjg1NzE2IDAuMTg3OTE2Nzg1NzE0Mjg1NzQgMCAtMS4yMjI3OTcyMTQyODU3MTQ0IC0wLjg0Mjk3MjU5Mjg1NzE0MjkgLTIuMDI4MTg2NDUgLTEuNTEzMDczMzc4NTcxNDI4OCAtMy4wNTU3MjQ3NDI4NTcxNDM1WiIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik02LjIwNTE4NjgwMDAwMDAwMSAxMy40NDU5OTg3MTQyODU3MTRjLTAuMDAyMzczNjg1NzE0Mjg1NzE0NyAwLjA3OTcwNDY0Mjg1NzE0Mjg4IC0wLjAwMzY4ODUyMTQyODU3MTQyOSAwLjE1OTY0MiAtMC4wMDM2ODg1MjE0Mjg1NzE0MjkgMC4yMzk5Mjg0Mjg1NzE0Mjg2IDAgMC4zNjAxMjUzNTcxNDI4NTcyIDAuMDI2Mjg1MDc4NTcxNDI4NTc1IDAuNzEzNTAyMDAwMDAwMDAwMSAwLjA1NzUwMzcwMDAwMDAwMDAwNSAxLjA1NzY4NjQyODU3MTQyODcgMC4wMjE3NDcxNSAwLjIyNzcxMDkyODU3MTQyODYgMC4xMDgxMTkwNTcxNDI4NTcxNiAwLjQzOTgzMDAwMDAwMDAwMDA1IDAuMjQ1MDEzMjM1NzE0Mjg1NzQgMC42MDIwMzE4NTcxNDI4NTcyIDAuMTM2OTA1ODE0Mjg1NzE0MyAwLjE2MjIwMTg1NzE0Mjg1NzE1IDAuMzE2MjcwMzUwMDAwMDAwMDMgMC4yNjQ3MTI1IDAuNTA4ODUzMDU3MTQyODU3MiAwLjI5MTAwOTIxNDI4NTcxNDMgMC4yOTI5OTg5MjE0Mjg1NzE0IDAuMDM4MTY1MTQyODU3MTQyODYgMC44ODQyNzkzNzg1NzE0Mjg3IDAuMDcxNTU5NjQyODU3MTQyODYgMS4xOTA5NzM1MzU3MTQyODU5IDAuMDcxNTU5NjQyODU3MTQyODYgMC4zMDY2OTQxNTcxNDI4NTcxNCAwIDAuODk4MjUzODcxNDI4NTcxNSAtMC4wMzMwNDU0Mjg1NzE0Mjg1OCAxLjE5MDk4NTE3MTQyODU3MTUgLTAuMDcxOTA4NzE0Mjg1NzE0MyAwLjE5MjU3MTA3MTQyODU3MTQ3IC0wLjAyNjE4MDM1NzE0Mjg1NzE0NCAwLjM3MTkzNTYwNzE0Mjg1NzE3IC0wLjEyODgwNzM1NzE0Mjg1NzE1IDAuNTA4ODQxNDIxNDI4NTcxNSAtMC4yOTEwMDkyMTQyODU3MTQzIDAuMTM2OTA1ODE0Mjg1NzE0MyAtMC4xNjIyMDE4NTcxNDI4NTcxNSAwLjIyMzI2NjA4NTcxNDI4NTc0IC0wLjM3NDMyMDkyODU3MTQyODYgMC4yNDUwMTMyMzU3MTQyODU3NCAtMC42MDE5MTU1IDAuMDMxMjE4NjIxNDI4NTcxNDMgLTAuMzQzNzE5MDAwMDAwMDAwMDUgMC4wNTc1MDM3MDAwMDAwMDAwMDUgLTAuNjk2OTc5Mjg1NzE0Mjg1OCAwLjA1NzUwMzcwMDAwMDAwMDAwNSAtMS4wNTc0NTM3MTQyODU3MTQ2IDAgLTAuMDgwMjg2NDI4NTcxNDI4NTkgLTAuMDAxMzAzMiAtMC4xNjAyMjM3ODU3MTQyODU3MiAtMC4wMDM2NzY4ODU3MTQyODU3MTQ3IC0wLjIzOTgxMjA3MTQyODU3MTQ3IC0wLjU4NzY3MzM4NTcxNDI4NTcgLTAuMTI0ODUxMjE0Mjg1NzE0MyAtMS4yMTU3ODA4Nzg1NzE0Mjg2IC0wLjE4NzMzNTAwMDAwMDAwMDAzIC0xLjk5ODc3MTM2NDI4NTcxNDMgLTAuMTg3MzM1MDAwMDAwMDAwMDMgLTEuMDczMzEzMTkyODU3MTQyOSAwIC0xLjQxMTg3NzU3MTQyODU3MTYgMC4wNjIzNjc0Mjg1NzE0Mjg1OCAtMS45OTg1NTAyODU3MTQyODYgMC4xODcyMTg2NDI4NTcxNDI4OFoiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBkPSJtOC4yMDM1MTYwMDcxNDI4NiAxMC45NjE3NTA0NDI4NTcxNDUgMCAyLjI5NzAyOTYyODU3MTQyOSIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik02LjkyNzg4MTAxNDI4NTcxNSA5LjQwMzE2OTc4NTcxNDI4N2MwLjIyMjAzMjcgMC41MjUyNDc3Nzg1NzE0Mjg2IDAuNTQwNzY5ODIxNDI4NTcxNCAwLjk5NzgyMDY3ODU3MTQyODggMC44MjQ1NzY1Mjg1NzE0Mjg2IDEuMzM5OTQ1NTg1NzE0Mjg2IDAuMjQxODQ4MzIxNDI4NTcxNDYgMC4yOTE1MzI4MjE0Mjg1NzE0NSAwLjY2MDgxNTQ4NTcxNDI4NTcgMC4yOTE1MzI4MjE0Mjg1NzE0NSAwLjkwMjY2MzgwNzE0Mjg1NzIgMCAwLjI4MzgwNjcwNzE0Mjg1NzE2IC0wLjM0MjEyNDkwNzE0Mjg1NzIgMC42MDI1NTU0NjQyODU3MTQ0IC0wLjgxNDY5NzgwNzE0Mjg1NzIgMC44MjQ1ODgxNjQyODU3MTQ0IC0xLjMzOTk0NTU4NTcxNDI4NiIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0yLjc5NzAwNDYzNTcxNDI4NiAyLjc5NzAwNDYzNTcxNDI4NiAwLjQ0NTY3MTEyODU3MTQyODY1IDAuNDQ1NjcxMTI4NTcxNDI4NjUiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJtOC4xNDUxMzk2Mjg1NzE0MyAwLjU4MTc4NTcxNDI4NTcxNDQgMCAwLjYzMDI3MTczNTcxNDI4NTciIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJtMTUuNzA4MzMwNjQyODU3MTQ0IDguMTQ1MDAwMDAwMDAwMDAxIC0wLjYzMDE5MDI4NTcxNDI4NTcgMCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xLjIxMjE1MDUzNTcxNDI4NTkgOC4xNDUwMDAwMDAwMDAwMDEgMC41ODE4Nzg4IDguMTQ1MDAwMDAwMDAwMDAxIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0ibTEzLjQ5MzEyMzM1NzE0Mjg1OCAyLjc5NzAwNDYzNTcxNDI4NiAtMC40NDU2NDc4NTcxNDI4NTcyIDAuNDQ1NjcxMTI4NTcxNDI4NjUiIC8+Cjwvc3ZnPg==" class="-translate-y-[2px] text-gray-400/70 -mr-0.5" />

</div>

<div class="autocomplete-result-text" x-text="result.highlighted" :title="result.text">

</div>

</div>

</div>

<div class="autocomplete-section-title" x-show="autocomplete_results.authors?.length &gt; 0">

Authors

</div>

<div class="autocomplete-result-container" @click="setQueryAndSubmit(result.text)" :class="index == autocomplete_results.authors.length - 1 &amp;&amp; 'rounded-b-lg'">

<div class="autocomplete-icon-and-text">

<div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjYyNSAtMC42MjUgMTcuNTQgMTcuNTQiIHN0cm9rZS13aWR0aD0iMS41IiBzdHJva2U9ImN1cnJlbnRDb2xvciIgd2lkdGg9IjE3LjU0IiBjbGFzcz0idGV4dC1ncmF5LTQwMC83MCBtbC0wLjUiPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTE0LjYzNzcyODU3MTQyODU3MyAxMi4zMjY2NDNjMS41NjgwMjg4NTcxNDI4NTcxIDEuMDQxMTYzNzE0Mjg1NzE0NCAwLjU4NDU3ODI4NTcxNDI4NTcgMy4wOTA3OTQ3ODU3MTQyODYgLTEuMzAwODcyODU3MTQyODU3NCAzLjA5MDc5NDc4NTcxNDI4NkgyLjk1MzIwMjQ2NDI4NTcxNWMtMS44ODU1NDc3MTkyODU3MTQ0IDAgLTIuODY4OTYzMDM0NTAwMDAwNiAtMi4wNDk2MzEwNzE0Mjg1NzE3IC0xLjMwMDk1NDMwNzE0Mjg1NyAtMy4wOTA3OTQ3ODU3MTQyODZDMy41MTAyMDQxMDcxNDI4NTc2IDExLjA5Mjg1MDAzNTcxNDI4NyA1Ljc0MzEyMDk1MDAwMDAwMSAxMC4zNzM1NjUwODU3MTQyODYgOC4xNDUwMDAwMDAwMDAwMDEgMTAuMzczNTY1MDg1NzE0Mjg2YzIuNDAxODc5MDUwMDAwMDAwMiAwIDQuNjM0NzM3NzE0Mjg1NzE0NSAwLjcxOTI4NDk1IDYuNDkyNzI4NTcxNDI4NTcyNSAxLjk1MzA3NzkxNDI4NTcxNDRaIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTguMTQ1MDAwMDAwMDAwMDAxIDguMTQ1MDAwMDAwMDAwMDAxYzIuMzI3MTQyODU3MTQyODU3NCAwIDMuNjM2MTYwNzE0Mjg1NzE1IC0xLjMwOTAxNzg1NzE0Mjg1NzIgMy42MzYxNjA3MTQyODU3MTUgLTMuNjM2MTYwNzE0Mjg1NzE1UzEwLjQ3MjE0Mjg1NzE0Mjg1OCAwLjg3MjY3ODU3MTQyODU3MTUgOC4xNDUwMDAwMDAwMDAwMDEgMC44NzI2Nzg1NzE0Mjg1NzE1IDQuNTA4ODM5Mjg1NzE0Mjg2IDIuMTgxNjk2NDI4NTcxNDI4NiA0LjUwODgzOTI4NTcxNDI4NiA0LjUwODgzOTI4NTcxNDI4NiA1LjgxNzg1NzE0Mjg1NzE0MyA4LjE0NTAwMDAwMDAwMDAwMSA4LjE0NTAwMDAwMDAwMDAwMSA4LjE0NTAwMDAwMDAwMDAwMVoiIC8+Cjwvc3ZnPg==" class="text-gray-400/70 ml-0.5" />

</div>

<div class="autocomplete-result-text" x-text="result.highlighted" :title="result.text">

</div>

</div>

<div class="autocomplete-result-metric" x-text="`${addCommas(result.metric)} ${result.metric === 1 ? 'paper' : 'papers'}`">

</div>

</div>

<div class="autocomplete-section-title flex items-center justify-between pr-4" x-show="autocomplete_results.queries?.length &gt; 0">

<div>

Recent

</div>

<div>

<a href="/history" class="underline">View all</a>

</div>

</div>

<span class="autocomplete-result-container" :href="result.url" :class="index == autocomplete_results.queries.length - 1 &amp;&amp; 'rounded-b-lg'"></span>

<div class="autocomplete-icon-and-text">

<div>

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjc1IC0wLjc1IDM0IDM0IiBzdHJva2Utd2lkdGg9IjEuNSIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIzNCIgY2xhc3M9Ii10cmFuc2xhdGUteS1bMnB4XSB0ZXh0LWdyYXktNDAwLzcwIC1tci0wLjUiPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0ibTMwLjc1OTYyNDk5OTk5OTk5NiAzMC43NTg5Mjg1NzE0Mjg1NyAtNS4xOTAwMTc4NTcxNDI4NTYgLTUuMTg5Nzg1NzE0Mjg1NzEzIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTE1LjM3OTQ0MTA3MTQyODU3MSAyOS4wMTc4NTcxNDI4NTcxNEMyNC4xMDgwMzU3MTQyODU3MTIgMjkuMDE3ODU3MTQyODU3MTQgMjkuMDE3ODU3MTQyODU3MTQgMjQuMTA4MDM1NzE0Mjg1NzEyIDI5LjAxNzg1NzE0Mjg1NzE0IDE1LjM3OTQ0MTA3MTQyODU3MSAyOS4wMTc4NTcxNDI4NTcxNCA2LjY1MDg5Mjg1NzE0Mjg1NyAyNC4xMDgwMzU3MTQyODU3MTIgMS43NDEwNzE0Mjg1NzE0Mjg0IDE1LjM3OTQ0MTA3MTQyODU3MSAxLjc0MTA3MTQyODU3MTQyODQgNi42NTA4OTI4NTcxNDI4NTcgMS43NDEwNzE0Mjg1NzE0Mjg0IDEuNzQxMDcxNDI4NTcxNDI4NCA2LjY1MDg5Mjg1NzE0Mjg1NyAxLjc0MTA3MTQyODU3MTQyODQgMTUuMzc5NDQxMDcxNDI4NTcxIDEuNzQxMDcxNDI4NTcxNDI4NCAyNC4xMDgwMzU3MTQyODU3MTIgNi42NTA4OTI4NTcxNDI4NTcgMjkuMDE3ODU3MTQyODU3MTQgMTUuMzc5NDQxMDcxNDI4NTcxIDI5LjAxNzg1NzE0Mjg1NzE0WiIgLz4KPC9zdmc+" class="-translate-y-[2px] text-gray-400/70 -mr-0.5" />

</div>

<div class="autocomplete-result-text" x-text="result.text" :title="result.text">

</div>

</div>

<div class="autocomplete-result-metric" x-text="result.age">

</div>

</div>

</div>

<div class="ml-4 sm:ml-14 bg-gradient-to-r from-search-bubble-separator-line to-transparent h-[1px] p-0 max-w-[360px]">

</div>

<div class="search-actions-container !flex-row">

<div class="search-dropdown-container">

<div class="relative" x-data="search_mode_selector({
    selected_search_mode: 'search',
    userCanAccessPro: false
  })" @click.outside="isSearchModeSelectorOpen = false">

<div class="selector" @click="isSearchModeSelectorOpen = true">

<div class="selector-selected-option">

<span x-text="getSelectedModeName()"> Search </span>

</div>

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTEiIGhlaWdodD0iNyIgdmlld2JveD0iMCAwIDExIDciIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIG9wYWNpdHk9IjAuNiIgZD0iTTUuNSA3TDAuNzM2ODYxIDAuMjVMMTAuMjYzMSAwLjI0OTk5OUw1LjUgN1oiIGZpbGw9IiM1NDRGNEEiIC8+Cjwvc3ZnPg==)

</div>

<div class="subject-area-options select-none absolute w-[340px] bg-[#32325D] rounded-[18px] z-[9999] left-0" x-show="isSearchModeSelectorOpen" x-cloak="">

<div class="flex flex-col">

<div>

<div class="flex items-center space-x-4 justify-between px-4.5 py-2" :class="{
              'rounded-t-[18px]': index === 0,
              'rounded-b-[18px]': index === modes.length - 1,
              'opacity-50 cursor-not-allowed': mode.disabled,
              'cursor-pointer hover:bg-[#4A4A70]': !mode.disabled
            }" @click="handleModeClick(mode.id)">

<div class="flex flex-col">

<div class="flex items-center gap-2">

<span class="selector-option-name" x-text="mode.name"></span> <span class="text-xs text-white bg-indigo-500 rounded-full px-1.5 py-[1px] ml-0.5">Pro</span>

</div>

<span class="selector-option-description" x-text="mode.description"></span>

</div>

<div :class="{ 'opacity-100': selected_search_mode === mode.id, 'opacity-0': selected_search_mode !== mode.id }">

![](data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjMiIGhlaWdodD0iMjMiIHZpZXdib3g9IjAgMCAyMyAyMyIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KICA8Y2lyY2xlIGN4PSIxMS41IiBjeT0iMTEuNSIgcj0iMTEuNSIgZmlsbD0id2hpdGUiIGZpbGwtb3BhY2l0eT0iMC45OSI+PC9jaXJjbGU+CiAgPHBhdGggZD0iTTUuMTExMzMgMTEuMDc0Mkw5LjM3MDU5IDE1LjMzMzVMMTcuODg5MSA2LjgxNDk0IiBmaWxsPSJ3aGl0ZSIgZmlsbC1vcGFjaXR5PSIwLjk5IiAvPgogIDxwYXRoIGQ9Ik01LjExMTMzIDExLjA3NDJMOS4zNzA1OSAxNS4zMzM1TDE3Ljg4OTEgNi44MTQ5NCIgc3Ryb2tlPSIjMzIzMjVEIiBzdHJva2Utd2lkdGg9IjEuNzAzNyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiAvPgo8L3N2Zz4=)

</div>

</div>

<div class="h-[1px] w-full opacity-15" style="background: linear-gradient(to right, #020203 0%, rgba(2, 2, 3, 0) 100%);">

</div>

</div>

</div>

</div>

</div>

</div>

<div>

<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0idGV4dC1nZW5lcmF0ZS1idXR0b24tY29sb3IiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgd2lkdGg9IjQ0IiBoZWlnaHQ9IjQ0IiBmaWxsPSJub25lIiB2aWV3Ym94PSIwIDAgNDQgNDQiPjxwYXRoIGZpbGw9ImN1cnJlbnRDb2xvciIgZD0iTTAgMGg0NHYyMEgweiIgLz48cmVjdCB3aWR0aD0iNDQiIGhlaWdodD0iNDQiIGZpbGw9ImN1cnJlbnRDb2xvciIgcng9IjIyIiAvPjxwYXRoIHN0cm9rZT0iI0UzNDczQiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBzdHJva2Utd2lkdGg9IjEuMjUiIGQ9Ik0yMS45OTYgOS42NTFWMzAuMzVNMzIuMzQ4IDIwLjg1Yy0zLjExNiAzLjc2NC01LjIxOCA2LjA2NC04LjM4MyA4Ljc3MmEzLjAyIDMuMDIgMCAwIDEtMy45MzIgMGMtMy4xNjUtMi43MDgtNS4yNjYtNS4wMDgtOC4zODMtOC43NzIiIC8+PC9zdmc+" class="text-generate-button-color" />

</div>

</div>

</div>

<div class="flex items-center justify-start py-2" x-show="isTextAreaLimitReached()" x-cloak="">

<div class="text-amber-500 text-sm">

2000 character limit reached

</div>

</div>

</div>

</div>

<div class="grid grid-cols-1 lg:grid-cols-[1fr_auto_1fr] mt-2" controller="article" article-slug="reasoning-tokens" article-user-signed-in="false" article-limit-reached="false" article-type="topic" article-daily-limit="">

<div class="sticky top-4 mt-[41px]">

<div class="flex flex-col space-y-7.6">

<div>

Chrome Extension

<div class="sidebar-section-body">

<a href="https://chromewebstore.google.com/detail/emergent-mind-%E2%80%94-arxiv-int/hgmnadjffdiipehljmhagdgpaoiiklml" class="sidebar-link" target="_blank">Install our Chrome Extension</a> to automatically enhance arXiv.

</div>

</div>

<div id="sponsor-sidebar-left">

Sponsor

<div class="sidebar-section-body mb-4 block">

<a href="/sponsorship" class="sidebar-link" target="_blank">Promote your business</a> to millions of monthly visitors.

</div>

<div>

<div controller="carbon-ad" carbon-ad-format-value="cover" carbon-ad-src-value="//cdn.carbonads.com/carbon.js?serve=CWBDVKJU&amp;placement=14427&amp;format=cover">

</div>

</div>

</div>

</div>

</div>

<div class="w-full lg:w-[var(--chat-bubble-container-width)] article-container">

<div>

<div id="topic-content" class="mb-6 w-full max-w-[var(--chat-bubble-container-width)] mx-auto chat-bubble-wrapper">

<div class="chat-bubble-arrow ml-[56px]">

</div>

<div class="chat-bubble-container relative">

<div class="mr-1.6 hidden md:flex justify-center grow-0" style="width: 24px; margin-left: 0px">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0iIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgZmlsbD0ibm9uZSIgdmlld2JveD0iMCAwIDI2IDI2IiBzdHJva2Utd2lkdGg9IjEuMDgzIiBzdHJva2U9ImN1cnJlbnRDb2xvciI+CjxwYXRoIGQ9Ik0xMi4wNDM1IDUuNzkwNTRDOS43NDIyMSAzLjI1ODE3IDYuNjU0MTUgMS41NzU4OCAzLjI3ODUyIDEuMDE1NjNDMi4zMDg4OCAwLjg3ODMwOCAxLjUxNzk5IDEuNjY0NzQgMS40MTQzNSAyLjYzNDUzQzAuODY0NTkxIDcuNzc4NiAwLjg1OTE4NCAxMC42NTQzIDEuNDE0MzUgMTUuNzk4M0MxLjQwOTQ0IDE2LjYwNjggMi4wNjYxIDE3LjM0NDYgMi44Njk3MiAxNy40MzM1QzQuNzY0OTMgMTcuNjkwNiA2LjU3ODkyIDE4LjMwMTkgOC4yMjMyOSAxOS4yMjEyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+CiAgPHBhdGggZD0iTTEyLjA0NDQgOC43NzY3NFY1Ljc5MDQxIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+CiAgPHBhdGggZD0iTTIyLjY3MjYgMTUuNzk4M0MyMy4zMTQ1IDEwLjY1NzkgMjMuMzUwMyA3Ljc3NTE0IDIyLjY3MjYgMi42MzQ1M0MyMi41OTE0IDIuMDE4MjEgMjEuNzc4MSAwLjg3ODMyMiAyMC44MDgzIDEuMDE1NjRDMTcuNDMyOCAxLjU3NTg5IDE0LjM0NDcgMy4yNTgxOSAxMi4wNDM1IDUuNzkwNTYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgLz4KICA8cGF0aCBkPSJNMjQuOTgxNiAyNC45OTk5QzI1LjI3NzMgMjEuNDI0NCAyMS45OTkzIDE5LjA2MyAxOC4xNDI4IDE5LjA2M1YxNC41NzhDMTguMTQyOCAxMy4zOTc3IDE3LjE4NiAxMi40NDA5IDE2LjAwNTcgMTIuNDQwOUMxNC44MjU0IDEyLjQ0MDkgMTMuODY4NiAxMy4zOTc3IDEzLjg2ODYgMTQuNTc4VjIxLjU4MDZMMTMuMDEzMSAyMS45NDczQzExLjY5ODcgMjIuNTEwNiAxMC45NzcyIDIzLjc0MDEgMTAuOTQxNCAyNC45OTk5IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+Cjwvc3ZnPg==" class="text-[var(--color-chat-bubble-icon-color)]" />

</div>

<div class="w-full min-w-0">

<div class="-mt-0.5 rich-text font-charter overflow-hidden">

<div class="rich-text font-charter">

# Reasoning Tokens in LLM Inference

<div class="bubble-subtitle">

Updated 13 April 2026

</div>

<div class="overview-container">

<div class="rich-text text-slate-900">

- Reasoning tokens are discrete elements emitted by LLMs during autoregressive generation that capture intermediate logical steps.
- They are identified using structural and semantic criteria, with techniques like predictive entropy and recurrence analysis quantifying their role.
- Methods such as conditional token selection and greedy pruning optimize token usage, balancing computational efficiency with inference accuracy.

</div>

</div>

A reasoning token is a discrete element, usually a word or symbol, emitted by LLMs during <a href="https://www.emergentmind.com/topics/autoregressive-generation" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">autoregressive generation</a> as part of the explicit step-by-step reasoning chain preceding a final answer. In chain-of-thought (CoT) settings, every token in the intermediate reasoning trace, denoted o₁, o₂, …, o_N, qualifies as a reasoning token: these collectively serve as the surface representation of the model’s unfolding inference trajectory, with each token recording intermediate logical steps, partial computations, cues for self-verification, or other facets of the reasoning process (<a href="/papers/2602.06266" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Pham et al., 5 Feb 2026</a>, <a href="/papers/2503.19326" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Cui et al., 25 Mar 2025</a>, <a href="/papers/2505.17827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Yuan et al., 23 May 2025</a>).

## 1. Formal Definitions and Computational Role

Reasoning tokens are precisely those output by an LLM as it works through explicit reasoning steps—distinct from both prompt tokens (input/context) and final answer tokens (output/conclusion). They instantiate the transient computational state of the model: at generation step t, the current state Sₜ is formed by extending the original prompt with tokens t₁:t, with each tᵢ in Σ (the vocabulary); at each new cycle, the model receives Sₜ as input and emits tₜ₊₁ (<a href="/papers/2512.12777" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Levy et al., 14 Dec 2025</a>). Thus,

<span class="katex-display"><span class="katex"><span class="katex-mathml">
``` math
S_0 = s_0 \quad\text{(prompt)},\quad S_k = s_0 \oplus t_1 \oplus \cdots \oplus t_k
```
</span></span></span>

Reasoning tokens serve as the **sole persistent information carrier** between generation cycles—internal activations are discarded—so reasoning tokens, rather than being a purely narrative artifact, constitute an externalized computational state that drives subsequent inference steps (<a href="/papers/2512.12777" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Levy et al., 14 Dec 2025</a>).

In multimodal or agentic models, reasoning tokens may also denote hidden steps (tool-use arguments, intermediate plans) not exposed in the final answer, and are distinct from standard boilerplate or formatting tokens (<a href="/papers/2412.14780" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Ye et al., 2024</a>).

## 2. Identification and Characterization

### Structural and Semantic Criteria

A reasoning token is operationally defined as a token whose content is specific to the sample, conveys semantic progress toward the solution, and is contingent on the input and prior reasoning (<a href="/papers/2503.19326" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Cui et al., 25 Mar 2025</a>, <a href="/papers/2412.14780" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Ye et al., 2024</a>). This contrasts with:

- **Boilerplate tokens**, which are format-governing, sample-independent, and exhibit minimal loss change under input-output permutation;
- **Final answer tokens**, which summarize the outcome or solution.

Shuffle-based predictability contrast (as implemented in the SHAD framework) allows precise discrimination: for token yₖ in response y of sample (x, y), the loss difference

<span class="katex-display"><span class="katex"><span class="katex-mathml">
``` math
LD(y_k) = -\log P(y_k|x,y_{<k};\theta_s) + \log P(y_k|x,y_{<k};\theta_o)
```
</span></span></span>

serves as a test: <span class="katex"><span class="katex-mathml">$`LD(y_k) > 0`$</span></span> indicates a reasoning token, <span class="katex"><span class="katex-mathml">$`LD(y_k) \le 0`$</span></span> implies boilerplate (<a href="/papers/2412.14780" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Ye et al., 2024</a>).

### Dynamical and Information-Theoretic Markers

Empirical work identifies inner characteristics of reasoning tokens via:

- **<a href="https://www.emergentmind.com/topics/recurrence-quantification-analysis-rqa" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Recurrence Quantification Analysis</a> (<a href="https://www.emergentmind.com/topics/robot-question-answering-rqa" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">RQA</a>):** reasoning tokens are points in high-dimensional hidden-state trajectory T = { h₁, ..., h_N } (<a href="/papers/2602.06266" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Pham et al., 5 Feb 2026</a>). RQA reveals patterns of recurrence (repetition), determinism (predictive structure), and laminarity (semantic stalling) at the token level, allowing quantification of reasoning dynamics beyond token count.
- **Predictive Entropy:** In <a href="https://www.emergentmind.com/topics/outcome-based-reinforcement-learning-with-verifiable-rewards-rlvr" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">RLVR</a> and <a href="https://www.emergentmind.com/topics/multimodal-reasoning" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">multimodal reasoning</a>, reasoning tokens are those whose predictive entropy (over the next-token distribution) is in the upper α fraction, marking critical forking points in the reasoning chain (<a href="/papers/2603.25077" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Lu et al., 26 Mar 2026</a>).

Tokens associated with information-theoretic spikes—i.e., <a href="https://www.emergentmind.com/topics/mutual-information-mi" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">mutual information</a> peaks between intermediate states and final answer—align with “<a href="https://www.emergentmind.com/topics/thinking-tokens" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">thinking tokens</a>” such as “Hmm”, “Wait”, “Therefore,” which are disproportionately influential for correctness (<a href="/papers/2506.02867" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Qian et al., 3 Jun 2025</a>).

## 3. Reasoning Token Compression and Importance Scoring

Not all reasoning tokens are equally functionally important; <a href="https://www.emergentmind.com/topics/reasoning-traces" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">reasoning traces</a> generated by RL LLMs often contain substantial redundancy (<a href="/papers/2505.17827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Yuan et al., 23 May 2025</a>, <a href="/papers/2601.03066" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Singh et al., 6 Jan 2026</a>). Several methods measure and optimize the contribution of each token:

- **<a href="https://www.emergentmind.com/topics/conditional-token-selection-cts" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Conditional Token Selection</a> (<a href="https://www.emergentmind.com/topics/conscious-tutoring-system-cts" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">CTS</a>):** tokens are scored by their “conditional importance”—the drop in perplexity or loss reduction for the final answer when the token is present versus omitted. For token tᵢ,

<span class="katex-display"><span class="katex"><span class="katex-mathml">
``` math
r_i = PPL_{RM}(t_i | t_{<i}) - PPL_{RM}(t_i | \text{answer}, t_{<i})
```
</span></span></span>

Only tokens with <span class="katex"><span class="katex-mathml">$`r_i`$</span></span> above a threshold are retained for compressed reasoning, yielding efficiency gains and in many cases improved accuracy (<a href="/papers/2505.17827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Yuan et al., 23 May 2025</a>).

- **Greedy Pruning:** LLMs’ likelihood sensitivity to token removal is computed (either for the answer-only or joint reasoning+answer objective). The least functionally important tokens (those whose removal least degrades the score) are pruned first (<a href="/papers/2601.03066" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Singh et al., 6 Jan 2026</a>).

<table class="CodeRay">
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<tbody>
<tr>
<td class="line-numbers"><pre><code>1
2
3
4
5</code></pre></td>
<td class="code"><pre><code>While |K| &gt; m:
  For each i ∈ K:
    L_i^{del} = ℒ(Q, R_{K\setminus{i}}, A)
  Remove i* = argmax_i L_i^{del}
Return final keep set K</code></pre></td>
</tr>
</tbody>
</table>

Systematic analyses reveal that explicit symbolic/arithmetic (SymbMath) tokens are much more likely to be critical under this scheme than natural-language or reference tokens (<a href="/papers/2601.03066" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Singh et al., 6 Jan 2026</a>).

### Redundant Token Pruning

Other methods identify and prune “low-importance” reasoning tokens via (a) attention sparsity to summarization/evaluation tokens (<a href="/papers/2507.08806" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Choi et al., 17 Jun 2025</a>), or (b) explicit removal of over-used thinking tokens (NoWait (<a href="/papers/2506.08343" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Wang et al., 10 Jun 2025</a>)).

## 4. Functional Variants and Special Classes

### Planning and Functional Tokens

Beyond plain reasoning tokens, several classes with higher semantic or structural specificity exist:

- **Planning Tokens:** Special symbols pre-pended at each reasoning step to guide the generation of the next chunk in a hierarchical fashion, structured as <span class="katex"><span class="katex-mathml">$`(\text{plan}_i, \text{step}_i)`$</span></span> pairs. These tokens encode discrete “types” of substeps (arithmetic, logic, etc.). Their embeddings are trained as additional vocabulary entries, and they enable globally coherent stepwise reasoning (<a href="/papers/2310.05707" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Wang et al., 2023</a>).
- **Functional Reasoning Tokens:** Tokens such as \<clarify\>, \<verify\>, \<refine\>, \<analysis\> etc., serve as explicit markers for operations (restating, verifying, refining, etc.), making chain-of-thought not just explicit but algorithmically actionable. They are learned through <a href="https://www.emergentmind.com/topics/surface-flux-transport-sft-models" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">SFT</a> + RL with tree search, and directly structure how inference evolves (<a href="/papers/2502.13389" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Zhang et al., 19 Feb 2025</a>).

### Latent and Mixture Tokens

- **<a href="https://www.emergentmind.com/topics/latent-tokens" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Latent Tokens</a>:** In <a href="https://www.emergentmind.com/topics/vector-quantized-variational-auto-encoder-vq-vae" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">VQ-VAE</a> or diffusion-based approaches, latent tokens represent entire reasoning chunks via compressed, discrete codebook indices. Mixed representations of latent and text tokens allow for reasoning trace abstraction while preserving accuracy; only the most semantically informative substeps remain as explicit tokens (<a href="/papers/2502.03275" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Su et al., 5 Feb 2025</a>, <a href="/papers/2602.03769" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">He et al., 3 Feb 2026</a>).
- **Mixture-of-Tokens:** Rather than sampling a single token per step, some RL algorithms sample k tokens, aggregate their embeddings as a weighted sum, and propagate in mixture space, broadening path exploration and preserving more <a href="https://www.emergentmind.com/topics/uncertainty" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">uncertainty</a> over <a href="https://www.emergentmind.com/topics/reasoning-trajectories" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">reasoning trajectories</a> (<a href="/papers/2509.21482" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Jain et al., 25 Sep 2025</a>).
- **Silent Reasoning Tokens:** In speech models implementing “Thinking-in-Speaking,” silent reasoning tokens are emitted contemporaneously with spoken response tokens but remain internal (not synthesized), structuring reasoning without incurring spoken latency. <a href="https://www.emergentmind.com/topics/interleaving" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Interleaving</a> these tokens ensures reasoning informs every response <a href="https://www.emergentmind.com/topics/segment" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">segment</a> (<a href="/papers/2508.15827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Xie et al., 18 Aug 2025</a>).

## 5. Vulnerabilities, Transparency, and Security Implications

### Security and Audit

Reasoning tokens are an attack surface: tampering with final “result” tokens can cause the model to ignore or override prior correct chains (the Compromising Thought, <a href="https://www.emergentmind.com/topics/continued-pretraining-cpt" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">CPT</a>, vulnerability), and structural manipulations of the chain have less impact than content manipulations at critical positions (<a href="/papers/2503.19326" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Cui et al., 25 Mar 2025</a>). In commercial APIs, reasoning tokens are often concealed, resulting in billing opacity and susceptibility to token-count inflation; frameworks like CoIn (<a href="/papers/2505.13778" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Sun et al., 19 May 2025</a>) and <a href="https://www.emergentmind.com/topics/palace" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">PALACE</a> (<a href="/papers/2508.00912" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Wang et al., 29 Jul 2025</a>) address this through cryptographic audits (Merkle trees over embeddings, semantic checks) and predictive estimators of unseen reasoning length.

### Coupling in Multimodal Reasoning

In multimodal settings, reasoning tokens must be identified and optimized in tandem with perception tokens; optimizing one class in isolation yields suboptimal performance (<a href="/papers/2603.25077" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Lu et al., 26 Mar 2026</a>). Reasoning-critical tokens correspond to high-entropy, decision-making steps in the <a href="https://www.emergentmind.com/topics/symbolic-reasoning" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">symbolic reasoning</a> chain; these are detected automatically via next-token entropy.

### Faithfulness and Interpretability

Contrary to widespread assumption, reasoning tokens—especially in “think-aloud” or chain-of-thought—do not always provide a faithful record of internal computation (<a href="/papers/2512.12777" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Levy et al., 14 Dec 2025</a>). The State-over-Tokens (SoT) framework holds that they are computational objects, not narrative, and future interpretability work should probe what information is encoded, which tokens are essential for final correctness, and how information propagates cycle-to-cycle.

## 6. Efficiency, Scaling, and Fundamental Bounds

Reasoning-token complexity is subject to fundamental limits. For <a href="https://www.emergentmind.com/topics/bapo-hard-problems" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">BAPO-hard problems</a> (e.g., majority, triplet match, reachability), any constant-bandwidth chain-of-thought requires Ω(n) reasoning tokens for an input of size n; these linear lower bounds are mirrored in practice by GPT-5.2, <a href="https://www.emergentmind.com/topics/gemini-2-5" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Gemini 2.5</a> Pro, etc. (<a href="/papers/2602.02909" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Tomlinson et al., 2 Feb 2026</a>). Compression methods and budgeted pruning cannot evade these limits on intrinsically difficult problems—token scaling is an unavoidable bottleneck.

Compression and pruning methods (CTS, greedy, structure-aware, attention-based) yield significant inference efficiency improvements—reducing token counts by ~10–76% without substantial loss, and sometimes with accuracy gains—on tasks with heavy overthinking or redundant reasoning traces (<a href="/papers/2505.17827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Yuan et al., 23 May 2025</a>, <a href="/papers/2601.03066" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Singh et al., 6 Jan 2026</a>, <a href="/papers/2507.08806" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Choi et al., 17 Jun 2025</a>, <a href="/papers/2506.08343" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Wang et al., 10 Jun 2025</a>).

<div class="overflow-x-auto max-w-full my-4">

| Method | Definition of Reasoning Tokens | Compression/Importance Metric | Key Impact/Observation |
|----|----|----|----|
| RQA (<a href="/papers/2602.06266" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Pham et al., 5 Feb 2026</a>) | All tokens in CoT output (o₁…o_N) | Recurrence/Determinism/Laminarity/RQA on hidden trajectory | Captures non-stationary dynamics, improves complexity prediction by +8% |
| CTS (<a href="/papers/2505.17827" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Yuan et al., 23 May 2025</a>) | All intermediate CoT tokens | Conditional perplexity decrease by answer | 9.1% accuracy gain with 13.2% fewer tokens on GPQA; identifies redundancy |
| Greedy Prune (<a href="/papers/2601.03066" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Singh et al., 6 Jan 2026</a>) | Token-level sensitivity in model likelihood | Likelihood-preserving deletion objective | Outperforms heuristic baselines, reveals functional hierarchy |
| SHAD (<a href="/papers/2412.14780" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Ye et al., 2024</a>) | Sample-specific, non-boilerplate, non-format tokens | Predictability shift under I/O shuffling | Reasoning-highlighted FT improves accuracy by 6.8 avg. points |
| RLVR / <a href="https://www.emergentmind.com/topics/tree-of-reasoning-tor" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">ToR</a> (<a href="/papers/2603.25077" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Lu et al., 26 Mar 2026</a>) | High-entropy tokens at symbolic forking points | Entropy percentile thresholding (α_r), reward-weighting | Reasoning-only optimization suboptimal, full-coupling required |
| CPT (<a href="/papers/2503.19326" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Cui et al., 25 Mar 2025</a>) | All CoT, especially final numerical result tokens | Tampered digit adoption rate r_CPT | Models highly vulnerable to end manipulations |

</div>

## 7. Outlook and Open Problems

Persistent questions include: the internal encoding and selection of reasoning tokens; structure-function correspondence in stepwise reasoning; the theoretical tightness of lower bounds on token complexity; interpretability and faithfulness; automatic detection and reweighting for new domains; and the extent to which non-linguistic, latent, or functional tokens can supplant or augment human-style reasoning trace formats (<a href="/papers/2512.12777" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Levy et al., 14 Dec 2025</a>, <a href="/papers/2502.03275" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Su et al., 5 Feb 2025</a>, <a href="/papers/2502.13389" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Zhang et al., 19 Feb 2025</a>, <a href="/papers/2310.05707" class="assistant-link" rel="nofollow" data-turbo="false" data-x-data="" data-x-tooltip.raw="">Wang et al., 2023</a>). Reasoning tokens, while central to transparency and performance, remain a critical locus for further mechanistic, security, and theoretical investigation.

<div x-data="report_issue">

<div class="next-steps-container">

<a href="/users/sign_up?redirect_to=https%3A%2F%2Fwww.emergentmind.com%2Farticles%2Freasoning-tokens" class="next-step-button" data-x-tooltip="{ content: &#39;Sign up to export markdown&#39; }"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjc1IC0wLjc1IDIxIDIxIiBzdHJva2Utd2lkdGg9IjAuODc1IiBzdHJva2U9ImN1cnJlbnRDb2xvciIgd2lkdGg9IjI0IiBjbGFzcz0idGV4dC1bIzhjOGM3M10iPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTE3LjkwMjk1IDE2LjEwNTQ2Nzg1NzE0Mjg2QzE4LjAzNjY2NDI4NTcxNDI4NCAxNC4wNTY4NTM1NzE0Mjg1NyAxOC4xMDcxNDI4NTcxNDI4NTggMTEuOTMwNTAzOTI4NTcxNDMgMTguMTA3MTQyODU3MTQyODU4IDkuNzVjMCAtMC41OTMzNDMyMTQyODU3MTQyIC0wLjAwNTE1MzU3MTQyODU3MTQyOCAtMS4xODI2NjEwNzE0Mjg1NzE1IC0wLjAxNTQ2MDcxNDI4NTcxNDI4NiAtMS43Njc1MDc4NTcxNDI4NTcgLTAuMDE5MjIxNDI4NTcxNDI4NTcgLTEuMDkxODc0NjQyODU3MTQyOSAtMC4zNjk2NjQyODU3MTQyODU3IC0yLjE1NzQ2NjA3MTQyODU3MTQgLTEuMDM4NjUzNTcxNDI4NTcxNCAtMy4wMjA2NDc1IC0xLjE0ODk2Nzg1NzE0Mjg1NyAtMS40ODI2NDA3MTQyODU3MTQgLTIuMTcxODgyMTQyODU3MTQyNyAtMi41MDQzNTcxNDI4NTcxNDI3IC0zLjc1NTIxMjUgLTMuNzExMjE0OTI4NTcxNDI4IC0wLjQ0MTY3NSAtMC4zMzY2NjE5Mjg1NzE0Mjg1NyAtMC45ODA3OTQyODU3MTQyODU3IC0wLjUxOTc1Mjk5OTk5OTk5OTkgLTEuNTM2MDAxMDcxNDI4NTcxNSAtMC41MzIzODc2MDcxNDI4NTdDMTEuMTI2MTk4NTcxNDI4NTcgMC43MDM3ODAwNzE0Mjg1NzE0IDEwLjQ2MTg2MTQyODU3MTQyOCAwLjY5NjQyODU3MTQyODU3MTQgOS43NSAwLjY5NjQyODU3MTQyODU3MTQgNy42MDQyMiAwLjY5NjQyODU3MTQyODU3MTQgNS44OTAxNjk5OTk5OTk5OTk1IDAuNzYzMjI1ODIxNDI4NTcxNCA0LjA5MzIxNzE0Mjg1NzE0MyAwLjg5MDI0NzQyODU3MTQyODZjLTEuMzQyMDE3ODU3MTQyODU3MiAwLjA5NDg2MzMyMTQyODU3MTQzIC0yLjQwODQ4Njc4NTcxNDI4NTUgMS4xNjE3NzkzNTcxNDI4NTcyIC0yLjQ5NjE1MzIxNDI4NTcxNCAyLjUwNDI4NDcxNDI4NTcxNDNDMS40NjMyOTM5Mjg1NzE0Mjg2IDUuNDQzMjAyMTQyODU3MTQyIDEuMzkyODU3MTQyODU3MTQyOCA3LjU2OTQ4MjE0Mjg1NzE0MiAxLjM5Mjg1NzE0Mjg1NzE0MjggOS43NWMwIDIuMTgwNTAzOTI4NTcxNDI4NSAwLjA3MDQzNjc4NTcxNDI4NTcgNC4zMDY4NTM1NzE0Mjg1NzEgMC4yMDQyMDY3ODU3MTQyODU3IDYuMzU1NDY3ODU3MTQyODU3IDAuMDg3NjY2NDI4NTcxNDI4NTYgMS4zNDI1NzQ5OTk5OTk5OTk5IDEuMTU0MTM1MzU3MTQyODU3IDIuNDA5MzY0Mjg1NzE0Mjg1NiAyLjQ5NjE1MzIxNDI4NTcxNCAyLjUwNDIxNzg1NzE0Mjg1NzNDNS44OTAxNjk5OTk5OTk5OTk1IDE4LjczNjcxNDI4NTcxNDI4NSA3LjYwNDIwNjA3MTQyODU3MSAxOC44MDM1NzE0Mjg1NzE0MjcgOS43NSAxOC44MDM1NzE0Mjg1NzE0MjdjMi4xNDU3OTM5Mjg1NzE0Mjg1IDAgMy44NTk4MyAtMC4wNjY4NTcxNDI4NTcxNDI4NSA1LjY1NjgxMDcxNDI4NTcxNCAtMC4xOTM4ODU3MTQyODU3MTQyNyAxLjM0MjAxNzg1NzE0Mjg1NzIgLTAuMDk0ODUzNTcxNDI4NTcxNDEgMi40MDg1Mjg1NzE0Mjg1NzE2IC0xLjE2MTY0Mjg1NzE0Mjg1NyAyLjQ5NjEzOTI4NTcxNDI4NTQgLTIuNTA0MjE3ODU3MTQyODU3M1oiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJtNy4zMTI1IDEzLjkxNDk2MzIxNDI4NTcxNSA0Ljg0Nzc5NzQ5OTk5OTk5OTUgMCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im05LjczNjc0IDYuMjY3ODU3MTQyODU3MTQyIDAgNC42NTE1NTc4NTcxNDI4NTc1IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTExLjk1OTY3MDM1NzE0Mjg1NyA4LjkwODkyMzIxNDI4NTcxMmMtMC40NDQ2MTM5Mjg1NzE0Mjg1NiAwLjg4OTIxMzkyODU3MTQyODYgLTEuMzMzODQxNzg1NzE0Mjg1NyAxLjc3ODQ0MTc4NTcxNDI4NTYgLTIuMjIzMDI3ODU3MTQyODU3MiAyLjIyMzA1NTcxNDI4NTcxNCAtMC44ODkyNTU3MTQyODU3MTQzIC0wLjQ0NDYxMzkyODU3MTQyODU2IC0xLjc3ODQ4MzU3MTQyODU3MTQgLTEuMzMzODQxNzg1NzE0Mjg1NyAtMi4yMjMwODM1NzE0Mjg1NzE1IC0yLjIyMzA1NTcxNDI4NTcxNCIgLz4KPC9zdmc+" class="text-[#8c8c73]" /> <span class="message-action-button-text">Markdown</span></a> <a href="/users/sign_up?redirect_to=https%3A%2F%2Fwww.emergentmind.com%2Farticles%2Freasoning-tokens" class="next-step-button" data-x-tooltip="{ content: &#39;Sign up to report an issue&#39; }"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjg1NSAtMC44NTUgMjQgMjQiIHN0cm9rZS13aWR0aD0iMi4wNTIiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMjAiIGNsYXNzPSJ0ZXh0LVsjOGM4YzczXSI+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMy4yMDA1NTc0MTQyODU3MTQgMTMuNzc0OTY1MjU3MTQyODU2YzIuMzAzMTMwMTcxNDI4NTcxMiAwLjE3ODUxMTA1NzE0Mjg1NzE0IDUuNDY3ODAwNjg1NzE0Mjg2IDAuNTM0MzIzMTQyODU3MTQyOSA3Ljk5NjY4MDc5Mjg1NzE0MyAwLjUzNDMyMzE0Mjg1NzE0MjkgMi40NDkyNzI5NjQyODU3MTQ1IDAgNC44MDk1MjkyMjE0Mjg1NzEgLTAuMjM0MDkyNzY0Mjg1NzE0MjcgNi43MTg2Njc3MjE0Mjg1NzIgLTAuNDE3Nzk0MjA3MTQyODU3MSAwLjc2NDA2OTM1NzE0Mjg1NzEgLTAuMDczNTI1MTU3MTQyODU3MTQgMS4zNTk2ODk5OTk5OTk5OTk4IC0wLjY4NDM1MDc2NDI4NTcxNDMgMS4xNDk2ODYzNTcxNDI4NTcgLTEuNDIyNjkxMDkyODU3MTQyOCAtMC42MDcwODQwNzE0Mjg1NzEzIC0yLjEzMzgyMTcgLTIuNTM2NzYxMjE0Mjg1NzE0IC01LjAxMTM0OTI0OTk5OTk5OSAtMi41MzY3NjEyMTQyODU3MTQgLTUuMDExMzQ5MjQ5OTk5OTk5czEuOTE5NDg3NDI4NTcxNDI4NSAtMi43MzcwODQ2Mjg1NzE0Mjg1IDIuNTMxOTg0Nzg1NzE0Mjg1NiAtNC44MjE5MDAxNzE0Mjg1NzFjMC4yMTYyMTMgLTAuNzM2NTI1Mjg1NzE0Mjg1NyAtMC4zODA4NDA1NzE0Mjg1NzE0IC0xLjM0ODE3MjQzODU3MTQyODcgLTEuMTQ0OTA5OTI4NTcxNDI4NCAtMS40MjE2OTI4MTkyODU3MTQzQzE2LjAwNjc2NzQyODU3MTQyNSAxLjAzMDE2NTc4NSAxMy42NDY1MTExNzE0Mjg1NzMgMC43OTYwNzE0Mjg1NzE0Mjg1IDExLjE5NzIzODIwNzE0Mjg1NiAwLjc5NjA3MTQyODU3MTQyODUgOS4xNjQzMjY1MjE0Mjg1NyAwLjc5NjA3MTQyODU3MTQyODUgNi43ODk1NjU4NDI4NTcxNDMgMS4wMjU5OTkxNDcxNDI4NTcxIDQuODk1OTY2NjU3MTQyODU3IDEuMjA4OTIzNjI0Mjg1NzE0MmMtMC43ODY2NDU5NDI4NTcxNDI4IDAuMDc1OTg5Nzk0Mjg1NzE0MjggLTEuNDExNDAyOCAwLjcwNTk3ODQzMjg1NzE0MjggLTEuNDU3ODEzNzY0Mjg1NzE0MyAxLjQ5NDkxNzA2MTQyODU3MTQgLTAuMjE3NTk4MTY0Mjg1NzE0MyAzLjY5OTEwNTEwNzE0Mjg1NyAtMC4yOTY3OTEzNDk5OTk5OTk5NSA3LjM4MzA1MzAxNDI4NTcxMyAtMC4yMzc1OTU0Nzg1NzE0Mjg1NyAxMS4wNzExMjQ1NzE0Mjg1NzFabTAgMGMwLjA0MTIyMDU3ODU3MTQyODU3IDIuNTY4ODU4ODE0Mjg1NzE0IDAuMTQ5NTk3NzQyODU3MTQyODYgNS4xMzk2OTE4ODU3MTQyODUgMC4zMjUwOTk2NSA3LjcxODk2MzMxNDI4NTcxNCIgLz4KPC9zdmc+" class="text-[#8c8c73]" /> <span class="message-action-button-text">Report Issue</span></a> <a href="/assistant/pricing?utm_source=chat-button" class="next-step-button chat-with-paper" data-x-tooltip="{ content: &#39;Upgrade to chat&#39; }" data-turbo="false"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjk2NSAtMC45NjUgMjcgMjciIHN0cm9rZS13aWR0aD0iMi4wMjUiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMjAiIGNsYXNzPSJ0ZXh0LVsjOGM4YzczXSAtc2NhbGUteC0xMDAiPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEyLjkzNTM0OTk5Mjg1NzE0MyAyMy4zOTAxMzA5Mjg1NzE0MjdjNy4xOTMxNzM5MzU3MTQyODYgMCAxMS4yMzkyOTI4NjQyODU3MTYgLTQuMDQ5MTYzMTQyODU3MTQzIDExLjIzOTI5Mjg2NDI4NTcxNiAtMTEuMjQ3NDIyNzA3MTQyODU3QzI0LjE3NDY0Mjg1NzE0Mjg1NyA0Ljk0NDM5NDkzNTcxNDI4NiAyMC4xMjg1MjM5Mjg1NzE0MyAwLjg5NTM1NzE0Mjg1NzE0MjkgMTIuOTM1MzQ5OTkyODU3MTQzIDAuODk1MzU3MTQyODU3MTQyOSA1Ljc0MjIxMTg3MTQyODU3MSAwLjg5NTM1NzE0Mjg1NzE0MjkgMS42OTYwNjI1MDA3MTQyODU1IDQuOTQ0Mzk0OTM1NzE0Mjg2IDEuNjk2MDYyNTAwNzE0Mjg1NSAxMi4xNDI3MDgyMjE0Mjg1N2MwIDIuMTk3NTI4NzU3MTQyODU3IDAuMzc3MTAxMTQ5Mjg1NzE0MjUgNC4xMDE1NzczNSAxLjEwNTcwNjk3Nzg1NzE0MyA1LjY4NjQ4NDg0Mjg1NzE0MkwwLjk1MzU5NjU0MzU3MTQyODUgMjIuOTE1NDEyNTcxNDI4NTdjLTAuMjY3NzYwMTM1IDAuNzM2ODc4OTI4NTcxNDI4NiAwLjQzMzA5MzIwMzU3MTQyODU1IDEuNDU3MjgzMjg1NzE0Mjg1NyAxLjE3NjQwNDM3Nzg1NzE0MjcgMS4yMDk0NDg0Mjg1NzE0Mjg2bDUuMjkyMDYyMTE0Mjg1NzE1IC0xLjc2NTI4NjE0Mjg1NzE0M2MxLjU0OTUyMjk3ODU3MTQyODYgMC42NzkzOTcgMy4zOTQ5NDM1ODU3MTQyODYgMS4wMzA1NTYwNzE0Mjg1NzE1IDUuNTEzMjg2OTU3MTQyODU3IDEuMDMwNTU2MDcxNDI4NTcxNVoiIC8+Cjwvc3ZnPg==" class="text-[#8c8c73] -scale-x-100" /> <span class="message-action-button-text">Upgrade to Chat</span></a>

</div>

</div>

<div id="references" x-data="{ expanded: true }">

<div class="flex items-center cursor-pointer mt-4 space-x-2" @click.prevent="expanded = !expanded">

<div>

<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0idy01LjUgaC01LjUgdHJhbnNsYXRlLXktMC41IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjc1IC0wLjc1IDM0IDM0IiBpZD0iRGVmaW5pdGlvbi1TZWFyY2gtQm9vay0tU3RyZWFtbGluZS1GbGV4IiBoZWlnaHQ9IjM0IiB3aWR0aD0iMzQiPjxkZXNjPkRlZmluaXRpb24gU2VhcmNoIEJvb2sgU3RyZWFtbGluZSBJY29uOiBodHRwczovL3N0cmVhbWxpbmVocS5jb208L2Rlc2M+PGcgaWQ9ImRlZmluaXRpb24tc2VhcmNoLWJvb2siPjxwYXRoIGlkPSJVbmlvbiIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEyLjI1MDI0ODIxNDI4NTcxMiAyNS4xODFjLTIuMjQxNDU1MzU3MTQyODU3IC0xLjQ1OTAxNzg1NzE0Mjg1NyAtNS42ODY4MjY3ODU3MTQyODYgLTMuMTc1NjkxMDcxNDI4NTcxIC04LjQzMDA4MjE0Mjg1NzE0MiAtMy41MTE4MzM5Mjg1NzE0Mjg0IC0wLjk1MjIyNjc4NTcxNDI4NTcgLTAuMDk1MjAxNzg1NzE0Mjg1NyAtMS42MDc5NzY5NjQyODU3MTQyIC0wLjk2MjMwMTc4NTcxNDI4NTYgLTEuNzgxMTAyMTQyODU3MTQyNyAtMS44MDgwMjE0Mjg1NzE0MjgyIC0xLjE2MzgwNjQyODU3MTQyODUgLTUuNjg1MTMyMTQyODU3MTQyIC0xLjE3ODQzNjA3MTQyODU3MTMgLTExLjIwMTQwMzU3MTQyODU3IDAgLTE2Ljg4NjUzNTcxNDI4NTcxNCAwLjIzNDQ0ODAzNTcxNDI4NTY5IC0xLjEzMTEwOTEwNzE0Mjg1NyAxLjA5NDcyNTM1NzE0Mjg1NyAtMS45NDE3NjM1NzE0Mjg1NzEzIDIuMjgxMzkzMjE0Mjg1NzE0IC0xLjc4OTkzNzQ5OTk5OTk5OTcgNC4xMzExNDQ2NDI4NTcxNDMgMC42MTk0MzYwNzE0Mjg1NzE0IDcuOTEwMzE0Mjg1NzE0Mjg1IDMuMDU5ODA1MzU3MTQyODU3IDEwLjcyNjYwMTc4NTcxNDI4MyA1Ljg1OTcyNjc4NTcxNDI4NUMxNy44ODM4Njc4NTcxNDI4NTcgNC4yNDQ0NzY3ODU3MTQyODUgMjEuNjkwNTkyODU3MTQyODU3IDEuODA0MTA3NDk5OTk5OTk5OCAyNS44NTE4OTI4NTcxNDI4NTQgMS4xODQ2NzE0Mjg1NzE0Mjg0YzEuMTk1MzAzNTcxNDI4NTcxNCAtMC4xNTE4MjYwNzE0Mjg1NzE0IDIuMDYxODkyODU3MTQyODU3IDAuNjU4ODI4MzkyODU3MTQyOSAyLjI5Nzk4MjE0Mjg1NzE0MjggMS43ODk5Mzc0OTk5OTk5OTk3IDAuNzMzODAzNTcxNDI4NTcxMyAzLjUxNDU0OTk5OTk5OTk5OTQgMS4wMDgxOTY0Mjg1NzE0Mjg0IDYuOTY0NTY0Mjg1NzE0Mjg0IDAuODM0MDg5Mjg1NzE0Mjg1NiAxMC40Mjk4NTM1NzE0Mjg1NzIiIHN0cm9rZS13aWR0aD0iMS41IiAvPjxwYXRoIGlkPSJWZWN0b3IiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0zMS4zMzkyODU3MTQyODU3MSAzMS4zMzkyODU3MTQyODU3MSAtMi44MjkzNTcxNDI4NTcxNDMgLTIuODI5MzU3MTQyODU3MTQzIiBzdHJva2Utd2lkdGg9IjEuNSIgLz48cGF0aCBpZD0iVmVjdG9yXzIiIHN0cm9rZT0iY3VycmVudENvbG9yIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0yMy43OTU4MDM1NzE0Mjg1NyAzMC4xNzg1NzE0Mjg1NzE0MjNjNC4wODU3MTQyODU3MTQyODUgMCA2LjM4MzkyODU3MTQyODU3MSAtMi4yOTgyMTQyODU3MTQyODUzIDYuMzgzOTI4NTcxNDI4NTcxIC02LjM4MzkyODU3MTQyODU3MSAwIC00LjA4NTY0NDY0Mjg1NzE0MyAtMi4yOTgyMTQyODU3MTQyODUzIC02LjM4Mzg1ODkyODU3MTQyOCAtNi4zODM5Mjg1NzE0Mjg1NzEgLTYuMzgzODU4OTI4NTcxNDI4IC00LjA4NTczNzUgMCAtNi4zODM5NTE3ODU3MTQyODUgMi4yOTgyMTQyODU3MTQyODUzIC02LjM4Mzk1MTc4NTcxNDI4NSA2LjM4Mzg1ODkyODU3MTQyOCAwIDQuMDg1NzE0Mjg1NzE0Mjg1IDIuMjk4MjE0Mjg1NzE0Mjg1MyA2LjM4MzkyODU3MTQyODU3MSA2LjM4Mzk1MTc4NTcxNDI4NSA2LjM4MzkyODU3MTQyODU3MVoiIHN0cm9rZS13aWR0aD0iMS41IiAvPjxwYXRoIGlkPSJWZWN0b3JfMyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0ibTE1LjA0ODE5NjQyODU3MTQyOCAxNi4yNSAwIC05LjIxMzE2OTY0Mjg1NzE0MiIgc3Ryb2tlLXdpZHRoPSIxLjUiIC8+PC9nPjwvc3ZnPg==" id="Definition-Search-Book--Streamline-Flex" class="w-5.5 h-5.5 translate-y-0.5" />

</div>

<span class="select-none">References (19)</span> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0idy00IGgtNCIgOmNsYXNzPSJleHBhbmRlZCAmYW1wOyZhbXA7ICYjMzk7cm90YXRlLTE4MCYjMzk7IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCA1MTIgNTEyIj48IS0tIUZvbnQgQXdlc29tZSBQcm8gNi42LjAgYnkgQGZvbnRhd2Vzb21lIC0gaHR0cHM6Ly9mb250YXdlc29tZS5jb20gTGljZW5zZSAtIGh0dHBzOi8vZm9udGF3ZXNvbWUuY29tL2xpY2Vuc2UgKENvbW1lcmNpYWwgTGljZW5zZSkgQ29weXJpZ2h0IDIwMjQgRm9udGljb25zLCBJbmMuLS0+PHBhdGggZD0iTTIzOSA0MDFjOS40IDkuNCAyNC42IDkuNCAzMy45IDBMNDY1IDIwOWM5LjQtOS40IDkuNC0yNC42IDAtMzMuOXMtMjQuNi05LjQtMzMuOSAwbC0xNzUgMTc1TDgxIDE3NWMtOS40LTkuNC0yNC42LTkuNC0zMy45IDBzLTkuNCAyNC42IDAgMzMuOUwyMzkgNDAxeiIgLz48L3N2Zz4=" class="w-4 h-4" />

</div>

<div x-show="expanded" x-cloak="">

<div class="chat-bubble-list">

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

1\.

</div>

<div>

<a href="/papers/2602.06266" class="rich-text-link-headline" data-turbo="false" target="_blank">Is my model "mind blurting"? Interpreting the dynamics of reasoning tokens with Recurrence Quantification Analysis (RQA)</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2026)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

2\.

</div>

<div>

<a href="/papers/2503.19326" class="rich-text-link-headline" data-turbo="false" target="_blank">Process or Result? Manipulated Ending Tokens Can Mislead Reasoning LLMs to Ignore the Correct Reasoning Steps</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

3\.

</div>

<div>

<a href="/papers/2505.17827" class="rich-text-link-headline" data-turbo="false" target="_blank">Not All Tokens Are What You Need In Thinking</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

4\.

</div>

<div>

<a href="/papers/2512.12777" class="rich-text-link-headline" data-turbo="false" target="_blank">State over Tokens: Characterizing the Role of Reasoning Tokens</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

5\.

</div>

<div>

<a href="/papers/2412.14780" class="rich-text-link-headline" data-turbo="false" target="_blank">Disentangling Reasoning Tokens and Boilerplate Tokens For Language Model Fine-tuning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2024)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

6\.

</div>

<div>

<a href="/papers/2603.25077" class="rich-text-link-headline" data-turbo="false" target="_blank">Bridging Perception and Reasoning: Token Reweighting for RLVR in Multimodal LLMs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2026)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

7\.

</div>

<div>

<a href="/papers/2506.02867" class="rich-text-link-headline" data-turbo="false" target="_blank">Demystifying Reasoning Dynamics with Mutual Information: Thinking Tokens are Information Peaks in LLM Reasoning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

8\.

</div>

<div>

<a href="/papers/2601.03066" class="rich-text-link-headline" data-turbo="false" target="_blank">Do LLMs Encode Functional Importance of Reasoning Tokens?</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2026)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

9\.

</div>

<div>

<a href="/papers/2507.08806" class="rich-text-link-headline" data-turbo="false" target="_blank">Think Clearly: Improving Reasoning via Redundant Token Pruning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

10\.

</div>

<div>

<a href="/papers/2506.08343" class="rich-text-link-headline" data-turbo="false" target="_blank">Wait, We Don't Need to "Wait"! Removing Thinking Tokens Improves Reasoning Efficiency</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

11\.

</div>

<div>

<a href="/papers/2310.05707" class="rich-text-link-headline" data-turbo="false" target="_blank">Guiding Language Model Reasoning with Planning Tokens</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2023)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

12\.

</div>

<div>

<a href="/papers/2502.13389" class="rich-text-link-headline" data-turbo="false" target="_blank">Reasoning with Reinforced Functional Token Tuning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

13\.

</div>

<div>

<a href="/papers/2502.03275" class="rich-text-link-headline" data-turbo="false" target="_blank">Token Assorted: Mixing Latent and Text Tokens for Improved Language Model Reasoning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

14\.

</div>

<div>

<a href="/papers/2602.03769" class="rich-text-link-headline" data-turbo="false" target="_blank">Reasoning with Latent Tokens in Diffusion Language Models</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2026)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

15\.

</div>

<div>

<a href="/papers/2509.21482" class="rich-text-link-headline" data-turbo="false" target="_blank">Learning to Reason with Mixture of Tokens</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

16\.

</div>

<div>

<a href="/papers/2508.15827" class="rich-text-link-headline" data-turbo="false" target="_blank">Mini-Omni-Reasoner: Token-Level Thinking-in-Speaking in Large Speech Models</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

17\.

</div>

<div>

<a href="/papers/2505.13778" class="rich-text-link-headline" data-turbo="false" target="_blank">CoIn: Counting the Invisible Reasoning Tokens in Commercial Opaque LLM APIs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

18\.

</div>

<div>

<a href="/papers/2508.00912" class="rich-text-link-headline" data-turbo="false" target="_blank">Predictive Auditing of Hidden Tokens in LLM APIs via Reasoning Length Estimation</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2025)</span>

</div>

</div>

</div>

<div class="flex items-top justify-between space-x-4">

<div class="flex flex-row space-x-2">

<div>

19\.

</div>

<div>

<a href="/papers/2602.02909" class="rich-text-link-headline" data-turbo="false" target="_blank">Reasoning about Reasoning: BAPO Bounds on Chain-of-Thought Token Complexity in LLMs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" /> <span class="text-sm text-gray-500">(2026)</span>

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

<div class="block lg:hidden">

<div class="flex justify-center">

<div controller="carbon-ad" carbon-ad-format-value="responsive" carbon-ad-src-value="//cdn.carbonads.com/carbon.js?serve=CWBDV2JL&amp;placement=wwwemergentmindcom&amp;format=responsive">

</div>

</div>

</div>

<div>

<div id="whiteboard" class="mb-6 w-full max-w-[var(--chat-bubble-container-width)] mx-auto chat-bubble-wrapper mt-6 ai-message">

<div class="chat-bubble-container relative">

<div class="mr-1.6 hidden md:flex justify-center grow-0" style="width: 24px; margin-left: 0px">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjUiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gLXRyYW5zbGF0ZS15LTAuNiB0cmFuc2xhdGUteC0wLjUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgZmlsbD0ibm9uZSIgdmlld2JveD0iLTAuNzE1IC0wLjcxNSAyMCAyMCIgc3Ryb2tlLXdpZHRoPSIwLjgiIHN0cm9rZT0iY3VycmVudENvbG9yIj4KPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNNi42MjI2OTg2ODU3MTQyODcgNC41Nzk5MTkxMDAwMDAwMDFjLTAuOTQ5NjQzMjcxNDI4NTcxNSAwLjAzMTkyNzEzNTcxNDI4NTcxNiAtMS44ODM1OTQ4OTI4NTcxNDMgMC4xMjIzMjMyNDI4NTcxNDI4NiAtMi43OTc5NTUxNjQyODU3MTQzIDAuMjI0MjMyNzVDMi4yODgxMjkwNzg1NzE0MjkgNC45NzU0MzM1NzE0Mjg1NzIgMS4wNTE2NDgyODE0Mjg1NzE1IDYuMjExOTMwMjg1NzE0Mjg3IDAuODg3MTY4NDg1NzE0Mjg1NyA3Ljc0OTI3NDI2NDI4NTcxNCAwLjc2NTc0NzIxNDI4NTcxNDQgOC44ODQxNzk4MTQyODU3MTYgMC42NjMyMTQyODU3MTQyODU4IDEwLjA0OTM0MTIgMC42NjMyMTQyODU3MTQyODU4IDExLjIzNzIxMTA0Mjg1NzE0NGMwIDEuMTg3ODgzMTA3MTQyODU3IDAuMTAyNTMyOTI4NTcxNDI4NTcgMi4zNTI5NzgxNzE0Mjg1NzE2IDAuMjIzOTU0MiAzLjQ4ODAwMzEwMDAwMDAwMDIgMC4xNjQ0Nzk3OTU3MTQyODU3MyAxLjUzNzMzMDcxNDI4NTcxNDQgMS40MDA5NjA1OTI4NTcxNDMgMi43NzM4Mjc0Mjg1NzE0MjkgMi45Mzc1NzUwMzU3MTQyODU2IDIuOTQ1MDY5MzU3MTQyODU3MiAxLjE0MTM1MTk5Mjg1NzE0MyAwLjEyNzIwNDUgMi4zMTMyMjUxMDcxNDI4NTczIDAuMjM2NTAyMjE0Mjg1NzE0MjcgMy41MDgwMTg5MDcxNDI4NTcgMC4yMzY1MDIyMTQyODU3MTQyN3MyLjM2NjY2NjkxNDI4NTcxNDYgLTAuMTA5Mjk3NzE0Mjg1NzE0MjkgMy41MDgwMDU2NDI4NTcxNDMgLTAuMjM2NTAyMjE0Mjg1NzE0MjdjMS41MzY2MTQ0NDI4NTcxNDMgLTAuMTcxMjQxOTI4NTcxNDI4NTYgMi43NzMxNjQyMTQyODU3MTQ1IC0xLjQwNzczODY0Mjg1NzE0MjggMi45Mzc2NDEzNTcxNDI4NTc3IC0yLjk0NTA2OTM1NzE0Mjg1NzIgMC4wOTg5NTE1NzE0Mjg1NzE0MyAtMC45MjU4NDcxNDI4NTcxNDI5IDAuMTg1NDM0NzE0Mjg1NzE0MyAtMS44NzE4OTU3OTI4NTcxNDMgMC4yMTM5NTI5Mjg1NzE0Mjg1OSAtMi44MzM5Mjc5MDcxNDI4NTc0IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEzLjc1MDQyMTc4NTcxNDI4OCAxNC44NDA0ODA3ODU3MTQyODZjLTAuNzU2ODczNDA3MTQyODU3MSAtMC44NDA1NTc3ODU3MTQyODU5IC0xLjU3NDg0MjExNDI4NTcxNDMgLTEuNjIwOTQ4NzcxNDI4NTcxNSAtMi4zOTcwODE5MjE0Mjg1NzE3IC0yLjI0MTM0NTk0Mjg1NzE0MyAtMC43NTc1MjMzNTcxNDI4NTcyIC0wLjU3MTU4NDYwMDAwMDAwMDEgLTEuNzg2MTAyMzkyODU3MTQzIC0wLjUyMjAyOTIyODU3MTQyODYgLTIuNTkxODY3OTU3MTQyODU3NiAtMC4wMjA3NTg2MDcxNDI4NTcxNDUgLTAuNTYwNjQxNTY0Mjg1NzE0MyAwLjM0ODc3MTEyODU3MTQyODYgLTEuMDExNTIxMTY0Mjg1NzE0MyAwLjY0ODY3NjYyODU3MTQyODYgLTEuNDQ5OTE5MDcxNDI4NTcxNSAxLjAzOTQwMjY5Mjg1NzE0MyIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0wLjY4NjUzMDI0NzE0Mjg1NzIgMTIuMTkzNzc4MjcxNDI4NTcyYzAuNTQ2NjQ2NDE2NDI4NTcxNSAtMC41NDM5Mjg1NjQyODU3MTQzIDEuMTA1OTUyMjY3MTQyODU3MiAtMS4wMDQzMzE5MjE0Mjg1NzE1IDEuODE4NjE1ODEgLTEuNDM3MjI1MTUwMDAwMDAwMiAwLjcwNDczMTUwMDAwMDAwMDEgLTAuNDI4MDkxNTU3MTQyODU3MiAxLjU5ODMzMzE2NDI4NTcxNDQgLTAuNDA0NzcyOTQyODU3MTQyOSAyLjIyOTY2MDEwNzE0Mjg1NzIgMC4xMjU2MzkzMTQyODU3MTQzIDEuMzgxOTI2MzQyODU3MTQzIDEuMTYxMDIyOTI4NTcxNDI4NiAyLjc2MzQ2ODAyMTQyODU3MiAzLjA0NzAzMTkyMTQyODU3MTcgMy44NTgyMjI1Nzg1NzE0Mjg2IDQuNDk5MjA1OTIxNDI4NTcyIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEyLjI3NDY5MDQxNDI4NTcxNSAzLjMzMjY5MTU3ODU3MTQyODZDMTMuMjAxMjE0MDM1NzE0Mjg3IDIuNDA2MTY3OTU3MTQyODU3NCAxMy4zNzU0NDA0Mjg1NzE0MyAwLjY2MzIxNDI4NTcxNDI4NTggMTMuNzYxNjk2NDI4NTcxNDMgMC42NjMyMTQyODU3MTQyODU4YzAuMzg2Mzg4NjQyODU3MTQyODYgMCAwLjU2MDY4MTM1NzE0Mjg1NzIgMS43NDI5NTM2NzE0Mjg1NzE0IDEuNDg3MTkxNzE0Mjg1NzE0MyAyLjY2OTQ3NzI5Mjg1NzE0M1MxNy45MDY3ODU3MTQyODU3MTQgNC4zNTczNDQzODU3MTQyODYgMTcuOTA2Nzg1NzE0Mjg1NzE0IDQuODA4MzAzNTcxNDI4NTcycy0xLjczMTM4NzIxNDI4NTcxNDMgMC41NDkwODgzNzE0Mjg1NzE1IC0yLjY1Nzg5NzU3MTQyODU3MTcgMS40NzU2MTE5OTI4NTcxNDNTMTQuMTQ4MDg1MDcxNDI4NTcyIDguOTUzMzkyODU3MTQyODU3IDEzLjc2MTY5NjQyODU3MTQzIDguOTUzMzkyODU3MTQyODU3Yy0wLjM4NjI1NjAwMDAwMDAwMDA0IDAgLTAuNTYwNDgyMzkyODU3MTQyOSAtMS43NDI5NTM2NzE0Mjg1NzE0IC0xLjQ4NzAwNjAxNDI4NTcxNDIgLTIuNjY5NDc3MjkyODU3MTQzUzkuNjE2NzI2NTIxNDI4NTczIDUuMjU5MjYyNzU3MTQyODU3IDkuNjE2NzI2NTIxNDI4NTczIDQuODA4MzAzNTcxNDI4NTcyczEuNzMxNDQwMjcxNDI4NTcxNSAtMC41NDkwODgzNzE0Mjg1NzE1IDIuNjU3OTYzODkyODU3MTQzIC0xLjQ3NTYxMTk5Mjg1NzE0MyIgLz4KPC9zdmc+" class="text-[var(--color-chat-bubble-icon-color)] -translate-y-0.6 translate-x-0.5" />

</div>

<div class="w-full min-w-0">

### Whiteboard

<div class="-mt-0.5 rich-text font-charter overflow-hidden">

<div id="whiteboard-reasoning-tokens">

No one has generated a whiteboard explanation for this topic yet.

<div class="next-steps-container">

<a href="#" class="next-step-button url-on-load" data-x-tooltip="{ content: &#39;Sign up to generate a whiteboard&#39; }" data-url="/users/sign_up?redirect_to=https%3A%2F%2Fwww.emergentmind.com%2Farticles%2Freasoning-tokens"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjk2NSAtMC45NjUgMjcgMjciIHN0cm9rZS13aWR0aD0iMS4zNSIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIyMCIgY2xhc3M9InRleHQtWyM4YzhjNzNdIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik00LjYzMzEzMjk3ODU3MTQyOCA0LjY0NzQ5NDUwNzE0Mjg1NzVDNS43ODAwNDk2NjQyODU3MTQgMy41MDA1Nzc4MjE0Mjg1NzEgNS45OTU3NDEyIDEuMzQzMDM1NzE0Mjg1NzE0MyA2LjQ3MzkzMzU0Mjg1NzE0MiAxLjM0MzAzNTcxNDI4NTcxNDNzMC42OTM5MDE3ODU3MTQyODU3IDIuMTU3NTQyMTA3MTQyODU3IDEuODQwODAwNTY0Mjg1NzE0NCAzLjMwNDQ1ODc5Mjg1NzE0MjVjMS4xNDY5MTY2ODU3MTQyODU4IDEuMTQ2OTE2Njg1NzE0Mjg1OCAzLjI5MDIwNDcwNzE0Mjg1NyAxLjI2ODM5ODc0Mjg1NzE0MjggMy4yOTAyMDQ3MDcxNDI4NTcgMS44MjY2MTgxMDcxNDI4NTY5IDAgMC41NTgyMzcyNzE0Mjg1NzE1IC0yLjE0MzI4ODAyMTQyODU3MTQgMC42Nzk3MDE0MjE0Mjg1NzE1IC0zLjI5MDIwNDcwNzE0Mjg1NyAxLjgyNjYxODEwNzE0Mjg1NjkgLTEuMTQ2ODk4Nzc4NTcxNDI4NiAxLjE0NjkxNjY4NTcxNDI4NTggLTEuMzYyNjA4MjIxNDI4NTcxNSAzLjMwNDQ1ODc5Mjg1NzE0MjUgLTEuODQwODAwNTY0Mjg1NzE0NCAzLjMwNDQ1ODc5Mjg1NzE0MjVzLTAuNjkzODgzODc4NTcxNDI4NSAtMi4xNTc1NDIxMDcxNDI4NTcgLTEuODQwODAwNTY0Mjg1NzE0NCAtMy4zMDQ0NTg3OTI4NTcxNDI1UzEuMzQyOTI2NDgwNzE0Mjg1OCA3LjAzMjM0OTg4NTcxNDI4NiAxLjM0MjkyNjQ4MDcxNDI4NTggNi40NzQxMTI2MTQyODU3MTVjMCAtMC41NTgyMTkzNjQyODU3MTQzIDIuMTQzMjg5ODEyMTQyODU3IC0wLjY3OTcwMTQyMTQyODU3MTUgMy4yOTAyMDY0OTc4NTcxNDMgLTEuODI2NjE4MTA3MTQyODU2OSIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xMy42OTM0MTMwNzE0Mjg1NzEgMTMuNzEzOTM0NjU3MTQyODU4YzEuNjUwNTcyOTg1NzE0Mjg1NyAtMS42NTA1NTUwNzg1NzE0Mjg3IDEuOTYwOTkzMzA3MTQyODU3IC00Ljc1NTU0NjIwNzE0Mjg1NyAyLjY0OTE2NDgwNzE0Mjg1NzMgLTQuNzU1NTQ2MjA3MTQyODU3IDAuNjg4MTg5NDA3MTQyODU3MSAwIDAuOTk4NjA5NzI4NTcxNDI4NiAzLjEwNDk5MTEyODU3MTQyODcgMi42NDkyMDA2MjE0Mjg1NzEzIDQuNzU1NTQ2MjA3MTQyODU3IDEuNjUwNTAxMzU3MTQyODU3IDEuNjUwNTcyOTg1NzE0Mjg1NyA0LjczNTAwNjcxNDI4NTcxNCAxLjgyNTM4MjUxNDI4NTcxNDMgNC43MzUwMDY3MTQyODU3MTQgMi42Mjg3NTA2NjQyODU3MTRzLTMuMDg0NTA1MzU3MTQyODU3IDAuOTc4MTc3Njc4NTcxNDI4NiAtNC43MzUwMDY3MTQyODU3MTQgMi42Mjg2NzkwMzU3MTQyODU3Yy0xLjY1MDU5MDg5Mjg1NzE0MjcgMS42NTA2ODA0Mjg1NzE0Mjg1IC0xLjk2MTAxMTIxNDI4NTcxNDEgNC43NTU1OTk5Mjg1NzE0MjkgLTIuNjQ5MjAwNjIxNDI4NTcxMyA0Ljc1NTU5OTkyODU3MTQyOSAtMC42ODgxNzE0OTk5OTk5OTk5IDAgLTAuOTk4NTkxODIxNDI4NTcxNCAtMy4xMDQ5MTk1IC0yLjY0OTE2NDgwNzE0Mjg1NzMgLTQuNzU1NTk5OTI4NTcxNDI5IC0xLjY1MDU1NTA3ODU3MTQyODcgLTEuNjUwNTAxMzU3MTQyODU3IC00LjczNTAyNDYyMTQyODU3MiAtMS44MjUzMTA4ODU3MTQyODU3IC00LjczNTAyNDYyMTQyODU3MiAtMi42Mjg2NzkwMzU3MTQyODU3UzEyLjA0Mjg1Nzk5Mjg1NzE0NCAxNS4zNjQ1MDc2NDI4NTcxNDMgMTMuNjkzNDEzMDcxNDI4NTcxIDEzLjcxMzkzNDY1NzE0Mjg1OCIgLz4KPC9zdmc+" class="text-[#8c8c73]" /> <span class="message-action-button-text">Sign Up to Generate</span></a>

</div>

</div>

</div>

</div>

</div>

</div>

</div>

<div>

<div id="follow-topic" class="mb-6 w-full max-w-[var(--chat-bubble-container-width)] mx-auto chat-bubble-wrapper mt-6 ai-message">

<div class="chat-bubble-container relative">

<div class="mr-1.6 hidden md:flex justify-center grow-0" style="width: 24px; margin-left: 0px">

<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMC45MDkiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMjIiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXktMC4xIHRyYW5zbGF0ZS14LTAuNSI+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNOC41NTk1NzYyMTQyODU3MTQgMTMuNTcxNjE5MjE0Mjg1NzE1Yy0wLjA4OTY3OTgzNTcxNDI4NTczIDAuMDAwOTI4NTAwMDAwMDAwMDAwMSAtMC4xNzk0OTIzMTQyODU3MTQzIDAuMDAxMzI2NDI4NTcxNDI4NTcxNSAtMC4yNjkzOTc2NDI4NTcxNDI5IDAuMDAxMzI2NDI4NTcxNDI4NTcxNSAtMS4zNTgyMDk4IDAgLTIuNjkwNzkzIC0wLjA5OTA4NDIxNDI4NTcxNDI5IC0zLjk4Nzk4NzA4NTcxNDI4NiAtMC4yMTY4NzEwNzE0Mjg1NzE0NSAtMC44NTg0NTEzMDcxNDI4NTcyIC0wLjA4MTk3MzI4NTcxNDI4NTcyIC0xLjY1ODc2NTI1IC0wLjQwNzc0NDE0Mjg1NzE0MjkgLTIuMjcwNDA3OTkyODU3MTQzMiAtMC45MjQwOTYyNTcxNDI4NTcxIC0wLjYxMTY1NjAwNzE0Mjg1NzIgLTAuNTE2MzM4ODUgLTAuOTk4NTcxMjQyMTQyODU3MiAtMS4xOTI4MTc0MjE0Mjg1NzE2IC0xLjA5NzY1OTQzNTcxNDI4NTcgLTEuOTE5MTQzMTc4NTcxNDI4NkMwLjc4NzY4NjM0Mjg1NzE0MyA5LjQwODc5NTU3ODU3MTQyOSAwLjY2MzIxNDI4NTcxNDI4NTggOC4yNzQ4MDUyNjQyODU3MTQgMC42NjMyMTQyODU3MTQyODU4IDcuMTE4MDkzMjI4NTcxNDI5YzAgLTEuMTU2NzI1MyAwLjEyNDQ3MjA1NzE0Mjg1NzE1IC0yLjI4OTY4MTAwMDAwMDAwMDMgMC4yNzA5MDk3NzE0Mjg1NzE1IC0zLjM5NDc1NTE3MTQyODU3MTcgMC4wOTkwODgxOTM1NzE0Mjg1OSAtMC43MjYzMTI0OTI4NTcxNDI5IDAuNDg2MDAzNDI4NTcxNDI4NiAtMS40MDI4MDQzMjg1NzE0Mjg3IDEuMDk3NjU5NDM1NzE0Mjg1NyAtMS45MTkxNDMxNzg1NzE0Mjg2QzIuNjQzNDI2MjM1NzE0Mjg2IDEuMjg3ODUwNzIyODU3MTQzIDMuNDQzNzQwMTc4NTcxNDI5IDAuOTYyMTE0MzUyODU3MTQzIDQuMzAyMTkxNDg1NzE0Mjg2IDAuODgwMDk3Mjk1MDAwMDAwMSA1LjU5OTM4NTU3MTQyODU3MiAwLjc2MjM2MDg0MjE0Mjg1NzIgNi45MzA3NDg0NTcxNDI4NTggMC42NjMyMTQyODU3MTQyODU4IDguMjkwMTc4NTcxNDI4NTcxIDAuNjYzMjE0Mjg1NzE0Mjg1OGMxLjM1OTQzMDExNDI4NTcxNDQgMCAyLjY5MjAxMzMxNDI4NTcxNDYgMC4wOTkxNDY1NTY0Mjg1NzE0MyAzLjk4Nzk4NzA4NTcxNDI4NiAwLjIxNjg4NDMzNTcxNDI4NTczIDAuODU4NDUxMzA3MTQyODU3MiAwLjA4MjAxNTczMTQyODU3MTQ0IDEuNjU4NzUxOTg1NzE0Mjg1OCAwLjQwNzc1MjEwMTQyODU3MTUgMi4yNzAzNjgyIDAuOTI0MDk2MjU3MTQyODU3MSAwLjYxMTc0ODg1NzE0Mjg1NzIgMC41MTYzMzg4NSAwLjk5ODY2ODA3MTQyODU3MTUgMS4xOTI4MzA2ODU3MTQyODU5IDEuMDk3NzUyMjg1NzE0Mjg1OCAxLjkxOTE0MzE3ODU3MTQyODYgMC4xNDY0Mzc3MTQyODU3MTQyOCAxLjEwNDAzOTU1NzE0Mjg1NzIgMC4yNzA4NTY3MTQyODU3MTQzIDIuMjM4MDQzMTM1NzE0Mjg2IDAuMjcwODU2NzE0Mjg1NzE0MyAzLjM5NDc1NTE3MTQyODU3MTcgMCAwLjUxMzk3NzgwNzE0Mjg1NzEgLTAuMDI0ODA0MjE0Mjg1NzE0MjkgMS4wMjMyNjAwNTcxNDI4NTcyIC0wLjA2NDk5NTAwMDAwMDAwMDAxIDEuNTI3NTAxODc4NTcxNDI4NSIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xLjM1OTc4ODI1IDIuNjAwNjA5MTIxNDI4NTcxNkMyLjk2MDQxNjEzNTcxNDI4NTUgNC4xNDc4ODgwNTAwMDAwMDEgNC42Mjc2MDQyMDcxNDI4NTcgNS41ODA4MTU1NzE0Mjg1NzEgNi40NTk5NzI0Mjg1NzE0MjkgNi44NDM4NDA4NTcxNDI4NThjMS4xMDQwOTI2MTQyODU3MTQ0IDAuNzYxMDUxNjU3MTQyODU3MyAyLjU1NjE4NzAyODU3MTQyODggMC43NjEwMzgzOTI4NTcxNDI5IDMuNjYwMjc5NjQyODU3MTQzIC0wLjAwMDAxMzI2NDI4NTcxNDI4NTcyIDEuODMyMzY4MjIxNDI4NTcxNSAtMS4yNjMwNTE4MTQyODU3MTQzIDMuNDk5NTE2NTAwMDAwMDAwNCAtMi42OTU5NzkzMzU3MTQyODU2IDUuMTAwMjUwNTAwMDAwMDAwNSAtNC4yNDMyNzE1Mjg1NzE0MjgiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMTQuNTkwNzE0Mjg1NzE0Mjg2IDExLjI3NDY0Mjg1NzE0Mjg1OHY2LjYzMjE0Mjg1NzE0Mjg1OE0xMS4yNzQ2NDI4NTcxNDI4NTggMTQuNTkwNzE0Mjg1NzE0Mjg2aDYuNjMyMTQyODU3MTQyODU4IiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] translate-y-0.1 translate-x-0.5" />

</div>

<div class="w-full min-w-0">

### Follow Topic

<div class="-mt-0.5 rich-text font-charter overflow-hidden">

Get notified by email when new papers are published related to **Reasoning Tokens**.

<div class="next-steps-container">

<a href="/users/sign_up?redirect_to=%2Ftopics%2Freasoning-tokens" class="next-step-button" data-turbo="false"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMS4wIiBzdHJva2U9ImN1cnJlbnRDb2xvciIgd2lkdGg9IjIwIiBjbGFzcz0idGV4dC1bIzY3NjE1Ql0iPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTUuNTczMjAxODcxNDI4NTcyIDE2LjcwNTgzNzI4NTcxNDI4NWMwLjMwNTk2NzI3ODU3MTQyODYgMC43Nzc2ODUwNzE0Mjg1NzE2IDEuMDEzNDQ0NDg1NzE0Mjg2IDEuMjAwOTQ4NDI4NTcxNDI4NyAyLjA1MzExMjQ2NDI4NTcxNDQgMS4yMDA5NDg0Mjg1NzE0Mjg3IDEuMDM5NjY3OTc4NTcxNDI4NyAwIDEuNzQ3MTQ1MTg1NzE0Mjg2IC0wLjQyMzI2MzM1NzE0Mjg1NzIgMi4wNTMxMTI0NjQyODU3MTQ0IC0xLjIwMDk0ODQyODU3MTQyODciIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMTQuNTkwNzE0Mjg1NzE0Mjg2IDcuMjk1MzU3MTQyODU3MTQzdi02LjYzMjE0Mjg1NzE0Mjg1OE0xMS4yNzQ2NDI4NTcxNDI4NTggMy45NzkyODU3MTQyODU3MTQ1aDYuNjMyMTQyODU3MTQyODU4IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTguOTk3NDk2NjA3MTQyODU3IDIuMTEwMjY4MjcxNDI4NTcxN0M4LjU3MzQ2MzkyMTQyODU3MSAyLjAzMDI5Nzg5Mjg1NzE0MyA4LjExNjE1MTE0Mjg1NzE0MyAxLjk4OTY0Mjg1NzE0Mjg1NzMgNy42MjY5MjQ0OTI4NTcxNDMgMS45ODk2NDI4NTcxNDI4NTczYy0zLjI4MDkwNzgwNzE0Mjg1NzUgMCAtNS4xMjY0MjA5MzU3MTQyODYgMS44Mjg2MTQ0Mjg1NzE0Mjg4IC01LjEyNjQyMDkzNTcxNDI4NiA1LjA3OTQ3ODYyODU3MTQyOSAwIDEuNjY2NTI0ODU3MTQyODU3MyAtMC41MzA0OTE4NDI4NTcxNDI5IDIuMTM4NTQ3NzI4NTcxNDI5IC0xLjAyMTM2MzI2NDI4NTcxNDIgMi41NzUzMDA4NjQyODU3MTQ1QzEuMDU2NDg4NDE5Mjg1NzE0MiAxMC4wMjA0NzgxMTQyODU3MTQgMC42NjMyMTQyODU3MTQyODU4IDEwLjM3MDQwMzIzNTcxNDI4NyAwLjY2MzIxNDI4NTcxNDI4NTggMTEuNDM0MTQ1ODkyODU3MTQ0YzAgMi40MDIyMjg0NjQyODU3MTQzIDUuMjM0NTUxMzkyODU3MTQzIDIuNzA2Mzc4NTM1NzE0Mjg2IDYuOTYzNzEwMjA3MTQyODU4IDIuNzA2Mzc4NTM1NzE0Mjg2QzkuMzU2MDk2NTcxNDI4NTczIDE0LjE0MDY1NzA3MTQyODU3MiAxNC41OTA3MTQyODU3MTQyODYgMTMuODM2Mzc0MzU3MTQyODU5IDE0LjU5MDcxNDI4NTcxNDI4NiAxMS40MzQxNDU4OTI4NTcxNDRjMCAtMC41NjU2NTU0NjQyODU3MTQzIC0wLjExMTE1NDcxNDI4NTcxNDI5IC0wLjkyOTQ2ODI5Mjg1NzE0MjggLTAuMjc4OTQ3OTI4NTcxNDI4NiAtMS4yMDI2ODYwNSIgLz4KPC9zdmc+" class="text-[#67615B]" /> <span class="message-action-button-text">Sign Up to Follow Topic by Email</span></a>

</div>

</div>

</div>

</div>

</div>

</div>

<div id="continue-learning">

<div id="follow-up-questions-reasoning-tokens" class="mb-6 w-full max-w-[var(--chat-bubble-container-width)] mx-auto chat-bubble-wrapper mt-6 ai-message">

<div class="chat-bubble-container relative">

<div class="mr-1.6 hidden md:flex justify-center grow-0" style="width: 24px; margin-left: 0px">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjEiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXktMC41IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMC45NTIiIHN0cm9rZT0iY3VycmVudENvbG9yIj4KPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMC45Mjg0MzUwMDUwMDAwMDAxIDEzLjkyNzVDMC41NzQ3MjAyNzcxNDI4NTcyIDEwLjgyMzU2NDI5Mjg1NzE0MiAwLjU3NDcyMDI3NzE0Mjg1NzIgNy43NDY0MzU3MDcxNDI4NTcgMC45Mjg0MzM2Nzg1NzE0Mjg2IDQuNjQyNSIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im00LjgyMTI2Mjc3ODU3MTQyOSA5LjI4MjQxMzQ2NDI4NTcxNiAxMy4wODU1MjI5MzU3MTQyODcgMCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xMy40NDMwODgyODU3MTQyODcgNC44MjEyNjI3Nzg1NzE0MjljMS43ODU1MDU1MDAwMDAwMDAyIDAuODkyNzM5NDg1NzE0Mjg1NyAzLjU3MTAxMTAwMDAwMDAwMDQgMi42NzgyNDQ5ODU3MTQyODYgNC40NjM2OTc0Mjg1NzE0MjkgNC40NjM2NzA5IC0wLjg5MjY4NjQyODU3MTQyODcgMS43ODU1NTg1NTcxNDI4NTcyIC0yLjY3ODE5MTkyODU3MTQyODYgMy41NzEwNjQwNTcxNDI4NTc0IC00LjQ2MzY5NzQyODU3MTQyOSA0LjQ2Mzc2Mzc1IiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] translate-y-0.5" />

</div>

<div class="w-full min-w-0">

### Continue Learning

<div class="-mt-0.5 rich-text font-charter overflow-hidden">

1.  <a href="#" class="rich-text-link-headline url-on-load" data-url="/search?q=How+do+reasoning+tokens+improve+the+interpretability+of+large+language+models%3F&amp;search_mode=research">How do reasoning tokens improve the interpretability of large language models?</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
2.  <a href="#" class="rich-text-link-headline url-on-load" data-url="/search?q=What+are+the+main+criteria+used+to+distinguish+reasoning+tokens+from+boilerplate+tokens%3F&amp;search_mode=research">What are the main criteria used to distinguish reasoning tokens from boilerplate tokens?</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
3.  <a href="#" class="rich-text-link-headline url-on-load" data-url="/search?q=In+the+context+of+Reasoning+Tokens%2C+how+do+methods+like+RQA+and+predictive+entropy+contribute+to+understanding+reasoning+dynamics%3F&amp;search_mode=research">How do methods like RQA and predictive entropy contribute to understanding reasoning dynamics?</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
4.  <a href="#" class="rich-text-link-headline url-on-load" data-url="/search?q=What+are+the+potential+security+risks+associated+with+exposing+or+manipulating+reasoning+tokens%3F&amp;search_mode=research">What are the potential security risks associated with exposing or manipulating reasoning tokens?</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
5.  <a href="#" class="rich-text-link-headline url-on-load" data-url="/search?q=Find+recent+papers+about+reasoning+token+optimization.&amp;search_mode=search">Find recent papers about reasoning token optimization.</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />

</div>

</div>

</div>

</div>

</div>

<div>

<div id="related-topics-reasoning-tokens" class="mb-6 w-full max-w-[var(--chat-bubble-container-width)] mx-auto chat-bubble-wrapper mt-6 ai-message">

<div class="chat-bubble-container relative">

<div class="mr-1.6 hidden md:flex justify-center grow-0" style="width: 24px; margin-left: 0px">

<img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0iIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgZmlsbD0ibm9uZSIgdmlld2JveD0iMCAwIDI0IDI0IiBzdHJva2Utd2lkdGg9IjEuMCIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiPgo8cGF0aCBkPSJNMi42OTQxOSAyMi44MDQxQzQuMzc5MTUgMjMuMDY1MyA2LjEyMzcxIDIzLjA2NTMgNy44MDg2NiAyMi44MDQxQzguNTcwODggMjIuNjg1OCA5LjExNTI3IDIyLjAzMDYgOS4xNjAzMSAyMS4yNjA2QzkuMjgyNDUgMTkuMTcyMyA5LjUwMjg2IDE0Ljk4OTggOS41MDI4NiAxMkM5LjUwMjg2IDkuMDEwMiA5LjI4MjQ1IDQuODI3NzMgOS4xNjAzMSAyLjczOTM1QzkuMTE1MjcgMS45NjkzMiA4LjU3MDg4IDEuMzE0MDggNy44MDg2NiAxLjE5NTkxQzYuMTIzNzEgMC45MzQ2OTYgNC4zNzkxNSAwLjkzNDY5NiAyLjY5NDE5IDEuMTk1OTFDMS45MzE5NSAxLjMxNDA4IDEuMzg3NTkgMS45NjkzMiAxLjM0MjU1IDIuNzM5MzVDMS4yMjA0IDQuODI3NzMgMSA5LjAxMDIgMSAxMkMxIDE0Ljk4OTggMS4yMjA0IDE5LjE3MjMgMS4zNDI1NSAyMS4yNjA2QzEuMzg3NTkgMjIuMDMwNiAxLjkzMTk1IDIyLjY4NTggMi42OTQxOSAyMi44MDQxWiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiAvPgogIDxwYXRoIGQ9Ik0xNi43OTQ4IDIyLjk4OTNDMTguNDY0MSAyMi43ODkxIDIwLjEyNTkgMjIuMzI4IDIxLjY2ODIgMjEuNjM2OUMyMi4zOCAyMS4zMTc4IDIyLjc0MzEgMjAuNTEzOCAyMi41ODgyIDE5LjcyNjlDMjIuMTg0OCAxNy42Nzk3IDIxLjM3NCAxMy42ODg2IDIwLjY0NDEgMTAuODY3NkMxOS45MTQyIDguMDQ2NjEgMTguNjg5NiA0LjE3MDM2IDE4LjA1MDQgMi4xODg0OUMxNy44MDQ3IDEuNDI2NzcgMTcuMTAxOSAwLjkxODUxNiAxNi4zMzE2IDEuMDEwOEMxNC42NjIyIDEuMjEwNzkgMTMuMDAwNCAxLjY3MTkzIDExLjQ1ODEgMi4zNjMxN0MxMC43NDY0IDIuNjgyMTQgMTAuMzgzMyAzLjQ4NjE0IDEwLjUzODMgNC4yNzMwMkMxMC45NDE2IDYuMzIwMzcgMTEuNzUyNSAxMC4zMTE0IDEyLjQ4MjQgMTMuMTMyNEMxMy4yMTIzIDE1Ljk1MzQgMTQuNDM2OSAxOS44Mjk3IDE1LjA3NjEgMjEuODExNUMxNS4zMjE4IDIyLjU3MzIgMTYuMDI0NCAyMy4wODE1IDE2Ljc5NDggMjIuOTg5M1oiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgLz4KICA8cGF0aCBkPSJNMS4xOTU3NyAxOC41ODYzQzMuODYwMjIgMTguODA0MyA2LjQ5NzQ4IDE4LjgwNDMgOS4xNjE5MyAxOC41ODYzQzkuMjQ2IDE2LjgzMjMgOS4zMjc1MiAxNC43NjQxIDkuMzUwODcgMTIuOTY0OEM2LjU2MDg0IDEzLjE4MiAzLjc5Njg1IDEzLjE4MiAxLjAwNjg0IDEyLjk2NDlDMS4wMzAxOSAxNC43NjQxIDEuMTExNjkgMTYuODMyMyAxLjE5NTc3IDE4LjU4NjNaIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+CiAgPHBhdGggZD0iTTE0LjQ0MSAxOS4zNjQ2QzE3LjA1MTUgMTguODUwNSAxOS41ODMgMTguMTM2IDIyLjA4NzUgMTcuMjA1OUMyMS43NDI2IDE1LjUwOTMgMjEuMzE4OSAxMy41MTM1IDIwLjkwNDYgMTEuNzkwMkMxOC4yNzk0IDEyLjc1MzUgMTUuNjI2MyAxMy41MDI1IDEyLjg5NTUgMTQuMDUxM0MxMy4zNTQ1IDE1Ljc2MiAxMy45MzQ3IDE3LjcxMzYgMTQuNDQxIDE5LjM2NDZaIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+Cjwvc3ZnPg==" class="text-[var(--color-chat-bubble-icon-color)]" />

</div>

<div class="w-full min-w-0">

### Related Topics

<div class="-mt-0.5 rich-text font-charter overflow-hidden">

1.  <a href="/topics/verbal-reasoning-traces" class="rich-text-link-headline" target="_blank" data-turbo="false">Verbal Reasoning Traces in LLMs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
2.  <a href="/topics/chain-of-thought-compression" class="rich-text-link-headline" target="_blank" data-turbo="false">Chain-of-Thought Compression Overview</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
3.  <a href="/topics/recursive-latent-space-reasoning" class="rich-text-link-headline" target="_blank" data-turbo="false">Recursive Latent Space Reasoning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
4.  <a href="/topics/token-level-entropy-gating" class="rich-text-link-headline" target="_blank" data-turbo="false">Token-Level Entropy Gating in LLMs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
5.  <a href="/topics/soft-thinking" class="rich-text-link-headline" target="_blank" data-turbo="false">Soft Thinking in LLMs</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
6.  <a href="/topics/visual-reasoning-tokens" class="rich-text-link-headline" target="_blank" data-turbo="false">Visual Reasoning Tokens in Multimodal Models</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
7.  <a href="/topics/reflective-and-backtracking-reasoning" class="rich-text-link-headline" target="_blank" data-turbo="false">Reflective and Backtracking Reasoning</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
8.  <a href="/topics/token-wise-strategies-in-latent-cot" class="rich-text-link-headline" target="_blank" data-turbo="false">Token-wise Strategies in Latent CoT</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
9.  <a href="/topics/thinking-tokens" class="rich-text-link-headline" target="_blank" data-turbo="false">Thinking Tokens</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />
10. <a href="/topics/thoughtterminator" class="rich-text-link-headline" target="_blank" data-turbo="false">Thoughtterminator in Large Reasoning Models</a> <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9IjAgMCAxNCAxNCIgc3Ryb2tlLXdpZHRoPSIxLjI3MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHdpZHRoPSIxMSIgY2xhc3M9ImlubGluZS1hcnJvdy1pY29uIj4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im0uOTY1IDEzLjAzNiAxMS4zMS0xMS4zMTFNMTIuNzY4IDEwLjA4NWMuMjk5LTMuMDEuMzQ5LTQuNzYuMTQ4LTcuMjYyYTEuODk2IDEuODk2IDAgMCAwLTEuNzM4LTEuNzM4Yy0yLjUwMi0uMi00LjI1Mi0uMTUxLTcuMjYyLjE0OCIgLz4KPC9zdmc+" class="inline-arrow-icon" />

</div>

</div>

</div>

</div>

</div>

</div>

<div class="sticky top-4 mt-[41px] flex flex-col">

<div class="flex flex-col space-y-7.6">

<div>

<div class="sidebar-toc-title">

Content

</div>

<a href="#topic-content" class="toc-link" data-article-target="tocLink" data-section-id="topic-content"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTgiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXgtMC41IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMS4xMTEiIHN0cm9rZT0iY3VycmVudENvbG9yIj4KPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMy40MzE4ODE5MDcxNDI4NTc1IDMuNDQyNTE5ODY0Mjg1NzE1QzQuMjgxNDMyODc4NTcxNDI5IDIuNTkyOTY4ODkyODU3MTQzIDQuNDQxMjAxMiAwLjk5NDgyMTQyODU3MTQyODYgNC43OTU0MTA2ODU3MTQyODYgMC45OTQ4MjE0Mjg1NzE0Mjg2czAuNTEzOTkxMDcxNDI4NTcxNSAxLjU5ODE0NzQ2NDI4NTcxNDMgMS4zNjM1Mjg3Nzg1NzE0Mjg3IDIuNDQ3Njk4NDM1NzE0Mjg2YzAuODQ5NTUwOTcxNDI4NTcxNSAwLjg0OTU1MDk3MTQyODU3MTUgMi40MzcxNDAwNjQyODU3MTQ0IDAuOTM5NTM1ODg1NzE0Mjg1NyAyLjQzNzE0MDA2NDI4NTcxNDQgMS4zNTMwMjM0NjQyODU3MTQyIDAgMC40MTM1MDA4NDI4NTcxNDI5IC0xLjU4NzU4OTA5Mjg1NzE0MyAwLjUwMzQ3MjQ5Mjg1NzE0MjkgLTIuNDM3MTQwMDY0Mjg1NzE0NCAxLjM1MzAyMzQ2NDI4NTcxNDIgLTAuODQ5NTM3NzA3MTQyODU3MSAwLjg0OTU1MDk3MTQyODU3MTUgLTEuMDA5MzE5MjkyODU3MTQyOCAyLjQ0NzY5ODQzNTcxNDI4NiAtMS4zNjM1Mjg3Nzg1NzE0Mjg3IDIuNDQ3Njk4NDM1NzE0Mjg2cy0wLjUxMzk3NzgwNzE0Mjg1NzEgLTEuNTk4MTQ3NDY0Mjg1NzE0MyAtMS4zNjM1Mjg3Nzg1NzE0Mjg3IC0yLjQ0NzY5ODQzNTcxNDI4NlMwLjk5NDc0MDUxNjQyODU3MTUgNS4yMDkwNDQxNzE0Mjg1NzEgMC45OTQ3NDA1MTY0Mjg1NzE1IDQuNzk1NTQzMzI4NTcxNDI5YzAgLTAuNDEzNDg3NTc4NTcxNDI4NiAxLjU4NzU5MDQxOTI4NTcxNDIgLTAuNTAzNDcyNDkyODU3MTQyOSAyLjQzNzE0MTM5MDcxNDI4NiAtMS4zNTMwMjM0NjQyODU3MTQyIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEwLjE0MzA2NjY0Mjg1NzE0MyAxMC4xNTgyNjc1MTQyODU3MTVjMS4yMjI2MjIyNzE0Mjg1NzE1IC0xLjIyMjYwOTAwNzE0Mjg1NzMgMS40NTI1NTg2NjQyODU3MTQyIC0zLjUyMjU1NjU2NDI4NTcxNSAxLjk2MjMwNTE2NDI4NTcxNDMgLTMuNTIyNTU2NTY0Mjg1NzE1IDAuNTA5NzU5NzY0Mjg1NzE0MyAwIDAuNzM5Njk2MTU3MTQyODU3MyAyLjI5OTk0NzU1NzE0Mjg1NyAxLjk2MjMzMTY5Mjg1NzE0MjggMy41MjI1NTY1NjQyODU3MTUgMS4yMjI1NjkyMTQyODU3MTQzIDEuMjIyNjIyMjcxNDI4NTcxNSAzLjUwNzM0MjQyODU3MTQyOSAxLjM1MjEwODIyODU3MTQyODggMy41MDczNDI0Mjg1NzE0MjkgMS45NDcxODM4Nzg1NzE0Mjg2cy0yLjI4NDc3MzIxNDI4NTcxNDQgMC43MjQ1NjE2MDcxNDI4NTcyIC0zLjUwNzM0MjQyODU3MTQyOSAxLjk0NzEzMDgyMTQyODU3MTZjLTEuMjIyNjM1NTM1NzE0Mjg1NyAxLjIyMjcwMTg1NzE0Mjg1NzIgLTEuNDUyNTcxOTI4NTcxNDI4NyAzLjUyMjU5NjM1NzE0Mjg1NyAtMS45NjIzMzE2OTI4NTcxNDI4IDMuNTIyNTk2MzU3MTQyODU3IC0wLjUwOTc0NjUgMCAtMC43Mzk2ODI4OTI4NTcxNDI4IC0yLjI5OTg5NDUgLTEuOTYyMzA1MTY0Mjg1NzE0MyAtMy41MjI1OTYzNTcxNDI4NTcgLTEuMjIyNjA5MDA3MTQyODU3MyAtMS4yMjI1NjkyMTQyODU3MTQzIC0zLjUwNzM1NTY5Mjg1NzE0MyAtMS4zNTIwNTUxNzE0Mjg1NzE2IC0zLjUwNzM1NTY5Mjg1NzE0MyAtMS45NDcxMzA4MjE0Mjg1NzE2UzguOTIwNDU3NjM1NzE0Mjg3IDExLjM4MDg4OTc4NTcxNDI4NiAxMC4xNDMwNjY2NDI4NTcxNDMgMTAuMTU4MjY3NTE0Mjg1NzE1IiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] translate-x-0.5" /> <span>Overview</span></a> <a href="#references" class="toc-link" data-article-target="tocLink" data-section-id="references"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMS4xMTEiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMTgiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXgtMC41Ij4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xMi4wMDM3MDEwNTcxNDI4NTkgNS4yMjQwMDYyODU3MTQyODZjLTEuMDQyMjE0NzIxNDI4NTcxNSAwIC0xLjYyODQ1NjM1NzE0Mjg1NzIgMC41ODYyNDE2MzU3MTQyODU3IC0xLjYyODQ1NjM1NzE0Mjg1NzIgMS42Mjg0NTYzNTcxNDI4NTcyczAuNTg2MjQxNjM1NzE0Mjg1NyAxLjYyODQ1NjM1NzE0Mjg1NzIgMS42Mjg0NTYzNTcxNDI4NTcyIDEuNjI4NDU2MzU3MTQyODU3MiAxLjYyODQwMzMgLTAuNTg2MjQxNjM1NzE0Mjg1NyAxLjYyODQwMzMgLTEuNjI4NDU2MzU3MTQyODU3MiAtMC41ODYxODg1Nzg1NzE0Mjg2IC0xLjYyODQ1NjM1NzE0Mjg1NzIgLTEuNjI4NDAzMyAtMS42Mjg0NTYzNTcxNDI4NTcyWiIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik02LjQyMzM3NjI2NDI4NTcxNCA1LjIyNDAwNjI4NTcxNDI4NmMtMS4wNDIyMTQ3MjE0Mjg1NzE1IDAgLTEuNjI4NDU2MzU3MTQyODU3MiAwLjU4NjI0MTYzNTcxNDI4NTcgLTEuNjI4NDU2MzU3MTQyODU3MiAxLjYyODQ1NjM1NzE0Mjg1NzJzMC41ODYyNDE2MzU3MTQyODU3IDEuNjI4NDU2MzU3MTQyODU3MiAxLjYyODQ1NjM1NzE0Mjg1NzIgMS42Mjg0NTYzNTcxNDI4NTcyIDEuNjI4NDU2MzU3MTQyODU3MiAtMC41ODYyNDE2MzU3MTQyODU3IDEuNjI4NDU2MzU3MTQyODU3MiAtMS42Mjg0NTYzNTcxNDI4NTcyIC0wLjU4NjI0MTYzNTcxNDI4NTcgLTEuNjI4NDU2MzU3MTQyODU3MiAtMS42Mjg0NTYzNTcxNDI4NTcyIC0xLjYyODQ1NjM1NzE0Mjg1NzJaIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEyLjM0MDMyMjEgMTAuNzI0MTIxOTQyODU3MTQ0YzAuOTMyNDUyNzU3MTQyODU3MiAtMC41MTc2MTIyMjE0Mjg1NzE0IDEuNDM1NTY3MTE0Mjg1NzE0MyAtMS41MTY4MzczOTI4NTcxNDMgMS40MzU1NjcxMTQyODU3MTQzIC0yLjkyMTMxMzAyMTQyODU3MTQgMCAtMC41NDUxMDkwODU3MTQyODU3IC0wLjA5NTIzNzU3MTQyODU3MTQ0IC0xLjE4MDQxNTMxNDI4NTcxNDMgLTAuMjQyNjAzNzg1NzE0Mjg1NzMgLTEuNTk4OTY5ODUwMDAwMDAwMiIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik02Ljc1ODY5NzQwNzE0Mjg1OCAxMC43MjQxMjE5NDI4NTcxNDRjMC45MzI1MDU4MTQyODU3MTQzIC0wLjUxNzYxMjIyMTQyODU3MTQgMS40MzU2MjAxNzE0Mjg1NzE1IC0xLjUxNjgzNzM5Mjg1NzE0MyAxLjQzNTYyMDE3MTQyODU3MTUgLTIuOTIxMzEzMDIxNDI4NTcxNCAwIC0wLjU0NTEwOTA4NTcxNDI4NTcgLTAuMDk1MzQzNjg1NzE0Mjg1NzMgLTEuMTgwNDE1MzE0Mjg1NzE0MyAtMC4yNDI2MTcwNSAtMS41OTg5Njk4NTAwMDAwMDAyIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTMuNDM5NTg4NDU3MTQyODU3IDEuMDQ2NTIyOTYxNDI4NTcxNEM1LjMyMjgyNTIxNDI4NTcxNCAwLjgzMTc4NDc4NzE0Mjg1NzIgNy4zODg4MzA1NjQyODU3MTU1IDAuNjYzMjE0Mjg1NzE0Mjg1OCA5LjI4NDAwNTE3ODU3MTQyOCAwLjY2MzIxNDI4NTcxNDI4NThjMS44OTUzNzM1Nzg1NzE0Mjg3IDAgMy45NjMwMjM3MDAwMDAwMDA0IDAuMTY4NjAzNjYyMTQyODU3MTYgNS44NDcyMjg3NSAwLjM4MzM3MjM0NDI4NTcxNDMgMS4yOTcxMTQ1MDAwMDAwMDAyIDAuMTQ3ODM5NzQ5Mjg1NzE0MyAyLjMxNTE0ODQyODU3MTQyODggMS4xODE1NjEzNDg1NzE0Mjg3IDIuNDU2NTQ1NzE0Mjg1NzE0OCAyLjQ4NzIxODA0ODU3MTQyODYgMCAwIDAuMzE5MDA2MDcxNDI4NTcxNDYgMS40OTMzODYxMzU3MTQyODU3IDAuMzE5MDA2MDcxNDI4NTcxNDYgNC40MDI3MDgyNDI4NTcxNDNzLTAuMzE4ODczNDI4NTcxNDI4NiA0LjQwMjcyMTUwNzE0Mjg1NyAtMC4zMTg4NzM0Mjg1NzE0Mjg2IDQuNDAyNzIxNTA3MTQyODU3Yy0wLjE0MTM5NzI4NTcxNDI4NTczIDEuMzA1NjAzNjQyODU3MTQzIC0xLjE1OTU2Mzg1NzE0Mjg1NzMgMi4zMzk0MjIwNzE0Mjg1NzIgLTIuNDU2NTQ1NzE0Mjg1NzE0OCAyLjQ4NzE4NjIxNDI4NTcxNDQgLTEuNzE2MjY1OTI4NTcxNDI4OCAwLjE5NTY0ODIxNDI4NTcxNDMgLTMuNTg0NjczMjE0Mjg1NzE0NSAwLjM1Mjk2MjY0Mjg1NzE0MjkgLTUuMzM2NDYwOTAwMDAwMDAwNSAwLjM3OTQ5MTIxNDI4NTcxNDM2bC0yLjI5MjA0MjA0Mjg1NzE0MyAyLjMwNjEyODcxNDI4NTcxNDNjLTAuODM4MDM3NTcxNDI4NTcxNSAwLjg0MzIxMDY0Mjg1NzE0MyAtMi4yNzA5NjUwOTI4NTcxNDI4IDAuMjQ2MDUyNSAtMi4yNzA5NjUwOTI4NTcxNDI4IC0wLjk0NjQwNjc4NTcxNDI4NTZ2LTEuNTU2NDMxMjg1NzE0Mjg2Yy0wLjYwNzk0MjAwNzE0Mjg1NzIgLTAuMDU0MTE4Mjg1NzE0Mjg1NzIgLTEuMjA4ODUzOTQyODU3MTQyOCAtMC4xMTYxOTUxNDI4NTcxNDI4NiAtMS43OTIyNDM3NTcxNDI4NTczIC0wLjE4MjY0OTIxNDI4NTcxNDMgLTEuMjk3MDIxNjUgLTAuMTQ3ODk2Nzg1NzE0Mjg1NzIgLTIuMzE1MTg0MjQyMTQyODU3MiAtMS4xODE3MTUyMTQyODU3MTQ0IC0yLjQ1NzA4NDI0NDI4NTcxNDQgLTIuNDg3MjY1OCAwIDAgLTAuMzE5MzU2MjQ4NTcxNDI4NiAtMS40OTI2OTYzOTI4NTcxNDMgLTAuMzE5MzU2MjQ4NTcxNDI4NiAtNC40MDIzODk5QzAuNjYzMjE0Mjg1NzE0Mjg1OCA1LjAyNzE5MDgxNDI4NTcxNDUgMC45ODI0OTM2MDE0Mjg1NzE1IDMuNTMzNzM4MzU3MTQyODU3IDAuOTgyNDkzNjAxNDI4NTcxNSAzLjUzMzczODM1NzE0Mjg1NyAxLjEyNDM5MjI3NzE0Mjg1NzIgMi4yMjgxMzQ3MTQyODU3MTQ0IDIuMTQyNTUzNTQyODU3MTQzIDEuMTk0NDE3MDk0Mjg1NzE0NCAzLjQzOTU4ODQ1NzE0Mjg1NyAxLjA0NjUyMjk2MTQyODU3MTRaIiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] translate-x-0.5" /> <span>References</span></a> <a href="#whiteboard" class="toc-link" data-article-target="tocLink" data-section-id="whiteboard"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTkiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gLXRyYW5zbGF0ZS15LTAuNSB0cmFuc2xhdGUteC0wLjUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgZmlsbD0ibm9uZSIgdmlld2JveD0iLTAuNzE1IC0wLjcxNSAyMCAyMCIgc3Ryb2tlLXdpZHRoPSIxLjA1MyIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiPgo8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik02LjYyMjY5ODY4NTcxNDI4NyA0LjU3OTkxOTEwMDAwMDAwMWMtMC45NDk2NDMyNzE0Mjg1NzE1IDAuMDMxOTI3MTM1NzE0Mjg1NzE2IC0xLjg4MzU5NDg5Mjg1NzE0MyAwLjEyMjMyMzI0Mjg1NzE0Mjg2IC0yLjc5Nzk1NTE2NDI4NTcxNDMgMC4yMjQyMzI3NUMyLjI4ODEyOTA3ODU3MTQyOSA0Ljk3NTQzMzU3MTQyODU3MiAxLjA1MTY0ODI4MTQyODU3MTUgNi4yMTE5MzAyODU3MTQyODcgMC44ODcxNjg0ODU3MTQyODU3IDcuNzQ5Mjc0MjY0Mjg1NzE0IDAuNzY1NzQ3MjE0Mjg1NzE0NCA4Ljg4NDE3OTgxNDI4NTcxNiAwLjY2MzIxNDI4NTcxNDI4NTggMTAuMDQ5MzQxMiAwLjY2MzIxNDI4NTcxNDI4NTggMTEuMjM3MjExMDQyODU3MTQ0YzAgMS4xODc4ODMxMDcxNDI4NTcgMC4xMDI1MzI5Mjg1NzE0Mjg1NyAyLjM1Mjk3ODE3MTQyODU3MTYgMC4yMjM5NTQyIDMuNDg4MDAzMTAwMDAwMDAwMiAwLjE2NDQ3OTc5NTcxNDI4NTczIDEuNTM3MzMwNzE0Mjg1NzE0NCAxLjQwMDk2MDU5Mjg1NzE0MyAyLjc3MzgyNzQyODU3MTQyOSAyLjkzNzU3NTAzNTcxNDI4NTYgMi45NDUwNjkzNTcxNDI4NTcyIDEuMTQxMzUxOTkyODU3MTQzIDAuMTI3MjA0NSAyLjMxMzIyNTEwNzE0Mjg1NzMgMC4yMzY1MDIyMTQyODU3MTQyNyAzLjUwODAxODkwNzE0Mjg1NyAwLjIzNjUwMjIxNDI4NTcxNDI3czIuMzY2NjY2OTE0Mjg1NzE0NiAtMC4xMDkyOTc3MTQyODU3MTQyOSAzLjUwODAwNTY0Mjg1NzE0MyAtMC4yMzY1MDIyMTQyODU3MTQyN2MxLjUzNjYxNDQ0Mjg1NzE0MyAtMC4xNzEyNDE5Mjg1NzE0Mjg1NiAyLjc3MzE2NDIxNDI4NTcxNDUgLTEuNDA3NzM4NjQyODU3MTQyOCAyLjkzNzY0MTM1NzE0Mjg1NzcgLTIuOTQ1MDY5MzU3MTQyODU3MiAwLjA5ODk1MTU3MTQyODU3MTQzIC0wLjkyNTg0NzE0Mjg1NzE0MjkgMC4xODU0MzQ3MTQyODU3MTQzIC0xLjg3MTg5NTc5Mjg1NzE0MyAwLjIxMzk1MjkyODU3MTQyODU5IC0yLjgzMzkyNzkwNzE0Mjg1NzQiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMTMuNzUwNDIxNzg1NzE0Mjg4IDE0Ljg0MDQ4MDc4NTcxNDI4NmMtMC43NTY4NzM0MDcxNDI4NTcxIC0wLjg0MDU1Nzc4NTcxNDI4NTkgLTEuNTc0ODQyMTE0Mjg1NzE0MyAtMS42MjA5NDg3NzE0Mjg1NzE1IC0yLjM5NzA4MTkyMTQyODU3MTcgLTIuMjQxMzQ1OTQyODU3MTQzIC0wLjc1NzUyMzM1NzE0Mjg1NzIgLTAuNTcxNTg0NjAwMDAwMDAwMSAtMS43ODYxMDIzOTI4NTcxNDMgLTAuNTIyMDI5MjI4NTcxNDI4NiAtMi41OTE4Njc5NTcxNDI4NTc2IC0wLjAyMDc1ODYwNzE0Mjg1NzE0NSAtMC41NjA2NDE1NjQyODU3MTQzIDAuMzQ4NzcxMTI4NTcxNDI4NiAtMS4wMTE1MjExNjQyODU3MTQzIDAuNjQ4Njc2NjI4NTcxNDI4NiAtMS40NDk5MTkwNzE0Mjg1NzE1IDEuMDM5NDAyNjkyODU3MTQzIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTAuNjg2NTMwMjQ3MTQyODU3MiAxMi4xOTM3NzgyNzE0Mjg1NzJjMC41NDY2NDY0MTY0Mjg1NzE1IC0wLjU0MzkyODU2NDI4NTcxNDMgMS4xMDU5NTIyNjcxNDI4NTcyIC0xLjAwNDMzMTkyMTQyODU3MTUgMS44MTg2MTU4MSAtMS40MzcyMjUxNTAwMDAwMDAyIDAuNzA0NzMxNTAwMDAwMDAwMSAtMC40MjgwOTE1NTcxNDI4NTcyIDEuNTk4MzMzMTY0Mjg1NzE0NCAtMC40MDQ3NzI5NDI4NTcxNDI5IDIuMjI5NjYwMTA3MTQyODU3MiAwLjEyNTYzOTMxNDI4NTcxNDMgMS4zODE5MjYzNDI4NTcxNDMgMS4xNjEwMjI5Mjg1NzE0Mjg2IDIuNzYzNDY4MDIxNDI4NTcyIDMuMDQ3MDMxOTIxNDI4NTcxNyAzLjg1ODIyMjU3ODU3MTQyODYgNC40OTkyMDU5MjE0Mjg1NzIiIC8+CiAgPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMTIuMjc0NjkwNDE0Mjg1NzE1IDMuMzMyNjkxNTc4NTcxNDI4NkMxMy4yMDEyMTQwMzU3MTQyODcgMi40MDYxNjc5NTcxNDI4NTc0IDEzLjM3NTQ0MDQyODU3MTQzIDAuNjYzMjE0Mjg1NzE0Mjg1OCAxMy43NjE2OTY0Mjg1NzE0MyAwLjY2MzIxNDI4NTcxNDI4NThjMC4zODYzODg2NDI4NTcxNDI4NiAwIDAuNTYwNjgxMzU3MTQyODU3MiAxLjc0Mjk1MzY3MTQyODU3MTQgMS40ODcxOTE3MTQyODU3MTQzIDIuNjY5NDc3MjkyODU3MTQzUzE3LjkwNjc4NTcxNDI4NTcxNCA0LjM1NzM0NDM4NTcxNDI4NiAxNy45MDY3ODU3MTQyODU3MTQgNC44MDgzMDM1NzE0Mjg1NzJzLTEuNzMxMzg3MjE0Mjg1NzE0MyAwLjU0OTA4ODM3MTQyODU3MTUgLTIuNjU3ODk3NTcxNDI4NTcxNyAxLjQ3NTYxMTk5Mjg1NzE0M1MxNC4xNDgwODUwNzE0Mjg1NzIgOC45NTMzOTI4NTcxNDI4NTcgMTMuNzYxNjk2NDI4NTcxNDMgOC45NTMzOTI4NTcxNDI4NTdjLTAuMzg2MjU2MDAwMDAwMDAwMDQgMCAtMC41NjA0ODIzOTI4NTcxNDI5IC0xLjc0Mjk1MzY3MTQyODU3MTQgLTEuNDg3MDA2MDE0Mjg1NzE0MiAtMi42Njk0NzcyOTI4NTcxNDNTOS42MTY3MjY1MjE0Mjg1NzMgNS4yNTkyNjI3NTcxNDI4NTcgOS42MTY3MjY1MjE0Mjg1NzMgNC44MDgzMDM1NzE0Mjg1NzJzMS43MzE0NDAyNzE0Mjg1NzE1IC0wLjU0OTA4ODM3MTQyODU3MTUgMi42NTc5NjM4OTI4NTcxNDMgLTEuNDc1NjExOTkyODU3MTQzIiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] -translate-y-0.5 translate-x-0.5" /> <span>Whiteboard</span></a> <a href="#follow-topic" class="toc-link" data-article-target="tocLink" data-section-id="follow-topic"><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMS4xMTEiIHN0cm9rZT0iY3VycmVudENvbG9yIiB3aWR0aD0iMTgiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXgtMC41Ij4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik04LjU1OTU3NjIxNDI4NTcxNCAxMy41NzE2MTkyMTQyODU3MTVjLTAuMDg5Njc5ODM1NzE0Mjg1NzMgMC4wMDA5Mjg1MDAwMDAwMDAwMDAxIC0wLjE3OTQ5MjMxNDI4NTcxNDMgMC4wMDEzMjY0Mjg1NzE0Mjg1NzE1IC0wLjI2OTM5NzY0Mjg1NzE0MjkgMC4wMDEzMjY0Mjg1NzE0Mjg1NzE1IC0xLjM1ODIwOTggMCAtMi42OTA3OTMgLTAuMDk5MDg0MjE0Mjg1NzE0MjkgLTMuOTg3OTg3MDg1NzE0Mjg2IC0wLjIxNjg3MTA3MTQyODU3MTQ1IC0wLjg1ODQ1MTMwNzE0Mjg1NzIgLTAuMDgxOTczMjg1NzE0Mjg1NzIgLTEuNjU4NzY1MjUgLTAuNDA3NzQ0MTQyODU3MTQyOSAtMi4yNzA0MDc5OTI4NTcxNDMyIC0wLjkyNDA5NjI1NzE0Mjg1NzEgLTAuNjExNjU2MDA3MTQyODU3MiAtMC41MTYzMzg4NSAtMC45OTg1NzEyNDIxNDI4NTcyIC0xLjE5MjgxNzQyMTQyODU3MTYgLTEuMDk3NjU5NDM1NzE0Mjg1NyAtMS45MTkxNDMxNzg1NzE0Mjg2QzAuNzg3Njg2MzQyODU3MTQzIDkuNDA4Nzk1NTc4NTcxNDI5IDAuNjYzMjE0Mjg1NzE0Mjg1OCA4LjI3NDgwNTI2NDI4NTcxNCAwLjY2MzIxNDI4NTcxNDI4NTggNy4xMTgwOTMyMjg1NzE0MjljMCAtMS4xNTY3MjUzIDAuMTI0NDcyMDU3MTQyODU3MTUgLTIuMjg5NjgxMDAwMDAwMDAwMyAwLjI3MDkwOTc3MTQyODU3MTUgLTMuMzk0NzU1MTcxNDI4NTcxNyAwLjA5OTA4ODE5MzU3MTQyODU5IC0wLjcyNjMxMjQ5Mjg1NzE0MjkgMC40ODYwMDM0Mjg1NzE0Mjg2IC0xLjQwMjgwNDMyODU3MTQyODcgMS4wOTc2NTk0MzU3MTQyODU3IC0xLjkxOTE0MzE3ODU3MTQyODZDMi42NDM0MjYyMzU3MTQyODYgMS4yODc4NTA3MjI4NTcxNDMgMy40NDM3NDAxNzg1NzE0MjkgMC45NjIxMTQzNTI4NTcxNDMgNC4zMDIxOTE0ODU3MTQyODYgMC44ODAwOTcyOTUwMDAwMDAxIDUuNTk5Mzg1NTcxNDI4NTcyIDAuNzYyMzYwODQyMTQyODU3MiA2LjkzMDc0ODQ1NzE0Mjg1OCAwLjY2MzIxNDI4NTcxNDI4NTggOC4yOTAxNzg1NzE0Mjg1NzEgMC42NjMyMTQyODU3MTQyODU4YzEuMzU5NDMwMTE0Mjg1NzE0NCAwIDIuNjkyMDEzMzE0Mjg1NzE0NiAwLjA5OTE0NjU1NjQyODU3MTQzIDMuOTg3OTg3MDg1NzE0Mjg2IDAuMjE2ODg0MzM1NzE0Mjg1NzMgMC44NTg0NTEzMDcxNDI4NTcyIDAuMDgyMDE1NzMxNDI4NTcxNDQgMS42NTg3NTE5ODU3MTQyODU4IDAuNDA3NzUyMTAxNDI4NTcxNSAyLjI3MDM2ODIgMC45MjQwOTYyNTcxNDI4NTcxIDAuNjExNzQ4ODU3MTQyODU3MiAwLjUxNjMzODg1IDAuOTk4NjY4MDcxNDI4NTcxNSAxLjE5MjgzMDY4NTcxNDI4NTkgMS4wOTc3NTIyODU3MTQyODU4IDEuOTE5MTQzMTc4NTcxNDI4NiAwLjE0NjQzNzcxNDI4NTcxNDI4IDEuMTA0MDM5NTU3MTQyODU3MiAwLjI3MDg1NjcxNDI4NTcxNDMgMi4yMzgwNDMxMzU3MTQyODYgMC4yNzA4NTY3MTQyODU3MTQzIDMuMzk0NzU1MTcxNDI4NTcxNyAwIDAuNTEzOTc3ODA3MTQyODU3MSAtMC4wMjQ4MDQyMTQyODU3MTQyOSAxLjAyMzI2MDA1NzE0Mjg1NzIgLTAuMDY0OTk1MDAwMDAwMDAwMDEgMS41Mjc1MDE4Nzg1NzE0Mjg1IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTEuMzU5Nzg4MjUgMi42MDA2MDkxMjE0Mjg1NzE2QzIuOTYwNDE2MTM1NzE0Mjg1NSA0LjE0Nzg4ODA1MDAwMDAwMSA0LjYyNzYwNDIwNzE0Mjg1NyA1LjU4MDgxNTU3MTQyODU3MSA2LjQ1OTk3MjQyODU3MTQyOSA2Ljg0Mzg0MDg1NzE0Mjg1OGMxLjEwNDA5MjYxNDI4NTcxNDQgMC43NjEwNTE2NTcxNDI4NTczIDIuNTU2MTg3MDI4NTcxNDI4OCAwLjc2MTAzODM5Mjg1NzE0MjkgMy42NjAyNzk2NDI4NTcxNDMgLTAuMDAwMDEzMjY0Mjg1NzE0Mjg1NzIgMS44MzIzNjgyMjE0Mjg1NzE1IC0xLjI2MzA1MTgxNDI4NTcxNDMgMy40OTk1MTY1MDAwMDAwMDA0IC0yLjY5NTk3OTMzNTcxNDI4NTYgNS4xMDAyNTA1MDAwMDAwMDA1IC00LjI0MzI3MTUyODU3MTQyOCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xNC41OTA3MTQyODU3MTQyODYgMTEuMjc0NjQyODU3MTQyODU4djYuNjMyMTQyODU3MTQyODU4TTExLjI3NDY0Mjg1NzE0Mjg1OCAxNC41OTA3MTQyODU3MTQyODZoNi42MzIxNDI4NTcxNDI4NTgiIC8+Cjwvc3ZnPg==" class="text-[var(--color-chat-bubble-icon-color)] translate-x-0.5" /> <span>Follow Topic</span></a> <a href="#continue-learning" class="toc-link" data-article-target="tocLink" data-section-id="continue-learning"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTciIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gdHJhbnNsYXRlLXgtMC41IiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGZpbGw9Im5vbmUiIHZpZXdib3g9Ii0wLjcxNSAtMC43MTUgMjAgMjAiIHN0cm9rZS13aWR0aD0iMS4xNzYiIHN0cm9rZT0iY3VycmVudENvbG9yIj4KPHBhdGggc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBkPSJNMC45Mjg0MzUwMDUwMDAwMDAxIDEzLjkyNzVDMC41NzQ3MjAyNzcxNDI4NTcyIDEwLjgyMzU2NDI5Mjg1NzE0MiAwLjU3NDcyMDI3NzE0Mjg1NzIgNy43NDY0MzU3MDcxNDI4NTcgMC45Mjg0MzM2Nzg1NzE0Mjg2IDQuNjQyNSIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Im00LjgyMTI2Mjc3ODU3MTQyOSA5LjI4MjQxMzQ2NDI4NTcxNiAxMy4wODU1MjI5MzU3MTQyODcgMCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xMy40NDMwODgyODU3MTQyODcgNC44MjEyNjI3Nzg1NzE0MjljMS43ODU1MDU1MDAwMDAwMDAyIDAuODkyNzM5NDg1NzE0Mjg1NyAzLjU3MTAxMTAwMDAwMDAwMDQgMi42NzgyNDQ5ODU3MTQyODYgNC40NjM2OTc0Mjg1NzE0MjkgNC40NjM2NzA5IC0wLjg5MjY4NjQyODU3MTQyODcgMS43ODU1NTg1NTcxNDI4NTcyIC0yLjY3ODE5MTkyODU3MTQyODYgMy41NzEwNjQwNTcxNDI4NTc0IC00LjQ2MzY5NzQyODU3MTQyOSA0LjQ2Mzc2Mzc1IiAvPgo8L3N2Zz4=" class="text-[var(--color-chat-bubble-icon-color)] translate-x-0.5" /> <span>Continue Learning</span></a> <a href="#related-topics-reasoning-tokens" class="toc-link" data-article-target="tocLink" data-section-id="related-topics-reasoning-tokens"><img src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAiIGNsYXNzPSJ0ZXh0LVt2YXIoLS1jb2xvci1jaGF0LWJ1YmJsZS1pY29uLWNvbG9yKV0gLXRyYW5zbGF0ZS15LTAuMSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIiBmaWxsPSJub25lIiB2aWV3Ym94PSIwIDAgMjQgMjQiIHN0cm9rZS13aWR0aD0iMS4yIiBzdHJva2U9ImN1cnJlbnRDb2xvciI+CjxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTUuOTMxIDYuOTM2bDEuMjc1IDQuMjQ5bTUuNjA3IDUuNjA5bDQuMjUxIDEuMjc1IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTExLjY4MyAxMi4zMTdsNS43NTkgLTUuNzU5IiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTUuNSA1LjVtLTEuNSAwYTEuNSAxLjUgMCAxIDAgMyAwYTEuNSAxLjUgMCAxIDAgLTMgMCIgLz4KICA8cGF0aCBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xOC41IDUuNW0tMS41IDBhMS41IDEuNSAwIDEgMCAzIDBhMS41IDEuNSAwIDEgMCAtMyAwIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTE4LjUgMTguNW0tMS41IDBhMS41IDEuNSAwIDEgMCAzIDBhMS41IDEuNSAwIDEgMCAtMyAwIiAvPgogIDxwYXRoIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIgZD0iTTguNSAxNS41bS00LjUgMGE0LjUgNC41IDAgMSAwIDkgMGE0LjUgNC41IDAgMSAwIC05IDAiIC8+Cjwvc3ZnPg==" class="text-[var(--color-chat-bubble-icon-color)] -translate-y-0.1" /> <span>Related Topics</span></a>

</div>

</div>

</div>

</div>

</div>

<div id="fixed-footer-newsletter" class="fixed bottom-0 left-0 right-0 bg-[hsl(52,44%,69%)]/30 backdrop-blur-[21px] px-0 py-2.1 z-50 max-w-[857px] mx-auto rounded-t-[18px] translate-y-full transition-transform duration-300 opacity-0" controller="newsletter-footer" newsletter-footer-visible-value="false">

<div class="flex flex-col md:flex-row md:items-center justify-between gap-2 max-[360px]:mx-2.5 mx-3 sm:mx-4 md:mx-0">

<div class="max-[360px]:px-4.1 px-2 md:pl-6 md:pr-0 flex items-center space-x-2.5 mx-auto md:mx-0 shrink-0">

<div class="text-[18px] md:text-[18px] text-rich-text-color font-charter -translate-y-0.1 md:-translate-y-0.1">

Stay informed about trending AI papers:

</div>

</div>

<div class="flex items-center max-[360px]:w-full">

<img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iLXRyYW5zbGF0ZS15LTAiIHdpZHRoPSIyMyIgaGVpZ2h0PSIyMyIgdmlld2JveD0iMCAwIDIxIDIxIiBmaWxsPSJub25lIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciPjxnIG9wYWNpdHk9IjAuNCIgdmVjdG9yLWVmZmVjdD0ibm9uLXNjYWxpbmctc3Ryb2tlIj48cGF0aCBkPSJNMjAuMTU5IDE5Ljg3MThDMTMuNDE5NSAxMy45OTM5IDcuMTY1MDUgNy43Mzk1MiAxLjI4NzExIDEiIHN0cm9rZT0iaHNsKDM5LDMwJSwxNCUpIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+PHBhdGggZD0iTTAuOTY0ODQ0IDE5Ljg3MThDNy43MDQzNSAxMy45OTM5IDEzLjk1ODggNy43Mzk1MiAxOS44MzY3IDEiIHN0cm9rZT0iaHNsKDM5LDMwJSwxNCUpIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIC8+PC9nPjwvc3ZnPg==" class="-translate-y-0" />

</div>

</div>

</div>

</div>

</div>

</div>
