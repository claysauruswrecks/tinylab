---
source_url: https://distill.pub/2020/circuits
ingested: 2026-12-28
kind: web-capture
sha256: 3cc144063d630a55a75a896599e79c6053d5d8a5a529fa77931da53c58086368
---
[Distill](/)

[About](/about/) [Prize](/prize/) [Submit](/journal/)

# Thread: *Circuits*

What can we learn if we invest heavily in reverse engineering a single neural network?

### Authors

### Affiliations

[Nick Cammarata](http://nickcammarata.com)
[OpenAI](https://openai.com)
[Shan Carter](http://shancarter.com)
[OpenAI](https://openai.com)
[Gabriel Goh](http://gabgoh.github.io)
[OpenAI](https://openai.com)
[Chris Olah](https://colah.github.io)
[OpenAI](https://openai.com)
[Michael Petrov](https://twitter.com/mpetrov)
[OpenAI](https://openai.com)
[Ludwig Schubert](https://schubert.io/)
[OpenAI](https://openai.com)
[Chelsea Voss](https://csvoss.com/)
[OpenAI](https://openai.com)
Ben Egan
[Mount Royal University](https://mtroyal.ca/)
[Swee Kiat Lim](https://greentfrapp.github.io/)
[Stanford University](https://stanford.edu/)

### Published

March 10, 2020

### DOI

[10.23915/distill.00024](https://doi.org/10.23915/distill.00024)

In the original narrative of deep learning, each neuron builds progressively more abstract, meaningful features by composing features in the preceding layer. In recent years, there’s been some skepticism of this view, but what happens if you take it really seriously?

InceptionV1 is a classic vision model with around 10,000 unique neurons — a large number, but still on a scale that a group effort could attack. What if you simply go through the model, neuron by neuron, trying to understand each one and the connections between them? The circuits collaboration aims to find out.

## Articles &amp; Comments

The natural unit of publication for investigating circuits seems to be short papers on individual circuits or small families of features. Compared to normal machine learning papers, this is a small and unusual topic for a paper.

To facilitate exploration of this direction, Distill is inviting a “thread” of short articles on circuits, interspersed with critical commentary by experts in adjacent fields. The thread will be a living document, with new articles added over time, organized through an open slack channel (#circuits in the [Distill slack](http://slack.distill.pub)). Content in this thread should be seen as early stage exploratory research.

Articles and comments are presented below in chronological order:

#### This is a living document

Expect more articles on this topic, along with critical comments from experts.

## Get Involved

The Circuits thread is open to articles exploring individual features, circuits, and their organization within neural networks. Critical commentary and discussion of existing articles is also welcome. The thread is organized through the open `#circuits` channel on the [Distill slack](http://slack.distill.pub). Articles can be suggested there, and will be included at the discretion of previous authors in the thread, or in the case of disagreement by an uninvolved editor.

If you would like get involved but don’t know where to start, small projects may be available if you ask in the channel.

## About the Thread Format

Part of Distill’s mandate is to experiment with new forms of scientific publishing. We believe that that reconciling faster and more continuous approaches to publication with review and discussion is an important open problem in scientific publishing.

Threads are collections of short articles, experiments, and critical commentary around a narrow or unusual research topic, along with a slack channel for real time discussion and collaboration. They are intended to be earlier stage than a full Distill paper, and allow for more fluid publishing, feedback and discussion. We also hope they’ll allow for wider participation. Think of a cross between a Twitter thread, an academic workshop, and a book of collected essays.

Threads are very much an experiment. We think it’s possible they’re a great format, and also possible they’re terrible. We plan to trial two such threads and then re-evaluate our thought on the format.

### Citation Information

If you wish to cite this thread as a whole, citation information can be found below. The author order is all participants in the thread in alphabetical order. Since this is a living document, the citation may add additional authors as it evolves. You can also cite individual articles using the citation information provided at the bottom of the corresponding article.

### Updates and Corrections

If you see mistakes or want to suggest changes, please [create an issue on GitHub](https://github.com/distillpub/post--circuits-overview/issues/new).

### Reuse

Diagrams and text are licensed under Creative Commons Attribution [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) with the [source available on GitHub](https://github.com/distillpub/post--circuits-overview), unless noted otherwise. The figures that have been reused from other sources don’t fall under this license and can be recognized by a note in their caption: “Figure from …”.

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

[Distill](/) is dedicated to clear explanations of machine learning

[About](https://distill.pub/about/) [Submit](https://distill.pub/journal/) [Prize](https://distill.pub/prize/) [Archive](https://distill.pub/archive/) [RSS](https://distill.pub/rss.xml) [GitHub](https://github.com/distillpub) [Twitter](https://twitter.com/distillpub)      ISSN 2476-0757
