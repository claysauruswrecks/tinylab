---
source_url: https://distill.pub/2017/feature-visualization
ingested: 2026-12-28
kind: web-capture
sha256: 1fe2c6d909341dd23696827708f40bdeb3a3242be709ed6c637261e157007d68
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

# Feature Visualization

How neural networks build up their understanding of images

<figure class="base-grid">
<div id="googlenet-examples" style="grid-column: screen; padding-left: 16px; padding-right: 16px;">

</div>
<figcaption>Feature visualization allows us to see how GoogLeNet, trained on the ImageNet dataset, builds up its understanding of images over many layers. Visualizations of all channels are available in the <a href="appendix/">appendix</a>.</figcaption>
</figure>

<div class="byline grid">

<div class="authors-affiliations grid">

### Authors

### Affiliations

<a href="https://colah.github.io/" class="name">Chris Olah</a>

<a href="https://g.co/brain" class="affiliation">Google Brain Team</a>

<a href="https://znah.net/" class="name">Alexander Mordvintsev</a>

<a href="https://research.google.com/" class="affiliation">Google Research</a>

<a href="https://schubert.io/" class="name">Ludwig Schubert</a>

<a href="https://g.co/brain" class="affiliation">Google Brain Team</a>

</div>

<div>

### Published

Nov. 7, 2017

</div>

<div>

### DOI

[10.23915/distill.00007](https://doi.org/10.23915/distill.00007)

</div>

</div>

There is a growing sense that neural networks need to be interpretable to humans. The field of neural network interpretability has formed in response to these concerns. As it matures, two major threads of research have begun to coalesce: feature visualization and attribution.

<figure id="fv-vs-attribution" class="grid" style="">
<div>
<div class="images">
<img src="images/objectives/neuron.png" /> <img src="images/objectives/channel.png" />
</div>
<strong>Feature visualization</strong> answers questions about what a network — or parts of a network — are looking for by generating examples.
</div>
<div>
<div class="images">
<img src="images/attribution-1.png" /> <img src="images/attribution-2.jpg" style="" />
</div>
<strong>Attribution</strong> As a young field, neural network interpretability does not yet have standardized terminology. Attribution has gone under many different names in the literature — including “feature visualization”! — but recent work seems to prefer terms like “attribution” and “saliency maps”. studies what part of an example is responsible for the network activating a particular way.
</div>
</figure>

This article focuses on feature visualization. While feature visualization is a powerful tool, actually getting it to work involves a number of details. In this article, we examine the major issues and explore common approaches to solving them. We find that remarkably simple methods can produce high-quality visualizations. Along the way we introduce a few tricks for exploring variation in what neurons react to, how they interact, and how to improve the optimization process.

------------------------------------------------------------------------

## Feature Visualization by Optimization

Neural networks are, generally speaking, differentiable with respect to their inputs. If we want to find out what kind of input would cause a certain behavior — whether that’s an internal neuron firing or the final output behavior — we can use derivatives to iteratively tweak the input towards that goal .

<figure class="base-grid" style="min-height: 168px;">

<figcaption>Starting from random noise, we optimize an image to activate a particular neuron (layer mixed4a, unit 11).</figcaption>
</figure>

While conceptually simple, there are subtle challenges in getting the optimization to work. We will explore them, as well as common approaches to tackle them in the section ”[The Enemy of Feature Visualization](#enemy-of-feature-vis)″.

### Optimization Objectives

What do we want examples of? This is the core question in working with examples, regardless of whether we’re searching through a dataset to find the examples, or optimizing images to create them from scratch. We have a wide variety of options in what we search for:

<figure id="optimization-objectives" class="base-grid">
<style>
    #optimization-objectives .objectives {
      grid-column: text;
      grid-template-columns: repeat(1, 1fr);
    }

    #optimization-objectives .objective {
      display: grid;
      grid-template-columns: repeat(2, 1fr) 1.1fr;
    }

    #optimization-objectives .objectives figcaption {
      padding: 4px 8px;
      word-wrap: break-word;
      word-break: break-word;
    }

    #optimization-objectives .objective .objective-icon {
      padding: 8px;
    }

    @media (min-width: 512px) {
      #optimization-objectives .objectives {
        grid-template-columns: repeat(5, 1fr);
        grid-column-gap: 16px;
      }

      #optimization-objectives .objective {
        display: flex;
        flex-flow: column;
      }

      #optimization-objectives .objectives figcaption {
        padding: 0;
        padding-top: 4px;
        word-wrap: break-word;
        word-break: break-word;
      }
    }
  </style>
<div class="objectives grid">
<div class="objective">
<div class="objective-icon">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNDQgMTQ0Ij48ZyBpZD0iUGFnZS0xLUNvcHkiIGZpbGw9Im5vbmUiIGZpbGwtcnVsZT0iZXZlbm9kZCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjcpIj48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMyIgZmlsbD0iIzg4OCIgZD0iTTQwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiBvcGFjaXR5PSIuMiIgLz48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMiIgZmlsbD0iIzg4OCIgZD0iTTIwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiBvcGFjaXR5PSIuNCIgLz48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHkiIGZpbGw9IiNBQUEiIGQ9Ik0wIDBsNTAgMjguOFYxNDRMMCAxMTUuMnoiIC8+PHBhdGggaWQ9IlJlY3RhbmdsZS1Db3B5LTQiIGZpbGw9IiNGNUE2MjMiIGQ9Ik0yNSA4My41Mmw5IDQuOTU0djE5LjgxNGwtOS00Ljk1NHoiIC8+PC9nPjwvc3ZnPg==" />
</div>
<img src="images/objectives/neuron.png" class="objective-opt" />
<strong>Neuron</strong><br />
<code>layer</code><sub><code>n</code></sub><code>[x,y,z]</code>
</div>
<div class="objective">
<div class="objective-icon">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNDQgMTQ0Ij48ZyBpZD0iUGFnZS0xLUNvcHkiIGZpbGw9Im5vbmUiIGZpbGwtcnVsZT0iZXZlbm9kZCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjcpIj48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMyIgZmlsbD0iIzg4OCIgZD0iTTQwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiBvcGFjaXR5PSIuMiIgLz48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMiIgZmlsbD0iI0Y1QTYyMyIgZD0iTTIwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiAvPjxwYXRoIGlkPSJSZWN0YW5nbGUtQ29weSIgZmlsbD0iI0FBQSIgZD0iTTAgMGw1MCAyOC44VjE0NEwwIDExNS4yeiIgLz48L2c+PC9zdmc+" />
</div>
<img src="images/objectives/channel.png" class="objective-opt" />
<strong>Channel</strong><br />
<code>layer</code><sub><code>n</code></sub><code>[:,:,z]</code>
</div>
<div class="objective">
<div class="objective-icon">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNDQgMTQ0Ij48ZyBpZD0iUGFnZS0xLUNvcHkiIGZpbGw9IiNGNUE2MjMiIGZpbGwtcnVsZT0iZXZlbm9kZCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjcpIj48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMyIgZD0iTTQwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiBvcGFjaXR5PSIuMiIgLz48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHktMiIgZD0iTTIwIDBsNTAgMjguOFYxNDRsLTUwLTI4Ljh6IiBvcGFjaXR5PSIuNCIgLz48cGF0aCBpZD0iUmVjdGFuZ2xlLUNvcHkiIGQ9Ik0wIDBsNTAgMjguOFYxNDRMMCAxMTUuMnoiIC8+PC9nPjwvc3ZnPg==" />
</div>
<img src="images/objectives/layer.png" class="objective-opt" />
<strong>Layer</strong>/DeepDream<br />
<code>layer</code><sub><code>n</code></sub><code>[:,:,:]</code><sup><code>2</code></sup>
</div>
<div class="objective">
<div class="objective-icon">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNDQgMTQ0Ij48ZyBpZD0iUGFnZS0xLUNvcHkiIGZpbGw9Im5vbmUiIGZpbGwtcnVsZT0iZXZlbm9kZCI+PGcgaWQ9Im9iamVjdGl2ZXNfbG9naXRzX3ByZSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoOSA5KSI+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTE3IiBjeD0iMTE1IiBjeT0iMjkiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciIHRyYW5zZm9ybT0ibWF0cml4KC0xIDAgMCAxIDIzMCAwKSI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTE4IiBjeD0iMTE1IiBjeT0iNjQiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciIHRyYW5zZm9ybT0ibWF0cml4KC0xIDAgMCAxIDIzMCAwKSI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTE5IiBjeD0iMTE1IiBjeT0iOTkiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciIHRyYW5zZm9ybT0ibWF0cml4KC0xIDAgMCAxIDIzMCAwKSI+PC9jaXJjbGU+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE1IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA5Ny41bC01MC4yNzItODYiIG9wYWNpdHk9Ii40MjgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE2IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA5Ny41bC01MC4yNzItNTMiIG9wYWNpdHk9Ii40MjgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE3IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA5Ny41bC01MC4yNzItMTgiIG9wYWNpdHk9Ii40MjgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE4IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA5Ny41bC01MC4yNzIgMTciIG9wYWNpdHk9Ii40MjgiIC8+PGcgaWQ9Ikdyb3VwLTItQ29weSIgc3Ryb2tlPSIjOTc5Nzk3IiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIG9wYWNpdHk9Ii40MjgiIHRyYW5zZm9ybT0ibWF0cml4KDEgMCAwIC0xIDExIDExNSkiPjxwYXRoIGlkPSJMaW5lLTMtQ29weS04IiBkPSJNNTAuNjM2IDg2LjVMLjM2NC41IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS03IiBkPSJNNTAuNjM2IDg2LjVMLjM2NCAzMy41IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS0zIiBkPSJNNTAuNjM2IDg2LjVMLjM2NCA2OC41IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS02IiBkPSJNNTAuNjM2IDg2LjVsLTUwLjI3MiAxNyIgLz48L2c+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE5IiBzdHJva2U9IiM5QjlCOUIiIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA2NC41bC01MC4yNzItNTMiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTIwIiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA2NC41bC01MC4yNzItMTgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTIxIiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA2NC41bC01MC4yNzIgMTciIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTIyIiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYwLjYzOCA2NC41bC00OS4yNzYgNTMiIC8+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTUiIGN4PSIxMSIgY3k9IjExIiByPSIxMSIgZmlsbD0iI0ZGRiIgc3Ryb2tlPSIjRDdEN0Q3Ij48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMjAiIGN4PSI1OSIgY3k9IjI5IiByPSIxMSIgZmlsbD0iI0Q4RDhEOCI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTYiIGN4PSIxMSIgY3k9IjQ2IiByPSIxMSIgZmlsbD0iI0ZGRiIgc3Ryb2tlPSIjRDdEN0Q3Ij48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMjEiIGN4PSI1OSIgY3k9IjY0IiByPSIxMSIgZmlsbD0iI0Y1QTYyMyI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTciIGN4PSIxMSIgY3k9IjgxIiByPSIxMSIgZmlsbD0iI0ZGRiIgc3Ryb2tlPSIjRDdEN0Q3Ij48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMjIiIGN4PSI1OSIgY3k9Ijk5IiByPSIxMSIgZmlsbD0iI0Q4RDhEOCI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTgiIGN4PSIxMSIgY3k9IjExNiIgcj0iMTEiIGZpbGw9IiNGRkYiIHN0cm9rZT0iI0Q3RDdENyI+PC9jaXJjbGU+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTIzIiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTc0Ljk1OCAyOS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMjQiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNMTAyLjk1OCAyOS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMjUiIHN0cm9rZT0iIzlCOUI5QiIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNNzQuOTU4IDY0LjVoLTUuODc0IiBvcGFjaXR5PSIuNCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMjYiIHN0cm9rZT0iIzlCOUI5QiIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNMTAyLjk1OCA2NC41aC01Ljg3NCIgb3BhY2l0eT0iLjQiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTI3IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTc0Ljk1OCA5OS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMjgiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNMTAyLjk1OCA5OS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cmVjdCBpZD0iUmVjdGFuZ2xlLTMtQ29weSIgd2lkdGg9IjIxIiBoZWlnaHQ9IjEwMyIgeD0iNzYuNSIgeT0iMTMuNSIgc3Ryb2tlPSIjOUI5QjlCIiBvcGFjaXR5PSIuNCIgcng9IjMiIC8+PHRleHQgaWQ9InNvZnRtYXgtY29weSIgZmlsbD0iIzk3OTc5NyIgZm9udC1mYW1pbHk9IlNGUHJvVGV4dC1MaWdodCwgU0YgUHJvIFRleHQiIGZvbnQtc2l6ZT0iMTQiIGZvbnQtd2VpZ2h0PSIzMDAiIG9wYWNpdHk9Ii42NzMiIHRyYW5zZm9ybT0icm90YXRlKC05MCA4NiA2NC41KSI+PHRzcGFuIHg9IjU5LjgxOCIgeT0iNjkuNSI+c29mdG1heDwvdHNwYW4+PC90ZXh0PjwvZz48L2c+PC9zdmc+" />
</div>
<img src="images/objectives/logits.png" class="objective-opt" />
<strong>Class Logits</strong><br />
<code>pre_softmax[k]</code>
</div>
<div class="objective">
<div class="objective-icon">
<img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdib3g9IjAgMCAxNDQgMTQ0Ij48ZyBpZD0iUGFnZS0xLUNvcHkiIGZpbGw9Im5vbmUiIGZpbGwtcnVsZT0iZXZlbm9kZCI+PGcgaWQ9Im9iamVjdGl2ZXNfbG9naXRzX3Bvc3QiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDkgOSkiPjxjaXJjbGUgaWQ9Ik92YWwtQ29weS0xNCIgY3g9IjExNSIgY3k9IjI5IiByPSIxMSIgZmlsbD0iI0Q4RDhEOCIgdHJhbnNmb3JtPSJtYXRyaXgoLTEgMCAwIDEgMjMwIDApIj48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMTUiIGN4PSIxMTUiIGN5PSI2NCIgcj0iMTEiIGZpbGw9IiNGNUE2MjMiIHRyYW5zZm9ybT0ibWF0cml4KC0xIDAgMCAxIDIzMCAwKSI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTE2IiBjeD0iMTE1IiBjeT0iOTkiIHI9IjExIiBmaWxsPSIjRDhEOEQ4IiB0cmFuc2Zvcm09Im1hdHJpeCgtMSAwIDAgMSAyMzAgMCkiPjwvY2lyY2xlPjxwYXRoIGlkPSJMaW5lLTMiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNNjEuNjM2IDk3LjVsLTUwLjI3Mi04NiIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHkiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNNjEuNjM2IDk3LjVsLTUwLjI3Mi01MyIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMiIgc3Ryb2tlPSIjOTc5Nzk3IiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIGQ9Ik02MS42MzYgOTcuNWwtNTAuMjcyLTE4IiBvcGFjaXR5PSIuNDI4IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS00IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA5Ny41bC01MC4yNzIgMTciIG9wYWNpdHk9Ii40MjgiIC8+PGcgaWQ9Ikdyb3VwLTIiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBvcGFjaXR5PSIuNDI4IiB0cmFuc2Zvcm09Im1hdHJpeCgxIDAgMCAtMSAxMSAxMTUpIj48cGF0aCBpZD0iTGluZS0zLUNvcHktOCIgZD0iTTUwLjYzNiA4Ni41TC4zNjQuNSIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktNyIgZD0iTTUwLjYzNiA4Ni41TC4zNjQgMzMuNSIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMyIgZD0iTTUwLjYzNiA4Ni41TC4zNjQgNjguNSIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktNiIgZD0iTTUwLjYzNiA4Ni41bC01MC4yNzIgMTciIC8+PC9nPjxwYXRoIGlkPSJMaW5lLTMtQ29weSIgc3Ryb2tlPSIjOUI5QjlCIiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIGQ9Ik02MS42MzYgNjQuNWwtNTAuMjcyLTUzIiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS0yIiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTYxLjYzNiA2NC41bC01MC4yNzItMTgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTQiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNNjEuNjM2IDY0LjVsLTUwLjI3MiAxNyIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktNSIgc3Ryb2tlPSIjOTc5Nzk3IiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIGQ9Ik02MC42MzggNjQuNWwtNDkuMjc2IDUzIiAvPjxjaXJjbGUgaWQ9Ik92YWwtQ29weSIgY3g9IjExIiBjeT0iMTEiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciPjwvY2lyY2xlPjxjaXJjbGUgaWQ9Ik92YWwtQ29weS05IiBjeD0iNTkiIGN5PSIyOSIgcj0iMTEiIGZpbGw9IiNGRkYiIHN0cm9rZT0iI0Q3RDdENyI+PC9jaXJjbGU+PGNpcmNsZSBpZD0iT3ZhbC1Db3B5LTIiIGN4PSIxMSIgY3k9IjQ2IiByPSIxMSIgZmlsbD0iI0ZGRiIgc3Ryb2tlPSIjRDdEN0Q3Ij48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMTAiIGN4PSI1OSIgY3k9IjY0IiByPSIxMSIgZmlsbD0iI0ZGRiIgc3Ryb2tlPSIjRDdEN0Q3Ij48L2NpcmNsZT48Y2lyY2xlIGlkPSJPdmFsLUNvcHktMyIgY3g9IjExIiBjeT0iODEiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciPjwvY2lyY2xlPjxjaXJjbGUgaWQ9Ik92YWwtQ29weS0xMSIgY3g9IjU5IiBjeT0iOTkiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciPjwvY2lyY2xlPjxjaXJjbGUgaWQ9Ik92YWwtQ29weS00IiBjeD0iMTEiIGN5PSIxMTYiIHI9IjExIiBmaWxsPSIjRkZGIiBzdHJva2U9IiNEN0Q3RDciPjwvY2lyY2xlPjxwYXRoIGlkPSJMaW5lLTMtQ29weS05IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTc0Ljk1OCAyOS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMTIiIHN0cm9rZT0iIzk3OTc5NyIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNMTAyLjk1OCAyOS41aC01Ljg3NCIgb3BhY2l0eT0iLjQyOCIgLz48cGF0aCBpZD0iTGluZS0zLUNvcHktMTAiIHN0cm9rZT0iIzlCOUI5QiIgc3Ryb2tlLWRhc2hhcnJheT0iMSwyIiBzdHJva2UtbGluZWNhcD0ic3F1YXJlIiBkPSJNNzQuOTU4IDY0LjVoLTUuODc0IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS0xMyIgc3Ryb2tlPSIjOUI5QjlCIiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIGQ9Ik0xMDIuOTU4IDY0LjVoLTUuODc0IiAvPjxwYXRoIGlkPSJMaW5lLTMtQ29weS0xMSIgc3Ryb2tlPSIjOTc5Nzk3IiBzdHJva2UtZGFzaGFycmF5PSIxLDIiIHN0cm9rZS1saW5lY2FwPSJzcXVhcmUiIGQ9Ik03NC45NTggOTkuNWgtNS44NzQiIG9wYWNpdHk9Ii40MjgiIC8+PHBhdGggaWQ9IkxpbmUtMy1Db3B5LTE0IiBzdHJva2U9IiM5Nzk3OTciIHN0cm9rZS1kYXNoYXJyYXk9IjEsMiIgc3Ryb2tlLWxpbmVjYXA9InNxdWFyZSIgZD0iTTEwMi45NTggOTkuNWgtNS44NzQiIG9wYWNpdHk9Ii40MjgiIC8+PHJlY3QgaWQ9IlJlY3RhbmdsZS0zIiB3aWR0aD0iMjEiIGhlaWdodD0iMTAzIiB4PSI3Ni41IiB5PSIxMy41IiBzdHJva2U9IiM5QjlCOUIiIHJ4PSIzIiAvPjx0ZXh0IGlkPSJzb2Z0bWF4IiBmaWxsPSIjOTc5Nzk3IiBmb250LWZhbWlseT0iU0ZQcm9UZXh0LVJlZ3VsYXIsIFNGIFBybyBUZXh0IiBmb250LXNpemU9IjE0IiB0cmFuc2Zvcm09InJvdGF0ZSgtOTAgODcgNjUuNSkiPjx0c3BhbiB4PSI2MC40OTQiIHk9IjcwLjUiPnNvZnRtYXg8L3RzcGFuPjwvdGV4dD48L2c+PC9nPjwvc3ZnPg==" />
</div>
<img src="images/objectives/logits_post.png" class="objective-opt" />
<strong>Class Probability</strong><br />
<code>softmax[k]</code>
</div>
</div>
<figcaption><p>Different <strong>optimization objectives</strong> show what different parts of a network are looking for.</p>
<br />

<p><strong><code>n</code></strong> layer index<br />
<strong><code>x,y</code></strong> spatial position<br />
<strong><code>z</code></strong> channel index<br />
<strong><code>k</code></strong> class index</p></figcaption>
</figure>

If we want to understand individual features, we can search for examples where they have high values — either for a *neuron* at an individual position, or for an entire *channel*. We used the channel objective to create most of the images in this article.

If we want to understand a *layer* as a whole, we can use the DeepDream objective , searching for images the layer finds “interesting.”

And if we want to create examples of output classes from a classifier, we have two options — optimizing *class logits* before the softmax or optimizing *class probabilities* after the softmax. One can see the logits as the evidence for each class, and the probabilities as the likelihood of each class given the evidence. Unfortunately, the easiest way to increase the probability softmax gives to a class is often to make the alternatives unlikely rather than to make the class of interest likely . From our experience, optimizing pre-softmax logits produces images of better visual quality. While the standard explanation is that maximizing probability doesn’t work very well because you can just push down evidence for other classes, an alternate hypothesis is that it’s just harder to optimize through the softmax function. We understand this has sometimes been an issue in adversarial examples, and the solution is to optimize the LogSumExp of the logits instead. This is equivalent to optimizing softmax but generally more tractable. Our experience was that the LogSumExp trick doesn’t seem better than dealing with the raw probabilities.\
\
Regardless of why that happens, it can be fixed by very strong regularization with generative models. In this case the probabilities can be a very principled thing to optimize.

The objectives we’ve mentioned only scratch the surface of possible objectives — there are a lot more that one could try. Of particular note are the objectives used in style transfer , which can teach us about the kinds of style and content a network understands, and objectives used in optimization-based model inversion , which help us understand what information a model keeps and what it throws away. We are only at the beginning of understanding which objectives are interesting, and there is a lot of room for more work in this area.

### Why visualize by optimization?

Optimization can give us an example input that causes the desired behavior — but why bother with that? Couldn’t we just look through the dataset for examples that cause the desired behavior?

It turns out that optimization approach can be a powerful way to understand what a model is really looking for, because it separates the things causing behavior from things that merely correlate with the causes. For example, consider the following neurons visualized with dataset examples and optimization:

<figure style="grid-column: screen;">

</figure>

Optimization also has the advantage of flexibility. For example, if we want to study how neurons jointly represent information, we can easily ask how a particular example would need to be different for an additional neuron to activate. This flexibility can also be helpful in visualizing how features evolve as the network trains. If we were limited to understanding the model on the fixed examples in our dataset, topics like these ones would be much harder to explore.

On the other hand, there are also significant challenges to visualizing features with optimization. In the following sections we’ll examine techniques to get diverse visualizations, understand how neurons interact, and avoid high frequency artifacts.

------------------------------------------------------------------------

## Diversity

Do our examples show us the full picture? When we create examples by optimization, this is something we need to be very careful of. It’s entirely possible for genuine examples to still mislead us by only showing us one “facet” of what a feature represents.

Dataset examples have a big advantage here. By looking through our dataset, we can find diverse examples. It doesn’t just give us ones activating a neuron intensely: we can look across a whole spectrum of activations to see what activates the neuron to different extents.

<figure class="shaded-figure" style="grid-column: screen;">
<div class="base-grid" style="margin-top: 4px;">
<div id="colab-negative" style="grid-column: text / text;">

</div>
</div>
</figure>

In contrast, optimization generally gives us just one extremely positive example — and if we’re creative, a very negative example as well. Is there some way that optimization could also give us this diversity?

### Achieving Diversity with Optimization

A given feature of a network may respond to a wide range of inputs. On the class level, for example, a classifier that has been trained to recognize dogs should recognize both closeups of their faces as well as wider profile images — even though those have quite different visual appearances. Early work by Wei *et al.* attempts to demonstrate this “intra-class” diversity by recording activations over the entire training set, clustering them and optimizing for the cluster centroids, revealing the different facets of a class that were learned.

A different approach by Nguyen, Yosinski, and collaborators was to search through the dataset for diverse examples and use those as starting points for the optimization process . The idea is that this initiates optimization in different facets of the feature so that the resulting example from optimization will demonstrate that facet. In more recent work, they combine visualizing classes with a generative model, which they can sample for diverse examples . Their first approach had limited success, and while the generative model approach works very well — we’ll discuss it more in the section on regularization under [learned priors](#learned-priors) — it can be a bit tricky.

We find there’s a very simple way to achieve diversity: adding a “diversity term” For this article we use an approach based on ideas from artistic style transfer. Following that work, we begin by computing the Gram matrix <span class="katex"><span class="katex-mathml">$`G`$</span></span> of the channels, where <span class="katex"><span class="katex-mathml">$`G_{i,j}`$</span></span> is a the dot product between the (flattened) response of filter <span class="katex"><span class="katex-mathml">$`i`$</span></span> and filter <span class="katex"><span class="katex-mathml">$`j`$</span></span>: <span class="katex-display"><span class="katex"><span class="katex-mathml">$`G_{i,j} = \sum_{x,y} \text{layer}_n\text{[x, y, i]} \cdot \text{layer}_n\text{[x, y, j]}`$</span></span></span> From this, we compute the diversity term: the negative pairwise cosine similarity of pairs of visualizations. <span class="katex-display"><span class="katex"><span class="katex-mathml">$`C_{\text{diversity}} = - \sum_{a} \sum_{b\neq a} ~ \frac{\text{vec}(G_a) \cdot \text{vec}(G_b)}{||\text{vec}(G_a)||~||\text{vec}(G_b)||}`$</span></span></span> We then maximize the diversity term jointly with the regular optimization objective. to one’s objective that pushes multiple examples to be different from each other. The diversity term can take a variety of forms, and we don’t have much understanding of their benefits yet. One possibility is to penalize the cosine similarity of different examples. Another is to use ideas from style transfer to force the feature to be displayed in different styles.

In lower level neurons, a diversity term can reveal the different facets a feature represents:

<figure class="grid l-page" style="grid-template-columns: repeat(6, 1fr)">
<div style="">
<img src="images/diversity/mixed4a_97_optimized.png" style="max-width: 147px;" />
Simple Optimization
</div>
<div style="grid-column-end: span 4">
<img src="images/diversity/mixed4a_97_diversity.png" />
Optimization with diversity reveals four different, curvy facets. <em>Layer mixed4a, Unit 97</em><br />

<div id="colab-diversity">

</div>
</div>
<div style="">
<img src="images/diversity/mixed4a_97_examples.jpg" style="max-width: 147px;" />
Dataset examples
</div>
</figure>

Diverse feature visualizations allow us to more closely pinpoint what activates a neuron, to the degree that we can make, and — by looking at dataset examples — *check* predictions about what inputs will activate the neuron.

For example, let’s examine this simple optimization result.

<span style="display: block; float: left; width: 147px; margin-right: 1em; margin-bottom: 0.5em; margin-top: 3px"> ![](images/diversity/mixed4a_143_optimized.png) <span class="figcaption">Simple optimization</span> </span> Looking at it in isolation one might infer that this neuron activates on the top of dog heads, as the optimization shows both eyes and only downward curved edges. Looking at the optimization with diversity however, we see optimization results which don’t include eyes, and also one which includes upward curved edges. We thus have to broaden our expectation of what this neuron activates on to be mostly about the fur texture. Checking this hypothesis against dataset examples shows that is broadly correct. Note the spoon with a texture and color similar enough to dog fur for the neuron to activate.

<figure class="base-grid">
<div style="grid-column: text;">
<img src="images/diversity/mixed4a_143_diversity.png" />
Optimization with diversity. <em>Layer mixed4a, Unit 143</em>
</div>
<div style="grid-column: gutter;">
<img src="images/diversity/mixed4a_143_examples.jpg" style="max-width: 147px;" />
Dataset examples
</div>
</figure>

The effect of diversity can be even more striking in higher level neurons, where it can show us different types of objects that stimulate a neuron. For example, one neuron responds to different kinds of balls, even though they have a variety of appearances.

<figure class="grid l-page" style="grid-template-columns: repeat(6, 1fr)">
<div style="">
<img src="images/diversity/mixed5a_9_optimized.png" style="max-width: 147px;" />
Simple Optimization
</div>
<div style="grid-column-end: span 4">
<img src="images/diversity/mixed5a_9_diversity.png" />
Optimization with diversity reveals multiple types of balls. <em>Layer mixed5a, Unit 9</em>
</div>
<div style="">
<img src="images/diversity/mixed5a_9_examples.jpg" style="max-width: 147px;" />
Dataset examples
</div>
</figure>

This simpler approach has a number of shortcomings: For one, the pressure to make examples different can cause unrelated artifacts (such as eyes) to appear. Additionally, the optimization may make examples be different in an unnatural way. For example, in the above example one might want to see examples of soccer balls clearly separated from other types of balls like golf or tennis balls. Dataset based approaches such as Wei *et al.* can split features apart more naturally — however they may not be as helpful in understanding how the model will behave on different data.

Diversity also starts to brush on a more fundamental issue: while the examples above represent a mostly coherent idea, there are also neurons that represent strange mixtures of ideas. Below, a neuron responds to two types of animal faces, and also to car bodies.

<figure class="grid l-page" style="grid-template-columns: repeat(6, 1fr)">
<div style="">
<img src="images/diversity/mixed4e_55_optimized.png" style="max-width: 147px;" />
Simple Optimization
</div>
<div style="grid-column-end: span 4">
<img src="images/diversity/mixed4e_55_diversity.png" />
Optimization with diversity show cats, foxes, but also cars. <em>Layer mixed4e, Unit 55</em>
</div>
<div style="">
<img src="images/diversity/mixed4e_55_examples.jpg" style="max-width: 147px;" />
Dataset examples
</div>
</figure>

Examples like these suggest that neurons are not necessarily the right semantic units for understanding neural nets.

------------------------------------------------------------------------

## Interaction between Neurons

If neurons are not the right way to understand neural nets, what is? In real life, combinations of neurons work together to represent images in neural networks. A helpful way to think about these combinations is geometrically: let’s define *activation space* to be all possible combinations of neuron activations. We can then think of individual neuron activations as the *basis vectors* of this activation space. Conversely, a combination of neuron activations is then just a vector in this space.

This framing unifies the concepts “neurons” and “combinations of neurons” as “vectors in activation space”. It allows us to ask: Should we expect the directions of the basis vectors to be any more interpretable than the directions of other vectors in this space?

Szegedy *et al.* found that random directions seem just as meaningful as the directions of the basis vectors. More recently Bau, Zhou *et al.* found the directions of the basis vectors to be interpretable more often than random directions. Our experience is broadly consistent with both results; we find that random directions often seem interpretable, but at a lower rate than basis directions.

<figure class="base-grid">

<figcaption><p>Dataset examples and optimized examples of <strong>random directions</strong> in activation space. The directions shown here were hand-picked for interpretability.</p>
<div id="colab-random">

</div></figcaption>
</figure>

We can also define interesting directions in activation space by doing arithmetic on neurons. For example, if we add a “black and white” neuron to a “mosaic” neuron, we obtain a black and white version of the mosaic. This is reminiscent of semantic arithmetic of word embeddings as seen in Word2Vec or generative models’ latent spaces.

<figure class="base-grid shaded-figure">

<figcaption><p>By jointly optimizing two neurons we can get a sense of how they interact.</p>
<div id="colab-combine">

</div></figcaption>
</figure>

These examples show us how neurons jointly represent images. To better understand how neurons interact, we can also interpolate between them. The optimization objective is a linear interpolation between the individual channel objectives. To get the interpolations to look better, we also add a small alignment objective that encourages lower layer activations to be similar. We additionally use a combination of separate and shared image parameterizations to make it easier for the optimization algorithm to cause objects to line up, while still giving it the freedom to create any image it needs to. This is similar to interpolating in the latent space of generative models.

<figure class="base-grid shaded-figure">

<figcaption><div id="colab-interpolation">

</div></figcaption>
</figure>

This is only starting to scratch the surface of how neurons interact. The truth is that we have almost no clue how to select meaningful directions, or whether there even exist particularly meaningful directions. Independent of finding directions, there are also questions on how directions interact — for example, interpolation can show us how a small number of directions interact, but in reality there are hundreds of directions interacting.

------------------------------------------------------------------------

## The Enemy of Feature Visualization

If you want to visualize features, you might just optimize an image to make neurons fire. Unfortunately, this doesn’t really work. Instead, you end up with a kind of neural network optical illusion — an image full of noise and nonsensical high-frequency patterns that the network responds strongly to.

<figure class="shaded-figure base-grid">

<figcaption><p>Even if you carefully tune learning rate, you’ll get noise.</p>
<p>Optimization results are enlarged to show detail and artifacts.</p>
<br />

<div id="colab-regularization-naive">

</div></figcaption>
</figure>

These patterns seem to be the images kind of cheating, finding ways to activate neurons that don’t occur in real life. If you optimize long enough, you’ll tend to see some of what the neuron genuinely detects as well, but the image is dominated by these high frequency patterns. These patterns seem to be closely related to the phenomenon of adversarial examples .

We don’t fully understand why these high frequency patterns form, but an important part seems to be strided convolutions and pooling operations, which create high-frequency patterns in the gradient .

Each **strided convolution or pooling** creates checkerboard patterns in the gradient magnitudes when we backprop through it.

<figure style="grid-column: page;">

</figure>

These high-frequency patterns show us that, while optimization based visualization’s freedom from constraints is appealing, it’s a double-edged sword. Without any constraints on images, we end up with adversarial examples. These are certainly interesting, but if we want to understand how these models work in real life, we need to somehow move past them…

### The Spectrum of Regularization

Dealing with this high frequency noise has been one of the primary challenges and overarching threads of feature visualization research. If you want to get useful visualizations, you need to impose a more natural structure using some kind of prior, regularizer, or constraint.

In fact, if you look at most notable papers on feature visualization, one of their main points will usually be an approach to regularization. Researchers have tried a lot of different things!

We can think of all of these approaches as living on a spectrum, based on how strongly they regularize the model. On one extreme, if we don’t regularize at all, we end up with adversarial examples. On the opposite end, we search over examples in our dataset and run into all the limitations we discussed earlier. In the middle we have three main families of regularization options.

<style>
  #feature-vis-history .row {
  }
  #feature-vis-history .line {
    width: 900px;
  }
  #feature-vis-history .row .info {
    display: inline-block;
    width: 320px;
    height: 56px;
    vertical-align: top;
  }
  #feature-vis-history .row .info img {
    width: 56px;
    height: 56px;
    border-radius: 5px;
    background: #EEE;
  }
  #feature-vis-history figcaption {
    line-height: 16px;
    vertical-align: top;
  }
  #feature-vis-history .row .info figcaption {
    width: 250px;
    margin-left: 8px;
    display: inline-block;
  }
  #feature-vis-history .row.header-row .info figcaption {
    margin-left: 0;
  }
  #feature-vis-history .header-row .sub-headers {
    display: inline-block;
    margin-top: 16px;
    margin-bottom: 10px;
    vertical-align: top;
  }
  #feature-vis-history .header-row .sub-headers figcaption {
    width: 100px; /*104px;*/
    display: inline-block;
    word-wrap: break-word;
    word-break: keep-all;
  }

  #feature-vis-history .row .spacer {
    display: inline-block;
    height: 48px;
    width: 45px;
  }

  #feature-vis-history .info p {
    margin-bottom: 4px;
  }

  #feature-vis-history .info .paper-title {
    font-weight: bold;
  }

  #feature-vis-history .info .paper-text {

  }

  @media (max-width: 1100px) {
    #feature-vis-history .row .spacer {
      display: inline-block;
      height: 48px;
      width: 24px;
    }
    #feature-vis-history .line {
      width: 750px;
    }
  }

  #feature-vis-history .row .category-check-container {
    /*vertical-align: middle;*/
    display: inline-block;
    margin: 8px;
    margin-left: 0px;
    margin-right: 70px;
    width: 32px;
    height: 32px;
    border-radius: 5px;
    border: 1px solid #CCC;
  }
  #feature-vis-history .row .category-check-container .category-check {
    margin: 6px;
    width: 20px;
    height: 20px;
    border-radius: 6px;
  }
  #feature-vis-history .row .category-check-container .set {
    background: #909092;
  }
  #feature-vis-history .line {
    margin-top: 4px;
    margin-bottom: 4px;
    margin-left: 67px;
    height: 1px;
    background: #EAEAEA;
  }

</style>

<figure id="feature-vis-history" style="grid-column: screen; min-height: 750px; overflow-x: scroll;">
<div class="wrapper" style="min-width: 950px; width: 950px; padding: 0 1rem; margin: 0 auto;">
<div class="row header-row" data-svelte-1206690277="">
<div class="info">

</div>
<div class="spacer">

</div>
<div style="display: inline-block;">
<div class="info" style="display: block; width: 300px;">
<strong>Weak Regularization</strong> avoids misleading correlations, but is less connected to real use.
</div>
<div class="sub-headers" style="display: block;">
<strong>Unregularized</strong>
<strong></strong>
<div>
Frequency
</div>
<div style="margin-top: 0px;">
Penalization
</div>
<strong></strong>
<div>
Transformation
</div>
<div style="margin-top: 0px;">
Robustness
</div>
</div>
</div>
<div class="spacer">

</div>
<div style="display: inline-block;">
<div style="display: block;">
<strong>Strong Regularization</strong> gives more realistic examples at risk of misleading correlations.
</div>
<div class="sub-headers" style="display: block;">
<strong></strong>
<div>
Learned
</div>
<div style="margin-top: 0px;">
Prior
</div>
<strong></strong>
<div>
Dataset
</div>
<div style="margin-top: 0px;">
Examples
</div>
</div>
</div>
</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Erhan2009.png" />
<p>Erhan, <em>et al.</em>, 2009</p>
<p>Introduced core idea. Minimal regularization.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Szegedy2013.png" />
<p>Szegedy, <em>et al.</em>, 2013</p>
<p>Adversarial examples. Visualizes with dataset examples.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Mahendran2015.png" />
<p>Mahendran &amp; Vedaldi, 2015</p>
<p>Introduces total variation regularizer. Reconstructs input from representation.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Nguyen2015.png" />
<p>Nguyen, <em>et al.</em>, 2015</p>
<p>Explores counterexamples. Introduces image blurring.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Mordvintsev2015.png" />
<p>Mordvintsev, <em>et al.</em>, 2015</p>
<p>Introduced jitter &amp; multi-scale. Explored GMM priors for classes.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Oygard2015.png" />
<p>Øygard, <em>et al.</em>, 2015</p>
<p>Introduces gradient blurring.<br />
(Also uses jitter.)</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Tyka2016.png" />
<p>Tyka, <em>et al.</em>, 2016</p>
<p>Regularizes with bilateral filters.<br />
(Also uses jitter.)</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Mordvintsev2016.png" />
<p>Mordvintsev, <em>et al.</em>, 2016</p>
<p>Normalizes gradient frequencies.<br />
(Also uses jitter.)</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Nguyen2016a.png" />
<p>Nguyen, <em>et al.</em>, 2016</p>
<p>Paramaterizes images with GAN generator.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
<div class="row" data-svelte-1206690277="">
<div class="info">
<img src="images/prior_vis_icons/Nguyen2016b.png" />
<p>Nguyen, <em>et al.</em>, 2016</p>
<p>Uses denoising autoencoder prior to make a generative model.</p>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
<div class="spacer">

</div>
<div class="category-check-container">
<div class="category-check set">

</div>
</div>
<div class="category-check-container">
<div class="category-check">

</div>
</div>
</div>
<div class="line" data-svelte-1206690277="">

</div>
</div>
</figure>

### Three Families of Regularization

Let’s consider these three intermediate categories of regularization in more depth.

**Frequency penalization** directly targets the high frequency noise these methods suffer from. It may explicitly penalize variance between neighboring pixels (total variation) , or implicitly penalize high-frequency noise by blurring the image each optimization step . If we think about blurring in Fourier space, it is equivalent to adding a scaled L2 penalty to the objective, penalizing each Fourier-component based on its frequency. Unfortunately, these approaches also discourage legitimate high-frequency features like edges along with noise. This can be slightly improved by using a bilateral filter, which preserves edges, instead of blurring .

(Some work uses similar techniques to reduce high frequencies in the gradient before they accumulate in the visualization . These techniques are in some ways very similar to the above and in some ways radically different — we’ll examine them in the next section, [Preconditioning and Parameterization](#preconditioning).)

<figure class="shaded-figure base-grid">

<figcaption><p>Frequency penalization directly targets high frequency noise</p>
<div id="colab-regularization-freq">

</div></figcaption>
</figure>

**Transformation robustness** tries to find examples that still activate the optimization target highly even if we slightly transform them. Even a small amount seems to be very effective in the case of images , especially when combined with a more general regularizer for high-frequencies . Concretely, this means that we stochastically jitter, rotate or scale the image before applying the optimization step.

<figure class="shaded-figure base-grid">

<figcaption><p>Stochastically transforming the image before applying the optimization step suppresses noise</p>
<div id="colab-regularization-transform">

</div></figcaption>
</figure>

**Learned priors.** Our previous regularizers use very simple heuristics to keep examples reasonable. A natural next step is to actually learn a model of the real data and try to enforce that. With a strong model, this becomes similar to searching over the dataset. This approach produces the most photorealistic visualizations, but it may be unclear what came from the model being visualized and what came from the prior.

One approach is to learn a generator that maps points in a latent space to examples of your data, such as a GAN or VAE, and optimize within that latent space . An alternative approach is to learn a prior that gives you access to the gradient of probability; this allows you to jointly optimize for the prior along with your objective . When one optimizes for the prior and the probability of a class, one recovers a generative model of the data conditioned on that particular class. Finally, Wei *et al.* approximate a generative model prior, at least for the color distribution, by penalizing distance between patches of the output and the nearest patches retrieved from a database of image patches collected from the training data.

------------------------------------------------------------------------

## Preconditioning and Parameterization

\

In the previous section, we saw a few methods that reduced high frequencies *in the gradient* rather than the visualization itself. It’s not clear this is really a regularizer: it resists high frequencies, but still allows them to form when the gradient consistently pushes for it. If it isn’t a regularizer, what does transforming the gradient like this do?

Transforming the gradient like this is actually quite a powerful tool — it’s called “preconditioning” in optimization. You can think of it as doing steepest descent to optimize the same objective, but in another parameterization of the space or under a different notion of distance. Gradient blurring is equivalent to gradient descent in a different parameterization of image space, where high frequency dimensions are stretched to make moving in those directions slower. Gradient Laplacian Pyramid normalization is a kind of adaptive learning rate approach in the same space. This changes which direction of descent will be steepest, and how fast the optimization moves in each direction, but it does not change what the minimums are. If there are many local minima, it can stretch and shrink their basins of attraction, changing which ones the optimization process falls into. As a result, using the right preconditioner can make an optimization problem radically easier.

How can we choose a preconditioner that will give us these benefits? A good first guess is one that makes your data decorrelated and whitened. In the case of images this means doing gradient descent in the Fourier basis, This points to a profound fact about the Fourier transform. As long as a correlation is consistent across spatial positions — such as the correlation between a pixel and its left neighbor being the same across all positions of an image — the Fourier coefficients will be independent variables. To see this, note that such a spatially consistent correlation can be expressed as a convolution, and by the convolution theorem becomes pointwise multiplication after the Fourier transform. with frequencies scaled so that they all have equal energy. Note that we have to be careful to get the colors to be decorrelated, too. The Fourier transforms decorrelates spatially, but a correlation will still exist between colors. To address this, we explicitly measure the correlation between colors in the training set and use a Cholesky decomposition to decorrelate them. Compare the directions of steepest decent before and after decorrelating colors:\
<span style="display: block; padding-top: 1em;"> <span style="display: inline-block;"> <img src="images/correlated_colors.jpeg" style="height: 112px; width: 112px; display: block;" /> <span class="figcaption"> Correlated Colors </span> </span> <span style="display: inline-block;"> <img src="images/decorrelated_colors.jpeg" style="height: 112px; width: 112px; display: block;" /> <span class="figcaption"> Decorrelated Colors </span> </span> </span>

Let’s see how using different measures of distance changes the direction of steepest descent. The regular L<sup>2</sup> gradient can be quite different from the directions of steepest descent in the L<sup>∞</sup> metric or in the decorrelated space:

<figure class="shaded-figure base-grid">

<figcaption>Three directions of steepest descent under different notions of distance</figcaption>
</figure>

All of these directions are valid descent directions for the same objective, but we can see they’re radically different. Notice that optimizing in the decorrelated space reduces high frequencies, while using L<sup>∞</sup> increases them.

Using the decorrelated descent direction results in quite different visualizations. It’s hard to do really fair comparisons because of hyperparameters, but the resulting visualizations seem a lot better — and develop faster, too.

<figure class="shaded-figure base-grid">

<figcaption><p>Combining the preconditioning and transformation robustness improves quality even further</p>
<div id="colab-regularization-preconditioner">

</div></figcaption>
</figure>

(Unless otherwise noted, the images in this article were optimizing in the decorrelated space and a suite of transformation robustness techniques. Images were optimized for 2560 steps in a color-decorrelated fourier-transformed space, using Adam at a learning rate of 0.05. We used each of following transformations in the given order at each step of the optimization:\
\
• Padding the input by 16 pixels to avoid edge artifacts\
• Jittering by up to 16 pixels\
• Scaling by a factor randomly selected from this list: 1, 0.975, 1.025, 0.95, 1.05\
• Rotating by an angle randomly selected from this list; in degrees: -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5\
• Jittering a second time by up to 8 pixels\
• Cropping the padding\
)

Is the preconditioner merely accelerating descent, bringing us to the same place normal gradient descent would have brought us if we were patient enough? Or is it also regularizing, changing which local minima we get attracted to? It’s hard to tell for sure. On the one hand, gradient descent seems to continue improving as you exponentially increase the number of optimization steps — it hasn’t converged, it’s just moving very slowly. On the other hand, if you turn off all other regularizers, the preconditioner seems to reduce high-frequency patterns.

------------------------------------------------------------------------

## Conclusion

Neural feature visualization has made great progress over the last few years. As a community, we’ve developed principled ways to create compelling visualizations. We’ve mapped out a number of important challenges and found ways of addressing them.

In the quest to make neural networks interpretable, feature visualization stands out as one of the most promising and developed research directions. By itself, feature visualization will never give a completely satisfactory understanding. We see it as one of the fundamental building blocks that, combined with additional tools, will empower humans to understand these systems.

There remains still a lot of important work to be done in improving feature visualization. Some issues that stand out include understanding neuron interaction, finding which units are most meaningful for understanding neural net activations, and giving a holistic view of the facets of a feature.

### Additional Resources

[**Appendix:** GoogLeNet Visualizations](appendix/)\
Visualizations of every channel in GoogLeNet

[**Code:** tensorflow/lucid](https://github.com/tensorflow/lucid)\
Open-source implementation of our techniques

[**Follow-up:** The Building Blocks of Interpretability](https://distill.pub/2018/building-blocks/)\
Exploration of how feature visualization and other techniques can be combined.

### Acknowledgments

We are extremely grateful to Shan Carter and Ian Goodfellow. Shan gave thoughtful feedback, especially on the design of the article. Ian generously stepped in to handle the review process of this article — we would not have been able to publish it without him.

We’re also grateful for the comments, thoughts and support of Arvind Satyanarayan, Ian Johnson, Greg Corrado, Blaise Aguera y Arcas, Katherine Ye, Michael Nielsen, Emma Pierson, Dario Amodei, Mike Tyka, Andrea Vedaldi, Ruth Fong, Jason Freidenfelds, Geoffrey Hinton, Timon Ruban, Been Kim, Martin Wattenberg, and Fernanda Viegas.

This work was made possible by many open source tools, for which we are grateful. In particular, all of our experiments were based on Tensorflow.

### Author Contributions

**Writing, Exposition, and Diagram Contributions.** Chris drafted most of the text of the article and made the original version of most interactive diagrams. Ludwig made the neuron addition, dataset examples, and interpolation diagrams, as well as refined the others. Ludwig also created the appendix that visualizes all of GoogLeNet.

**Research Contributions.** The biggest technical contribution of this work is likely the section on preconditioning. Alex discovered in prior work that normalizing gradient frequencies had a radical effect on visualizing neurons. Chris reframed this as adaptive gradient descent in a different basis. Together, they iterated on a number of ways of parameterizing images. Similarly, Alex originally introduced the use of diversity term, and Chris reﬁned using it. Chris did the exploration of interpolating between neurons.

**Infrastructure Contributions.** All experiments are based on code written by Alex, some of which was [published previously](https://github.com/tensorflow/tensorflow/blob/master/tensorflow/examples/tutorials/deepdream/deepdream.ipynb). Alex, Chris and Ludwig all contributed significantly to refining this into the present library, [Lucid](https://github.com/tensorflow/lucid). Alex and Chris introduced particularly important abstractions.

### Discussion and Review

[Review 1 - Anonymous](https://github.com/distillpub/post--feature-visualization/issues/1)\
[Review 2 - Anonymous](https://github.com/distillpub/post--feature-visualization/issues/4)\
[Review 3 - Anonymous](https://github.com/distillpub/post--feature-visualization/issues/6)\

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

1.  <span id="szegedy2015going"><span class="title">Going deeper with convolutions</span>  [\[PDF\]](https://arxiv.org/pdf/1409.4842.pdf)\
    Szegedy, C., Liu, W., Jia, Y., Sermanet, P., Reed, S., Anguelov, D., Erhan, D., Vanhoucke, V. and Rabinovich, A., 2015. Proceedings of the IEEE conference on computer vision and pattern recognition, pp. 1--9.</span>
2.  <span id="deng2009imagenet"><span class="title">Imagenet: A large-scale hierarchical image database</span>  [\[PDF\]](http://www.image-net.org/papers/imagenet_cvpr09.pdf)\
    Deng, J., Dong, W., Socher, R., Li, L., Li, K. and Fei-Fei, L., 2009. Computer Vision and Pattern Recognition, 2009. CVPR 2009. IEEE Conference on, pp. 248--255. <a href="https://doi.org/10.1109/cvprw.2009.5206848" style="text-decoration:inherit;">DOI: 10.1109/cvprw.2009.5206848</a></span>
3.  <span id="erhan2009visualizing"><span class="title">Visualizing higher-layer features of a deep network</span>  [\[PDF\]](https://www.researchgate.net/profile/Aaron_Courville/publication/265022827_Visualizing_Higher-Layer_Features_of_a_Deep_Network/links/53ff82b00cf24c81027da530.pdf)\
    Erhan, D., Bengio, Y., Courville, A. and Vincent, P., 2009. University of Montreal, Vol 1341, pp. 3.</span>
4.  <span id="mordvintsev2015inceptionism"><span class="title">Inceptionism: Going deeper into neural networks</span>  [\[HTML\]](https://research.googleblog.com/2015/06/inceptionism-going-deeper-into-neural.html)\
    Mordvintsev, A., Olah, C. and Tyka, M., 2015. Google Research Blog.</span>
5.  <span id="simonyan2013deep"><span class="title">Deep inside convolutional networks: Visualising image classification models and saliency maps</span>  [\[PDF\]](https://arxiv.org/pdf/1312.6034.pdf)\
    Simonyan, K., Vedaldi, A. and Zisserman, A., 2013. arXiv preprint arXiv:1312.6034.</span>
6.  <span id="gatys2015neural"><span class="title">A neural algorithm of artistic style</span>  [\[PDF\]](https://arxiv.org/pdf/1508.06576.pdf)\
    Gatys, L.A., Ecker, A.S. and Bethge, M., 2015. arXiv preprint arXiv:1508.06576.</span>
7.  <span id="mahendran2015understanding"><span class="title">Understanding deep image representations by inverting them</span>  [\[PDF\]](https://arxiv.org/pdf/1412.0035v1.pdf)\
    Mahendran, A. and Vedaldi, A., 2015. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pp. 5188--5196. <a href="https://doi.org/10.1109/cvpr.2015.7299155" style="text-decoration:inherit;">DOI: 10.1109/cvpr.2015.7299155</a></span>
8.  <span id="mneuron2015"><span class="title">Understanding Intra-Class Knowledge Inside {CNN}</span>  [\[PDF\]](http://arxiv.org/pdf/1507.02379.pdf)\
    Wei, D., Zhou, B., Torralba, A. and Freeman, W.T., 2015. CoRR, Vol abs/1507.02379.</span>
9.  <span id="nguyen2016multifaceted"><span class="title">Multifaceted feature visualization: Uncovering the different types of features learned by each neuron in deep neural networks</span>  [\[PDF\]](https://arxiv.org/pdf/1602.03616.pdf)\
    Nguyen, A., Yosinski, J. and Clune, J., 2016. arXiv preprint arXiv:1602.03616.</span>
10. <span id="nguyen2016plug"><span class="title">Plug & play generative networks: Conditional iterative generation of images in latent space</span>  [\[PDF\]](https://arxiv.org/pdf/1612.00005.pdf)\
    Nguyen, A., Yosinski, J., Bengio, Y., Dosovitskiy, A. and Clune, J., 2016. arXiv preprint arXiv:1612.00005.</span>
11. <span id="szegedy2013intriguing"><span class="title">Intriguing properties of neural networks</span>  [\[PDF\]](https://arxiv.org/pdf/1312.6199.pdf)\
    Szegedy, C., Zaremba, W., Sutskever, I., Bruna, J., Erhan, D., Goodfellow, I. and Fergus, R., 2013. arXiv preprint arXiv:1312.6199.</span>
12. <span id="netdissect2017"><span class="title">Network Dissection: Quantifying Interpretability of Deep Visual Representations</span>  [\[PDF\]](https://arxiv.org/pdf/1704.05796.pdf)\
    Bau, D., Zhou, B., Khosla, A., Oliva, A. and Torralba, A., 2017. Computer Vision and Pattern Recognition.</span>
13. <span id="odena2016deconvolution"><span class="title">Deconvolution and checkerboard artifacts</span>  [\[link\]](http://distill.pub/2016/deconv-checkerboard/)\
    Odena, A., Dumoulin, V. and Olah, C., 2016. Distill, Vol 1(10), pp. e3. <a href="https://doi.org/distill.00003" style="text-decoration:inherit;">DOI: distill.00003</a></span>
14. <span id="nguyen2015deep"><span class="title">Deep neural networks are easily fooled: High confidence predictions for unrecognizable images</span>  [\[PDF\]](https://arxiv.org/pdf/1412.1897.pdf)\
    Nguyen, A., Yosinski, J. and Clune, J., 2015. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pp. 427--436. <a href="https://doi.org/10.1109/cvpr.2015.7298640" style="text-decoration:inherit;">DOI: 10.1109/cvpr.2015.7298640</a></span>
15. <span id="oygard2015vis"><span class="title">Visualizing GoogLeNet Classes</span>  [\[link\]](https://www.auduno.com/2015/07/29/visualizing-googlenet-classes/)\
    Øygard, A., 2015.</span>
16. <span id="tyka2016bilateral"><span class="title">Class visualization with bilateral filters</span>  [\[HTML\]](https://mtyka.github.io/deepdream/2016/02/05/bilateral-class-vis.html)\
    Tyka, M., 2016.</span>
17. <span id="mordvintsev2016deepdreaming"><span class="title">DeepDreaming with TensorFlow</span>  [\[link\]](https://github.com/tensorflow/tensorflow/blob/master/tensorflow/examples/tutorials/deepdream/deepdream.ipynb)\
    Mordvintsev, A., 2016.</span>
18. <span id="nguyen2016synthesizing"><span class="title">Synthesizing the preferred inputs for neurons in neural networks via deep generator networks</span>  [\[PDF\]](https://arxiv.org/pdf/1605.09304.pdf)\
    Nguyen, A., Dosovitskiy, A., Yosinski, J., Brox, T. and Clune, J., 2016. Advances in Neural Information Processing Systems, pp. 3387--3395.</span>
19. <span id="abadi2016tensorflow"><span class="title">Tensorflow: Large-scale machine learning on heterogeneous distributed systems</span>  [\[PDF\]](https://arxiv.org/pdf/1603.04467.pdf)\
    Abadi, M., Agarwal, A., Barham, P., Brevdo, E., Chen, Z., Citro, C., Corrado, G.S., Davis, A., Dean, J., Devin, M., Ghemawat, S., Goodfellow, I.J., Harp, A., Irving, G., Isard, M., Jia, Y., J{\\{o}}zefowicz, R., Kaiser, L., Kudlur, M., Levenberg, J., Man{\\{e}}, D., Monga, R., Moore, S., Murray, D.G., Olah, C., Schuster, M., Shlens, J., Steiner, B., Sutskever, I., Talwar, K., Tucker, P.A., Vanhoucke, V., Vasudevan, V., Vi{\\{e}}gas, F.B., Vinyals, O., Warden, P., Wattenberg, M., Wicke, M., Yu, Y. and Zheng, X., 2016. arXiv preprint arXiv:1603.04467.</span>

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

If you see mistakes or want to suggest changes, please [create an issue on GitHub](https://github.com/distillpub/post--feature-visualization/issues/new).

### Reuse

Diagrams and text are licensed under Creative Commons Attribution [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the <a href="https://github.com/distillpub/post--feature-visualization" class="github">source available on GitHub</a>, unless noted otherwise. The figures that have been reused from other sources don’t fall under this license and can be recognized by a note in their caption: “Figure from …”.

### Citation

For attribution in academic contexts, please cite this work as

``` citation
Olah, et al., "Feature Visualization", Distill, 2017.
```

BibTeX citation

``` citation
@article{olah2017feature,
  author = {Olah, Chris and Mordvintsev, Alexander and Schubert, Ludwig},
  title = {Feature Visualization},
  journal = {Distill},
  year = {2017},
  note = {https://distill.pub/2017/feature-visualization},
  doi = {10.23915/distill.00007}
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
