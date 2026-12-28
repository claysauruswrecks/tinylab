---
source_url: https://paradigma.inc/research/limite-1b-violetto/
ingested: 2026-12-28
kind: web-capture
sha256: 6bdfb4ceb6579913495066c5a4611e5f5a90c7cb10b8d13010652b3670fc36fd
---
<div id="content">

<div id="abs-outer">

<div class="leftcolumn">

<div class="subheader">

# Computer Science \> Computation and Language

</div>

<div class="header-breadcrumbs-mobile">

**arXiv:2611.21646** (cs)

</div>

<div id="content-inner">

<div id="abs">

<div class="dateline">

\[Submitted on 14 Oct 2026\]

</div>

# <span class="descriptor">Title:</span>Limite 1B - Violetto: Technical Report

<div class="authors">

<span class="descriptor">Authors:</span><a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Prignano,+M" rel="nofollow">Mario Prignano</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Cirillo,+G" rel="nofollow">Gabriele Cirillo</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Morosini,+A" rel="nofollow">Alessio Morosini</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Cerovaz,+L" rel="nofollow">Luca Cerovaz</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Bartolocci,+A" rel="nofollow">Alessandro Bartolocci</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Rodol%C3%A0,+E" rel="nofollow">Emanuele Rodolà</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Starace,+G" rel="nofollow">Giulio Starace</a>, <a href="https://arxiv.org/search/cs?searchtype=author&amp;query=Pappone,+F" rel="nofollow">Francesco Pappone</a>

</div>

<div id="download-button-info" hidden="">

View a PDF of the paper titled Limite 1B - Violetto: Technical Report, by Mario Prignano and 7 other authors

</div>

<a href="/pdf/2611.21646" class="mobile-submission-download">View PDF</a> <a href="https://arxiv.org/html/2611.21646v1" class="mobile-submission-download">HTML (experimental)</a>

> <span class="descriptor">Abstract:</span>We present Limite 1B - Violetto, a one-billion-parameter model designed for high-throughput mathematical reasoning. Limite is trained from scratch on 237 billion tokens from a carefully curated, mathematics-centric corpus and supports context lengths of up to 131k tokens. Its architecture and training recipe were developed together to maximize reasoning capability while keeping training and inference costs low. Post-training combines knowledge distillation, targeted supervised fine-tuning, and RLVR on a curated curriculum. Limite achieves 94.01% on AIME 2026 and 74.25% on BeyondAIME, placing it among models many times its size on our evaluation suite. The model is deliberately only lightly instruction-tuned: it is intended primarily as a single-turn mathematical solver and as a fast, parallel component of larger systems, rather than as a general-purpose assistant. We release the model, its base and value checkpoints, and an optimized serving implementation under the Apache 2.0 license.

<div class="metatable">

<table data-summary="Additional metadata">
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<tbody>
<tr>
<td class="tablecell label">Comments:</td>
<td class="tablecell comments mathjax">36 pages. Model, checkpoints and serving code: <a href="https://github.com/paradigma-inc/limite-violetto" class="link-external link-https" rel="external noopener nofollow">this https URL</a></td>
</tr>
<tr>
<td class="tablecell label">Subjects:</td>
<td class="tablecell subjects"><span class="primary-subject">Computation and Language (cs.CL)</span>; Machine Learning (cs.LG)</td>
</tr>
<tr>
<td class="tablecell label">Cite as:</td>
<td class="tablecell arxivid"><span class="arxivid"><a href="https://arxiv.org/abs/2611.21646">arXiv:2611.21646</a> [cs.CL]</span></td>
</tr>
<tr>
<td class="tablecell label"> </td>
<td class="tablecell arxividv">(or <span class="arxivid"> <a href="https://arxiv.org/abs/2611.21646v1">arXiv:2611.21646v1</a> [cs.CL]</span> for this version)</td>
</tr>
<tr>
<td class="tablecell label"> </td>
<td class="tablecell arxivdoi"><a href="https://doi.org/10.48550/arXiv.2611.21646" id="arxiv-doi-link">https://doi.org/10.48550/arXiv.2611.21646</a>
<div class="button-and-tooltip">
<img src="data:image/svg+xml;base64,PHN2ZyBoZWlnaHQ9IjE1IiByb2xlPSJwcmVzZW50YXRpb24iIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyIgdmlld2JveD0iMCAwIDUxMiA1MTIiPjxwYXRoIGZpbGw9ImN1cnJlbnRDb2xvciIgZD0iTTI1NiA4QzExOS4wNDMgOCA4IDExOS4wODMgOCAyNTZjMCAxMzYuOTk3IDExMS4wNDMgMjQ4IDI0OCAyNDhzMjQ4LTExMS4wMDMgMjQ4LTI0OEM1MDQgMTE5LjA4MyAzOTIuOTU3IDggMjU2IDh6bTAgMTEwYzIzLjE5NiAwIDQyIDE4LjgwNCA0MiA0MnMtMTguODA0IDQyLTQyIDQyLTQyLTE4LjgwNC00Mi00MiAxOC44MDQtNDIgNDItNDJ6bTU2IDI1NGMwIDYuNjI3LTUuMzczIDEyLTEyIDEyaC04OGMtNi42MjcgMC0xMi01LjM3My0xMi0xMnYtMjRjMC02LjYyNyA1LjM3My0xMiAxMi0xMmgxMnYtNjRoLTEyYy02LjYyNyAwLTEyLTUuMzczLTEyLTEydi0yNGMwLTYuNjI3IDUuMzczLTEyIDEyLTEyaDY0YzYuNjI3IDAgMTIgNS4zNzMgMTIgMTJ2MTAwaDEyYzYuNjI3IDAgMTIgNS4zNzMgMTIgMTJ2MjR6IiBjbGFzcyAvPjwvc3ZnPg==" /> <span class="visually-hidden">Focus to learn more</span>
<div id="more-info-desc-1" role="tooltip">
<span class="left-corner"></span> arXiv-issued DOI via DataCite (pending registration)
</div>
</div></td>
</tr>
</tbody>
</table>

</div>

</div>

</div>

<div class="submission-history">

## Submission history

From: Mario Prignano \[<a href="/show-email/e717ef46/2611.21646" rel="nofollow">view email</a>\]\
**\[v1\]** Wed, 14 Oct 2026 13:49:22 UTC (1,430 KB)\

</div>

</div>

<div class="extra-services">

<div class="full-text">

<span id="other"></span> <span class="descriptor">Full-text links:</span>

## Access Paper:

- <div id="download-button-info" hidden="">

  View a PDF of the paper titled Limite 1B - Violetto: Technical Report, by Mario Prignano and 7 other authors

  </div>

- <a href="/pdf/2611.21646" class="abs-button download-pdf" aria-describedby="download-button-info" accesskey="f">View PDF</a>

- <a href="https://arxiv.org/html/2611.21646v1" id="latexml-download-link" class="abs-button">HTML (experimental)</a>

- <a href="/src/2611.21646" class="abs-button download-eprint">TeX Source</a>

<div class="abs-license">

<a href="http://creativecommons.org/licenses/by/4.0/" class="has_license" title="Rights to this article"><img src="https://arxiv.org/icons/licenses/by-4.0.png" role="presentation" alt="license icon" /> <span>view license</span></a>

</div>

</div>

<div class="extra-third-party">

### Additional Features

- <a href="/audio/2611.21646" class="abs-button download-audio">Audio Summary</a>

</div>

<div class="browse">

### Current browse context:

<div class="current">

cs.CL

</div>

<div class="prevnext">

<span class="arrow"> <a href="/prevnext?id=2611.21646&amp;function=prev&amp;context=cs.CL" class="abs-button prev-url" accesskey="p" rel="nofollow" title="previous in cs.CL (accesskey p)">&lt; prev</a> </span> <span class="is-hidden-mobile">  \|  </span> <span class="arrow"> <a href="/prevnext?id=2611.21646&amp;function=next&amp;context=cs.CL" class="abs-button next-url" accesskey="n" rel="nofollow" title="next in cs.CL (accesskey n)">next &gt;</a> </span>\

</div>

<div class="list">

<a href="/list/cs.CL/new" class="abs-button abs-button-grey abs-button-small context-new" rel="nofollow">new</a> <span class="is-hidden-mobile"> \| </span> <a href="/list/cs.CL/recent" class="abs-button abs-button-grey abs-button-small context-recent" rel="nofollow">recent</a> <span class="is-hidden-mobile"> \| </span><a href="/list/cs.CL/2026-11" class="abs-button abs-button-grey abs-button-small context-id" rel="nofollow">2026-11</a>

</div>

<div class="abs-switch-cat">

Change to browse by:

<div class="switch context-change">

<a href="/abs/2611.21646?context=cs" rel="nofollow">cs</a>\
<a href="/abs/2611.21646?context=cs.LG" class="subclass" rel="nofollow">cs.LG</a>\

</div>

</div>

</div>

<div class="extra-ref-cite">

### References & Citations

- <a href="https://scixplorer.org/abs/arXiv:2611.21646" class="abs-button abs-button-small cite-ads">SciX</a>
- <a href="https://scholar.google.com/scholar_lookup?arxiv_id=2611.21646" class="abs-button abs-button-small cite-google-scholar" target="_blank" rel="noopener">Google Scholar</a>
- <a href="https://api.semanticscholar.org/arXiv:2611.21646" class="abs-button abs-button-small cite-semantic-scholar" target="_blank" rel="noopener">Semantic Scholar</a>

<div style="clear:both;">

</div>

</div>

<div class="extra-ref-cite">

export BibTeX citation

<span id="bib-cite-loading" hidden="true">Loading...</span>

</div>

<div id="bib-cite-modal" class="bib-modal" hidden="true">

<div class="bib-modal-content">

<div class="bib-modal-title">

## BibTeX formatted citation

×

</div>

<div>

</div>

<div>

Data provided by: <span id="bib-cite-source-api"></span>

</div>

</div>

</div>

<div class="bookmarks">

<div>

### Bookmark

</div>

<a href="http://www.bibsonomy.org/BibtexHandler?requTask=upload&amp;url=https://arxiv.org/abs/2611.21646&amp;description=Limite%201B%20-%20Violetto:%20Technical%20Report" class="abs-button abs-button-grey abs-button-small" title="Bookmark on BibSonomy"><img src="/static/browse/0.3.4/images/icons/social/bibsonomy.png" alt="BibSonomy" /></a> <a href="https://reddit.com/submit?url=https://arxiv.org/abs/2611.21646&amp;title=Limite%201B%20-%20Violetto:%20Technical%20Report" class="abs-button abs-button-grey abs-button-small" title="Bookmark on Reddit"><img src="/static/browse/0.3.4/images/icons/social/reddit.png" alt="Reddit" /></a>

</div>

</div>

<div id="labstabs">

<div class="labstabs" role="tablist" aria-label="arXivLabs tools">

Bibliographic Tools

<div id="tabpanel-one" class="tab labs-display-bib" role="tabpanel" aria-labelledby="tab-label-one">

# Bibliographic and Citation Tools

<div class="toggle">

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Bibliographic Explorer Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-bibex">Bibliographic Explorer</span> *([What is the Explorer?](https://info.arxiv.org/labs/showcase.html#arxiv-bibliographic-explorer))*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Connected Papers Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-connected-papers">Connected Papers</span> *(<a href="https://www.connectedpapers.com/about" target="_blank">What is Connected Papers?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Litmaps Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-litmaps">Litmaps</span> *(<a href="https://www.litmaps.co/" target="_blank">What is Litmaps?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">scite.ai Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-scite">scite Smart Citations</span> *(<a href="https://www.scite.ai/" target="_blank">What are Smart Citations?</a>)*

</div>

</div>

</div>

<div class="labs-content-placeholder labs-display" style="display: none;">

</div>

<div id="connectedpapers-output" style="min-height: 15px">

</div>

<div id="litmaps-open-in" style="min-height: 15px">

</div>

<div id="scite-open-in" style="min-height: 15px">

</div>

</div>

Code, Data, Media

<div id="tabpanel-two" class="tab" role="tabpanel" aria-labelledby="tab-label-two">

# Code, Data and Media Associated with this Article

<div class="toggle">

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">alphaXiv Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-alphaxiv">alphaXiv</span> *(<a href="https://alphaxiv.org/" target="_blank">What is alphaXiv?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Links to Code Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-cx">CatalyzeX Code Finder for Papers</span> *(<a href="https://www.catalyzex.com" target="_blank">What is CatalyzeX?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">DagsHub Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-dagshub">DagsHub</span> *(<a href="https://dagshub.com/" target="_blank">What is DagsHub?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">GotitPub Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-gotitpub">Gotit.pub</span> *(<a href="http://gotit.pub/faq" target="_blank">What is GotitPub?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Huggingface Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-huggingface">Hugging Face</span> *(<a href="https://huggingface.co/huggingface" target="_blank">What is Huggingface?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">ScienceCast Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-sciencecast">ScienceCast</span> *(<a href="https://sciencecast.org/welcome" target="_blank">What is ScienceCast?</a>)*

</div>

</div>

</div>

<div id="alphaxiv-output" style="display:none">

</div>

<div id="catalyzex-output" style="display:none">

</div>

<div id="dagshub-output" style="display:none">

</div>

<div id="gotitpub-output" style="display:none">

</div>

<div id="sciencecast-output" style="display:none">

</div>

<div id="huggingface-output" style="display:none">

</div>

</div>

Demos

<div id="tabpanel-demos" class="tab" role="tabpanel" aria-labelledby="labstabs-demos-label">

# Demos

<div class="toggle">

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Replicate Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-replicate">Replicate</span> *(<a href="https://replicate.com/docs/arxiv/about" target="_blank">What is Replicate?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Spaces Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-spaces">Hugging Face Spaces</span> *(<a href="https://huggingface.co/docs/hub/spaces" target="_blank">What is Spaces?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Spaces Toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-txyz">TXYZ.AI</span> *(<a href="https://txyz.ai" target="_blank">What is TXYZ.AI?</a>)*

</div>

</div>

</div>

<div id="replicate-output">

</div>

<div id="spaces-output">

</div>

<div id="txyz-output">

</div>

</div>

Related Papers

<div id="tabpanel-four" class="tab" role="tabpanel" aria-labelledby="tab-label-four">

# Recommenders and Search Tools

<div class="toggle">

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Link to Influence Flower</span>

</div>

<div class="column lab-name">

<span id="label-for-influenceflower">Influence Flower</span> *(<a href="https://influencemap.cmlab.dev/" target="_blank">What are Influence Flowers?</a>)*

</div>

</div>

<div class="columns is-mobile lab-row">

<div class="column lab-switch">

<span class="slider"></span> <span class="is-sr-only">Core recommender toggle</span>

</div>

<div class="column lab-name">

<span id="label-for-core">CORE Recommender</span> *([What is CORE?](https://core.ac.uk/services/recommender))*

</div>

</div>

</div>

<div id="influenceflower-output">

</div>

<div id="influenceflower-output-graph" style="display:none">

- <span class="btn tab-btn" onclick="openTab(event, 'tab-author')">Author</span>
- <span class="btn tab-btn" onclick="openTab(event, 'tab-venue')">Venue</span>
- <span class="btn tab-btn" onclick="openTab(event, 'tab-inst')">Institution</span>
- <span class="btn tab-btn" onclick="openTab(event, 'tab-topic')">Topic</span>

<div class="flower-tab-content">

<div id="tab-author" class="tab-flower active">

<img src="data:image/svg+xml;base64,PHN2ZyBpZD0iZmxvd2VyLWdyYXBoLWF1dGhvciI+PC9zdmc+" id="flower-graph-author" />

</div>

<div id="tab-venue" class="tab-flower">

<img src="data:image/svg+xml;base64,PHN2ZyBpZD0iZmxvd2VyLWdyYXBoLXZlbnVlIj48L3N2Zz4=" id="flower-graph-venue" />

</div>

<div id="tab-inst" class="tab-flower">

<img src="data:image/svg+xml;base64,PHN2ZyBpZD0iZmxvd2VyLWdyYXBoLWluc3QiPjwvc3ZnPg==" id="flower-graph-inst" />

</div>

<div id="tab-topic" class="tab-flower">

<img src="data:image/svg+xml;base64,PHN2ZyBpZD0iZmxvd2VyLWdyYXBoLXRvcGljIj48L3N2Zz4=" id="flower-graph-topic" />

</div>

</div>

</div>

<div id="coreRecommenderOutput">

</div>

<div id="iarxivOutput">

</div>

</div>

About arXivLabs

<div id="tabpanel-five" class="tab" role="tabpanel" aria-labelledby="tab-label-five">

<div class="columns">

<div class="column">

# arXivLabs: experimental projects with community collaborators

arXivLabs is a framework that allows collaborators to develop and share new arXiv features directly on our website.

Both individuals and organizations that work with arXivLabs have embraced and accepted our values of openness, community, excellence, and user data privacy. arXiv is committed to these values and only works with partners that adhere to them.

Have an idea for a project that will add value for arXiv's community? [**Learn more about arXivLabs**](https://info.arxiv.org/labs/index.html).

</div>

<div class="column is-narrow is-full-mobile">

![](data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHJvbGU9InByZXNlbnRhdGlvbiIgdmlld2JveD0iMCAwIDYzNS41NzIgODExIj48cGF0aCBkPSJNMTc1LjYgNjc2djI3aC0yN3YtMjd6bS01NCAyN3YyN2gyN3YtMjd6bS0yNyAyN3YyN2gyN3YtMjd6bTM5Ni01NHYyN2gtMjd2LTI3em0wIDI3djI3aDI3di0yN3ptMjcgMjd2MjdoMjd2LTI3em0tMjctNDE0aDI3djI3aC0yN3ptMjcgMGgyN3YtMjdoLTI3em0yNy0yN2gyN3YtMjdoLTI3em0tMzk2IDQ1aC0yN3YtMjdoMjd6bS0yNy01NGgtMjd2MjdoMjd6bS0yNy0yN2gtMjd2MjdoMjd6IiAvPjxwYXRoIGQ9Ik05NC42IDczMHYyN2gtMjd2LTI3em00NzcgMHYyN2gtMjd2LTI3em0tMjctNDk1aDI3djI3aC0yN3ptLTQ1MCAxOGgtMjd2LTI3aDI3em00NzcgOWgyN3YyN2gtMjd6bS01NCA0OTVoMjd2MjdoLTI3em0tNDIzIDBoMjd2MjdoLTI3em0tNTQtNTA0aDI3djI3aC0yN3oiIGZpbGw9IiM2NjYiIC8+PHBhdGggZD0iTTY3LjYgNzMwdjI3aC0yN3YtMjd6bTU0IDU0djI3aC0yN3YtMjd6bTAtMTA4djI3aDI3di0yN3ptLTI3IDI3djI3aDI3di0yN3ptLTgxIDB2MjdoMjd2LTI3em01ODUgMjd2MjdoLTI3di0yN3ptLTEwOC01NHYyN2gyN3YtMjd6bTI3IDI3djI3aDI3di0yN3ptODEgMHYyN2gyN3YtMjd6bS01NC00OTVoMjd2MjdoLTI3em0tNTQgMTA4aDI3di0yN2gtMjd6bTI3LTI3aDI3di0yN2gtMjd6bTAtODFoMjd2LTI3aC0yN3ptLTQyMyAxOGgtMjd2LTI3aDI3em01NCA1NGgtMjd2MjdoMjd6bS0yNy0yN2gtMjd2MjdoMjd6bTAtODFoLTI3djI3aDI3em00MjMgNjEydjI3aC0yN3YtMjd6bTgxLTUyMnYyN2gtMjd2LTI3em0tNTg1LTl2MjdoLTI3di0yN3oiIGZpbGw9IiM5OTkiIC8+PHBhdGggZD0iTTk0LjYgNzg0djI3aC0yN3YtMjd6bS0yNy0yN3YyN2gyN3YtMjd6bS0yNy01NHYyN2gyN3YtMjd6bTI3IDB2MjdoMjd2LTI3em0wLTI3djI3aDI3di0yN3ptMjcgMHYyN2gyN3YtMjd6bTAtMjd2MjdoMjd2LTI3em0yNyAwdjI3aDI3di0yN3ptLTEwOCA4MXYyN2gyN3YtMjd6bTU1OCA1NHYyN2gtMjd2LTI3em0tMjctMjd2MjdoMjd2LTI3em0yNy01NHYyN2gyN3YtMjd6bS0yNyAwdjI3aDI3di0yN3ptMC0yN3YyN2gyN3YtMjd6bS0yNyAwdjI3aDI3di0yN3ptMC0yN3YyN2gyN3YtMjd6bS0yNyAwdjI3aDI3di0yN3ptMTA4IDgxdjI3aDI3di0yN3ptMC00OTVoMjd2MjdoLTI3em0tMjcgMjdoMjd2LTI3aC0yN3ptLTU0LTI3aDI3di0yN2gtMjd6bTAgMjdoMjd2LTI3aC0yN3ptLTI3IDBoMjd2LTI3aC0yN3ptMCAyN2gyN3YtMjdoLTI3em0tMjcgMGgyN3YtMjdoLTI3em0wIDI3aDI3di0yN2gtMjd6bTgxLTEwOGgyN3YtMjdoLTI3em0tNTA0IDQ1aC0yN3YtMjdoMjd6bTI3LTI3aC0yN3YyN2gyN3ptNTQtMjdoLTI3djI3aDI3em0wIDI3aC0yN3YyN2gyN3ptMjcgMGgtMjd2MjdoMjd6bTAgMjdoLTI3djI3aDI3em0yNyAwaC0yN3YyN2gyN3ptMCAyN2gtMjd2MjdoMjd6bS04MS0xMDhoLTI3djI3aDI3eiIgZmlsbD0iI2NjYyIgLz48cGF0aCBkPSJNNTk4LjYgNjY1LjFINDEuNUMtNzYuNSA2NjcgMTc2IDI4MC4yIDE3NiAyODAuMmg1M2E0Ni41IDQ2LjUgMCAwMTYyLjgtNTYuMyAyOS4yIDI5LjIgMCAxMTI4LjUgMzUuOWgtMWE0Ni41IDQ2LjUgMCAwMS0xLjUgMjAuM2wxNDIuNS0uMXMyNTUuMyAzODcgMTM4LjMgMzg1LjF6TTI5MSAxODFhMjkuMyAyOS4zIDAgMTAtMjkuMi0yOS4zQTI5LjMgMjkuMyAwIDAwMjkxIDE4MXptNjUuNC02Ni44YTIyLjQgMjIuNCAwIDEwLTIyLjUtMjIuNCAyMi40IDIyLjQgMCAwMDIyLjUgMjIuNHoiIGZpbGw9IiNmYzAiIC8+PHBhdGggZD0iTTI0NS41IDE3MlYxMGgxNTN2MTYyczMyNCA0OTUgMTk4IDQ5NWgtNTU4Yy0xMjYgMCAyMDctNDk1IDIwNy00OTV6bTEyNiA1NGg1Nm0tMTMgNzJoNTZtLTkgNzJoNTZtLTIwIDcyaDU2bS0yMiA3Mmg1Nm0tMjkgNzJoNTZtLTQ1Ny00NWMyMC44IDQxLjcgODcuMyA4MSAxNjAuNyA4MSA3Mi4xIDAgMTQyLjEtMzguMiAxNjMuNC04MSIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjMDAwIiBzdHJva2UtbWl0ZXJsaW1pdD0iMTAiIHN0cm9rZS13aWR0aD0iMjAiIC8+PHBhdGggZD0iTTI3My4zIDQyMS43YzAgMzEtOS44IDU2LjMtMjEuOSA1Ni4zcy0yMS44LTI1LjItMjEuOC01Ni4zIDkuOC01Ni4zIDIxLjgtNTYuMyAyMS45IDI1LjIgMjEuOSA1Ni4zem0xMTQuNC01Ni4zYy0xMiAwLTIxLjggMjUuMi0yMS44IDU2LjNzOS43IDU2LjMgMjEuOCA1Ni4zIDIxLjktMjUuMiAyMS45LTU2LjMtOS44LTU2LjMtMjEuOS01Ni4zek0xNTAuMSA1MjYuNmMtMTguMiA2LjctMjcuNSAyMi45LTIzLjIgMzAuMnMxNC44LTUuNSAzMy0xMi4yIDM3LjQtNC45IDMzLTEyLjItMjQuNS0xMi42LTQyLjgtNS44em0yOTYgNS44Yy00LjIgNy4zIDE0LjkgNS41IDMzLjEgMTIuMnMyOC43IDE5LjUgMzMgMTIuMi01LTIzLjUtMjMuMi0zMC4yLTM4LjUtMS41LTQyLjggNS44eiIgLz48L3N2Zz4=)

</div>

</div>

</div>

</div>

</div>

<div class="endorsers">

<a href="/auth/show-endorsers/2611.21646" class="endorser-who" rel="nofollow">Which authors of this paper are endorsers?</a> \| <a href="javascript:setMathjaxCookie()" id="mathjax_toggle">Disable MathJax</a> ([What is MathJax?](https://info.arxiv.org/help/mathjax.html)) <span class="help" style="font-style: normal; float: right; margin-top: 0; margin-right: 1em;"></span>

</div>

</div>

</div>
