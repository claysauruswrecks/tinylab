---
source_url: https://distill.pub/2020/growing-ca/
ingested: 2026-12-28
kind: web-capture
sha256: 7a01160d13107b3c90dc4d8d22f2212878a6e0bc8c404cb991a202bced3b631c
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

<style>
    /* ****************************************
       * Thread Info
       ******************************************/

    .thread-info {
      background-color: hsl(54, 78%, 96%);
      border-left: solid hsl(54, 33%, 67%) 1px;
      padding: 1em;
      color: hsla(0, 0%, 0%, 0.67);
    }

    #thread-nav {
      margin-top: 20;
      margin-bottom: 1.5rem;
      display: grid;
      grid-template-columns: 45px 2fr 3fr;
      grid-template-areas:
        'thread-icon explanation explanation '
        'thread-icon prev next';
      grid-column-gap: 1.5em;
    }

    @media (min-width: 768px) {
      #thread-nav {
        grid-template-columns: 65px 3fr 2fr;
      }
    }

    #thread-nav .thread-icon {
      grid-area: thread-icon;
      padding: 0.5em;
      justify-self: center;
    }

    #thread-nav .explanation {
      grid-area: explanation;
      font-size: 85%;
      color: hsl(0, 0%, 0.33);
    }

    #thread-nav .prev {
      grid-area: prev;
    }

    #thread-nav .prev::before {
      content: '← Previous Article';
    }

    #thread-nav .overview {
      scroll-behavior: smooth;
    }

    #thread-nav .overview::before {
      content: '↑';
      white-space: nowrap;
      margin-right: 0.5em;
    }

    #thread-nav .next {
      grid-area: next;
      scroll-behavior: smooth;
    }

    #thread-nav .next::before {
      content: 'Next Article →';
    }

    #thread-nav .next::before,
    #thread-nav .prev::before {
      display: block;
      white-space: nowrap;
      padding: 0.5em 0;
      font-size: 80%;
      font-weight: bold;
      margin-top: 0px;
      margin-right: 0.5em;
      text-transform: uppercase;
    }

    #thread-nav .prev,
    #thread-nav .next,
    #thread-nav .overview {
      font-size: 80%;
      line-height: 1.5em;
      font-weight: 600;
      border-bottom: none;
      color: #2e6db7;
      /* margin-top: 0.25em; */
      letter-spacing: 0.25px;
    }

    figure {
      text-align: center;
      margin-bottom: 0.5em;
      margin-top: 0.5em;
    }
    figure img {
      max-width: 100%;
      width: unset;
    }
    video {
      max-width: 100%;
    }
    .colab-root {
      display: inline-block;
      background: rgba(255, 255, 255, 0.75);
      padding: 4px 8px;
      border-radius: 4px;
      font-size: 11px !important;
      text-decoration: none;
      color: #aaa;
      border: none;
      font-weight: 300;
      border: solid 1px rgba(0, 0, 0, 0.08);
      border-bottom-color: rgba(0, 0, 0, 0.15);
      text-transform: uppercase;
      line-height: 16px;
    }

    span.colab-span {
      background-image: url(images/colab.svg);
      background-repeat: no-repeat;
      background-size: 20px;
      background-position-y: 2px;
      display: inline-block;
      padding-left: 24px;
      border-radius: 4px;
      text-decoration: none;
    }

    a.colab-root:hover {
      color: #666;
      background: white;
      border-color: rgba(0, 0, 0, 0.2);
    }

    /* TOC */
    @media (max-width: 1000px) {
      d-contents {
        justify-self: start;
        align-self: start;
        grid-column-start: 2;
        grid-column-end: 6;
        padding-bottom: 0.5em;
        margin-bottom: 1em;
        padding-left: 0.25em;
        border-bottom: 1px solid rgba(0, 0, 0, 0.1);
        border-bottom-width: 1px;
        border-bottom-style: solid;
        border-bottom-color: rgba(0, 0, 0, 0.1);
      }
    }

    @media (min-width: 1000px) {
      d-contents {
        align-self: start;
        grid-column-start: 1;
        grid-column-end: 4;
        justify-self: end;
        padding-right: 3em;
        padding-left: 2em;
        border-right: 1px solid rgba(0, 0, 0, 0.1);
        border-right-width: 1px;
        border-right-style: solid;
        border-right-color: rgba(0, 0, 0, 0.1);
      }
    }

    @media (min-width: 1180px) {
      d-contents {
        grid-column-start: 1;
        grid-column-end: 4;
        justify-self: end;
        padding-right: 3em;
        padding-left: 2em;
        border-right: 1px solid rgba(0, 0, 0, 0.1);
        border-right-width: 1px;
        border-right-style: solid;
        border-right-color: rgba(0, 0, 0, 0.1);
      }
    }

    d-contents nav h3 {
      margin-top: 0;
      margin-bottom: 1em;
    }

    d-contents nav a {
      color: rgba(0, 0, 0, 0.8);
      border-bottom: none;
      text-decoration: none;
    }

    d-contents li {
      list-style-type: none;
    }

    d-contents ul {
      padding-left: 1em;
    }

    d-contents nav ul li {
      margin-bottom: 0.25em;
    }

    d-contents nav a:hover {
      text-decoration: underline solid rgba(0, 0, 0, 0.6);
    }

    d-contents nav ul {
      margin-top: 0;
      margin-bottom: 6px;
    }

    d-contents nav > div {
      display: block;
      outline: none;
      margin-bottom: 0.5em;
    }

    d-contents nav > div > a {
      font-size: 13px;
      font-weight: 600;
    }

    d-contents nav > div > a:hover,
    d-contents nav > ul > li > a:hover {
      text-decoration: none;
    }

    /* code blocks to margins */
    @media (min-width: 1600px) {
      d-code {
        margin-top: -10px;
        grid-column-start: 12;
        grid-column-end: 14;
      }
    }
    /* so title is on one line */
    d-title h1,
    d-title p {
      grid-column: middle;
    }
  </style>

# Growing Neural Cellular Automata

Differentiable Model of Morphogenesis

![](data:image/svg+xml;base64,PHN2ZyBzdHlsZT0iZGlzcGxheTogbm9uZTsiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CiAgICA8c3ltYm9sIGlkPSJwbGF5SWNvbiIgdmlld2JveD0iMCAwIDI0IDI0Ij48cGF0aCBkPSJNOCA1djE0bDExLTd6IiAvPjxwYXRoIGQ9Ik0wIDBoMjR2MjRIMHoiIGZpbGw9Im5vbmUiIC8+PC9zeW1ib2w+CiAgICA8c3ltYm9sIGlkPSJwYXVzZUljb24iIHZpZXdib3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTYgMTloNFY1SDZ2MTR6bTgtMTR2MTRoNFY1aC00eiIgLz48cGF0aCBkPSJNMCAwaDI0djI0SDB6IiBmaWxsPSJub25lIiAvPjwvc3ltYm9sPgogICAgPHN5bWJvbCBpZD0icmVzZXRJY29uIiB2aWV3Ym94PSIwIDAgMjQgMjQiPjxwYXRoIGQ9Ik0wIDBoMjR2MjRIMHoiIGZpbGw9Im5vbmUiIC8+PHBhdGggZD0iTTEyIDVWMUw3IDZsNSA1VjdjMy4zMSAwIDYgMi42OSA2IDZzLTIuNjkgNi02IDYtNi0yLjY5LTYtNkg0YzAgNC40MiAzLjU4IDggOCA4czgtMy41OCA4LTgtMy41OC04LTgtOHoiIC8+PC9zeW1ib2w+Cjwvc3ZnPg==) <style>
#demo {
    font-size: 14px;
    user-select: none;
    grid-template-columns: auto;
    grid-template-rows: auto auto auto;
    grid-auto-flow: column;
    row-gap: 10px;
}

.hint a {
  color: inherit;
}

@media (min-width: 1000px) {
  #demo {
    grid-template-columns: 1fr 300px;
    grid-template-rows: auto auto;
  }
  #demo-controls {
    grid-row: 1/3;
  }
}

#demo-canvas {
    border: 1px solid lightgrey;
    image-rendering: pixelated;
    touch-action: none;
    width: 100%;
}

#demo-controls {
    line-height: 1em;
    display: grid;
    grid-template-columns: 120px auto;
    grid-template-rows: auto 60px 80px 75px 1fr;
    row-gap: 20px;
    overflow: hidden;
}

@media (min-width: 1000px){
  #demo-controls {
    grid-template-rows: auto 60px 80px 100px 1fr;
  }
}

#pattern-selector {
    grid-column: 1/3;
    display: grid;
    grid-template-columns: repeat(5, auto);
    justify-items: center;
}
@media (max-width: 1000px) and  (min-width: 500px) {
  #pattern-selector {
    grid-template-columns: repeat(10, auto);
  }
}

#pattern-selector * {
    width: 40px;
    height: 40px;
    background-image: url('images/emoji.png');
    cursor: pointer;
}
.icon {
    width: 30px; height: 30px;
    background: steelblue;
    fill: white;
    border-radius: 20px;
    padding: 5px;
    margin: 2px;
    cursor: pointer;
}
#model-selector {
    line-height: 1.4em;
}
#demo-tip{
    display: grid;
    grid-template-columns: 40px auto;
    align-items: center;
    column-gap: 10px;
    margin-bottom: 20px;
}
#pointer {
    width: 40px;
}
#status {
    font-size: 12px;
    color: rgba(0, 0, 0, 0.6);
    font-family: monospace;
}
#model-hints {
    color: rgba(0, 0, 0, 0.6);
    grid-column: 1/3;
}
#model-hints span {
    display: none;
}
.hint {
    color: rgba(0, 0, 0, 0.6);
    line-height: 1.4em;
    user-select: text;
}

input[type=range] {
  -webkit-appearance: none; /* Hides the slider so that custom slider can be made */
  width: 95%; /* Specific width is required for Firefox. */
  background: transparent; /* Otherwise white in Chrome */
  margin-bottom: 8px;
}

.hint a {
  font-size: 90%;
}

@media (max-width: 350px) {
  .hint a {
    font-size: 75%;
  }
}

input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
}

input[type=range]:focus {
  outline: none; /* Removes the blue border. You should probably do some kind of focus styling for accessibility reasons though. */
}

input[type=range]::-ms-track {
  width: 100%;
  cursor: pointer;

  /* Hides the slider so custom styles can be added */
  background: transparent;
  border-color: transparent;
  color: transparent;
}

/* Thumb */

/* Special styling for WebKit/Blink */
input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
  height: 14px;
  width: 14px;
  border-radius: 50%;
  background: steelblue;
  cursor: pointer;
  margin-top: -6px; /* You need to specify a margin in Chrome, but in Firefox and IE it is automatic */
}

/* All the same stuff for Firefox */
input[type=range]::-moz-range-thumb {
  height: 14px;
  width: 14px;
  border-radius: 50%;
  background: steelblue;
  cursor: pointer;
  border: none;
}

/* All the same stuff for IE */
input[type=range]::-ms-thumb {
  height: 14px;
  width: 14px;
  border-radius: 50%;
  background: grey;
  cursor: pointer;
}

/* Track */

input[type=range]::-webkit-slider-runnable-track {
  width: 100%;
  height: 3px;
  cursor: pointer;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 2px;
  border: none;
}

input[type=range]:focus::-webkit-slider-runnable-track {
  background: rgba(0, 0, 0, 0.15);
}

input[type=range]::-moz-range-track {
  width: 100%;
  height: 3px;
  cursor: pointer;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 2px;
  border: none;
}

input[type=range]::-ms-track {
  width: 100%;
  height: 3px;
  cursor: pointer;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 2px;
  border: none;
}
input[type=range]::-ms-fill-lower {
  background: rgba(0, 0, 0, 0.1);
}
input[type=range]:focus::-ms-fill-lower {
  background: rgba(0, 0, 0, 0.1);
}
input[type=range]::-ms-fill-upper {
  background: rgba(0, 0, 0, 0.1);
}
input[type=range]:focus::-ms-fill-upper {
  background: rgba(0, 0, 0, 0.1);
}

input[type="radio"] {
    background-color: steelblue;
}

#colab-hero-div { 
  grid-column: 1/3;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  border-top-width: 1px;
  border-top-style: solid;
  border-top-color: rgba(0, 0, 0, 0.1);
  padding-top: 15px;
}

#colab-hero {
  margin: auto;
  display: block;
  text-align: center;
  width: 200px;
  height: 16px;
}

</style>

<div id="demo" class="l-body-outset grid">

<div id="demo-tip">

<img src="images/pointer.svg" id="pointer" />

<div class="hint">

Click or tap the image to erase the part of the pattern and see it regenerate. Double clicking places a new seed cell on the grid.

</div>

</div>

<div id="demo-controls">

<div id="pattern-selector">

</div>

<div>

<span id="play-pause"> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iaWNvbiIgaWQ9InBsYXkiPjx1c2UgeGxpbms6aHJlZj0iI3BsYXlJY29uIiAvPjwvc3ZnPg==" id="play" class="icon" /> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iaWNvbiIgaWQ9InBhdXNlIiBzdHlsZT0iZGlzcGxheTogbm9uZTsiPjx1c2UgeGxpbms6aHJlZj0iI3BhdXNlSWNvbiIgLz48L3N2Zz4=" id="pause" class="icon" /> </span> <img src="data:image/svg+xml;base64,PHN2ZyBjbGFzcz0iaWNvbiIgaWQ9InJlc2V0Ij48dXNlIHhsaW5rOmhyZWY9IiNyZXNldEljb24iIC8+PC9zdmc+" id="reset" class="icon" />

</div>

<div>

Speed: <span id="speedLabel"></span>\
\

<div id="status">

Step <span id="stepCount"></span> (<span id="ips"></span> step/s)

</div>

</div>

<div id="model-selector">

Model type:\
Growing\
Persistent\
Regenerating\

</div>

<div style="white-space: nowrap;">

Rotation <span id="rotationLabel"></span> <span class="hint">[\[experiment 4\]](#experiment-4)</span>\
\

</div>

<div id="model-hints" class="hint">

<span id="ex1-hint"> **Growing** models were trained to generate patterns, but don't know how to persist them. Some patterns explode, some decay, but some happen to be almost stable or even regenerate parts! [\[experiment 1\]](#experiment-1) </span> <span id="ex2-hint"> **Persistent** models are trained to make the pattern stay for a prolonged period of time. Interstingly, they often develop some regenerative capabilities without being explicitly instructed to do so [\[experiment 2\]](#experiment-2). </span> <span id="ex3-hint"> **Regenerating** models were subject to pattern damages during training, so their regenerative capabilities are much stronger, especially in the central area. [\[experiment 3\]](#experiment-3) </span>

</div>

<div id="colab-hero-div">

<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb" id="colab-hero" class="colab-root">Try in a <span class="colab-span">Notebook</span></a>

</div>

</div>

</div>

<div class="byline grid">

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://znah.net/" class="name">Alexander Mordvintsev</a>

<a href="https://ai.google/" class="affiliation">Google</a>

<span class="name">Ettore Randazzo</span>

<a href="https://ai.google/" class="affiliation">Google</a>

<a href="https://eyvind.me/" class="name">Eyvind Niklasson</a>

<a href="https://ai.google/" class="affiliation">Google</a>

<a href="http://www.drmichaellevin.org" class="name">Michael Levin</a>

<a href="http://allencenter.tufts.edu" class="affiliation">Allen Discovery Center at Tufts University</a>

</div>

<div>

### Published

Feb. 11, 2020

</div>

<div>

### DOI

[10.23915/distill.00023](https://doi.org/10.23915/distill.00023)

</div>

</div>

### Contents

<div>

[Model](#model)

</div>

<div>

[Experiments](#experiment-1)

</div>

- [Learning to Grow](#experiment-1)
- [What persists, exists](#experiment-2)
- [Learning to regenerate](#experiment-3)
- [Rotating the perceptive field](#experiment-4)

<div>

[Related Work](#related-work)

</div>

<div>

[Discussion](#discussion)

</div>

<div id="thread-nav" class="section thread-info" style="margin-top: 10px; margin-bottom: 40px">

<img src="images/multiple-pages.svg" class="thread-icon" width="43" height="50" />

This article is part of the [Differentiable Self-organizing Systems Thread](/2020/selforg/), an experimental format collecting invited short articles delving into differentiable self-organizing systems, interspersed with critical commentary from several experts in adjacent fields.

<a href="/2020/selforg/" class="prev">Differentiable Self-organizing Systems Thread</a> <a href="/2020/selforg/mnist/" class="next">Self-classifying MNIST Digits</a>

</div>

Most multicellular organisms begin their life as a single egg cell - a single cell whose progeny reliably self-assemble into highly complex anatomies with many organs and tissues in precisely the same arrangement each time. The ability to build their own bodies is probably the most fundamental skill every living creature possesses. Morphogenesis (the process of an organism’s shape development) is one of the most striking examples of a phenomenon called *self-organisation*. Cells, the tiny building blocks of bodies, communicate with their neighbors to decide the shape of organs and body plans, where to grow each organ, how to interconnect them, and when to eventually stop. Understanding the interplay of the emergence of complex outcomes from simple rules and homeostatic Self-regulatory feedback loops trying maintain the body in a stable state or preserve its correct overall morphology under external perturbations feedback loops is an active area of research . What is clear is that evolution has learned to exploit the laws of physics and computation to implement the highly robust morphogenetic software that runs on genome-encoded cellular hardware.

This process is extremely robust to perturbations. Even when the organism is fully developed, some species still have the capability to repair damage - a process known as regeneration. Some creatures, such as salamanders, can fully regenerate vital organs, limbs, eyes, or even parts of the brain! Morphogenesis is a surprisingly adaptive process. Sometimes even a very atypical development process can result in a viable organism - for example, when an early mammalian embryo is cut in two, each half will form a complete individual - monozygotic twins!

The biggest puzzle in this field is the question of how the cell collective knows what to build and when to stop. The sciences of genomics and stem cell biology are only part of the puzzle, as they explain the distribution of specific components in each cell, and the establishment of different types of cells. While we know of many genes that are *required* for the process of regeneration, we still do not know the algorithm that is *sufficient* for cells to know how to build or remodel complex organs to a very specific anatomical end-goal. Thus, one major lynch-pin of future work in biomedicine is the discovery of the process by which large-scale anatomy is specified within cell collectives, and how we can rewrite this information to have rational control of growth and form. It is also becoming clear that the software of life possesses numerous modules or subroutines, such as “build an eye here”, which can be activated with simple signal triggers. Discovery of such subroutines and a mapping out of the developmental logic is a new field at the intersection of developmental biology and computer science. An important next step is to try to formulate computational models of this process, both to enrich the conceptual toolkit of biologists and to help translate the discoveries of biology into better robotics and computational technology.

Imagine if we could design systems of the same plasticity and robustness as biological life: structures and machines that could grow and repair themselves. Such technology would transform the current efforts in regenerative medicine, where scientists and clinicians seek to discover the inputs or stimuli that could cause cells in the body to build structures on demand as needed. To help crack the puzzle of the morphogenetic code, and also exploit the insights of biology to create self-repairing systems in real life, we try to replicate some of the desired properties in an *in silico* experiment.

## Model

Those in engineering disciplines and researchers often use many kinds of simulations incorporating local interaction, including systems of partial derivative equation (PDEs), particle systems, and various kinds of Cellular Automata (CA). We will focus on Cellular Automata models as a roadmap for the effort of identifying cell-level rules which give rise to complex, regenerative behavior of the collective. CAs typically consist of a grid of cells being iteratively updated, with the same set of rules being applied to each cell at every step. The new state of a cell depends only on the states of the few cells in its immediate neighborhood. Despite their apparent simplicity, CAs often demonstrate rich, interesting behaviours, and have a long history of being applied to modeling biological phenomena.

Let’s try to develop a cellular automata update rule that, starting from a single cell, will produce a predefined multicellular pattern on a 2D grid. This is our analogous toy model of organism development. To design the CA, we must specify the possible cell states, and their update function. Typical CA models represent cell states with a set of discrete values, although variants using vectors of continuous values exist. The use of continuous values has the virtue of allowing the update rule to be a differentiable function of the cell’s neighbourhood’s states. The rules that guide individual cell behavior based on the local environment are analogous to the low-level hardware specification encoded by the genome of an organism. Running our model for a set amount of steps from a starting configuration will reveal the patterning behavior that is enabled by such hardware.

So - what is so special about differentiable update rules? They will allow us to use the powerful language of loss functions to express our wishes, and the extensive existing machinery around gradient-based numerical optimization to fulfill them. The art of stacking together differentiable functions, and optimizing their parameters to perform various tasks has a long history. In recent years it has flourished under various names, such as (Deep) Neural Networks, Deep Learning or Differentiable Programming.

<figure style="
        margin-left: auto;
        margin-right: auto;
        grid-column: page;
        width: 100%;
        max-width: 2000px;
      ">

<figcaption>A single update step of the model.</figcaption>
</figure>

### Cell State

We will represent each cell state as a vector of 16 real values (see the figure above). The first three channels represent the cell color visible to us (RGB). The target pattern has color channel values in range <span class="katex"><span class="katex-mathml">$`[0.0, 1.0]`$</span></span> and an <span class="katex"><span class="katex-mathml">$`\alpha`$</span></span> equal to 1.0 for foreground pixels, and 0.0 for background.

The alpha channel (<span class="katex"><span class="katex-mathml">$`\alpha`$</span></span>) has a special meaning: it demarcates living cells, those belonging to the pattern being grown. In particular, cells having <span class="katex"><span class="katex-mathml">$`\alpha > 0.1`$</span></span> and their neighbors are considered “living”. Other cells are “dead” or empty and have their state vector values explicitly set to 0.0 at each time step. Thus cells with <span class="katex"><span class="katex-mathml">$`\alpha > 0.1`$</span></span> can be thought of as “mature”, while their neighbors with <span class="katex"><span class="katex-mathml">$`\alpha \leq 0.1`$</span></span> are “growing”, and can become mature if their alpha passes the 0.1 threshold.

<figure>
<img src="figures/alive2.svg" style="width: 300px" />
<figcaption><span><span class="katex"><span class="katex-mathml"><span class="math inline">$\vec{state} \rightarrow 0.00$</span></span></span></span> when no neighbour with <span><span class="katex"><span class="katex-mathml"><span class="math inline"><em>α</em> &gt; 0.10</span></span></span></span></figcaption>
</figure>

Hidden channels don’t have a predefined meaning, and it’s up to the update rule to decide what to use them for. They can be interpreted as concentrations of some chemicals, electric potentials or some other signaling mechanism that are used by cells to orchestrate the growth. In terms of our biological analogy - all our cells share the same genome (update rule) and are only differentiated by the information encoded the chemical signalling they receive, emit, and store internally (their state vectors).

### Cellular Automaton rule

Now it’s time to define the update rule. Our CA runs on a regular 2D grid of 16-dimensional vectors, essentially a 3D array of shape \[height, width, 16\]. We want to apply the same operation to each cell, and the result of this operation can only depend on the small (3x3) neighborhood of the cell. This is heavily reminiscent of the convolution operation, one of the cornerstones of signal processing and differential programming. Convolution is a linear operation, but it can be combined with other per-cell operations to produce a complex update rule, capable of learning the desired behaviour. Our cell update rule can be split into the following phases, applied in order:

**Perception.** This step defines what each cell perceives of the environment surrounding it. We implement this via a 3x3 convolution with a fixed kernel. One may argue that defining this kernel is superfluous - after all we could simply have the cell learn the requisite perception kernel coefficients. Our choice of fixed operations are motivated by the fact that real life cells often rely only on chemical gradients to guide the organism development. Thus, we are using classical Sobel filters to estimate the partial derivatives of cell state channels in the <span class="katex"><span class="katex-mathml">$`\vec{x}`$</span></span> and <span class="katex"><span class="katex-mathml">$`\vec{y}`$</span></span> directions, forming a 2D gradient vector in each direction, for each state channel. We concatenate those gradients with the cells own states, forming a <span class="katex"><span class="katex-mathml">$`16*2+16=48`$</span></span> dimensional *perception vector*, or rather *percepted vector,* for each cell.

def perceive(state_grid):

sobel_x = \[\[-1, 0, +1\],

\[-2, 0, +2\],

\[-1, 0, +1\]\]

sobel_y = transpose(sobel_x)

\# Convolve sobel filters with states

\# in x, y and channel dimension.

grad_x = conv2d(sobel_x, state_grid)

grad_y = conv2d(sobel_y, state_grid)

\# Concatenate the cell’s state channels,

\# the gradients of channels in x and

\# the gradient of channels in y.

perception_grid = concat(

state_grid, grad_x, grad_y, axis=2)

return perception_grid

**Update rule.** Each cell now applies a series of operations to the perception vector, consisting of typical differentiable programming building blocks, such as 1x1-convolutions and ReLU nonlinearities, which we call the cell’s “update rule”. Recall that the update rule is learned, but every cell runs the same update rule. The network parametrizing this update rule consists of approximately 8,000 parameters. Inspired by residual neural networks, the update rule outputs an incremental update to the cell’s state, which applied to the cell before the next time step. The update rule is designed to exhibit “do-nothing” initial behaviour - implemented by initializing the weights of the final convolutional layer in the update rule with zero. We also forego applying a ReLU to the output of the last layer of the update rule as the incremental updates to the cell state must necessarily be able to both add or subtract from the state.

def update(perception_vector):

\# The following pseudocode operates on

\# a single cell’s perception vector.

\# Our reference implementation uses 1D

\# convolutions for performance reasons.

x = dense(perception_vector, output_len=128)

x = relu(x)

ds = dense(x, output_len=16, weights_init=0.0)

return ds

**Stochastic cell update.** Typical cellular automata update all cells simultaneously. This implies the existence of a global clock, synchronizing all cells. Relying on global synchronisation is not something one expects from a self-organising system. We relax this requirement by assuming that each cell performs an update independently, waiting for a random time interval between updates. To model this behaviour we apply a random per-cell mask to update vectors, setting all update values to zero with some predefined probability (we use 0.5 during training). This operation can be also seen as an application of per-cell dropout to update vectors.

def stochastic_update(state_grid, ds_grid):

\# Zero out a random fraction of the updates.

rand_mask = cast(random(64, 64) \< 0.5, float32)

ds_grid = ds_grid \* rand_mask

return state_grid + ds_grid

**Living cell masking.** We want to model the growth process that starts with a single cell, and don’t want empty cells to participate in computations or carry any hidden state. We enforce this by explicitly setting all channels of empty cells to zeros. A cell is considered empty if there is no “mature” (alpha\>0.1) cell in its 3x3 neightborhood.

def alive_masking(state_grid):

\# Take the alpha channel as the measure of “life”.

alive = max_pool(state_grid\[:, :, 3\], (3,3)) \> 0.1

state_grid = state_grid \* cast(alive, float32)

return state_grid

## Experiment 1: Learning to Grow

<figure style="
        margin-left: auto;
        margin-right: auto;
        grid-column: page;
        width: 100%;
        max-width: 900px;
      ">

<figcaption>Training regime for learning a target pattern.</figcaption>
</figure>

In our first experiment, we simply train the CA to achieve a target image after a random number of updates. This approach is quite naive and will run into issues. But the challenges it surfaces will help us refine future attempts.

We initialize the grid with zeros, except a single seed cell in the center, which will have all channels except RGB We set RGB channels of the seed to zero because we want it to be visible on the white background. set to one. Once the grid is initialized, we iteratively apply the update rule. We sample a random number of CA steps from the \[64, 96\] This should be a sufficient number of steps to grow the pattern of the size we work with (40x40), even considering the stochastic nature of our update rule. range for each training step, as we want the pattern to be stable across a number of iterations. At the last step we apply pixel-wise L2 loss between RGBA channels in the grid and the target pattern. This loss can be differentiably optimized We observed training instabilities, that were manifesting themselves as sudden jumps of the loss value in the later stages of the training. We managed to mitigate them by applying per-variable L2 normalization to parameter gradients. This may have the effect similar to the weight normalization . Other training parameters are available in the accompanying source code. with respect to the update rule parameters by backpropagation-through-time, the standard method of training recurrent neural networks.

Once the optimisation converges, we can run simulations to see how our learned CAs grow patterns starting from the seed cell. Let’s see what happens when we run it for longer than the number of steps used during training. The animation below shows the behaviour of a few different models, trained to generate different emoji patterns.

<figure>
Your browser does not support the video tag.
<figcaption>Many of the patterns exhibit instability for longer time periods.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=4O4tzfe-GRJ7" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

We can see that different training runs can lead to models with drastically different long term behaviours. Some tend to die out, some don’t seem to know how to stop growing, but some happen to be almost stable! How can we steer the training towards producing persistent patterns all the time?

## Experiment 2: What persists, exists

One way of understanding why the previous experiment was unstable is to draw a parallel to dynamical systems. We can consider every cell to be a dynamical system, with each cell sharing the same dynamics, and all cells being locally coupled amongst themselves. When we train our cell update model we are adjusting these dynamics. Our goal is to find dynamics that satisfy a number of properties. Initially, we wanted the system to evolve from the seed pattern to the target pattern - a trajectory which we achieved in Experiment 1. Now, we want to avoid the instability we observed - which in our dynamical system metaphor consists of making the target pattern an attractor.

One strategy to achieve this is letting the CA iterate for much longer time and periodically applying the loss against the target, training the system by backpropagation through these longer time intervals. Intuitively we claim that with longer time intervals and several applications of loss, the model is more likely to create an attractor for the target shape, as we iteratively mold the dynamics to return to the target pattern from wherever the system has decided to venture. However, longer time periods substantially increase the training time and more importantly, the memory requirements, given that the entire episode’s intermediate activations must be stored in memory for a backwards-pass to occur.

Instead, we propose a “sample pool” based strategy to a similar effect. We define a pool of seed states to start the iterations from, initially filled with the single black pixel seed state. We then sample a batch from this pool which we use in our training step. To prevent the equivalent of “catastrophic forgetting” we replace one sample in this batch with the original, single-pixel seed state. After concluding the training step , we replace samples in the pool that were sampled for the batch with the output states from the training step over this batch. The animation below shows a random sample of the entries in the pool every 20 training steps.

def pool_training():

\# Set alpha and hidden channels to (1.0).

seed = zeros(64, 64, 16)

seed\[64//2, 64//2, 3:\] = 1.0

target = targets\[‘lizard’\]

pool = \[seed\] \* 1024

for i in range(training_iterations):

idxs, batch = pool.sample(32)

\# Sort by loss, descending.

batch = sort_desc(batch, loss(batch))

\# Replace the highest-loss sample with the seed.

batch\[0\] = seed

\# Perform training.

outputs, loss = train(batch, target)

\# Place outputs back in the pool.

pool\[idxs\] = outputs

<figure>
Your browser does not support the video tag.
<figcaption>A random sample of the patterns in the pool during training, sampled every 20 training steps.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=B4JAbAJf6Alw" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

Early on in the training process, the random dynamics in the system allow the model to end up in various incomplete and incorrect states. As these states are sampled from the pool, we refine the dynamics to be able to recover from such states. Finally, as the model becomes more robust at going from a seed state to the target state, the samples in the pool reflect this and are more likely to be very close to the target pattern, allowing the training to refine these almost completed patterns further.

Essentially, we use the previous final states as new starting points to force our CA to learn how to persist or even improve an already formed pattern, in addition to being able to grow it from a seed. This makes it possible to add a periodical loss for significantly longer time intervals than otherwise possible, encouraging the generation of an attractor as the target shape in our coupled system. We also noticed that reseeding the highest loss sample in the batch, instead of a random one, makes training more stable at the initial stages, as it helps to clean up the low quality states from the pool.

Here is what a typical training progress of a CA rule looks like. The cell rule learns to stabilize the pattern in parallel to refining its features.

<figure>
Your browser does not support the video tag.
<figcaption>CA behaviour at training steps 100, 500, 1000, 4000.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=nqvkfl9W4ODI" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

## Experiment 3: Learning to regenerate

In addition to being able to grow their own bodies, living creatures are great at maintaining them. Not only does worn out skin get replaced with new skin, but very heavy damage to complex vital organs can be regenerated in some species. Is there a chance that some of the models we trained above have regenerative capabilities?

<figure>
Your browser does not support the video tag.
<figcaption>Patterns exhibit some regenerative properties upon being damaged, but not full re-growth.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=S5JRLGxX1dnX" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

The animation above shows three different models trained using the same settings. We let each of the models develop a pattern over 100 steps, then damage the final state in five different ways: by removing different halves of the formed pattern, and by cutting out a square from the center. Once again, we see that these models show quite different out-of-training mode behaviour. For example “the lizard” develops quite strong regenerative capabilities, without being explicitly trained for it!

Since we trained our coupled system of cells to generate an attractor towards a target shape from a single cell, it was likely that these systems, once damaged, would generalize towards non-self-destructive reactions. That’s because the systems were trained to grow, stabilize, and never entirely self-destruct. Some of these systems might naturally gravitate towards regenerative capabilities, but nothing stops them from developing different behaviors such as explosive mitoses (uncontrolled growth), unresponsiveness to damage (overstabilization), or even self destruction, especially for the more severe types of damage.

If we want our model to show more consistent and accurate regenerative capabilities, we can try to increase the basin of attraction for our target pattern - increase the space of cell configurations that naturally gravitate towards our target shape. We will do this by damaging a few pool-sampled states before each training step. The system now has to be capable of regenerating from states damaged by randomly placed erasing circles. Our hope is that this will generalize to regenerational capabilities from various types of damage.

<figure>
Your browser does not support the video tag.
<figcaption>Damaging samples in the pool encourages the learning of robust regenerative qualities. Row 1 are samples from the pool, Row 2 are their respective states after iterating the model.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=QeXZKb5v2gxj" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

The animation above shows training progress, which includes sample damage. We sample 8 states from the pool. Then we replace the highest-loss sample (top-left-most in the above) with the seed state, and damage the three lowest-loss (top-right-most) states by setting a random circular region within the pattern to zeros. The bottom row shows states after iteration from the respective top-most starting state. As in Experiment 2, the resulting states get injected back into the pool.

<figure>
Your browser does not support the video tag.
<figcaption>Patterns exposed to damage during training exhibit astounding regenerative capabilities.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=TDzJM69u4_8p" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

As we can see from the animation above, models that were exposed to damage during training are much more robust, including to types of damage not experienced in the training process (for instance rectangular damage as above).

## Experiment 4: Rotating the perceptive field

As previously described, we model the cell’s perception of its neighbouring cells by estimating the gradients of state channels in <span class="katex"><span class="katex-mathml">$`\vec{x}`$</span></span> and <span class="katex"><span class="katex-mathml">$`\vec{y}`$</span></span> using Sobel filters. A convenient analogy is that each agent has two sensors (chemosensory receptors, for instance) pointing in orthogonal directions that can sense the gradients in the concentration of certain chemicals along the axis of the sensor. What happens if we rotate those sensors? We can do this by rotating the Sobel kernels.

<figure>
<span><span class="katex"><span class="katex-mathml"><span class="math inline">$ \begin{bmatrix} K_x \\ K_y \end{bmatrix} = \begin{bmatrix} \cos \theta &amp;
    -\sin \theta \\ \sin \theta &amp; \cos \theta \end{bmatrix} * \begin{bmatrix}
    Sobel_x \\ Sobel_y \end{bmatrix} $</span></span></span></span>
</figure>

This simple modification of the perceptive field produces rotated versions of the pattern for an angle of choosing without retraining as seen below.

<figure>
<img src="figures/rotation.png" style="width: 448px" />
<figcaption>Rotating the axis along which the perception step computes gradients brings about rotated versions of the pattern.<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=1CVR9MeYnjuY" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

In a perfect world, not quantized by individual cells in a pixel-lattice, this would not be too surprising, as, after all, one would expect the perceived gradients in <span class="katex"><span class="katex-mathml">$`\vec{x}`$</span></span> and <span class="katex"><span class="katex-mathml">$`\vec{y}`$</span></span> to be invariant to the chosen angle - a simple change of frame of reference. However, it is important to note that things are not as simple in a pixel based model. Rotating pixel based graphics involves computing a mapping that’s not necessarily bijective and classically involves interpolating between pixels to achieve the desired result. This is because a single pixel, when rotated, will now likely overlap several pixels. The successful growth of patterns as above suggests a certain robustness to the underlying conditions outside of those experienced during training.

## Related Work

### CA and PDEs

There exists an extensive body of literature that describes the various flavours of cellular automata and PDE systems, and their applications to modelling physical, biological or even social systems. Although it would be impossible to present a just overview of this field in a few lines, we will describe some prominent examples that inspired this work. Alan Turing introduced his famous Turing patterns back in 1952 , suggesting how reaction-diffusion systems can be a valid model for chemical behaviors during morphogenesis. A particularly inspiring reaction-diffusion model that stood the test of time is the Gray-Scott model , which shows an extreme variety of behaviors controlled by just a few variables.

Ever since von Neumann introduced CAs as models for self-replication they have captivated researchers’ minds, who observed extremely complex behaviours emerging from very simple rules. Likewise, the a broader audience outside of academia were seduced by CA’s life-like behaviours thanks to Conway’s Game of Life . Perhaps motivated in part by the proof that something as simple as the Rule 110 is Turing complete, Wolfram’s “*A New Kind of Science”* asks for a paradigm shift centered around the extensive usage of elementary computer programs such as CA as tools for understanding the world.

More recently, several researchers generalized Conway’s Game of life to work on more continuous domains. We were particularly inspired by Rafler’s SmoothLife and Chan’s Lenia , the latter of which also discovers and classifies entire species of “lifeforms”.

A number of researchers have used evolutionary algorithms to find CA rules that reproduce predefined simple patterns . For example, J. Miller proposed an experiment similar to ours, using evolutionary algorithms to design a CA rule that could build and regenerate the French flag, starting from a seed cell.

### Neural Networks and Self-Organisation

The close relation between Convolutional Neural Networks and Cellular Automata has already been observed by a number of researchers . The connection is so strong it allowed us to build Neural CA models using components readily available in popular ML frameworks. Thus, using a different jargon, our Neural CA could potentially be named “Recurrent Residual Convolutional Networks with ‘per-pixel’ Dropout”.

The Neural GPU offers a computational architecture very similar to ours, but applied in the context of learning multiplication and a sorting algorithm.

Looking more broadly, we think that the concept of self-organisation is finding its way into mainstream machine learning with popularisation of Graph Neural Network models. Typically, GNNs run a repeated computation across vertices of a (possibly dynamic) graph. Vertices communicate locally through graph edges, and aggregate global information required to perform the task over multiple rounds of message exchanges, just as atoms can be thought of as communicating with each other to produce the emergent properties of a molecule , or even points of a point cloud talk to their neighbors to figure out their global shape .

Self-organization also appeared in fascinating contemporary work using more traditional dynamic graph networks, where the authors evolved Self-Assembling Agents to solve a variety of virtual tasks .

### Swarm Robotics

One of the most remarkable demonstrations of the power of self-organisation is when it is applied to swarm modeling. Back in 1987, Reynolds’ Boids simulated the flocking behaviour of birds with just a tiny set of handcrafted rules. Nowadays, we can embed tiny robots with programs and test their collective behavior on physical agents, as demonstrated by work such as Mergeable Nervous Systems and Kilobots . To the best of our knowledge, programs embedded into swarm robots are currently designed by humans. We hope our work can serve as an inspiration for the field and encourage the design of collective behaviors through differentiable modeling.

## Discussion

### Embryogenetic Modeling

<figure>
Your browser does not support the video tag.
<figcaption>Regeneration-capable 2-headed planarian, the creature that inspired this work<br />
<br />
<a href="https://colab.research.google.com/github/google-research/self-organising-systems/blob/master/notebooks/growing_ca.ipynb#scrollTo=fQ1u2MqFy7Ni" class="colab-root">Reproduce in a <span class="colab-span">Notebook</span></a></figcaption>
</figure>

This article describes a toy embryogenesis and regeneration model. This is a major direction for future work, with many applications in biology and beyond. In addition to the implications for understanding the evolution and control of regeneration, and harnessing this understanding for biomedical repair, there is the field of bioengineering. As the field transitions from synthetic biology of single cell collectives to a true synthetic morphology of novel living machines , it will be essential to develop strategies for programming system-level capabilities, such as anatomical homeostasis (regenerative repair). It has long been known that regenerative organisms can restore a specific anatomical pattern; however, more recently it’s been found that the target morphology is not hard coded by the DNA, but is maintained by a physiological circuit that stores a setpoint for this anatomical homeostasis . Techniques are now available for re-writing this setpoint, resulting for example in 2-headed flatworms that, when cut into pieces in plain water (with no more manipulations) result in subsequent generations of 2-headed regenerated worms (as shown above). It is essential to begin to develop models of the computational processes that store the system-level target state for swarm behavior , so that efficient strategies can be developed for rationally editing this information structure, resulting in desired large-scale outcomes (thus defeating the inverse problem that holds back regenerative medicine and many other advances).

### Engineering and machine learning

The models described in this article run on the powerful GPU of a modern computer or a smartphone. Yet, let’s speculate about what a “more physical” implementation of such a system could look like. We can imagine it as a grid of tiny independent computers, simulating individual cells. Each of those computers would require approximately 10Kb of ROM to store the “cell genome”: neural network weights and the control code, and about 256 bytes of RAM for the cell state and intermediate activations. The cells must be able to communicate their 16-value state vectors to neighbors. Each cell would also require an RGB-diode to display the color of the pixel it represents. A single cell update would require about 10k multiply-add operations and does not have to be synchronised across the grid. We propose that cells might wait for random time intervals between updates. The system described above is uniform and decentralised. Yet, our method provides a way to program it to reach the predefined global state, and recover this state in case of multi-element failures and restarts. We therefore conjecture this kind of modeling may be used for designing reliable, self-organising agents. On the more theoretical machine learning front, we show an instance of a decentralized model able to accomplish remarkably complex tasks. We believe this direction to be opposite to the more traditional global modeling used in the majority of contemporary work in the deep learning field, and we hope this work to be an inspiration to explore more decentralized learning modeling.

<div id="thread-nav" class="section thread-info" style="margin-top: 10px; margin-bottom: 40px">

<img src="images/multiple-pages.svg" class="thread-icon" width="43" height="50" />

This article is part of the [Differentiable Self-organizing Systems Thread](/2020/selforg/), an experimental format collecting invited short articles delving into differentiable self-organizing systems, interspersed with critical commentary from several experts in adjacent fields.

<a href="/2020/selforg/" class="prev">Differentiable Self-organizing Systems Thread</a> <a href="/2020/selforg/mnist/" class="next">Self-classifying MNIST Digits</a>

</div>

### Acknowledgments

We would like to thank Blaise Aguera y Arcas for his support, as well as for teasing our work in his excellent 2019 talk at NeurIPS . We also thank Jyrki Alakuijala for his continuous support. We thank Damien Henry, Mark Sandler, Sean Silva and Bert Chan for their review of our early drafts, and Andrew Jackson for proofreading the text.

On the Distill side, we are especially grateful to Chris Olah for reviewing the article draft, insightful comments on text and diagrams, and general support of the publication.

### Author Contributions

**Research:** Alexander came up with the Self-Organising Asynchronous Neural Cellular Automata model and Ettore contributed to its design. Ettore designed and performed most of the experiments for this work. Alexander supervised the entire process and contributed extensively to the later stages of development by performing experiments and refining the model.

The idea of applying neural networks to understanding regeneration, and to designing self-organising systems, was proposed by Michael Levin in his email to Alexander, that was sent following the DeepDream publication by Alexander in 2015. Alexander’s proposal of this model and this work were inspired by the talk given by Michael at NeurIPS 2018 as well as the subsequent email exchange between Alexander and Michael.

**Demos:** Alexander created both the WebGL and the tf.js demo. Ettore contributed to the tf.js demo.

**Writing & Diagrams:** Alexander outlined the structure of the article, and contributed to the content throughout. Ettore contributed to the content throughout. Eyvind drew all the diagrams, contributed to the content throughout, and wrote all of the pseudocode. Michael made extensive contributions to the article text, providing the biological context and motivation for this work.

### Implementation details

**WebGL playground.** Starting from our first experiments on Neural CA growth and regeneration, we wanted to challenge our models with new situations not seen during training, like removing large portions of the pattern, or seeding multiple instances side-by-side. To facilitate exploration and sharing of our models, we created a TensorFlow.js playground that allowed us to interact with trained models right in a browser. The code for exporting and loading CA models in TF.js format is available in the accompanying Colab notebook.

While writing this article, we decided to see how far one can push the performance and portability of this interactive playground. We reimplemented all necessary operations from scratch using the WebGL API and GLSL shader language. This implementation powers the demo that can be found on the top of this page. We decided to quantize all model parameters and activations We noticed that our models are more sensitive to the accuracy of small magnitude activation values, rather than the large ones. That’s why we use the non-linear <span class="katex"><span class="katex-mathml">$`\arctan`$</span></span> function to compress the unbounded activation values to the bounded segment, preserving the highest accuracy around zero. to 8-bit values, in order to maximize the performance and compatibility with mobile hardware.

The quantization was largely an afterthought, and was not accounted for during training. That’s why there are slight differences in models’ behaviours between the online demo and the Python version. However, most of the CAs that we’ve trained managed to survive the somewhat draconic quantization without severe artifacts, although in a few cases we had to resort to selecting the best model checkpoint between a few training runs.

**Colaboratory Notebook.** All of the experiments, images and videos in this article can be recreated using the single notebook referenced at the beginning of the article. Images have a “Recreate in Colab” button which brings you to the corresponding cell that generated the image. Our reference implementation of the Neural CA was written while striving to be as concise and simple as possible and thus foregoes many performance optimizations and tricks one could implement. For the core of the CA - the neural network parametrizing the update rule - the full code is contained in the tf.keras.Model NeuralCA class. Note that this network consists of just 8.3K parameters - minute by most standards and we suspect it could be minimized further employing pruning or other forms of compression. The update loop consists of a native python loop iteratively applying the aforementioned update function, and making use of various techniques we’ve described in the article, such as having a sample pool and applying damage to the starting seeds. The rest of the notebook consists of code to generate and visualize the various images and videos employed in this article, utilizing models pre-trained by us using this very same colab. These pre-trained models can be easily recreated in a matter of minutes with a current generation GPU or one provided for free in Colab.

<style>
d-citation-list {
  contain: style;
}

d-citation-list .references {
  grid-column: text;
}

d-citation-list .references .title {
  font-weight: 500;
}
</style>

### References

1.  <span id="PezzuloGiovanniLevin2016"><span class="title">Top-down models in biology: explanation and control of complex living systems above the molecular level</span>  [\[link\]](https://royalsocietypublishing.org/doi/abs/10.1098/rsif.2016.0555)\
    Pezzulo, G. and Levin, M., 2016. Journal of The Royal Society Interface, Vol 13(124), pp. 20160555. <a href="https://doi.org/10.1098/rsif.2016.0555" style="text-decoration:inherit;">DOI: 10.1098/rsif.2016.0555</a></span>
2.  <span id="C5IB00221D"><span class="title">Re-membering the body: applications of computational neuroscience to the top-down control of regeneration of limbs and other complex organs</span>  [\[link\]](http://dx.doi.org/10.1039/C5IB00221D)\
    Pezzulo, G. and Levin, M., 2015. Integr. Biol., Vol 7(12), pp. 1487-1517. The Royal Society of Chemistry. <a href="https://doi.org/10.1039/C5IB00221D" style="text-decoration:inherit;">DOI: 10.1039/C5IB00221D</a></span>
3.  <span id="Pai313"><span class="title">Transmembrane voltage potential controls embryonic eye patterning in Xenopus laevis</span>  [\[link\]](https://dev.biologists.org/content/139/2/313)\
    Pai, V.P., Aw, S., Shomrat, T., Lemire, J.M. and Levin, M., 2012. Development, Vol 139(2), pp. 313--323. The Company of Biologists Ltd. <a href="https://doi.org/10.1242/dev.073759" style="text-decoration:inherit;">DOI: 10.1242/dev.073759</a></span>
4.  <span id="Salimans2016WeightNA"><span class="title">Weight Normalization: A Simple Reparameterization to Accelerate Training of Deep Neural Networks</span>  [\[PDF\]](http://arxiv.org/pdf/1602.07868.pdf)\
    Salimans, T. and Kingma, D.P., 2016. NIPS.</span>
5.  <span id="turing1990chemical"><span class="title">The chemical basis of morphogenesis</span>  [\[link\]](https://doi.org/10.1007/BF02459572)\
    Turing, A.M., 1990. Bulletin of mathematical biology, Vol 52(1-2), pp. 153--197. Springer. <a href="https://doi.org/10.1007/BF02459572" style="text-decoration:inherit;">DOI: 10.1007/BF02459572</a></span>
6.  <span id="Pearson189"><span class="title">Complex Patterns in a Simple System</span>  [\[link\]](https://science.sciencemag.org/content/261/5118/189)\
    Pearson, J.E., 1993. Science, Vol 261(5118), pp. 189--192. American Association for the Advancement of Science. <a href="https://doi.org/10.1126/science.261.5118.189" style="text-decoration:inherit;">DOI: 10.1126/science.261.5118.189</a></span>
7.  <span id="10.5555/1102024"><span class="title">Theory of Self-Reproducing Automata</span>\
    Neumann, J.V. and Burks, A.W., 1966. University of Illinois Press.</span>
8.  <span id="10.2307/24927642"><span class="title">MATHEMATICAL GAMES</span>  [\[link\]](http://www.jstor.org/stable/24927642)\
    Gardner, M., 1970. Scientific American, Vol 223(4), pp. 120--123. Scientific American, a division of Nature America, Inc.</span>
9.  <span id="Wolfram2002ANK"><span class="title">A New Kind of Science</span>  [\[link\]](https://www.wolframscience.com)\
    Wolfram, S., 2002. Wolfram Media.</span>
10. <span id="rafler2011generalization"><span class="title">Generalization of Conway's "Game of Life" to a continuous domain - SmoothLife</span>\
    Rafler, S., 2011.</span>
11. <span id="Chan_2019"><span class="title">Lenia: Biology of Artificial Life</span>  [\[link\]](http://dx.doi.org/10.25088/complexsystems.28.3.251)\
    Chan, B.W., 2019. Complex Systems, Vol 28(3), pp. 251–286. Wolfram Research, Inc. <a href="https://doi.org/10.25088/complexsystems.28.3.251" style="text-decoration:inherit;">DOI: 10.25088/complexsystems.28.3.251</a></span>
12. <span id="Reinke2019IntrinsicallyME"><span class="title">Intrinsically Motivated Exploration for Automated Discovery of Patterns in Morphogenetic Systems</span>\
    Reinke, C., Etcheverry, M. and Oudeyer, P., 2019. ArXiv, Vol abs/1908.06663.</span>
13. <span id="10.1007/978-3-642-19167-1_2"><span class="title">Evolving Self-organizing Cellular Automata Based on Neural Network Genotypes</span>\
    Elmenreich, W. and Fehervari, I., 2011. Self-Organizing Systems, pp. 16--25. Springer Berlin Heidelberg.</span>
14. <span id="Nichele2018CANEATEC"><span class="title">CA-NEAT: Evolved Compositional Pattern Producing Networks for Cellular Automata Morphogenesis and Replication</span>\
    Nichele, S., Ose, M.B., Risi, S. and Tufte, G., 2018. IEEE Transactions on Cognitive and Developmental Systems, Vol 10, pp. 687-700.</span>
15. <span id="Miller2004"><span class="title">Evolving a Self-Repairing, Self-Regulating, French Flag Organism</span>\
    Miller, J., 2004. , Vol 3102, pp. 129-139. <a href="https://doi.org/10.1007/978-3-540-24854-5_12" style="text-decoration:inherit;">DOI: 10.1007/978-3-540-24854-5_12</a></span>
16. <span id="wulff1993learning"><span class="title">Learning Cellular Automaton Dynamics with Neural Networks</span>  [\[PDF\]](https://papers.nips.cc/paper/703-learning-cellular-automaton-dynamics-with-neural-networks.pdf)\
    Wulff, N.H. and Hertz, J.A., 1992. Proceedings of the 5th International Conference on Neural Information Processing Systems, pp. 631–638. Morgan Kaufmann Publishers Inc. <a href="https://doi.org/10.5555/2987061.2987139" style="text-decoration:inherit;">DOI: 10.5555/2987061.2987139</a></span>
17. <span id="Gilpin2018CellularAA"><span class="title">Cellular automata as convolutional neural networks</span>  [\[PDF\]](http://arxiv.org/pdf/1809.02942.pdf)\
    Gilpin, W., 2018. Physical review. E, Vol 100 3-1, pp. 032402.</span>
18. <span id="Kaiser2015NeuralGPU"><span class="title">Neural GPUs Learn Algorithms</span>\
    Kaiser, L. and Sutskever, I., 2015. CoRR, Vol abs/1511.08228.</span>
19. <span id="Freivalds2017ImprovingTN"><span class="title">Improving the Neural GPU Architecture for Algorithm Learning</span>\
    Freivalds, K. and Liepins, R., 2017. ArXiv, Vol abs/1702.08727.</span>
20. <span id="wu2019comprehensive"><span class="title">A Comprehensive Survey on Graph Neural Networks</span>\
    Wu, Z., Pan, S., Chen, F., Long, G., Zhang, C. and Yu, P.S., 2019.</span>
21. <span id="NIPS2015_5954"><span class="title">Convolutional Networks on Graphs for Learning Molecular Fingerprints</span>  [\[PDF\]](http://papers.nips.cc/paper/5954-convolutional-networks-on-graphs-for-learning-molecular-fingerprints.pdf)\
    Duvenaud, D., Maclaurin, D., Aguilera-Iparraguirre, J., G\\{o}mez-Bombarelli, R., Hirzel, T., Aspuru-Guzik, A. and Adams, R.P., 2015. Proceedings of the 28th International Conference on Neural Information Processing Systems - Volume 2, pp. 2224–2232. MIT Press. <a href="https://doi.org/10.5555/2969442.2969488" style="text-decoration:inherit;">DOI: 10.5555/2969442.2969488</a></span>
22. <span id="Wang_2019"><span class="title">Dynamic Graph CNN for Learning on Point Clouds</span>  [\[link\]](http://dx.doi.org/10.1145/3326362)\
    Wang, Y., Sun, Y., Liu, Z., Sarma, S.E., Bronstein, M.M. and Solomon, J.M., 2019. ACM Transactions on Graphics, Vol 38(5), pp. 1–12. Association for Computing Machinery (ACM). <a href="https://doi.org/10.1145/3326362" style="text-decoration:inherit;">DOI: 10.1145/3326362</a></span>
23. <span id="pathak19assemblies"><span class="title">Learning to Control Self- Assembling Morphologies: A Study of Generalization via Modularity</span>  [\[link\]](https://pathak22.github.io/modular-assemblies/)\
    Pathak, D., Lu, C., Darrell, T., Isola, P. and Efros, A.A., 2019. NeurIPS.</span>
24. <span id="boids"><span class="title">Flocks, Herds and Schools: A Distributed Behavioral Model</span>  [\[link\]](https://doi.org/10.1145/37402.37406)\
    Reynolds, C.W., 1987. SIGGRAPH Comput. Graph., Vol 21(4), pp. 25–34. Association for Computing Machinery. <a href="https://doi.org/10.1145/37402.37406" style="text-decoration:inherit;">DOI: 10.1145/37402.37406</a></span>
25. <span id="mathews2017mergeable"><span class="title">Mergeable nervous systems for robots</span>\
    Mathews, N., Christensen, A.L., O’Grady, R., Mondada, F. and Dorigo, M., 2017. Nature communications, Vol 8(1), pp. 1--7. Nature Publishing Group. <a href="https://doi.org/10.1038/s41467-017-00109-2" style="text-decoration:inherit;">DOI: 10.1038/s41467-017-00109-2</a></span>
26. <span id="kilobots"><span class="title">Kilobot: A low cost scalable robot system for collective behaviors</span>\
    {Rubenstein}, M., {Ahler}, C. and {Nagpal}, R., 2012. 2012 IEEE International Conference on Robotics and Automation, Vol (), pp. 3293-3298. <a href="https://doi.org/10.1109/ICRA.2012.6224638" style="text-decoration:inherit;">DOI: 10.1109/ICRA.2012.6224638</a></span>
27. <span id="WhatBodiesThink"><span class="title">What Bodies Think About: Bioelectric Computation Outside the Nervous System</span>  [\[link\]](http://www.youtube.com/watch?v=RjD1aLm4Thg)\
    Levin, M., 2018.</span>
28. <span id="Kriegman1853"><span class="title">A scalable pipeline for designing reconfigurable organisms</span>  [\[link\]](https://www.pnas.org/content/117/4/1853)\
    Kriegman, S., Blackiston, D., Levin, M. and Bongard, J., 2020. Proceedings of the National Academy of Sciences, Vol 117(4), pp. 1853--1859. National Academy of Sciences. <a href="https://doi.org/10.1073/pnas.1910837117" style="text-decoration:inherit;">DOI: 10.1073/pnas.1910837117</a></span>
29. <span id="Kamm2018"><span class="title">Perspective: The promise of multi-cellular engineered living systems</span>  [\[link\]](https://doi.org/10.1063/1.5038337)\
    Kamm, R.D., Bashir, R., Arora, N., Dar, R.D., Gillette, M.U., Griffith, L.G., Kemp, M.L., Kinlaw, K., Levin, M., Martin, A.C., McDevitt, T.C., Nerem, R.M., Powers, M.J., Saif, T.A., Sharpe, J., Takayama, S., Takeuchi, S., Weiss, R., Ye, K., Yevick, H.G. and Zaman, M.H., 2018. APL Bioengineering, Vol 2(4), pp. 040901. <a href="https://doi.org/10.1063/1.5038337" style="text-decoration:inherit;">DOI: 10.1063/1.5038337</a></span>
30. <span id="doi:10.1080/19420889.2016.1192733"><span class="title">Physiological inputs regulate species-specific anatomy during embryogenesis and regeneration</span>  [\[link\]](https://doi.org/10.1080/19420889.2016.1192733)\
    Sullivan, K.G., Emmons-Bell, M. and Levin, M., 2016. Communicative \\ Integrative Biology, Vol 9(4), pp. e1192733. Taylor & Francis. <a href="https://doi.org/10.1080/19420889.2016.1192733" style="text-decoration:inherit;">DOI: 10.1080/19420889.2016.1192733</a></span>
31. <span id="OVIEDO2010188"><span class="title">Long-range neural and gap junction protein-mediated cues control polarity during planarian regeneration</span>  [\[link\]](http://www.sciencedirect.com/science/article/pii/S001216060901402X)\
    Oviedo, N.J., Morokuma, J., Walentek, P., Kema, I.P., Gu, M.B., Ahn, J., Hwang, J.S., Gojobori, T. and Levin, M., 2010. Developmental Biology, Vol 339(1), pp. 188 - 199. <a href="https://doi.org/https://doi.org/10.1016/j.ydbio.2009.12.012" style="text-decoration:inherit;">DOI: https://doi.org/10.1016/j.ydbio.2009.12.012</a></span>
32. <span id="DURANT20172231"><span class="title">Long-Term, Stochastic Editing of Regenerative Anatomy via Targeting Endogenous Bioelectric Gradients</span>  [\[link\]](http://www.sciencedirect.com/science/article/pii/S0006349517304277)\
    Durant, F., Morokuma, J., Fields, C., Williams, K., Adams, D.S. and Levin, M., 2017. Biophysical Journal, Vol 112(10), pp. 2231 - 2243. <a href="https://doi.org/https://doi.org/10.1016/j.bpj.2017.04.011" style="text-decoration:inherit;">DOI: https://doi.org/10.1016/j.bpj.2017.04.011</a></span>
33. <span id="doi:10.1162/isal_a_00043"><span class="title">Pattern Regeneration in Coupled Networks</span>  [\[link\]](https://www.mitpressjournals.org/doi/abs/10.1162/isal_a_00043)\
    Moore, D.G., Walker, S.I. and Levin, M., 2018. Artificial Life Conference Proceedings, Vol (30), pp. 204-205. <a href="https://doi.org/10.1162/isal\_a\_00043" style="text-decoration:inherit;">DOI: 10.1162/isal\_a\_00043</a></span>
34. <span id="PIETAK201852"><span class="title">Bioelectrical control of positional information in development and regeneration: A review of conceptual and computational advances</span>  [\[link\]](http://www.sciencedirect.com/science/article/pii/S0079610718300415)\
    Pietak, A. and Levin, M., 2018. Progress in Biophysics and Molecular Biology, Vol 137, pp. 52 - 68. <a href="https://doi.org/https://doi.org/10.1016/j.pbiomolbio.2018.03.008" style="text-decoration:inherit;">DOI: https://doi.org/10.1016/j.pbiomolbio.2018.03.008</a></span>
35. <span id="doi:10.1162/isal_a_00041"><span class="title">Modeling Cell Migration in a Simulated Bioelectrical Signaling Network for Anatomical Regeneration</span>  [\[link\]](https://www.mitpressjournals.org/doi/abs/10.1162/isal_a_00041)\
    Ferreira, G.B.S., Scheutz, M. and Levin, M., 2018. Artificial Life Conference Proceedings, Vol (30), pp. 194-201. <a href="https://doi.org/10.1162/isal\_a\_00041" style="text-decoration:inherit;">DOI: 10.1162/isal\_a\_00041</a></span>
36. <span id="doi:10.1162/isal_a_029"><span class="title">Investigating the effects of noise on a cell-to-cell communication mechanism for structure regeneration</span>  [\[link\]](https://www.mitpressjournals.org/doi/abs/10.1162/isal_a_029)\
    Ferreira, G.B.S., Scheutz, M. and Levin, M., 2017. Artificial Life Conference Proceedings, Vol (29), pp. 170-177. <a href="https://doi.org/10.1162/isal\_a\_029" style="text-decoration:inherit;">DOI: 10.1162/isal\_a\_029</a></span>
37. <span id="SocialIntelligence"><span class="title">Social Intelligence</span>  [\[link\]](https://slideslive.com/38922302)\
    Arcas, B.A.y., 2019.</span>
38. <span id="mordvintsev2015inceptionism"><span class="title">Inceptionism: Going deeper into neural networks</span>  [\[HTML\]](https://research.googleblog.com/2015/06/inceptionism-going-deeper-into-neural.html)\
    Mordvintsev, A., Olah, C. and Tyka, M., 2015. Google Research Blog.</span>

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

If you see mistakes or want to suggest changes, please [create an issue on GitHub](https://github.com/distillpub/post--growing-ca/issues/new).

### Reuse

Diagrams and text are licensed under Creative Commons Attribution [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the <a href="https://github.com/distillpub/post--growing-ca" class="github">source available on GitHub</a>, unless noted otherwise. The figures that have been reused from other sources don’t fall under this license and can be recognized by a note in their caption: “Figure from …”.

### Citation

For attribution in academic contexts, please cite this work as

``` citation
Mordvintsev, et al., "Growing Neural Cellular Automata", Distill, 2020.
```

BibTeX citation

``` citation
@article{mordvintsev2020growing,
  author = {Mordvintsev, Alexander and Randazzo, Ettore and Niklasson, Eyvind and Levin, Michael},
  title = {Growing Neural Cellular Automata},
  journal = {Distill},
  year = {2020},
  note = {https://distill.pub/2020/growing-ca},
  doi = {10.23915/distill.00023}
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
