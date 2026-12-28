---
source_url: https://distill.pub/2020/circuits
ingested: 2026-12-28
kind: web-capture
sha256: 691654f18e5a20be2835f235fa109546b5088b63f2915d9778ebbe27b89097c3
---
<style>
distill-header {
  position: relative;
  height: 60px;
  background-color: hsl(200, 60%, 15%);
  width: 100%;
  box-sizing: border-box;
  z-index: 2;
  color: rgba(0, 0, 0, 0.8);
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.05);
}
distill-header .content {
  height: 70px;
  grid-column: page;
}
distill-header a {
  font-size: 16px;
  height: 60px;
  line-height: 60px;
  text-decoration: none;
  color: rgba(255, 255, 255, 0.8);
  padding: 22px 0;
}
distill-header a:hover {
  color: rgba(255, 255, 255, 1);
}
distill-header svg {
  width: 24px;
  position: relative;
  top: 4px;
  margin-right: 2px;
}
@media(min-width: 1080px) {
  distill-header {
    height: 70px;
  }
  distill-header a {
    height: 70px;
    line-height: 70px;
    padding: 28px 0;
  }
  distill-header .logo {
  }
}
distill-header svg path {
  fill: none;
  stroke: rgba(255, 255, 255, 0.8);
  stroke-width: 3px;
}
distill-header .logo {
  font-size: 17px;
  font-weight: 200;
}
distill-header .nav {
  float: right;
  font-weight: 300;
}
distill-header .nav a {
  font-size: 12px;
  margin-left: 24px;
  text-transform: uppercase;
}
</style>

<div class="content">

<a href="/" class="logo"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSItNjA3IDQxOSA2NCA2NCI+CiAgPHBhdGggZD0iTS01NzMuNCw0NzguOWMtOCwwLTE0LjYtNi40LTE0LjYtMTQuNXMxNC42LTI1LjksMTQuNi00MC44YzAsMTQuOSwxNC42LDMyLjgsMTQuNiw0MC44Uy01NjUuNCw0NzguOS01NzMuNCw0NzguOXoiIC8+Cjwvc3ZnPg==" /> Distill</a>

[About](/about/) [Prize](/prize/) [Submit](/journal/)

</div>

# Thread: *Circuits*

What can we learn if we invest heavily in reverse engineering a single neural network?

<style>
    .authors-affiliations {
      display: none;
    }
  </style>

<div class="byline grid">

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="http://nickcammarata.com" class="name">Nick Cammarata</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="http://shancarter.com" class="name">Shan Carter</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="http://gabgoh.github.io" class="name">Gabriel Goh</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="https://colah.github.io" class="name">Chris Olah</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="https://schubert.io/" class="name">Ludwig Schubert</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<a href="https://csvoss.com/" class="name">Chelsea Voss</a>

<a href="https://openai.com" class="affiliation">OpenAI</a>

<span class="name">Ben Egan</span>

<a href="https://mtroyal.ca/" class="affiliation">Mount Royal University</a>

<a href="https://greentfrapp.github.io/" class="name">Swee Kiat Lim</a>

<a href="https://stanford.edu/" class="affiliation">Stanford University</a>

</div>

<div>

### Published

March 10, 2020

</div>

<div>

### DOI

[10.23915/distill.00024](https://doi.org/10.23915/distill.00024)

</div>

</div>

In the original narrative of deep learning, each neuron builds progressively more abstract, meaningful features by composing features in the preceding layer. In recent years, there’s been some skepticism of this view, but what happens if you take it really seriously?

InceptionV1 is a classic vision model with around 10,000 unique neurons — a large number, but still on a scale that a group effort could attack. What if you simply go through the model, neuron by neuron, trying to understand each one and the connections between them? The circuits collaboration aims to find out.

## Articles & Comments

The natural unit of publication for investigating circuits seems to be short papers on individual circuits or small families of features. Compared to normal machine learning papers, this is a small and unusual topic for a paper.

To facilitate exploration of this direction, Distill is inviting a “thread” of short articles on circuits, interspersed with critical commentary by experts in adjacent fields. The thread will be a living document, with new articles added over time, organized through an open slack channel (#circuits in the [Distill slack](http://slack.distill.pub)). Content in this thread should be seen as early stage exploratory research.

Articles and comments are presented below in chronological order:

<div id="commentaries" class="articles">

<div class="icon">

</div>

<div>

### [Zoom In: An Introduction to Circuits](zoom-in/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://colah.github.io/" class="name">Chris Olah</a>, <a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>, <a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="http://shancarter.com/" class="name">Shan Carter</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

Does it make sense to treat individual neurons and the connections between them as a serious object of study? This essay proposes three claims which, if true, might justify serious inquiry into them: the existence of meaningful features, the existence of meaningful circuits between features, and the universality of those features and circuits.\
\
It also discuses historical successes of science “zooming in,” whether we should be concerned about this research being qualitative, and approaches to rigorous investigation.\
\
<a href="zoom-in/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [An Overview of Early Vision in InceptionV1](early-vision/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://colah.github.io/" class="name">Chris Olah</a>, <a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>, <a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="http://shancarter.com/" class="name">Shan Carter</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

An overview of all the neurons in the first five layers of InceptionV1, organized into a taxonomy of “neuron groups.” This article sets the stage for future deep dives into particular aspects of early vision.\
\
<a href="early-vision/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Curve Detectors](curve-detectors/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>, <a href="http://shancarter.com/" class="name">Shan Carter</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

Every vision model we’ve explored in detail contains neurons which detect curves. Curve detectors is the first in a series of three articles exploring this neuron family in detail.\
\
<a href="curve-detectors/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Naturally Occurring Equivariance in Neural Networks](equivariance/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://colah.github.io/" class="name">Chris Olah</a>, <a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="https://csvoss.com/" class="name">Chelsea Voss</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

Neural networks naturally learn many transformed copies of the same feature, connected by symmetric weights.\
\
<a href="equivariance/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [High-Low Frequency Detectors](frequency-edges/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="https://csvoss.com/" class="name">Chelsea Voss</a>, <a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

A family of early-vision neurons reacting to directional transitions from high to low spatial frequency.\
\
<a href="frequency-edges/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Curve Circuits](curve-circuits/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="http://nickcammarata.com/" class="name">Nick Cammarata</a>, <a href="http://gabgoh.github.io/" class="name">Gabriel Goh</a>, <a href="http://shancarter.com/" class="name">Shan Carter</a>, <a href="https://csvoss.com/" class="name">Chelsea Voss</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

We reverse engineer a non-trivial learned algorithm from the weights of a neural network and use its core ideas to craft an artificial artificial neural network from scratch that reimplements it.\
\
<a href="curve-circuits/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Visualizing Weights](visualizing-weights/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://csvoss.com" class="name">Chelsea Voss</a>, <a href="http://nickcammarata.com" class="name">Nick Cammarata</a>, <a href="https://gabgoh.github.io" class="name">Gabriel Goh</a>, <a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, Ben Egan, <a href="https://greentfrapp.github.io/" class="name">Swee Kiat Lim</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>, <a href="https://mtroyal.ca" class="affiliation">Mount Royal University</a>, <a href="https://stanford.edu" class="affiliation">Stanford University</a>

</div>

</div>

We present techniques for visualizing, contextualizing, and understanding neural network weights.\
\
<a href="visualizing-weights/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Branch Specialization](branch-specialization/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://csvoss.com" class="name">Chelsea Voss</a>, <a href="https://gabgoh.github.io" class="name">Gabriel Goh</a>, <a href="http://nickcammarata.com" class="name">Nick Cammarata</a>, <a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

When a neural network layer is divided into multiple branches, neurons self-organize into coherent groupings.\
\
<a href="branch-specialization/" class="continue">Read Full Article</a>

<div class="icon">

</div>

<div>

### [Weight Banding](weight-banding/)

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://twitter.com/mpetrov" class="name">Michael Petrov</a>, <a href="https://csvoss.com" class="name">Chelsea Voss</a>, <a href="https://schubert.io/" class="name">Ludwig Schubert</a>, <a href="http://nickcammarata.com" class="name">Nick Cammarata</a>, <a href="https://gabgoh.github.io" class="name">Gabriel Goh</a>, <a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://openai.com/" class="affiliation">OpenAI</a>

</div>

</div>

Weights in the final layer of common visual models appear as horizontal bands. We investigate how and why.\
\
<a href="weight-banding/" class="continue">Read Full Article</a>

</div>

<div class="info">

#### This is a living document

Expect more articles on this topic, along with critical comments from experts.

</div>

## Get Involved

The Circuits thread is open to articles exploring individual features, circuits, and their organization within neural networks. Critical commentary and discussion of existing articles is also welcome. The thread is organized through the open `#circuits` channel on the [Distill slack](http://slack.distill.pub). Articles can be suggested there, and will be included at the discretion of previous authors in the thread, or in the case of disagreement by an uninvolved editor.

If you would like get involved but don’t know where to start, small projects may be available if you ask in the channel.

## About the Thread Format

Part of Distill’s mandate is to experiment with new forms of scientific publishing. We believe that that reconciling faster and more continuous approaches to publication with review and discussion is an important open problem in scientific publishing.

Threads are collections of short articles, experiments, and critical commentary around a narrow or unusual research topic, along with a slack channel for real time discussion and collaboration. They are intended to be earlier stage than a full Distill paper, and allow for more fluid publishing, feedback and discussion. We also hope they’ll allow for wider participation. Think of a cross between a Twitter thread, an academic workshop, and a book of collected essays.

Threads are very much an experiment. We think it’s possible they’re a great format, and also possible they’re terrible. We plan to trial two such threads and then re-evaluate our thought on the format.

### Citation Information

If you wish to cite this thread as a whole, citation information can be found below. The author order is all participants in the thread in alphabetical order. Since this is a living document, the citation may add additional authors as it evolves. You can also cite individual articles using the citation information provided at the bottom of the corresponding article.

<style>
  distill-appendix {
    contain: layout style;
  }

  distill-appendix .citation {
    font-size: 11px;
    line-height: 15px;
    border-left: 1px solid rgba(0, 0, 0, 0.1);
    padding-left: 18px;
    border: 1px solid rgba(0,0,0,0.1);
    background: rgba(0, 0, 0, 0.02);
    padding: 10px 18px;
    border-radius: 3px;
    color: rgba(150, 150, 150, 1);
    overflow: hidden;
    margin-top: -12px;
    white-space: pre-wrap;
    word-wrap: break-word;
  }

  distill-appendix > * {
    grid-column: text;
  }
</style>

### Updates and Corrections

If you see mistakes or want to suggest changes, please [create an issue on GitHub](https://github.com/distillpub/post--circuits-overview/issues/new).

### Reuse

Diagrams and text are licensed under Creative Commons Attribution [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the <a href="https://github.com/distillpub/post--circuits-overview" class="github">source available on GitHub</a>, unless noted otherwise. The figures that have been reused from other sources don’t fall under this license and can be recognized by a note in their caption: “Figure from …”.

### Citation

For attribution in academic contexts, please cite this work as

``` citation
Cammarata, et al., "Thread: Circuits", Distill, 2020.
```

BibTeX citation

``` citation
@article{cammarata2020thread:,
  author = {Cammarata, Nick and Carter, Shan and Goh, Gabriel and Olah, Chris and Petrov, Michael and Schubert, Ludwig and Voss, Chelsea and Egan, Ben and Lim, Swee Kiat},
  title = {Thread: Circuits},
  journal = {Distill},
  year = {2020},
  note = {https://distill.pub/2020/circuits},
  doi = {10.23915/distill.00024}
}
```

<style>

:host {
  color: rgba(255, 255, 255, 0.5);
  font-weight: 300;
  padding: 2rem 0;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  background-color: hsl(180, 5%, 15%); /*hsl(200, 60%, 15%);*/
  text-align: left;
  contain: content;
}

.footer-container .logo svg {
  width: 24px;
  position: relative;
  top: 4px;
  margin-right: 2px;
}

.footer-container .logo svg path {
  fill: none;
  stroke: rgba(255, 255, 255, 0.8);
  stroke-width: 3px;
}

.footer-container .logo {
  font-size: 17px;
  font-weight: 200;
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  margin-right: 6px;
}

.footer-container {
  grid-column: text;
}

.footer-container .nav {
  font-size: 0.9em;
  margin-top: 1.5em;
}

.footer-container .nav a {
  color: rgba(255, 255, 255, 0.8);
  margin-right: 6px;
  text-decoration: none;
}

</style>

<div class="footer-container">

<a href="/" class="logo"><img src="data:image/svg+xml;base64,PHN2ZyB2aWV3Ym94PSItNjA3IDQxOSA2NCA2NCI+CiAgPHBhdGggZD0iTS01NzMuNCw0NzguOWMtOCwwLTE0LjYtNi40LTE0LjYtMTQuNXMxNC42LTI1LjksMTQuNi00MC44YzAsMTQuOSwxNC42LDMyLjgsMTQuNiw0MC44Uy01NjUuNCw0NzguOS01NzMuNCw0NzguOXoiIC8+Cjwvc3ZnPg==" /> Distill</a> is dedicated to clear explanations of machine learning

<div class="nav">

[About](https://distill.pub/about/) [Submit](https://distill.pub/journal/) [Prize](https://distill.pub/prize/) [Archive](https://distill.pub/archive/) [RSS](https://distill.pub/rss.xml) [GitHub](https://github.com/distillpub) [Twitter](https://twitter.com/distillpub)      ISSN 2476-0757

</div>

</div>
