---
source_url: http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence
ingested: 2026-12-28
kind: web-capture
title: "Kullback–Leibler divergence"
sha256: 474940aae35d0f2b491082171e3ec03f5184b21044a0313d9640497f19ef6e4f
---
# Kullback–Leibler divergence

In [mathematical statistics](https://en.wikipedia.org/wiki/Mathematical_statistics), the **Kullback–Leibler** (**KL**) **divergence** (also called **relative entropy** and **I-divergence**),<sup>[\[1\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Csiszar-1)</sup> denoted , is a type of [statistical distance](https://en.wikipedia.org/wiki/Statistical_distance): a measure of how much an approximating [probability distribution](https://en.wikipedia.org/wiki/Probability_distribution) Q is different from a true probability distribution P.[\[2\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-KullbackLeibler1951-2)<sup>[\[3\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback1959-3)</sup> Mathematically, it is defined as

A simple [interpretation](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Interpretations) of the KL divergence of P from Q is the [expected](https://en.wikipedia.org/wiki/Expected_value) excess [surprisal](https://en.wikipedia.org/wiki/Surprisal) from using the approximation Q instead of P when the actual is P. While it is a measure of how different two distributions are and is thus a distance in some sense, it is not actually a [metric](<https://en.wikipedia.org/wiki/Metric_(mathematics)>), which is the most familiar and formal type of distance. In particular, it is not symmetric in the two distributions (in contrast to [variation of information](https://en.wikipedia.org/wiki/Variation_of_information)) and does not satisfy the [triangle inequality](https://en.wikipedia.org/wiki/Triangle_inequality). Instead, in terms of [information geometry](https://en.wikipedia.org/wiki/Information_geometry), it is a type of [divergence](<https://en.wikipedia.org/wiki/Divergence_(statistics)>),<sup>[\[4\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201611-4)</sup> a generalization of [squared distance](https://en.wikipedia.org/wiki/Squared_Euclidean_distance), and for certain classes of distributions (notably an [exponential family](https://en.wikipedia.org/wiki/Exponential_family)), it satisfies a generalized [Pythagorean theorem](https://en.wikipedia.org/wiki/Pythagorean_theorem) (which applies to squared distances).[\[5\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201628-5)

KL divergence is always a non-negative [real number](https://en.wikipedia.org/wiki/Real_number), with value 0 if and only if the two distributions in question are identical. It has diverse applications, both theoretical, such as characterizing the relative [(Shannon) entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) in information systems, randomness in continuous [time series](https://en.wikipedia.org/wiki/Time_series), and information gain when comparing statistical models of [inference](https://en.wikipedia.org/wiki/Inference); and practical, such as applied statistics, [fluid mechanics](https://en.wikipedia.org/wiki/Fluid_mechanics), [neuroscience](https://en.wikipedia.org/wiki/Neuroscience), [bioinformatics](https://en.wikipedia.org/wiki/Bioinformatics), and [machine learning](https://en.wikipedia.org/wiki/Machine_learning).

## Introduction and context

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=1)\]

Consider two probability distributions: a true P and an approximating Q. Often, P represents the data, the observations, or a measured probability distribution, and distribution Q represents instead a theory, a model, a description, or another approximation of P. However, sometimes the true distribution P represents a model, and the approximating distribution Q represents (simulated) data that are intended to match the true distribution. The Kullback–Leibler divergence  is then interpreted as the average difference of the number of bits required for encoding samples of P using a [code](https://en.wikipedia.org/wiki/Entropy_coding) optimized for Q rather than one optimized for P.

Note that the roles of P and Q can be reversed in some situations where that is easier to compute and the goal is to minimize , such as with the [expectation–maximization algorithm](https://en.wikipedia.org/wiki/Expectation–maximization_algorithm) (EM) and [evidence lower bound](https://en.wikipedia.org/wiki/Evidence_lower_bound) (ELBO) computations. This role-reversal approach exploits that  if and only if  and that, in many cases, reducing one has the effect of reducing the other.

## Etymology

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=2)\]

The relative entropy was introduced by [Solomon Kullback](https://en.wikipedia.org/wiki/Solomon_Kullback) and [Richard Leibler](https://en.wikipedia.org/wiki/Richard_Leibler) in 1951 as "the mean information for discrimination between  and  per observation from ",<sup>[\[6\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullbackLeibler195180-6)</sup> where one is comparing two probability measures , and  are the hypotheses that one is selecting from measure  (respectively). They denoted this by  and defined the "'divergence' between  and " as the symmetrized quantity , which had already been defined and used by [Harold Jeffreys](https://en.wikipedia.org/wiki/Harold_Jeffreys) in 1948.<sup>[\[7\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEJeffreys1948158-7)</sup> Later, the symmetrized form was again referred to as the "divergence", and the relative entropies in each direction as a "directed divergences" between two distributions;<sup>[\[8\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback19597-8)</sup> Kullback preferred the term **discrimination information**.<sup>[\[9\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Kullback1987-9)</sup> The term "divergence" is in contrast to a distance (metric), since the symmetrized divergence does not satisfy the triangle inequality.<sup>[\[10\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback19596-10)</sup> Numerous references to earlier uses of the symmetrized divergence and to other [statistical distances](https://en.wikipedia.org/wiki/Statistical_distance) are given by Kullback.<sup>[\[11\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback19596–7§1.3_Divergence-11)</sup> The asymmetric "directed divergence" has come to be known as the Kullback–Leibler divergence, while the symmetrized "divergence" is now referred to as the **Jeffreys divergence**.

## Definition

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=3)\]

For [discrete probability distributions](https://en.wikipedia.org/wiki/Discrete_probability_distribution) P and Q defined on the same [sample space](https://en.wikipedia.org/wiki/Sample_space)  the relative entropy from Q to P is defined<sup>[\[12\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-MacKey2003-12)</sup> to be
which is equivalent to
In other words, it is the [expectation](<https://en.wikipedia.org/wiki/Expectation_(statistics)>) of the logarithmic difference between the probabilities P and Q, where the expectation is taken using the probabilities P.

Relative entropy is only defined in this way if, for all x,  implies  ([absolute continuity](https://en.wikipedia.org/wiki/Absolute_continuity)). Otherwise, it is often defined as ,<sup>[\[1\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Csiszar-1)</sup> but the value  is possible even if  everywhere,[\[13\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-13)<sup>[\[14\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-14)</sup> provided that  is infinite in extent. Analogous comments apply to the continuous and general measure cases defined below.

Whenever is zero, the contribution of the corresponding term is interpreted as zero because

For distributions P and Q of a [continuous random variable](https://en.wikipedia.org/wiki/Continuous_random_variable), relative entropy is defined to be the integral<sup>[\[15\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-15)</sup>
where p and q denote the [probability density functions](https://en.wikipedia.org/wiki/Probability_density_function) of P and Q.

More generally, if P and Q are probability [measures](<https://en.wikipedia.org/wiki/Measure_(mathematics)>) on a [measurable space](https://en.wikipedia.org/wiki/Measurable_space)  and P is [absolutely continuous](https://en.wikipedia.org/wiki/Absolutely_continuous_measure) with respect to Q, then the relative entropy from Q to P is defined as
where  is the [Radon–Nikodym derivative](https://en.wikipedia.org/wiki/Radon–Nikodym_derivative) of P with respect to Q, i.e. the unique Q almost everywhere defined function r on  such that  which exists because P is absolutely continuous with respect to Q. We also assume that the expression on the right-hand side exists. Equivalently (by the [chain rule](https://en.wikipedia.org/wiki/Chain_rule)), this can be written as
which is the [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of P relative to Q. Continuing in this case, if  is any measure on  for which densities p and q with  and  exist (meaning that P and Q are both absolutely continuous with respect to ), then the relative entropy from Q to P is given as

Note that such a measure  for which densities can be defined always exists, since one can take  although in practice it will usually be one that applies in the context such as [counting measure](https://en.wikipedia.org/wiki/Counting_measure) for discrete distributions, or [Lebesgue measure](https://en.wikipedia.org/wiki/Lebesgue_measure) or a convenient variant thereof such as [Gaussian measure](https://en.wikipedia.org/wiki/Gaussian_measure) or the uniform measure on the [sphere](https://en.wikipedia.org/wiki/Sphere), [Haar measure](https://en.wikipedia.org/wiki/Haar_measure) on a [Lie group](https://en.wikipedia.org/wiki/Lie_group) etc. for continuous distributions.

The logarithms in these formulae are usually taken to [base](https://en.wikipedia.org/wiki/Base_of_a_logarithm) 2 if information is measured in units of [bits](https://en.wikipedia.org/wiki/Bit), or to base e if information is measured in [nats](<https://en.wikipedia.org/wiki/Nat_(unit)>). Most formulas involving relative entropy hold regardless of the base of the logarithm.

Various conventions exist for referring to  in words. Often it is referred to as the divergence *between* P and Q, but this fails to convey the fundamental asymmetry in the relation. Sometimes, as in this article, it may be described as the divergence of P *from* Q or as the divergence *from* Q *to* P. This reflects the [asymmetry](https://en.wikipedia.org/wiki/Asymmetry) in [Bayesian inference](https://en.wikipedia.org/wiki/Bayesian_inference), which starts *from* a [prior distribution](https://en.wikipedia.org/wiki/Prior_distribution) Q and updates *to* the [posterior](https://en.wikipedia.org/wiki/Posterior_distribution) P. Another common way to refer to  is as the relative entropy of P *with respect to* Q or the information gain from P over Q.

## Basic example

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=4)\]

Kullback<sup>[\[3\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback1959-3)</sup> gives the following example (Table 2.1, Example 2.1). Let P and Q be the distributions shown in the table and figure. P is the distribution on the left side of the figure, a [binomial distribution](https://en.wikipedia.org/wiki/Binomial_distribution) with  and . Q is the distribution on the right side of the figure, a [discrete uniform distribution](https://en.wikipedia.org/wiki/Discrete_uniform_distribution) with the three possible outcomes `x` = 0, 1, 2 (i.e. ), each with probability .

| x Distribution | 0 | 1 | 2 | 
|---|---|---|---|
|  | 9/25 | 12/25 | 4/25 | 
|  | 1/3 | 1/3 | 1/3 | 

Relative entropies  and  are calculated as follows. This example uses the [natural log](https://en.wikipedia.org/wiki/Natural_logarithm) with base [e](<https://en.wikipedia.org/wiki/E_(mathematical_constant)>), designated ln to get results in [nats](<https://en.wikipedia.org/wiki/Nat_(unit)>) (see [units of information](https://en.wikipedia.org/wiki/Units_of_information)):

## Interpretations

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=5)\]

### Statistics

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=6)\]

In the field of statistics, the [Neyman–Pearson lemma](https://en.wikipedia.org/wiki/Neyman–Pearson_lemma) states that the most powerful way to distinguish between the two distributions P and Q based on an observation Y (drawn from one of them) is through the log of the ratio of their likelihoods: . The KL divergence is the expected value of this statistic if Y is actually drawn from P. Kullback motivated the statistic as an expected log likelihood ratio.[\[16\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback19595-16)

### Coding

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=7)\]

In the context of [coding theory](https://en.wikipedia.org/wiki/Coding_theory),  can be constructed by measuring the expected number of extra [bits](https://en.wikipedia.org/wiki/Bit) required to [code](https://en.wikipedia.org/wiki/Huffman_coding) samples from P using a code optimized for Q rather than the code optimized for P.

### Inference

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=8)\]

In the context of [machine learning](https://en.wikipedia.org/wiki/Machine_learning),  is often called the [information gain](https://en.wikipedia.org/wiki/Information_gain_in_decision_trees) achieved if P would be used instead of Q which is currently used. By analogy with information theory, it is called the *relative entropy* of P with respect to Q.

Expressed in the language of [Bayesian inference](https://en.wikipedia.org/wiki/Bayesian_inference),  is a measure of the information gained by revising one's beliefs from the [prior probability distribution](https://en.wikipedia.org/wiki/Prior_probability_distribution) Q to the [posterior probability distribution](https://en.wikipedia.org/wiki/Posterior_distribution) P. In other words, it is the amount of information lost when Q is used to approximate P.[\[17\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-17)

### Information geometry

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=9)\]

In applications, P typically represents the "true" distribution of data, observations, or a precisely calculated theoretical distribution, while Q typically represents a theory, model, description, or [approximation](https://en.wikipedia.org/wiki/Approximation) of P. In order to find a distribution Q that is closest to P, we can minimize the KL divergence and compute an [information projection](https://en.wikipedia.org/wiki/Information_projection).

While it is a [statistical distance](https://en.wikipedia.org/wiki/Statistical_distance), it is not a [metric](<https://en.wikipedia.org/wiki/Metric_(mathematics)>), the most familiar type of distance, but instead it is a [divergence](<https://en.wikipedia.org/wiki/Divergence_(statistics)>).<sup>[\[4\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201611-4)</sup> While metrics are symmetric and generalize *linear* distance, satisfying the [triangle inequality](https://en.wikipedia.org/wiki/Triangle_inequality), divergences are asymmetric and generalize *squared* distance, in some cases satisfying a generalized [Pythagorean theorem](https://en.wikipedia.org/wiki/Pythagorean_theorem). In general  does not equal , and the asymmetry is an important part of the geometry.<sup>[\[4\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201611-4)</sup> The [infinitesimal](<https://en.wikipedia.org/wiki/Infinitesimal_generator_(stochastic_processes)>) form of relative entropy, specifically its [Hessian](https://en.wikipedia.org/wiki/Hessian_matrix), gives a [metric tensor](https://en.wikipedia.org/wiki/Metric_tensor) that equals the [Fisher information metric](https://en.wikipedia.org/wiki/Fisher_information_metric); see [§ Fisher information metric](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Fisher_information_metric). Fisher information metric on the certain probability distribution let determine the natural gradient for information-geometric optimization algorithms.<sup>[\[18\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-18)</sup> Its quantum version is Fubini-study metric.<sup>[\[19\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-19)</sup> Relative entropy satisfies a generalized Pythagorean theorem for [exponential families](https://en.wikipedia.org/wiki/Exponential_families) (geometrically interpreted as [dually flat manifolds](https://en.wikipedia.org/wiki/Dually_flat_manifold)), and this allows one to minimize relative entropy by geometric means, for example by [information projection](https://en.wikipedia.org/wiki/Information_projection) and in [maximum likelihood estimation](https://en.wikipedia.org/wiki/Maximum_likelihood_estimation).[\[5\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201628-5)

The relative entropy is the [Bregman divergence](https://en.wikipedia.org/wiki/Bregman_divergence) generated by the negative entropy, but it is also of the form of an [f-divergence](https://en.wikipedia.org/wiki/F-divergence). For probabilities over a finite [alphabet](<https://en.wikipedia.org/wiki/Alphabet_(formal_languages)>), it is unique in being a member of both of these classes of [statistical divergences](https://en.wikipedia.org/wiki/Statistical_divergence). The application of Bregman divergence can be found in [mirror descent](https://en.wikipedia.org/wiki/Mirror_descent).[\[20\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-20)

### Finance (game theory)

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=10)\]

Consider a growth-optimizing investor in a fair game with mutually exclusive outcomes
(e.g. a "horse race" in which the official odds add up to one).
The rate of return expected by such an investor is equal to the relative entropy
between the investor's believed probabilities and the official odds.<sup>[\[21\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-21)</sup>
This is a special case of a much more general connection between financial returns and divergence measures.[\[22\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-22)

Financial risks are connected to  via information geometry.<sup>[\[23\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-23)</sup> Investors' views, the prevailing market view, and risky scenarios form triangles on the relevant manifold of probability distributions. The shape of the triangles determines key financial risks (both qualitatively and quantitatively). For instance, obtuse triangles in which investors' views and risk scenarios appear on "opposite sides" relative to the market describe negative risks, acute triangles describe positive exposure, and the right-angled situation in the middle corresponds to zero risk.

## Motivation

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=11)\]

In information theory, the [Kraft–McMillan theorem](https://en.wikipedia.org/wiki/Kraft–McMillan_inequality) establishes that any directly decodable coding scheme for coding a message to identify one value  out of a set of possibilities X can be seen as representing an implicit probability distribution  over X, where  is the length of the code for  in bits. Therefore, relative entropy can be interpreted as the expected extra message-length per datum that must be communicated if a code that is optimal for a given (wrong) distribution Q is used, compared to using a code based on the true distribution P: it is the *excess* entropy.

where  is the [cross entropy](https://en.wikipedia.org/wiki/Cross_entropy) of Q relative to P and  is the [entropy](https://en.wikipedia.org/wiki/Information_entropy) of P (which is the same as the cross-entropy of P with itself).

The relative entropy  can be thought of geometrically as a [statistical distance](https://en.wikipedia.org/wiki/Statistical_distance), a measure of how far the distribution Q is from the distribution P. Geometrically it is a [divergence](<https://en.wikipedia.org/wiki/Divergence_(statistics)>): an asymmetric, generalized form of squared distance. The cross-entropy  is itself such a measurement (formally a [loss function](https://en.wikipedia.org/wiki/Loss_function)), but it cannot be thought of as a distance, since  is not zero. This can be fixed by subtracting  to make  agree more closely with our notion of distance, as the *excess* loss. The resulting function is asymmetric, and while this can be symmetrized (see [§ Symmetrised divergence](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Symmetrised_divergence)), the asymmetric form is more useful. See [§ Interpretations](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Interpretations) for more on the geometric interpretation.

Relative entropy relates to "[rate function](https://en.wikipedia.org/wiki/Rate_function)" in the theory of [large deviations](https://en.wikipedia.org/wiki/Large_deviations).[\[24\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Sanov-24)[\[25\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Novak-25)

Arthur Hobson proved that relative entropy is the only measure of difference between probability distributions that satisfies some desired properties, which are the canonical extension to those appearing in a commonly used [characterization of entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)#Characterization>).<sup>[\[26\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-26)</sup> Consequently, [mutual information](https://en.wikipedia.org/wiki/Mutual_information) is the only measure of mutual dependence that obeys certain related conditions, since it can be defined [in terms of Kullback–Leibler divergence](https://en.wikipedia.org/wiki/Mutual_information#Relation_to_Kullback–Leibler_divergence).

## Properties

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=12)\]

- Relative entropy is always [non-negative](https://en.wikipedia.org/wiki/Non-negative),  a result known as [Gibbs' inequality](https://en.wikipedia.org/wiki/Gibbs'_inequality), with  equals zero [if and only if](https://en.wikipedia.org/wiki/If_and_only_if) as measures.

In particular, if  and , then  -[almost everywhere](https://en.wikipedia.org/wiki/Almost_everywhere). The entropy  thus sets a minimum value for the cross-entropy , the [expected](https://en.wikipedia.org/wiki/Expected_value) number of [bits](https://en.wikipedia.org/wiki/Bit) required when using a code based on Q rather than P; and the Kullback–Leibler divergence therefore represents the expected number of extra bits that must be transmitted to identify a value x drawn from X, if a code is used corresponding to the probability distribution Q, rather than the "true" distribution P.

- No upper-bound exists for the general case. However, it is shown that if P and Q are two discrete probability distributions built by distributing the same discrete quantity, then the maximum value of  can be calculated.<sup>[\[27\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Bonnici2020-27)</sup>
- Relative entropy remains well-defined for continuous distributions, and furthermore is invariant under [parameter transformations](https://en.wikipedia.org/wiki/Change_of_variables). For example, if a transformation is made from variable x to variable , then, since  and  where  is the [absolute value](https://en.wikipedia.org/wiki/Absolute_value) of the derivative or more generally of the [Jacobian](https://en.wikipedia.org/wiki/Jacobian), the relative entropy may be rewritten:  where  and . Although it was assumed that the transformation was continuous, this need not be the case. This also shows that the relative entropy produces a [dimensionally consistent](https://en.wikipedia.org/wiki/Dimensional_analysis) quantity, since if x is a dimensioned variable,  and  are also dimensioned, since e.g.  is dimensionless. The argument of the logarithmic term is and remains dimensionless, as it must. It can therefore be seen as in some ways a more fundamental quantity than some other properties in information theory<sup>[\[28\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-VerduLecture-28)</sup> (such as [self-information](https://en.wikipedia.org/wiki/Self-information) or [Shannon entropy](https://en.wikipedia.org/wiki/Shannon_entropy)), which can become undefined or negative for non-discrete probabilities.
- Relative entropy is [additive](https://en.wikipedia.org/wiki/Additive_map) for [independent distributions](https://en.wikipedia.org/wiki/Independent_random_variables) in much the same way as Shannon entropy. If  are independent distributions, and , and likewise  for independent distributions  then
- Relative entropy  is [convex](https://en.wikipedia.org/wiki/Convex_function) in the pair of [probability measures](https://en.wikipedia.org/wiki/Probability_measure) , i.e. if  and  are two pairs of probability measures then
-  may be Taylor expanded about its minimum (i.e. ) as  which converges if and only if  [almost surely](https://en.wikipedia.org/wiki/Almost_surely) w.r.t .

Denote and note that . The first derivative of may be derived and evaluated as follows Further derivatives may be derived and evaluated as follows Hence solving for via the Taylor expansion of about evaluated at yields a.s. is a sufficient condition for convergence of the series by the following absolute convergence argument a.s. is also a necessary condition for convergence of the series by the following proof by contradiction. Assume that with measure strictly greater than . It then follows that there must exist some values , , and such that and with measure . The previous proof of sufficiency demonstrated that the measure component of the series where is bounded, so we need only concern ourselves with the behavior of the measure component of the series where . The absolute value of the th term of this component of the series is then lower bounded by , which is unbounded as , so the series diverges.

## Duality formula for variational inference

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=13)\]

The following result, due to Donsker and Varadhan,<sup>[\[29\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-29)</sup> is known as **Donsker and Varadhan's variational formula**.

**Theorem \[Duality Formula for Variational Inference\]**—Let  be a set endowed with an appropriate -field , and two probability measures P and Q, which formulate two [probability spaces](https://en.wikipedia.org/wiki/Probability_spaces)  and , with . ( indicates that Q is absolutely continuous with respect to P.) Let h be a real-valued integrable [random variable](https://en.wikipedia.org/wiki/Random_variable) on . Then the following equality holds

Further, the supremum on the right-hand side is attained if and only if it holds

almost surely with respect to probability measure P, where denotes the Radon-Nikodym derivative of Q with respect to P.

**Proof**

For a short proof assuming integrability of with respect to P, let have P-density , i.e. Then

Therefore,

where the last inequality follows from , for which equality occurs if and only if . The conclusion follows.

## Examples

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=14)\]

### Multivariate normal distributions

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=15)\]

Suppose that we have two [multivariate normal distributions](https://en.wikipedia.org/wiki/Multivariate_normal_distribution), with means  and with (non-singular) [covariance matrices](https://en.wikipedia.org/wiki/Covariance_matrix)  If the two distributions have the same dimension, k, then the relative entropy between the distributions is as follows:[\[30\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-30)

The [logarithm](https://en.wikipedia.org/wiki/Logarithm) in the last term must be taken to base [e](<https://en.wikipedia.org/wiki/E_(mathematical_constant)>) since all terms apart from the last are base-e logarithms of expressions that are either factors of the density function or otherwise arise naturally. The equation therefore gives a result measured in [nats](<https://en.wikipedia.org/wiki/Nat_(unit)>). Dividing the entire expression above by  yields the divergence in [bits](https://en.wikipedia.org/wiki/Bit).

In a numerical implementation, it is helpful to express the result in terms of the Cholesky decompositions such that and . Then with M and y solutions to the triangular linear systems , and ,

A special case, and a common quantity in [variational inference](https://en.wikipedia.org/wiki/Variational_inference), is the relative entropy between a diagonal multivariate normal, and a standard normal distribution (with zero mean and unit variance):

For two univariate normal distributions **p** and **q** the above simplifies to[\[31\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-31)

In the case of co-centered normal distributions with , this simplifies<sup>[\[32\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-auto-32)</sup> to:

### Uniform distributions

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=16)\]

Consider two uniform distributions, with the support of enclosed within (). Then the information gain is:

Intuitively,<sup>[\[32\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-auto-32)</sup> the information gain to a k times narrower uniform distribution contains  bits. This connects with the use of bits in computing, where  bits would be needed to identify one element of a k long stream.

### Exponential family

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=17)\]

The [exponential family](https://en.wikipedia.org/wiki/Exponential_family) of distribution is given by

where  is reference measure,  is [sufficient statistics](https://en.wikipedia.org/wiki/Sufficient_statistic),  is canonical natural parameters, and  is the log-partition function.

The KL divergence between two distributions  and  is given by[\[33\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-33)

where is the mean parameter of .

For example, for the [Poisson distribution](https://en.wikipedia.org/wiki/Poisson_distribution) with mean , the sufficient statistics , the natural parameter , and log partition function . As such, the divergence between two Poisson distributions with means  and  is

As another example, for a normal distribution with unit variance , the sufficient statistics , the natural parameter , and log partition function . Thus, the divergence between two normal distributions and is

As final example, the divergence between a normal distribution with unit variance and a Poisson distribution with mean is

## Relation to metrics

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=18)\]

While relative entropy is a [statistical distance](https://en.wikipedia.org/wiki/Statistical_distance), it is not a [metric](<https://en.wikipedia.org/wiki/Metric_(mathematics)>) on the space of probability distributions, but instead it is a [divergence](<https://en.wikipedia.org/wiki/Divergence_(statistics)>).<sup>[\[4\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201611-4)</sup> While metrics are symmetric and generalize *linear* distance, satisfying the [triangle inequality](https://en.wikipedia.org/wiki/Triangle_inequality), divergences are asymmetric in general and generalize *squared* distance, in some cases satisfying a generalized [Pythagorean theorem](https://en.wikipedia.org/wiki/Pythagorean_theorem). In general  does not equal , and while this can be symmetrized (see [§ Symmetrised divergence](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Symmetrised_divergence)), the asymmetry is an important part of the geometry.[\[4\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEAmari201611-4)

It generates a [topology](https://en.wikipedia.org/wiki/Topology#Topologies_on_sets) on the space of [probability distributions](https://en.wikipedia.org/wiki/Probability_distribution). More concretely, if  is a sequence of distributions such that

then it is said that

[Pinsker's inequality](https://en.wikipedia.org/wiki/Pinsker's_inequality) entails that

where the latter stands for the usual convergence in [total variation](https://en.wikipedia.org/wiki/Total_variation).

### Fisher information metric

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=19)\]

Relative entropy is directly related to the [Fisher information metric](https://en.wikipedia.org/wiki/Fisher_information_metric). This can be made explicit as follows. Assume that the probability distributions P and Q are both parameterized by some (possibly multi-dimensional) parameter . Consider then two close by values of  and  so that the parameter  differs by only a small amount from the parameter value . Specifically, up to first order one has (using the [Einstein summation convention](https://en.wikipedia.org/wiki/Einstein_summation_convention))

with  a small change of  in the j direction, and  the corresponding rate of change in the probability distribution. Since relative entropy has an absolute minimum 0 for , i.e. , it changes only to *second* order in the small parameters . More formally, as for any minimum, the first derivatives of the divergence vanish

and by the [Taylor expansion](https://en.wikipedia.org/wiki/Taylor_series) one has up to second order

where the [Hessian matrix](https://en.wikipedia.org/wiki/Hessian_matrix) of the divergence

must be [positive semi-definite](https://en.wikipedia.org/wiki/Positive-definite_matrix). Letting  vary (and dropping the subindex 0) the Hessian  defines a (possibly degenerate) [Riemannian metric](https://en.wikipedia.org/wiki/Riemannian_metric) on the θ [parameter space](https://en.wikipedia.org/wiki/Parameter_space), called the Fisher information metric.

#### Fisher information metric theorem

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=20)\]

There is an associated theorem.<sup>[\[3\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback1959-3)</sup>
When  satisfies the following regularity conditions:

exist,

where ξ is independent of ρ

then:

### Variation of information

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=21)\]

Another information-theoretic metric is [variation of information](https://en.wikipedia.org/wiki/Variation_of_information), which is roughly a symmetrization of [conditional entropy](https://en.wikipedia.org/wiki/Conditional_entropy). It is a metric on the set of [partitions](https://en.wikipedia.org/wiki/Partition_of_a_set) of a discrete [probability space](https://en.wikipedia.org/wiki/Probability_space).

### MAUVE Metric

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=22)\]

MAUVE is a measure of the statistical gap between two text distributions, such as the difference between text generated by a model and human-written text. This measure is computed using Kullback–Leibler divergences between the two distributions in a quantized embedding space of a [foundation model](https://en.wikipedia.org/wiki/Foundation_model).

## Relation to other quantities of information theory

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=23)\]

Many of the other quantities of information theory can be interpreted as applications of relative entropy to specific cases.

### Self-information

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=24)\]

The [self-information](https://en.wikipedia.org/wiki/Self-information), also known as the [information content](https://en.wikipedia.org/wiki/Information_content) of a signal, random variable, or [event](<https://en.wikipedia.org/wiki/Event_(probability_theory)>) is defined as the negative logarithm of the [probability](https://en.wikipedia.org/wiki/Probability) of the given outcome occurring.

When applied to a [discrete random variable](https://en.wikipedia.org/wiki/Discrete_random_variable), the self-information can be represented as<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

is the relative entropy of the probability distribution  from a [Kronecker delta](https://en.wikipedia.org/wiki/Kronecker_delta) representing certainty that  — i.e. the number of extra bits that must be transmitted to identify i if only the probability distribution  is available to the receiver, not the fact that .

### Mutual information

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=25)\]

The [mutual information](https://en.wikipedia.org/wiki/Mutual_information),

is the relative entropy of the [joint probability distribution](https://en.wikipedia.org/wiki/Joint_probability_distribution)  from the product  of the two [marginal probability distributions](https://en.wikipedia.org/wiki/Marginal_probability_distribution) — i.e. the expected number of extra bits that must be transmitted to identify X and Y if they are coded using only their marginal distributions instead of the joint distribution.

### Shannon entropy

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=26)\]

The [Shannon entropy](https://en.wikipedia.org/wiki/Shannon_entropy),

is the number of bits which would have to be transmitted to identify X from N equally likely possibilities, *less* the relative entropy of the uniform distribution on the [random variates](https://en.wikipedia.org/wiki/Random_variate) of X, , from the true distribution  — i.e. *less* the expected number of bits saved, which would have had to be sent if the value of X were coded according to the uniform distribution  rather than the true distribution . This definition of Shannon entropy forms the basis of [E.T. Jaynes](https://en.wikipedia.org/wiki/E.T._Jaynes)'s alternative generalization to continuous distributions, the [limiting density of discrete points](https://en.wikipedia.org/wiki/Limiting_density_of_discrete_points) (as opposed to the usual [differential entropy](https://en.wikipedia.org/wiki/Differential_entropy)), which defines the continuous entropy as
which is equivalent to:

### Conditional entropy

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=27)\]

is the number of bits which would have to be transmitted to identify X from N equally likely possibilities, *less* the relative entropy of the true joint distribution  from the product distribution  from — i.e. *less* the expected number of bits saved which would have had to be sent if the value of X were coded according to the uniform distribution  rather than the conditional distribution  of X given Y.

### Cross entropy

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=28)\]

When we have a set of possible events, coming from the distribution p, we can encode them (with a [lossless data compression](https://en.wikipedia.org/wiki/Lossless_compression)) using [entropy encoding](https://en.wikipedia.org/wiki/Entropy_encoding). This compresses the data by replacing each fixed-length input symbol with a corresponding unique, variable-length, [prefix-free code](https://en.wikipedia.org/wiki/Prefix-free_code) (e.g.: the events (A, B, C) with probabilities p = (1/2, 1/4, 1/4) can be encoded as the bits (0, 10, 11)). If we know the distribution p in advance, we can devise an encoding that would be optimal (e.g.: using [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding)). Meaning the messages we encode will have the shortest length on average (assuming the encoded events are sampled from p), which will be equal to [Shannon's Entropy](https://en.wikipedia.org/wiki/Shannon's_entropy) of p (denoted as ). However, if we use a different probability distribution (q) when creating the entropy encoding scheme, then a larger number of [bits](https://en.wikipedia.org/wiki/Bit) will be used (on average) to identify an event from a set of possibilities. This new (larger) number is measured by the [cross entropy](https://en.wikipedia.org/wiki/Cross_entropy) between p and q.

The [cross entropy](https://en.wikipedia.org/wiki/Cross_entropy) between two [probability distributions](https://en.wikipedia.org/wiki/Probability_distribution) (p and q) measures the average number of [bits](https://en.wikipedia.org/wiki/Bit) needed to identify an event from a set of possibilities, if a coding scheme is used based on a given probability distribution q, rather than the "true" distribution p. The cross entropy for two distributions p and q over the same [probability space](https://en.wikipedia.org/wiki/Probability_space) is thus defined as follows.

For explicit derivation of this, see the [Motivation](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Motivation) section above.

Under this scenario, relative entropies (kl-divergence) can be interpreted as the extra number of bits, on average, that are needed (beyond ) for encoding the events because of using q for constructing the encoding scheme instead of p.

## Bayesian updating

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=29)\]

In [Bayesian statistics](https://en.wikipedia.org/wiki/Bayesian_statistics), relative entropy can be used as a measure of the information gain in moving from a [prior distribution](https://en.wikipedia.org/wiki/Prior_distribution) to a [posterior distribution](https://en.wikipedia.org/wiki/Posterior_distribution): . If some new fact  is discovered, it can be used to update the posterior distribution for X from  to a new posterior distribution  using [Bayes' theorem](https://en.wikipedia.org/wiki/Bayes'_theorem):

This distribution has a new [entropy](https://en.wikipedia.org/wiki/Entropy_in_thermodynamics_and_information_theory):

which may be less than or greater than the original entropy . However, from the standpoint of the new probability distribution one can estimate that to have used the original code based on instead of a new code based on would have added an expected number of bits:

to the message length. This therefore represents the amount of useful information, or information gain, about X, that has been learned by discovering .

If a further piece of data, , subsequently comes in, the probability distribution for x can be updated further, to give a new best guess . If one reinvestigates the information gain for using rather than , it turns out that it may be either greater or less than previously estimated:

may be ≤ or > than

and so the combined information gain does *not* obey the triangle inequality:

may be \<, = or > than

All one can say is that on *average*, averaging using , the two sides will average out.

### Bayesian experimental design

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=30)\]

A common goal in [Bayesian experimental design](https://en.wikipedia.org/wiki/Bayesian_experimental_design) is to maximise the expected relative entropy between the prior and the posterior.<sup>[\[35\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-35)</sup> When posteriors are approximated to be Gaussian distributions, a design maximising the expected relative entropy is called [Bayes d-optimal](https://en.wikipedia.org/wiki/D-optimal_design).

## Discrimination information

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=31)\]

Relative entropy  can also be interpreted as the expected **discrimination information** for  over : the mean information per sample for discriminating in favor of a hypothesis  against a hypothesis , when hypothesis  is true.<sup>[\[36\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-36)</sup> Another name for this quantity, given to it by [I. J. Good](https://en.wikipedia.org/wiki/I._J._Good), is the expected weight of evidence for  over  to be expected from each sample.

The expected weight of evidence for  over  is **not** the same as the information gain expected per sample about the probability distribution  of the hypotheses,

Either of the two quantities can be used as a [utility function](https://en.wikipedia.org/wiki/Utility_function) in Bayesian experimental design, to choose an optimal next question to investigate: but they will in general lead to rather different experimental strategies.

On the entropy scale of *information gain* there is very little difference between near certainty and absolute certainty—coding according to a near certainty requires hardly any more bits than coding according to an absolute certainty. On the other hand, on the [logit](https://en.wikipedia.org/wiki/Logit) scale implied by weight of evidence, the difference between the two is enormous – infinite perhaps; this might reflect the difference between being almost sure (on a probabilistic level) that, say, the [Riemann hypothesis](https://en.wikipedia.org/wiki/Riemann_hypothesis) is correct, compared to being certain that it is correct because one has a [mathematical proof](https://en.wikipedia.org/wiki/Mathematical_proof). These two different scales of [loss function](https://en.wikipedia.org/wiki/Loss_function) for uncertainty are *both* useful, according to how well each reflects the particular circumstances of the problem in question.

### Principle of minimum discrimination information

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=32)\]

The idea of relative entropy as discrimination information led Kullback to propose the Principle of **Minimum Discrimination Information** (**MDI**): given new facts, a new distribution f should be chosen which is as hard to discriminate from the original distribution  as possible; so that the new data produces as small an information gain  as possible.

For example, if one had a prior distribution over x and a, and subsequently learnt the true distribution of a was , then the relative entropy between the new joint distribution for x and a, , and the earlier prior distribution would be:

i.e. the sum of the relative entropy of  the prior distribution for a from the updated distribution , plus the expected value (using the probability distribution ) of the relative entropy of the prior conditional distribution  from the new conditional distribution . (Note that often the later expected value is called the *conditional relative entropy* (or *conditional Kullback–Leibler divergence*) and denoted by [\[3\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullback1959-3)<sup>[\[34\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-CoverThomas-34)</sup>) This is minimized if  over the whole support of ; and we note that this result incorporates Bayes' theorem, if the new distribution  is in fact a δ function representing certainty that a has one particular value.

MDI can be seen as an extension of [Laplace](https://en.wikipedia.org/wiki/Laplace)'s [Principle of Insufficient Reason](https://en.wikipedia.org/wiki/Principle_of_Insufficient_Reason), and the [Principle of Maximum Entropy](https://en.wikipedia.org/wiki/Principle_of_Maximum_Entropy) of [E.T. Jaynes](https://en.wikipedia.org/wiki/E.T._Jaynes). In particular, it is the natural extension of the principle of maximum entropy from discrete to continuous distributions, for which Shannon entropy ceases to be so useful (see *[differential entropy](https://en.wikipedia.org/wiki/Differential_entropy)*), but the relative entropy continues to be just as relevant.

In the engineering literature, MDI is sometimes called the **Principle of Minimum Cross-Entropy** (MCE) or **Minxent** for short. Minimising relative entropy from m to p with respect to m is equivalent to minimizing the cross-entropy of p and m, since

which is appropriate if one is trying to choose an adequate approximation to p. However, this is just as often *not* the task one is trying to achieve. Instead, just as often it is m that is some fixed prior reference measure, and p that one is attempting to optimise by minimising  subject to some constraint. This has led to some ambiguity in the literature, with some authors attempting to resolve the inconsistency by redefining cross-entropy to be , rather than  <sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>.

## Relationship to available work

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=33)\]

[Surprisals](https://en.wikipedia.org/wiki/Surprisal)<sup>[\[37\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-37)</sup> add where probabilities multiply. The surprisal for an event of probability p is defined as . If k is  then surprisal is in nats, bits, or  so that, for instance, there are N bits of surprisal for landing all "heads" on a toss of N coins.

Best-guess states (e.g. for atoms in a gas) are inferred by maximizing the *average surprisal* S ([entropy](https://en.wikipedia.org/wiki/Entropy)) for a given set of control parameters (like pressure P or volume V). This constrained [entropy maximization](https://en.wikipedia.org/wiki/Entropy_maximization), both classically<sup>[\[38\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-38)</sup> and quantum mechanically,<sup>[\[39\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-39)</sup> minimizes [Gibbs](https://en.wikipedia.org/wiki/Josiah_Willard_Gibbs) availability in entropy units<sup>[\[40\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-40)</sup>  where Z is a constrained multiplicity or [partition function](<https://en.wikipedia.org/wiki/Partition_function_(mathematics)>).

When temperature T is fixed, free energy () is also minimized. Thus if  and number of molecules N are constant, the [Helmholtz free energy](https://en.wikipedia.org/wiki/Helmholtz_free_energy)  (where U is energy and S is entropy) is minimized as a system "equilibrates." If T and P are held constant (say during processes in your body), the [Gibbs free energy](https://en.wikipedia.org/wiki/Gibbs_free_energy)  is minimized instead. The change in free energy under these conditions is a measure of available [work](<https://en.wikipedia.org/wiki/Work_(thermodynamics)>) that might be done in the process. Thus available work for an [ideal gas](https://en.wikipedia.org/wiki/Ideal_gas) at constant temperature  and pressure  is  where  and  (see also [Gibbs inequality](https://en.wikipedia.org/wiki/Gibbs_inequality)).

More generally<sup>[\[41\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-41)</sup> the [work available](https://en.wikipedia.org/wiki/Exergy) relative to some ambient is obtained by multiplying ambient temperature  by relative entropy or *net surprisal*  defined as the average value of  where  is the probability of a given state under ambient conditions. For instance, the work available in equilibrating a monatomic ideal gas to ambient values of  and  is thus , where relative entropy

The resulting contours of constant relative entropy, shown at right for a mole of Argon at [standard temperature and pressure](https://en.wikipedia.org/wiki/Standard_temperature_and_pressure), for example put limits on the conversion of hot to cold as in flame-powered air-conditioning or in the unpowered device to convert boiling-water to ice-water discussed here.<sup>[\[42\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-42)</sup> Thus relative entropy measures thermodynamic availability in bits.

## Quantum information theory

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=34)\]

For [density matrices](https://en.wikipedia.org/wiki/Density_matrix) P and Q on a [Hilbert space](https://en.wikipedia.org/wiki/Hilbert_space), the [quantum relative entropy](https://en.wikipedia.org/wiki/Quantum_relative_entropy) from Q to P is defined to be

In [quantum information science](https://en.wikipedia.org/wiki/Quantum_information_science) the minimum of  over all separable states Q can also be used as a measure of [entanglement](https://en.wikipedia.org/wiki/Quantum_entanglement) in the state P.

## Relationship between models and reality

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=35)\]

Just as relative entropy of "actual from ambient" measures thermodynamic availability, relative entropy of "reality from a model" is also useful even if the only clues we have about reality are some experimental measurements. In the former case relative entropy describes *distance to equilibrium* or (when multiplied by ambient temperature) the amount of *available work*, while in the latter case it tells you about surprises that reality has up its sleeve or, in other words, *how much the model has yet to learn*.

Although this tool for evaluating models against systems that are accessible experimentally may be applied in any field, its application to selecting a [statistical model](https://en.wikipedia.org/wiki/Statistical_model) via [Akaike information criterion](https://en.wikipedia.org/wiki/Akaike_information_criterion) are particularly well described in papers<sup>[\[43\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-43)</sup> and a book<sup>[\[44\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-44)</sup> by Burnham and Anderson. In a nutshell the relative entropy of reality from a model may be estimated, to within a constant additive term, by a function of the deviations observed between data and the model's predictions (like the [mean squared deviation](https://en.wikipedia.org/wiki/Mean_squared_deviation)) . Estimates of such divergence for models that share the same additive term can in turn be used to select among models.

When trying to fit parametrized models to data there are various estimators which attempt to minimize relative entropy, such as [maximum likelihood](https://en.wikipedia.org/wiki/Maximum_likelihood) and [maximum spacing](https://en.wikipedia.org/wiki/Maximum_spacing_estimation) estimators.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Symmetrised divergence

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=36)\]

[Kullback & Leibler (1951)](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullbackLeibler1951)
also considered the symmetrized function:[\[6\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEKullbackLeibler195180-6)

which they referred to as the "divergence", though today the "KL divergence" refers to the asymmetric function (see [§ Etymology](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#Etymology) for the evolution of the term). This function is symmetric and nonnegative, and had already been defined and used by [Harold Jeffreys](https://en.wikipedia.org/wiki/Harold_Jeffreys) in 1948;<sup>[\[7\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-FOOTNOTEJeffreys1948158-7)</sup> it is accordingly called the **Jeffreys divergence**.

This quantity has sometimes been used for [feature selection](https://en.wikipedia.org/wiki/Feature_selection) in [classification](https://en.wikipedia.org/wiki/Statistical_classification) problems, where P and Q are the conditional [Probability density functions](https://en.wikipedia.org/wiki/Probability_density_function) of a feature under two different classes. In the Banking and Finance industries, this quantity is referred to as **Population Stability Index** (**PSI**), and is used to assess distributional shifts in model features through time.

An alternative is given via the -divergence,

which can be interpreted as the expected information gain about X from discovering which probability distribution X is drawn from, P or Q, if they currently have probabilities  and  respectively.<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup> <sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The value  gives the [Jensen–Shannon divergence](https://en.wikipedia.org/wiki/Jensen–Shannon_divergence), defined by

where M is the average of the two distributions,

We can also interpret  as the capacity of a noisy information channel with two inputs giving the output distributions P and Q. The Jensen–Shannon divergence, like all f-divergences, is *locally* proportional to the [Fisher information metric](https://en.wikipedia.org/wiki/Fisher_information_metric). It is similar to the [Hellinger metric](https://en.wikipedia.org/wiki/Hellinger_metric) (in the sense that it induces the same [affine connection](https://en.wikipedia.org/wiki/Affine_connection) on a [statistical manifold](https://en.wikipedia.org/wiki/Statistical_manifold)).

Furthermore, the Jensen–Shannon divergence can be generalized using abstract statistical M-mixtures relying on an abstract mean M.[\[45\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Nielsen2019-45)[\[46\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-Nielsen2020-46)

## Relationship to other probability-distance measures

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=37)\]

There are many other important measures of [probability distance](https://en.wikipedia.org/wiki/Statistical_distance). Some of these are particularly connected with relative entropy. For example:

- The [total-variation distance](https://en.wikipedia.org/wiki/Total-variation_distance_of_probability_measures), . This is connected to the divergence through [Pinsker's inequality](https://en.wikipedia.org/wiki/Pinsker's_inequality):  Pinsker's inequality is vacuous for any distributions where , since the total variation distance is at most 1. For such distributions, an alternative bound can be used, due to [Bretagnolle and Huber](https://en.wikipedia.org/wiki/Bretagnolle–Huber_inequality)<sup>[\[47\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-47)</sup> (see, also, Tsybakov<sup>[\[48\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-48)</sup>):
- The family of [Rényi divergences](https://en.wikipedia.org/wiki/Rényi_divergence) generalize relative entropy. Depending on the value of a certain parameter, , various inequalities may be deduced.

Other notable measures of distance include the [Hellinger distance](https://en.wikipedia.org/wiki/Hellinger_distance), *histogram intersection*, *[Chi-squared statistic](https://en.wikipedia.org/wiki/Chi-squared_test)*, *quadratic form distance*, *[match distance](https://en.wikipedia.org/wiki/Matching_distance)*, *[Kolmogorov–Smirnov distance](https://en.wikipedia.org/wiki/Kolmogorov–Smirnov_test)*, and *[earth mover's distance](https://en.wikipedia.org/wiki/Earth_mover's_distance)*.[\[49\]](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_note-earth-49)

## Data differencing

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=38)\]

Just as *absolute* entropy serves as theoretical background for [data *compression*](https://en.wikipedia.org/wiki/Data_compression), *relative* entropy serves as theoretical background for [data *differencing*](https://en.wikipedia.org/wiki/Data_differencing) – the absolute entropy of a set of data in this sense being the data required to reconstruct it (minimum compressed size), while the relative entropy of a target set of data, given a source set of data, is the data required to reconstruct the target *given* the source (minimum size of a [patch](<https://en.wikipedia.org/wiki/Patch_(computing)>)).

## See also

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=39)\]

## References

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=40)\]

1. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Csiszar_1-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Csiszar_1-1) Csiszar, I. (February 1975). ["I-Divergence Geometry of Probability Distributions and Minimization Problems"](https://doi.org/10.1214%2Faop%2F1176996454). *Ann. Probab*. **3** (1): 146–158. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1214/aop/1176996454](https://doi.org/10.1214%2Faop%2F1176996454).
2. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-KullbackLeibler1951_2-0) [Kullback, S.](https://en.wikipedia.org/wiki/Solomon_Kullback); [Leibler, R.A.](https://en.wikipedia.org/wiki/Richard_Leibler) (1951). ["On information and sufficiency"](https://doi.org/10.1214%2Faoms%2F1177729694). *[Annals of Mathematical Statistics](https://en.wikipedia.org/wiki/Annals_of_Mathematical_Statistics)*. **22** (1): 79–86. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1214/aoms/1177729694](https://doi.org/10.1214%2Faoms%2F1177729694). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2236703](https://www.jstor.org/stable/2236703). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0039968](https://mathscinet.ams.org/mathscinet-getitem?mr=0039968).
3. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback1959_3-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback1959_3-1) [3](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback1959_3-2) [4](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback1959_3-3) [Kullback 1959](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullback1959).
4. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201611_4-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201611_4-1) [3](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201611_4-2) [4](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201611_4-3) [5](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201611_4-4) [Amari 2016](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFAmari2016), p. 11.
5. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201628_5-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEAmari201628_5-1) [Amari 2016](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFAmari2016), p. 28.
6. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullbackLeibler195180_6-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullbackLeibler195180_6-1) [Kullback & Leibler 1951](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullbackLeibler1951), p. 80.
7. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEJeffreys1948158_7-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEJeffreys1948158_7-1) [Jeffreys 1948](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFJeffreys1948), p. 158.
8. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback19597_8-0) [Kullback 1959](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullback1959), p. 7.
9. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Kullback1987_9-0) [Kullback, S.](https://en.wikipedia.org/wiki/Solomon_Kullback) (1987). ["Letter to the Editor: The Kullback–Leibler distance"](https://archive.org/details/sim_american-statistician_1987-11_41_4/page/n95). *[The American Statistician](https://en.wikipedia.org/wiki/The_American_Statistician)*. **41** (4): 340–341. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/00031305.1987.10475510](https://doi.org/10.1080%2F00031305.1987.10475510). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2684769](https://www.jstor.org/stable/2684769).
10. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback19596_10-0) [Kullback 1959](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullback1959), p. 6.
11. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback19596–7§1.3_Divergence_11-0) [Kullback 1959](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullback1959), pp. 6–7, §1.3 Divergence.
12. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-MacKey2003_12-0) MacKay, David J. C. (2003). [*Information Theory, Inference, and Learning Algorithms*](https://books.google.com/books?id=AKuMj4PN_EMC) (1st ed.). Cambridge University Press. p. [34](https://archive.org/details/informationtheor0000mack/page/34). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-64298-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-64298-9) – via Google Books.
13. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-13) ["What's the maximum value of Kullback–Leibler (KL) divergence?"](https://stats.stackexchange.com/q/351947). Machine learning. *Statistics Stack Exchange*. Cross validated.
14. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-14) ["In what situations is the integral equal to infinity?"](https://math.stackexchange.com/q/20961). Integration. *Mathematics Stack Exchange*.
15. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-15) Bishop, Christopher M. *Pattern recognition and machine learning*. p. 55. [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [1334664824](https://search.worldcat.org/oclc/1334664824).
16. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-FOOTNOTEKullback19595_16-0) [Kullback 1959](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#CITEREFKullback1959), p. 5.
17. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-17) Burnham, K. P.; Anderson, D. R. (2002). [*Model Selection and Multi-Model Inference*](https://archive.org/details/modelselectionmu0000burn) (2nd ed.). Springer. p. [51](https://archive.org/details/modelselectionmu0000burn/page/51). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-95364-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-95364-9).
18. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-18) Abdulkadirov, Ruslan; Lyakhov, Pavel; Nagornov, Nikolay (January 2023). ["Survey of Optimization Algorithms in Modern Neural Networks"](https://doi.org/10.3390%2Fmath11112466). *Mathematics*. **11** (11): 2466. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3390/math11112466](https://doi.org/10.3390%2Fmath11112466). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2227-7390](https://search.worldcat.org/issn/2227-7390).
19. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-19) Matassa, Marco (December 2021). ["Fubini-Study metrics and Levi-Civita connections on quantum projective spaces"](https://doi.org/10.1016%2Fj.aim.2021.108101). *[Advances in Mathematics](https://en.wikipedia.org/wiki/Advances_in_Mathematics)*. **393** 108101. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2010.03291](https://arxiv.org/abs/2010.03291). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.aim.2021.108101](https://doi.org/10.1016%2Fj.aim.2021.108101). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0001-8708](https://search.worldcat.org/issn/0001-8708).
20. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-20) Lan, Guanghui (March 2023). ["Policy mirror descent for reinforcement learning: linear convergence, new sampling complexity, and generalized problem classes"](https://link.springer.com/article/10.1007/s10107-022-01816-5). *Mathematical Programming*. **198** (1): 1059–1106. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2102.00135](https://arxiv.org/abs/2102.00135). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s10107-022-01816-5](https://doi.org/10.1007%2Fs10107-022-01816-5). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1436-4646](https://search.worldcat.org/issn/1436-4646). [Archived](https://web.archive.org/web/20251103023120/https://link.springer.com/article/10.1007/s10107-022-01816-5) from the original on 2025-11-03. Retrieved 2024-11-18.
21. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-21) Kelly, J. L. Jr. (1956). "A New Interpretation of Information Rate". *Bell Syst. Tech. J*. **2** (4): 917–926. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/j.1538-7305.1956.tb03809.x](https://doi.org/10.1002%2Fj.1538-7305.1956.tb03809.x).
22. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-22) Soklakov, A. N. (2020). ["Economics of Disagreement—Financial Intuition for the Rényi Divergence"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7517462). *Entropy*. **22** (8): 860. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1811.08308](https://arxiv.org/abs/1811.08308). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2020Entrp..22..860S](https://scixplorer.org/abs/2020Entrp..22..860S). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3390/e22080860](https://doi.org/10.3390%2Fe22080860). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [7517462](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7517462). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [33286632](https://pubmed.ncbi.nlm.nih.gov/33286632).
23. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-23) Soklakov, A. N. (2023). "Information Geometry of Risks and Returns". *Risk*. **June**. [SSRN](<https://en.wikipedia.org/wiki/SSRN_(identifier)>) [4134885](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4134885).
24. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Sanov_24-0) Sanov, I.N. (1957). "On the probability of large deviations of random magnitudes". *Mat. Sbornik*. **42** (84): 11–44.
25. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Novak_25-0) Novak S.Y. (2011), *Extreme Value Methods with Applications to Finance* ch. 14.5 ([Chapman & Hall](https://en.wikipedia.org/wiki/Chapman_&_Hall)). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4398-3574-6](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4398-3574-6).
26. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-26) Hobson, Arthur (1971). *Concepts in statistical mechanics*. New York: Gordon and Breach. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-677-03240-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-677-03240-5).
27. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Bonnici2020_27-0) [Bonnici, V.](https://en.wikipedia.org/wiki/Vincenzo_Bonnici?action=edit&redlink=1) (2020). "Kullback-Leibler divergence between quantum distributions, and its upper-bound". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2008.05932](https://arxiv.org/abs/2008.05932) \[[cs.LG](https://arxiv.org/archive/cs.LG)\].
28. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-VerduLecture_28-0) See the section "differential entropy – 4" in [Relative Entropy](http://videolectures.net/nips09_verdu_re/) [Archived](https://web.archive.org/web/20181225205234/http://videolectures.net/nips09_verdu_re/) 2018-12-25 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) video lecture by [Sergio Verdú](https://en.wikipedia.org/wiki/Sergio_Verdú) [NIPS](https://en.wikipedia.org/wiki/Conference_on_Neural_Information_Processing_Systems) 2009
29. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-29) Donsker, Monroe D.; Varadhan, SR Srinivasa (1983). "Asymptotic evaluation of certain Markov process expectations for large time. IV". *Communications on Pure and Applied Mathematics*. **36** (2): 183–212. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/cpa.3160360204](https://doi.org/10.1002%2Fcpa.3160360204).
30. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-30) Duchi J. ["Derivations for Linear Algebra and Optimization"](https://web.archive.org/web/20180417182505/http://web.stanford.edu/~jduchi/projects/general_notes.pdf) (PDF). p. 13. Archived from [the original](https://web.stanford.edu/~jduchi/projects/general_notes.pdf) (PDF) on 2018-04-17.
31. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-31) Belov, Dmitry I.; Armstrong, Ronald D. (2011-04-15). "Distributions of the Kullback-Leibler divergence with applications". *British Journal of Mathematical and Statistical Psychology*. **64** (2): 291–309. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1348/000711010x522227](https://doi.org/10.1348%2F000711010x522227). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0007-1102](https://search.worldcat.org/issn/0007-1102). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [21492134](https://pubmed.ncbi.nlm.nih.gov/21492134).
32. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-auto_32-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-auto_32-1) Buchner, Johannes (2022-04-29). *An intuition for physicists: information gain from experiments*. [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [1363563215](https://search.worldcat.org/oclc/1363563215).
33. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-33) Nielsen, Frank; Garcia, Vincent (2011). "Statistical exponential families: A digest with flash cards". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0911.4863](https://arxiv.org/abs/0911.4863) \[[cs.LG](https://arxiv.org/archive/cs.LG)\].
34. [1](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-CoverThomas_34-0) [2](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-CoverThomas_34-1) Cover, Thomas M.; Thomas, Joy A. (1991), *Elements of Information Theory*, [John Wiley & Sons](https://en.wikipedia.org/wiki/John_Wiley_&_Sons), p. 22
35. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-35) Chaloner, K.; Verdinelli, I. (1995). ["Bayesian experimental design: a review"](https://doi.org/10.1214%2Fss%2F1177009939). *[Statistical Science](https://en.wikipedia.org/wiki/Statistical_Science)*. **10** (3): 273–304. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1214/ss/1177009939](https://doi.org/10.1214%2Fss%2F1177009939). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[11299/199630](https://hdl.handle.net/11299%2F199630).
36. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-36) Press, W.H.; Teukolsky, S.A.; Vetterling, W.T.; Flannery, B.P. (2007). "Section 14.7.2. Kullback–Leibler Distance". [*Numerical Recipes: The Art of Scientific Computing*](https://en.wikipedia.org/wiki/Numerical_Recipes) (3rd ed.). Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-88068-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-88068-8).
37. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-37) Tribus, Myron (1959). [*Thermostatics and Thermodynamics: An Introduction to Energy, Information and States of Matter, with Engineering Applications*](https://books.google.com/books?id=eyrYrQEACAAJ). Van Nostrand.
38. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-38) Jaynes, E. T. (1957). ["Information theory and statistical mechanics"](http://bayes.wustl.edu/etj/articles/theory.1.pdf) (PDF). *Physical Review*. **106** (4): 620–630. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1957PhRv..106..620J](https://scixplorer.org/abs/1957PhRv..106..620J). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/physrev.106.620](https://doi.org/10.1103%2Fphysrev.106.620). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [17870175](https://api.semanticscholar.org/CorpusID:17870175). [Archived](https://web.archive.org/web/20241214054502/https://bayes.wustl.edu/etj/articles/theory.1.pdf) (PDF) from the original on 2024-12-14. Retrieved 2008-02-18.
39. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-39) Jaynes, E. T. (1957). ["Information theory and statistical mechanics II"](http://bayes.wustl.edu/etj/articles/theory.2.pdf) (PDF). *Physical Review*. **108** (2): 171–190. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1957PhRv..108..171J](https://scixplorer.org/abs/1957PhRv..108..171J). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/physrev.108.171](https://doi.org/10.1103%2Fphysrev.108.171). [Archived](https://web.archive.org/web/20110514123605/http://bayes.wustl.edu/etj/articles/theory.2.pdf) (PDF) from the original on 2011-05-14. Retrieved 2008-02-18.
40. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-40) Gibbs, Josiah Willard (1871). [*A Method of Geometrical Representation of the Thermodynamic Properties of Substances by Means of Surfaces*](https://books.google.com/books?id=6ijzXwAACAAJ). The Academy. footnote page 52.
41. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-41) Tribus, M.; McIrvine, E. C. (1971). "Energy and information". *Scientific American*. **224** (3): 179–186. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1971SciAm.225c.179T](https://scixplorer.org/abs/1971SciAm.225c.179T). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1038/scientificamerican0971-179](https://doi.org/10.1038%2Fscientificamerican0971-179).
42. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-42) Fraundorf, P. (2007). ["Thermal roots of correlation-based complexity"](http://www3.interscience.wiley.com/cgi-bin/abstract/117861985/ABSTRACT). *Complexity*. **13** (3): 18–26. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1103.2481](https://arxiv.org/abs/1103.2481). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008Cmplx..13c..18F](https://scixplorer.org/abs/2008Cmplx..13c..18F). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/cplx.20195](https://doi.org/10.1002%2Fcplx.20195). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [20794688](https://api.semanticscholar.org/CorpusID:20794688).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))
43. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-43) Burnham, K.P.; Anderson, D.R. (2001). ["Kullback–Leibler information as a basis for strong inference in ecological studies"](https://doi.org/10.1071%2FWR99107). *Wildlife Research*. **28** (2): 111–119. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1071/WR99107](https://doi.org/10.1071%2FWR99107).
44. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-44) Burnham, Kenneth P. (December 2010). *Model selection and multimodel inference: a practical information-theoretic approach*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-2973-0](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-2973-0). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [878132909](https://search.worldcat.org/oclc/878132909).
45. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Nielsen2019_45-0) Nielsen, Frank (2019). ["On the Jensen–Shannon Symmetrization of Distances Relying on Abstract Means"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7514974). *[Entropy](https://en.wikipedia.org/wiki/Entropy)*. **21** (5): 485. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1904.04017](https://arxiv.org/abs/1904.04017). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2019Entrp..21..485N](https://scixplorer.org/abs/2019Entrp..21..485N). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3390/e21050485](https://doi.org/10.3390%2Fe21050485). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [7514974](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7514974). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [33267199](https://pubmed.ncbi.nlm.nih.gov/33267199).
46. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-Nielsen2020_46-0) Nielsen, Frank (2020). ["On a Generalization of the Jensen–Shannon Divergence and the Jensen–Shannon Centroid"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7516653). *[Entropy](https://en.wikipedia.org/wiki/Entropy)*. **22** (2): 221. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1912.00610](https://arxiv.org/abs/1912.00610). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2020Entrp..22..221N](https://scixplorer.org/abs/2020Entrp..22..221N). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3390/e22020221](https://doi.org/10.3390%2Fe22020221). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [7516653](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7516653). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [33285995](https://pubmed.ncbi.nlm.nih.gov/33285995).
47. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-47) Bretagnolle, J.; Huber, C. (1978), "Estimation des densités : Risque minimax", *Séminaire de Probabilités XII*, Lecture Notes in Mathematics (in French), vol. 649, Berlin, Heidelberg: Springer Berlin Heidelberg, pp. 342–363, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bfb0064610](https://doi.org/10.1007%2Fbfb0064610), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-08761-8](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-08761-8), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [122597694](https://api.semanticscholar.org/CorpusID:122597694) Lemma 2.1
48. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-48) B.), Tsybakov, A. B. (Alexandre (2010). *Introduction to nonparametric estimation*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-2709-5](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-2709-5). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [757859245](https://search.worldcat.org/oclc/757859245).`{{`[cite book](https://en.wikipedia.org/wiki/Template:Cite_book)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list)) Equation 2.25.
49. [↑](http://en.wikipedia.org/wiki/Kullback%E2%80%93Leibler_divergence#cite_ref-earth_49-0) Rubner, Y.; Tomasi, C.; [Guibas, L. J.](https://en.wikipedia.org/wiki/Leonidas_J._Guibas) (2000). "The earth mover's distance as a metric for image retrieval". *[International Journal of Computer Vision](https://en.wikipedia.org/wiki/International_Journal_of_Computer_Vision)*. **40** (2): 99–121. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1023/A:1026543900054](https://doi.org/10.1023%2FA%3A1026543900054). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14106275](https://api.semanticscholar.org/CorpusID:14106275).

- [Amari, Shun-ichi](https://en.wikipedia.org/wiki/Shun'ichi_Amari) (2016). *Information Geometry and Its Applications*. Applied Mathematical Sciences. Vol. 194. Springer Japan. pp. XIII, 374. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-4-431-55978-8](https://doi.org/10.1007%2F978-4-431-55978-8). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-4-431-55977-1](https://en.wikipedia.org/wiki/Special:BookSources/978-4-431-55977-1).
- Kullback, Solomon (1959), *Information Theory and Statistics*, [John Wiley & Sons](https://en.wikipedia.org/wiki/John_Wiley_&_Sons). Republished by [Dover Publications](https://en.wikipedia.org/wiki/Dover_Publications) in 1968; reprinted in 1978: [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8446-5625-9](https://en.wikipedia.org/wiki/Special:BookSources/0-8446-5625-9).
- Jeffreys, Harold (1948). *Theory of Probability* (Second ed.). Oxford University Press.

## External links

\[
[edit source](http://en.wikipedia.org/w/index.php?title=Kullback%E2%80%93Leibler_divergence&action=edit&section=41)\]

- [Information Theoretical Estimators Toolbox](https://bitbucket.org/szzoli/ite/)
- [Ruby gem for calculating Kullback–Leibler divergence](https://github.com/evansenter/diverge)
- [Jon Shlens' tutorial on Kullback–Leibler divergence and likelihood theory](https://arxiv.org/abs/1404.2000)
- [Matlab code for calculating Kullback–Leibler divergence for discrete distributions](http://www.mathworks.com/matlabcentral/fileexchange/loadFile.do?objectId=13089&objectType=file) [Archived](https://web.archive.org/web/20070929155435/http://www.mathworks.com/matlabcentral/fileexchange/loadFile.do?objectId=13089&objectType=file) 2007-09-29 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [Sergio Verdú](https://en.wikipedia.org/wiki/Sergio_Verdú), [Relative Entropy](http://videolectures.net/nips09_verdu_re/), [NIPS](https://en.wikipedia.org/wiki/Conference_on_Neural_Information_Processing_Systems) 2009. One-hour video lecture.
- [A modern summary of info-theoretic divergence measures](https://arxiv.org/abs/math/0604246)
