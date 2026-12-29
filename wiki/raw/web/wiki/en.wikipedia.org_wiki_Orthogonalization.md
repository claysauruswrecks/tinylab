---
source_url: https://en.wikipedia.org/wiki/Orthogonalization
ingested: 2026-12-28
kind: web-capture
title: "Orthogonalization"
sha256: e5f642d71c98bb6a111566dd67cb3f33175d303887c57147956bb98480ac5dbd
---
# Orthogonalization

In [linear algebra](https://en.wikipedia.org/wiki/Linear_algebra), **orthogonalization** is the process of finding a [set](<https://en.wikipedia.org/wiki/Set_(mathematics)>) of [orthogonal vectors](https://en.wikipedia.org/wiki/Orthogonal_vector) that [span](<https://en.wikipedia.org/wiki/Span_(linear_algebra)>) a particular [subspace](https://en.wikipedia.org/wiki/Linear_subspace).  Formally, starting with a [linearly independent](https://en.wikipedia.org/wiki/Linearly_independent) set of vectors {*v*<sub>1</sub>, ... , *v*<sub>*k*</sub>} in an [inner product space](https://en.wikipedia.org/wiki/Inner_product_space) (most commonly the [Euclidean space](https://en.wikipedia.org/wiki/Euclidean_space) **R**<sup>*n*</sup>), orthogonalization results in a set of [orthogonal](https://en.wikipedia.org/wiki/Orthogonality) vectors {*u*<sub>1</sub>, ... , *u*<sub>*k*</sub>} that [generate](<https://en.wikipedia.org/wiki/Generator_(mathematics)>) the same subspace as the vectors *v*<sub>1</sub>, ... , *v*<sub>*k*</sub>.  Every vector in the new set is orthogonal to every other vector in the new set; and the new set and the old set have the same [linear span](https://en.wikipedia.org/wiki/Linear_span).

In addition, if we want the resulting vectors to all be [unit vectors](https://en.wikipedia.org/wiki/Unit_vector), then we [normalize](https://en.wikipedia.org/wiki/Unit_vector) each vector and the procedure is called **orthonormalization**.

Orthogonalization is also possible with respect to any [symmetric bilinear form](https://en.wikipedia.org/wiki/Symmetric_bilinear_form) (not necessarily an inner product, not necessarily over [real numbers](https://en.wikipedia.org/wiki/Real_number)), but standard algorithms may encounter [division by zero](https://en.wikipedia.org/wiki/Division_by_zero) in this more general setting.

## Orthogonalization algorithms

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonalization&action=edit&section=1)\]

Methods for performing orthogonalization include:

- [Gram–Schmidt process](https://en.wikipedia.org/wiki/Gram–Schmidt_process), which uses [projection](<https://en.wikipedia.org/wiki/Projection_(linear_algebra)>)
- [Householder transformation](https://en.wikipedia.org/wiki/Householder_transformation), which uses [reflection](<https://en.wikipedia.org/wiki/Reflection_(mathematics)>)
- [Givens rotation](https://en.wikipedia.org/wiki/Givens_rotation)
- Symmetric orthogonalization, which uses the [Singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition)

When performing orthogonalization on a computer, the Householder transformation is usually preferred over the Gram–Schmidt process since it is more [numerically stable](https://en.wikipedia.org/wiki/Numerical_stability), i.e. rounding errors tend to have less serious effects.

On the other hand, the Gram–Schmidt process produces the jth orthogonalized vector after the jth iteration, while orthogonalization using Householder reflections produces all the vectors only at the end. This makes only the Gram–Schmidt process applicable for [iterative methods](https://en.wikipedia.org/wiki/Iterative_method) like the [Arnoldi iteration](https://en.wikipedia.org/wiki/Arnoldi_iteration).

The Givens rotation is more easily [parallelized](https://en.wikipedia.org/wiki/Parallel_computing) than Householder transformations.

Symmetric orthogonalization was formulated by [Per-Olov Löwdin](https://en.wikipedia.org/wiki/Per-Olov_Löwdin).[\[1\]](https://en.wikipedia.org/wiki/Orthogonalization#cite_note-1)

## Local orthogonalization

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonalization&action=edit&section=2)\]

To compensate for the loss of useful signal in traditional noise attenuation approaches because of incorrect parameter selection or inadequacy of [denoising](https://en.wikipedia.org/wiki/Denoising) assumptions, a weighting operator can be applied on the initially denoised section for the retrieval of useful signal from the initial noise section. The new denoising process is referred to as the local orthogonalization of signal and noise.<sup>[\[2\]](https://en.wikipedia.org/wiki/Orthogonalization#cite_note-ortho-2)</sup>
It has a wide range of applications in many [signals processing](https://en.wikipedia.org/wiki/Signal_processing) and [seismic exploration](https://en.wikipedia.org/wiki/Seismic_exploration) fields.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonalization&action=edit&section=3)\]

***[orthogonalization](https://en.wiktionary.org/wiki/orthogonalization)***in Wiktionary, the free dictionary.

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonalization&action=edit&section=4)\]

1. [↑](https://en.wikipedia.org/wiki/Orthogonalization#cite_ref-1) Löwdin, Per-Olov (1970). ["On the nonorthogonality problem"](https://www.sciencedirect.com/science/article/pii/S0065327608603391). *Advances in quantum chemistry*. Vol. 5. Elsevier. pp. 185–199. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0065-3276(08)60339-1](https://doi.org/10.1016%2FS0065-3276%2808%2960339-1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780120348053](https://en.wikipedia.org/wiki/Special:BookSources/9780120348053).
2. [↑](https://en.wikipedia.org/wiki/Orthogonalization#cite_ref-ortho_2-0) Chen, Yangkang; Fomel, Sergey (2015). "Random noise attenuation using local signal-and-noise orthogonalization". *Geophysics*. **80** (6): WD1–WD9. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2015Geop...80D...1C](https://scixplorer.org/abs/2015Geop...80D...1C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1190/GEO2014-0227.1](https://doi.org/10.1190%2FGEO2014-0227.1).
