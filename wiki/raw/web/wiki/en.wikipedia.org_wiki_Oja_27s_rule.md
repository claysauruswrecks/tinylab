---
source_url: https://en.wikipedia.org/wiki/Oja%27s_rule
ingested: 2026-12-28
kind: web-capture
title: "Oja's rule"
sha256: 2d950cf780c99df3a343a76cf6171fd164cc9640353dd3df95e43ef33ba9e41f
---
# Oja's rule

**Oja's learning rule**, or simply **Oja's rule**, named after Finnish computer scientist [Erkki Oja](https://en.wikipedia.org/wiki/Erkki_Oja) (Finnish pronunciation: [\[ˈojɑ\]](https://en.wikipedia.org/wiki/Help:IPA/Finnish), [*AW-yuh*](https://en.wikipedia.org/wiki/Help:Pronunciation_respelling_key)), is a model of how neurons in the brain or in [artificial neural networks](https://en.wikipedia.org/wiki/Artificial_neural_networks) change connection strength, or learn, over time. It is a modification of the standard [Hebb's Rule](https://en.wikipedia.org/wiki/Hebbian_theory) that, through multiplicative normalization, solves all stability problems and generates an algorithm for [principal components analysis](https://en.wikipedia.org/wiki/Principal_components_analysis). This is a computational form of an effect which is believed to happen in biological neurons.

## Theory

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=1)\]

Oja's rule requires a number of simplifications to derive, but in its final form it is demonstrably stable, unlike Hebb's rule. It is a single-neuron special case of the [Generalized Hebbian Algorithm](https://en.wikipedia.org/wiki/Generalized_Hebbian_Algorithm). However, Oja's rule can also be generalized in other ways to varying degrees of stability and success.

### Formula

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=2)\]

Consider a simplified model of a neuron  that returns a [linear combination](https://en.wikipedia.org/wiki/Linear_combination) of its inputs **x** using presynaptic weights **w**:

Oja's rule defines the change in presynaptic weights **w** given the output response  of a neuron to its inputs **x** to be

where *η* is the *learning rate* which can also change with time. Note that the bold symbols are [vectors](https://en.wikipedia.org/wiki/Euclidean_vector) and *n* defines a discrete time iteration. The rule can also be made for continuous iterations as

### Derivation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=3)\]

The simplest [learning rule](https://en.wikipedia.org/wiki/Learning_rule) known is Hebb's rule, which states in conceptual terms that *neurons that fire together, wire together*. In component form as a difference equation, it is written

  ,

or in scalar form with implicit  *n*-dependence,

  ,

where *y*(**x**<sub>*n*</sub>) is again the output, this time explicitly dependent on its input vector **x**.

Hebb's rule has synaptic weights approaching infinity with a positive learning rate. We can stop this by normalizing the weights so that each weight's magnitude is restricted between 0, corresponding to no weight, and 1, corresponding to being the only input neuron with any weight. We do this by normalizing the weight vector to be of length one:

  .

Note that in Oja's original paper,[\[1\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Oja82-1)*p*=2, corresponding to quadrature (root sum of squares), which is the familiar [Cartesian](https://en.wikipedia.org/wiki/Cartesian_coordinates) normalization rule. However, any type of normalization, even linear, will give the same result [without loss of generality](https://en.wikipedia.org/wiki/Without_loss_of_generality).

For a small learning rate  the equation can be expanded as a [Power series](https://en.wikipedia.org/wiki/Power_series) in .[\[1\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Oja82-1)

  .

For small *η*, our [higher-order terms](https://en.wikipedia.org/wiki/Big-O_notation) *O*(*η*<sup>2</sup>) go to zero. We again make the specification of a linear neuron, that is, the output of the neuron is equal to the sum of the product of each input and its synaptic weight to the power of p-1, which in the case of *p*=2 is synaptic weight itself, or

  .

We also specify that our weights normalize to 1, which will be a necessary condition for stability, so

  ,

which, when substituted into our expansion, gives Oja's rule, or

  .

### Stability and PCA

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=4)\]

In analyzing the convergence of a single neuron evolving by Oja's rule, one extracts the first *principal component*, or feature, of a data set. Furthermore, with extensions using the [Generalized Hebbian Algorithm](https://en.wikipedia.org/wiki/Generalized_Hebbian_Algorithm), one can create a multi-Oja neural network that can extract as many features as desired, allowing for [principal components analysis](https://en.wikipedia.org/wiki/Principal_components_analysis).

A principal component *a*<sub>*j*</sub> is extracted from a dataset **x** through some associated vector **q**<sub>*j*</sub>, or *a*<sub>j</sub> = **q**<sub>*j*</sub>⋅**x**, and we can restore our original dataset by taking

  .

In the case of a single neuron trained by Oja's rule, we find the weight vector converges to **q**<sub>1</sub>, or the first principal component, as time or number of iterations approaches infinity. We can also define, given a set of input vectors *X*<sub>*i*</sub>, that its correlation matrix *R*<sub>*ij*</sub> = *XiX*<sub>*j*</sub> has an associated [eigenvector](https://en.wikipedia.org/wiki/Eigenvector) given by **q**<sub>*j*</sub> with [eigenvalue](https://en.wikipedia.org/wiki/Eigenvalue) *λ*<sub>*j*</sub>. The [variance](https://en.wikipedia.org/wiki/Variance) of outputs of our Oja neuron σ<sup>2</sup>(*n*) = ⟨y<sup>2</sup>(*n*)⟩ then converges with time iterations to the principal eigenvalue, or

  .

These results are derived using [Lyapunov function](https://en.wikipedia.org/wiki/Lyapunov_function) analysis, and they show that Oja's neuron necessarily converges on strictly the first principal component if certain conditions are met in our original learning rule. Most importantly, our learning rate *η* is allowed to vary with time, but only such that its sum is *divergent* but its power sum is *convergent*, that is

  .

Our output [activation function](https://en.wikipedia.org/wiki/Activation_function) *y*(**x**(*n*)) is also allowed to be nonlinear and nonstatic, but it must be continuously differentiable in both **x** and **w** and have derivatives bounded in time.[\[2\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Haykin98-2)

## Applications

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=5)\]

Oja's rule was originally described in Oja's 1982 paper,<sup>[\[1\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Oja82-1)</sup> but the principle of self-organization to which it is applied is first attributed to [Alan Turing](https://en.wikipedia.org/wiki/Alan_Turing) in 1952.<sup>[\[2\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Haykin98-2)</sup> PCA has also had a long history of use before Oja's rule formalized its use in network computation in 1989. The model can thus be applied to any problem of [self-organizing mapping](https://en.wikipedia.org/wiki/Self-organizing_map), in particular those in which feature extraction is of primary interest. Therefore, Oja's rule has an important place in image and speech processing. It is also useful as it expands easily to higher dimensions of processing, thus being able to integrate multiple outputs quickly. A canonical example is its use in [binocular vision](https://en.wikipedia.org/wiki/Binocular_vision).[\[3\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-Intrator07-3)

### Biology and Oja's subspace rule

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=6)\]

There is clear evidence for both [long-term potentiation](https://en.wikipedia.org/wiki/Long-term_potentiation) and [long-term depression](https://en.wikipedia.org/wiki/Long-term_depression) in biological neural networks, along with a normalization effect in both input weights and neuron outputs. However, while there is no direct experimental evidence yet of Oja's rule active in a biological neural network, a [biophysical](https://en.wikipedia.org/wiki/Biophysics) derivation of a generalization of the rule is possible. Such a derivation requires retrograde signalling from the postsynaptic neuron, which is biologically plausible (see [neural backpropagation](https://en.wikipedia.org/wiki/Neural_backpropagation)), and takes the form of

where as before *w*<sub>*ij*</sub> is the synaptic weight between the *i*th input and *j*th output neurons, *x* is the input, *y* is the postsynaptic output, and we define *ε* to be a constant analogous the learning rate, and *c*<sub>pre</sub> and *c*<sub>post</sub> are presynaptic and postsynaptic functions that model the weakening of signals over time. Note that the angle brackets denote the average and the ∗ operator is a [convolution](https://en.wikipedia.org/wiki/Convolution). By taking the pre- and post-synaptic functions into frequency space and combining integration terms with the convolution, we find that this gives an arbitrary-dimensional generalization of Oja's rule known as **Oja's Subspace**,<sup>[\[4\]](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_note-4)</sup> namely

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=7)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=8)\]

1. [1](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Oja82_1-0) [2](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Oja82_1-1) [3](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Oja82_1-2) [Oja, Erkki](https://en.wikipedia.org/wiki/Erkki_Oja) (November 1982). "Simplified neuron model as a principal component analyzer". *Journal of Mathematical Biology*. **15** (3): 267–273. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF00275687](https://doi.org/10.1007%2FBF00275687). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [7153672](https://pubmed.ncbi.nlm.nih.gov/7153672). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16577977](https://api.semanticscholar.org/CorpusID:16577977). BF00275687.
2. [1](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Haykin98_2-0) [2](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Haykin98_2-1) [Haykin, Simon](https://en.wikipedia.org/wiki/Simon_Haykin) (1998). *Neural Networks: A Comprehensive Foundation* (2 ed.). Prentice Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-273350-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-273350-2).
3. [↑](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-Intrator07_3-0) Intrator, Nathan (2007). ["Unsupervised Learning"](http://www.cs.tau.ac.il/~nin/Courses/NC06/Hebb_PCA.ppt). *Neural Computation lectures*. [Tel-Aviv University](https://en.wikipedia.org/wiki/Tel-Aviv_University). Retrieved 2007-11-22.
4. [↑](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-4) [Oja, Erkki](https://en.wikipedia.org/wiki/Erkki_Oja) (1989). "Neural Networks, Principal Components, and Subspaces". *International Journal of Neural Systems*. **1** (1): 61–68. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1142/S0129065789000475](https://doi.org/10.1142%2FS0129065789000475).
5. [↑](https://en.wikipedia.org/wiki/Oja%27s_rule#cite_ref-5) Friston, K.J.; C.D. Frith; R.S.J. Frackowiak (22 October 1993). "Principal Component Analysis Learning Algorithms: A Neurobiological Analysis". *Proceedings: Biological Sciences*. **254** (1339): 47–54. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1993RSPSB.254...47F](https://scixplorer.org/abs/1993RSPSB.254...47F). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1098/rspb.1993.0125](https://doi.org/10.1098%2Frspb.1993.0125). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [49565](https://www.jstor.org/stable/49565). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [8265675](https://pubmed.ncbi.nlm.nih.gov/8265675). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [42179377](https://api.semanticscholar.org/CorpusID:42179377).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Oja%27s_rule&action=edit&section=9)\]
