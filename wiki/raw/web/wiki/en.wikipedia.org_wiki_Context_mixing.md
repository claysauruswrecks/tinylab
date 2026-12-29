---
source_url: https://en.wikipedia.org/wiki/Context_mixing
ingested: 2026-12-28
kind: web-capture
title: "Context mixing"
sha256: f3f483dae76a022f45b1d9532e9e6d5b8d9ec8ed82cab0d5c3c8a3bead870f90
---
# Context mixing

**Context mixing** is a type of [data compression](https://en.wikipedia.org/wiki/Data_compression) [algorithm](https://en.wikipedia.org/wiki/Algorithm) in which the next-[symbol](https://en.wikipedia.org/wiki/Symbol) predictions of two or more [statistical models](https://en.wikipedia.org/wiki/Statistical_model) are combined to yield a prediction that is often more accurate than any of the individual predictions.  For example, one simple method (not necessarily the best) is to [average](https://en.wikipedia.org/wiki/Average) the [probabilities](https://en.wikipedia.org/wiki/Probabilities) assigned by each [model](https://en.wikipedia.org/wiki/Mathematical_model). The [random forest](https://en.wikipedia.org/wiki/Random_forest) is another method: it outputs the prediction that is the [mode](<https://en.wikipedia.org/wiki/Mode_(statistics)>) of the predictions output by individual models.  Combining models is an active area of research in [machine learning](https://en.wikipedia.org/wiki/Machine_learning).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The [PAQ](https://en.wikipedia.org/wiki/PAQ) series of [data compression](https://en.wikipedia.org/wiki/Data_compression) programs use context mixing to assign probabilities to individual [bits](https://en.wikipedia.org/wiki/Bit) of the input.

## Application to Data Compression

\[
[edit](https://en.wikipedia.org/w/index.php?title=Context_mixing&action=edit&section=1)\]

Suppose that we are given two conditional probabilities,  and , and we wish to estimate , the probability of event X given both conditions  and . There is insufficient information for [probability theory](https://en.wikipedia.org/wiki/Probability_theory) to give a result. In fact, it is possible to construct scenarios in which the result could be anything at all. <sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> But intuitively, we would expect the result to be some kind of average of the two.

The problem is important for data compression. In this application,  and  are contexts,  is the event that the next bit or symbol of the data to be compressed has a particular value, and  and  are the probability estimates by two independent models. The [compression ratio](https://en.wikipedia.org/wiki/Data_compression_ratio) depends on how closely the estimated probability approaches the true but unknown probability of event . It is often the case that contexts  and  have occurred often enough to accurately estimate  and  by counting occurrences of  in each context, but the two contexts either have not occurred together frequently, or there are insufficient computing resources (time and memory) to collect statistics for the combined case.

For example, suppose that we are compressing a text file. We wish to predict whether the next character will be a linefeed, given that the previous character was a period (context ) and that the last linefeed occurred 72 characters ago (context ). Suppose that a linefeed previously occurred after 1 of the last 5 periods () and in 5 out of the last 10 lines at column 72 (). How should these predictions be combined?

Two general approaches have been used, linear and logistic mixing. Linear mixing uses a weighted average of the predictions weighted by evidence. In this example,  gets more weight than  because  is based on a greater number of tests. Older versions of [PAQ](https://en.wikipedia.org/wiki/PAQ) uses this approach.<sup>[\[1\]](https://en.wikipedia.org/wiki/Context_mixing#cite_note-1)</sup> Newer versions use logistic (or [neural network](https://en.wikipedia.org/wiki/Neural_network)) mixing by first transforming the predictions into the [logistic](https://en.wikipedia.org/wiki/Logistic_function) domain, log(p/(1-p)) before averaging.<sup>[\[2\]](https://en.wikipedia.org/wiki/Context_mixing#cite_note-2)</sup> This effectively gives greater weight to predictions near 0 or 1, in this case . In both cases, additional weights may be given to each of the input models and adapted to favor the models that have given the most accurate predictions in the past. All but the oldest versions of PAQ use adaptive weighting.

Most context mixing compressors predict one bit of input at a time. The output probability is simply the probability that the next bit will be a 1.

### Linear Mixing

\[
[edit](https://en.wikipedia.org/w/index.php?title=Context_mixing&action=edit&section=2)\]

We are given a set of predictions , where , and and are the counts of 0 and 1 bits respectively for the 'th model. The probabilities are computed by weighted addition of the 0 and 1 counts:

The weights  are initially equal and always sum to 1. Under the initial conditions, each model is weighted in proportion to evidence. The weights are then adjusted to favor the more accurate models. Suppose we are given that the actual bit being predicted is  (0 or 1). Then the weight adjustment is:<sup>[\[3\]](https://en.wikipedia.org/wiki/Context_mixing#cite_note-3)</sup>Compression can be improved by bounding  so that the model weighting is better balanced. In PAQ6, whenever one of the bit counts is incremented, the part of the other count that exceeds 2 is halved. For example, after the sequence 000000001, the counts would go from  to .

### Logistic Mixing

\[
[edit](https://en.wikipedia.org/w/index.php?title=Context_mixing&action=edit&section=3)\]

Let be the prediction by the 'th model that the next bit will be a 1. Then the final prediction is calculated:

where is the probability that the next bit will be a 1, is the probability estimated by the 'th model, and

After each prediction, the model is updated by adjusting the weights to minimize coding cost.

where is the learning rate (typically 0.002 to 0.01), is the predicted bit, and () is the prediction error.

### List of Context Mixing Compressors

\[
[edit](https://en.wikipedia.org/w/index.php?title=Context_mixing&action=edit&section=4)\]

All versions below use logistic mixing unless otherwise indicated.

- All [PAQ](https://en.wikipedia.org/wiki/PAQ) versions (Matt Mahoney, Serge Osnach, Alexander Ratushnyak, Przemysław Skibiński, Jan Ondrus, and others) . PAQAR and versions prior to PAQ7 used linear mixing. Later versions used logistic mixing.- All LPAQ versions (Matt Mahoney, Alexander Ratushnyak) .- [ZPAQ](https://en.wikipedia.org/wiki/ZPAQ) (Matt Mahoney) .- WinRK 3.0.3 (Malcolm Taylor) in maximum compression PWCM mode . Version 3.0.2 was based on linear mixing.- NanoZip (Sami Runsas) in maximum compression mode (option -cc) .- xwrt 3.2 (Przemysław Skibiński) in maximum compression mode (options -i10 through -i14) as a back end to a dictionary encoder.- cmm1 through cmm4, M1, and M1X2 (Christopher Mattern) use a small number of contexts for high speed. M1 and M1X2 use a [genetic algorithm](https://en.wikipedia.org/wiki/Genetic_algorithm) to select two [bit masked](https://en.wikipedia.org/wiki/Bit_mask) contexts in a separate optimization pass.
- ccm (Christian Martelock).
- bit (Osman Turan) .- pimple, pimple2, tc, and px (Ilia Muraviev) .- enc (Serge Osnach) tries several methods based on [PPM](https://en.wikipedia.org/wiki/Prediction_by_Partial_Matching) and (linear) context mixing and chooses the best one. - fpaq2 (Nania Francesco Antonio) using fixed weight averaging for high speed.
- [cmix](https://github.com/byronknoll/cmix) (Byron Knoll) mixes many models, and is currently ranked first in the Large Text Compression benchmark,<sup>[\[4\]](https://en.wikipedia.org/wiki/Context_mixing#cite_note-largetext-4)</sup> as well as the [Silesia corpus](https://en.wikipedia.org/wiki/Silesia_corpus)<sup>[\[5\]](https://en.wikipedia.org/wiki/Context_mixing#cite_note-silesia-5)</sup> and has surpassed the winning entry of the [Hutter Prize](https://en.wikipedia.org/wiki/Hutter_Prize) although it is not eligible due to using too much memory.

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Context_mixing&action=edit&section=5)\]

1. [↑](https://en.wikipedia.org/wiki/Context_mixing#cite_ref-1) Mahoney, M. (2005), "Adaptive Weighing of Context Models for Lossless Data Compression", *Florida Tech. Technical Report CS-2005-16*
2. [↑](https://en.wikipedia.org/wiki/Context_mixing#cite_ref-2) Mahoney, M. ["PAQ8 Data Compression Program"](https://mattmahoney.net/dc/#paq).
3. [↑](https://en.wikipedia.org/wiki/Context_mixing#cite_ref-3) Mahoney, M. V. (2005). [Adaptive weighing of context models for lossless data compression.](https://mattmahoney.net/dc/cs200516.pdf)
4. [↑](https://en.wikipedia.org/wiki/Context_mixing#cite_ref-largetext_4-0) Matt Mahoney (2015-09-25). ["Large Text Compression Benchmark"](https://mattmahoney.net/dc/text.html). Retrieved 2015-11-04.
5. [↑](https://en.wikipedia.org/wiki/Context_mixing#cite_ref-silesia_5-0) Matt Mahoney (2015-09-23). ["Silesia Open Source Compression Benchmark"](https://mattmahoney.net/dc/silesia.html). Retrieved 2015-11-04.
