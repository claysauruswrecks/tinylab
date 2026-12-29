---
source_url: https://en.wikipedia.org/wiki/Cumulant
ingested: 2026-12-28
kind: web-capture
title: "Cumulant"
sha256: d8968b2ab834791e669c4699398a42670e078f1226c6af5bd5776423d9823697
---
# Cumulant

In [probability theory](https://en.wikipedia.org/wiki/Probability_theory) and [statistics](https://en.wikipedia.org/wiki/Statistics), the **cumulants** κ<sub>n</sub> of a [probability distribution](https://en.wikipedia.org/wiki/Probability_distribution) are a set of quantities that provide an alternative to the *[moments](<https://en.wikipedia.org/wiki/Moment_(mathematics)>)* of the distribution.  Any two probability distributions whose moments are identical will have identical cumulants as well, and vice versa.

The first cumulant is the [mean](https://en.wikipedia.org/wiki/Mean), the second cumulant is the [variance](https://en.wikipedia.org/wiki/Variance), and the third cumulant is the same as the third [central moment](https://en.wikipedia.org/wiki/Central_moment). But fourth and higher-order cumulants are not equal to central moments. In some cases theoretical treatments of problems in terms of cumulants are simpler than those using moments. In particular, when two or more random variables are [statistically independent](https://en.wikipedia.org/wiki/Statistically_independent), the *n*th-order cumulant of their sum is equal to the sum of their *n*th-order cumulants. Also, the third and higher-order cumulants of a [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution) are zero, and it is the only distribution with this property.

Just as for moments, where *joint moments* are used for collections of random variables, it is possible to define *joint cumulants*.

## Definition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=1)\]

The cumulants of a random variable X are defined using the **cumulant generating function (CGF)** *K*(*t*), which is a [generating function](https://en.wikipedia.org/wiki/Generating_function) that is the [natural logarithm](https://en.wikipedia.org/wiki/Natural_logarithm) of the [moment generating function](https://en.wikipedia.org/wiki/Moment_generating_function):

The cumulants κ<sub>n</sub> are obtained from a [power series](https://en.wikipedia.org/wiki/Power_series) expansion of the cumulant generating function:

This expansion is a [Maclaurin series](https://en.wikipedia.org/wiki/Maclaurin_series), so the nth cumulant can be obtained by differentiating the above expansion n times and evaluating the result at zero:[\[1\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-1)

If the moment-generating function does not exist, the cumulants can be defined in terms of the relationship between cumulants and moments discussed later.

### Alternative definition of the cumulant generating function

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=2)\]

Some writers[\[2\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-2)<sup>[\[3\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-3)</sup> prefer to define the cumulant generating function as the natural logarithm of the [characteristic function](<https://en.wikipedia.org/wiki/Characteristic_function_(probability_theory)>), which is sometimes also called the ***second* characteristic function**,[\[4\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-4)**second characteristic**,<sup>[\[5\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-5)</sup> or **characteristic exponent**,[\[6\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-6)

An advantage of *H*(*t*) — in some sense the function *K*(*t*) evaluated for purely imaginary arguments — is that E\[*e*<sup>*itX*</sup>\] is well defined for all real values of *t* even when E\[*e*<sup>*tX*</sup>\] is not well defined for all real values of *t*, such as can occur when there is "too much" probability that *X* has a large magnitude.  Although the function *H*(*t*) will be well defined, it will nonetheless mimic *K*(*t*) in terms of the length of its [Maclaurin series](https://en.wikipedia.org/wiki/Maclaurin_series), which may not extend beyond (or, rarely, even to) linear order in the argument *t*, and in particular the number of cumulants that are well defined will not change.  Nevertheless, even when *H*(*t*) does not have a long Maclaurin series, it can be used directly in analyzing and, particularly, adding random variables.  Both the [Cauchy distribution](https://en.wikipedia.org/wiki/Cauchy_distribution) (also called the Lorentzian) and more generally, [stable distributions](https://en.wikipedia.org/wiki/Stable_distribution) (related to the [Lévy distribution](https://en.wikipedia.org/wiki/Lévy_distribution)) are examples of distributions for which the power-series expansions of the generating functions have only finitely many well-defined terms.

## Some basic properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=3)\]

The th cumulant of (the distribution of) a random variable enjoys the following properties:

- If  and  is constant (i.e. not random) then  i.e. the cumulant is [translation invariant](https://en.wikipedia.org/wiki/Translation_invariant). (If  then we have
- If  is constant (i.e. not random) then  i.e. the th cumulant is [homogeneous](https://en.wikipedia.org/wiki/Homogeneous_polynomial) of degree .
- If random variables are independent then That is, the cumulant is cumulative — hence the name.

The cumulative property follows quickly by considering the cumulant generating function:
so that each cumulant of a sum of independent random variables is the sum of the corresponding cumulants of the [addends](https://en.wikipedia.org/wiki/Addend).  That is, when the addends are statistically independent, the mean of the sum is the sum of the means, the variance of the sum is the sum of the variances, the third cumulant (which happens to be the third central moment) of the sum is the sum of the third cumulants, and so on for each order of cumulant.

A distribution with given cumulants *κ*<sub>*n*</sub> can be approximated through an [Edgeworth series](https://en.wikipedia.org/wiki/Edgeworth_series).

### First several cumulants as functions of the moments

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=4)\]

All of the higher cumulants are polynomial functions of the central moments, with integer coefficients, but only in degrees 2 and 3 are the cumulants actually central moments.

Let be the cumulants, be the mean, and be the central moments. Then:

- (the mean).
- (the variance, or second central moment).
- .
- . (This is the first case in which cumulants are not simply moments or central moments. The central moments of degree more than 3 lack the cumulative property.)
- .

## Cumulants of some discrete probability distributions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=5)\]

- The constant random variables *X* = *μ*. The cumulant generating function is *K*(*t*) = *μt*.  The first cumulant is *κ*<sub>1</sub> = *K*′(0) = *μ* and the other cumulants are zero, *κ*<sub>2</sub> = *κ*<sub>3</sub> = *κ*<sub>4</sub> = ⋅⋅⋅ = 0.
- The [Bernoulli distributions](https://en.wikipedia.org/wiki/Bernoulli_distribution), (number of successes in one trial with probability *p* of success). The cumulant generating function is *K*(*t*) = log(1 − *p* + *p*e<sup>*t*</sup>). The first cumulants are *κ*<sub>1</sub> = *K* '(0) = *p* and *κ*<sub>2</sub> = *K′′*(0) = *p*·(1 − *p*). The cumulants satisfy a recursion formula
- The [geometric distributions](https://en.wikipedia.org/wiki/Geometric_distribution), (number of failures before one success with probability *p* of success on each trial). The cumulant generating function is *K*(*t*) = log(*p* / (1 + (*p* − 1)e<sup>*t*</sup>)). The first cumulants are *κ*<sub>1</sub> = *K′*(0) = *p*<sup>−1</sup> − 1, and *κ*<sub>2</sub> = *K′′*(0) = *κ*<sub>1</sub>*p*<sup>−1</sup>. Substituting *p* = (*μ* + 1)<sup>−1</sup> gives *K*(*t*) = −log(1 + *μ*(1−e<sup>*t*</sup>)) and *κ*<sub>1</sub> = *μ*.
- The [Poisson distributions](https://en.wikipedia.org/wiki/Poisson_distribution). The cumulant generating function is *K*(*t*) = *μ*(e<sup>*t*</sup> − 1). All cumulants are equal to the parameter: *κ*<sub>1</sub> = *κ*<sub>2</sub> = *κ*<sub>3</sub> = ... = *μ*.
- The [binomial distributions](https://en.wikipedia.org/wiki/Binomial_distribution), (number of successes in *n* [independent](https://en.wikipedia.org/wiki/Statistical_independence) trials with probability *p* of success on each trial). The special case *n* = 1 is a Bernoulli distribution. Every cumulant is just *n* times the corresponding cumulant of the corresponding Bernoulli distribution.  The cumulant generating function is *K*(*t*) = *n* log(1 − *p* + *p*e<sup>*t*</sup>). The first cumulants are *κ*<sub>1</sub> = *K′*(0) = *np* and *κ*<sub>2</sub> = *K′′*(0) = *κ*<sub>1</sub>(1 − *p*). Substituting *p* = *μ*·*n*<sup>−1</sup> gives *K* '(*t*) = ((*μ*<sup>−1</sup> − *n*<sup>−1</sup>)·e<sup>−*t*</sup> + *n*<sup>−1</sup>)<sup>−1</sup> and *κ*<sub>1</sub> = *μ*. The limiting case *n* → +∞ is a Poisson distribution.
- The [negative binomial distributions](https://en.wikipedia.org/wiki/Negative_binomial_distribution), (number of failures before *r* successes with probability *p* of success on each trial). The special case *r* = 1 is a geometric distribution. Every cumulant is just *r* times the corresponding cumulant of the corresponding geometric distribution. The derivative of the cumulant generating function is *K*′(*t*) = *r*·((1 − *p*)<sup>−1</sup>·e<sup>−*t*</sup>−1)<sup>−1</sup>. The first cumulants are *κ*<sub>1</sub> = *K*′(0) = *r*·(*p*<sup>−1</sup>−1), and *κ*<sub>2</sub> = *K*′′(0) = *κ*<sub>1</sub>·*p*<sup>−1</sup>. Substituting *p* = (μ·*r*<sup>−1</sup>+1)<sup>−1</sup> gives *K*′(*t*) = ((*μ*<sup>−1</sup> + *r*<sup>−1</sup>)*e*<sup>−*t*</sup> − *r*<sup>−1</sup>)<sup>−1</sup> and *κ*<sub>1</sub> = *μ*. Comparing these formulas to those of the binomial distributions explains the name 'negative binomial distribution'. The [limiting case](<https://en.wikipedia.org/wiki/Limiting_case_(mathematics)>) *r* → +∞  is a Poisson distribution.

Introducing the [variance-to-mean ratio](https://en.wikipedia.org/wiki/Variance-to-mean_ratio)
the above probability distributions get a unified formula for the derivative of the cumulant generating function:<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The second derivative is
confirming that the first cumulant is *κ*<sub>1</sub> = *K′*(0) = *μ* and the second cumulant is *κ*<sub>2</sub> = *K′′*(0) = *με*.

The constant random variables *X* = *μ* have *ε* = 0.

The binomial distributions have *ε* = 1 − *p* so that 0 \< *ε* \< 1.

The Poisson distributions have *ε* = 1.

The negative binomial distributions have *ε* = *p*<sup>−1</sup> so that *ε* > 1.

Note the analogy to the classification of [conic sections](https://en.wikipedia.org/wiki/Conic_sections) by [eccentricity](<https://en.wikipedia.org/wiki/Eccentricity_(mathematics)>): circles *ε* = 0, ellipses 0 \< *ε* \< 1, parabolas *ε* = 1, hyperbolas *ε* > 1.

## Cumulants of some continuous probability distributions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=6)\]

- For the [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution) with [expected value](https://en.wikipedia.org/wiki/Expected_value) *μ* and [variance](https://en.wikipedia.org/wiki/Variance) *σ*<sup>2</sup>, the cumulant generating function is *K*(*t*) = *μt* + *σ*<sup>2</sup>*t*<sup>2</sup>/2. The first and second derivatives of the cumulant generating function are *K*′(*t*) = *μ* + *σ*<sup>2</sup>·*t* and *K*′′(*t*) = *σ*<sup>2</sup>. The cumulants are *κ*<sub>1</sub> = *μ*, *κ*<sub>2</sub> = *σ*<sup>2</sup>, and *κ*<sub>3</sub> = *κ*<sub>4</sub> = ⋅⋅⋅ = 0. The special case *σ*<sup>2</sup> = 0 is a constant random variable *X* = *μ*.
- The cumulants of the [uniform distribution](<https://en.wikipedia.org/wiki/Uniform_distribution_(continuous)>) on the interval \[*a*, *b*\] are *κ*<sub>1</sub> = (*a* + *b*) /2, and *κ*<sub>*n*</sub> = (*b* - *a*)<sup>*n*</sup>*B*<sub>*n*</sub> /*n* for *n* ≥ 2, where *B*<sub>*n*</sub> is the *n*th [Bernoulli number](https://en.wikipedia.org/wiki/Bernoulli_number).
- The cumulants of the [exponential distribution](https://en.wikipedia.org/wiki/Exponential_distribution) with rate parameter *λ* are *κ*<sub>*n*</sub> = *λ*<sup>−*n*</sup> (*n* − 1)!.

## Some properties of the cumulant generating function

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=7)\]

The cumulant generating function *K*(*t*), if it exists, is [infinitely differentiable](https://en.wikipedia.org/wiki/Infinitely_differentiable) and [convex](https://en.wikipedia.org/wiki/Convex_function), and passes through the origin.  Its first derivative ranges monotonically in the open interval from the [infimum](https://en.wikipedia.org/wiki/Infimum) to the [supremum](https://en.wikipedia.org/wiki/Supremum) of the support of the probability distribution, and its second derivative is strictly positive everywhere it is defined, except for the [degenerate distribution](https://en.wikipedia.org/wiki/Degenerate_distribution) of a single point mass.  The cumulant generating function exists [if and only if](https://en.wikipedia.org/wiki/If_and_only_if) the tails of the distribution are majorized by an [exponential decay](https://en.wikipedia.org/wiki/Exponential_decay), that is, (*see [Big O notation](https://en.wikipedia.org/wiki/Big_O_notation)*)
where  is the [cumulative distribution function](https://en.wikipedia.org/wiki/Cumulative_distribution_function).  The cumulant generating function will have [vertical asymptote](https://en.wikipedia.org/wiki/Vertical_asymptote)(s) at the negative [supremum](https://en.wikipedia.org/wiki/Supremum) of such *c*, if such a supremum exists, and at the [supremum](https://en.wikipedia.org/wiki/Supremum) of such *d*, if such a supremum exists, otherwise it will be defined for all real numbers.

If the [support](<https://en.wikipedia.org/wiki/Support_(mathematics)>) of a random variable *X* has finite upper or lower bounds, then its cumulant generating function *y* = *K*(*t*), if it exists, approaches [asymptote](https://en.wikipedia.org/wiki/Asymptote)(s) whose slope is equal to the supremum or infimum of the support,
respectively, lying above both these lines everywhere. (The [integrals](https://en.wikipedia.org/wiki/Integral)
yield the [*y*-intercepts](https://en.wikipedia.org/wiki/Y-intercept) of these asymptotes, since *K*(0) = 0.)

For a shift of the distribution by *c*,  For a degenerate point mass at *c*, the cumulant generating function is the straight line , and more generally,  if and only if *X* and *Y* are independent and their cumulant generating functions exist; ([subindependence](https://en.wikipedia.org/wiki/Subindependence) and the existence of second moments sufficing to imply independence.<sup>[\[7\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-7)</sup>)

The [natural exponential family](https://en.wikipedia.org/wiki/Natural_exponential_family) of a distribution may be realized by shifting or translating *K*(*t*), and adjusting it vertically so that it always passes through the origin: if *f* is the pdf with cumulant generating function  and  is its natural exponential family, then  and

If *K*(*t*) is finite for a range *t*<sub>1</sub> \< Re(*t*) \< *t*<sub>2</sub> then if *t*<sub>1</sub> \< 0 \< *t*<sub>2</sub> then *K*(*t*) is analytic and infinitely differentiable for *t*<sub>1</sub> \< Re(*t*) \< *t*<sub>2</sub>. Moreover for *t* real and *t*<sub>1</sub> \< *t* \< *t*<sub>2</sub> *K*(*t*) is strictly convex, and *K*′(*t*) is strictly increasing. <sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Further properties of cumulants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=8)\]

### A negative result

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=9)\]

Given the results for the cumulants of the [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution), it might be hoped to find families of distributions for which
*κ*<sub>*m*</sub> = *κ*<sub>*m*+1</sub> = ⋯ = 0 for some *m* > 3, with the lower-order cumulants (orders 3 to *m* − 1) being non-zero. There are no such distributions.<sup>[\[8\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-8)</sup> The underlying result here is that the cumulant generating function cannot be a finite-order polynomial of degree greater than 2.

### Cumulants and moments

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=10)\]

The [moment generating function](https://en.wikipedia.org/wiki/Moment_generating_function) is given by:

So the cumulant generating function is the logarithm of the moment generating function

The first cumulant is the [expected value](https://en.wikipedia.org/wiki/Expected_value); the second and third cumulants are respectively the second and third [central moments](https://en.wikipedia.org/wiki/Central_moment) (the second central moment is the [variance](https://en.wikipedia.org/wiki/Variance)); but the higher cumulants are neither moments nor central moments, but rather more complicated polynomial functions of the moments.

The moments can be recovered in terms of cumulants by evaluating the *n*th derivative of  at ,

Likewise, the cumulants can be recovered in terms of moments by evaluating the *n*th derivative of  at ,

The explicit expression for the *n*th moment in terms of the first *n* cumulants, and vice versa, can be obtained by using [Faà di Bruno's formula](https://en.wikipedia.org/wiki/Faà_di_Bruno's_formula) for higher derivatives of composite functions. In general, we have
where  are incomplete (or partial) [Bell polynomials](https://en.wikipedia.org/wiki/Bell_polynomials).

In the like manner, if the mean is given by , the central moment generating function is given by
and the *n*th central moment is obtained in terms of cumulants as

Also, for *n* > 1, the *n*th cumulant in terms of the central moments is

The *n*th [moment](<https://en.wikipedia.org/wiki/Moment_(mathematics)>) *μ*′<sub>*n*</sub> is an *n*th-degree polynomial in the first *n* cumulants. The first few expressions are:

The "prime" distinguishes the moments *μ*′<sub>*n*</sub> from the [central moments](https://en.wikipedia.org/wiki/Moment_about_the_mean) *μ*<sub>*n*</sub>.  To express the *central* moments as functions of the cumulants, just drop from these polynomials all terms in which *κ*<sub>1</sub> appears as a factor:

Similarly, the *n*th cumulant *κ*<sub>*n*</sub> is an *n*th-degree polynomial in the first *n* non-central moments. The first few expressions are:

In general,<sup>[\[9\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-9)</sup> the cumulant is the [determinant](https://en.wikipedia.org/wiki/Determinant) of a matrix:

To express the cumulants *κ*<sub>*n*</sub> for *n* > 1 as functions of the central moments, drop from these polynomials all terms in which μ'<sub>1</sub> appears as a factor:

The cumulants can be related to the moments by [differentiating](<https://en.wikipedia.org/wiki/Differentiation_(mathematics)>) the relationship *K*(*t*) = log *M*(*t*) with respect to *t*, giving *M′*(*t*) = *K′*(*t*) *M*(*t*), which conveniently contains no exponentials or logarithms.  Equating the coefficient of *t* <sup>*n*−1</sup> / (*n*−1)! on the left and right sides and using *μ′*<sub>0</sub> = 1 gives the following formulas for *n* ≥ 1:<sup>[\[10\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-10)</sup>
These allow either  or  to be computed from the other using knowledge of the lower-order cumulants and moments.  The corresponding formulas for the central moments  for  are formed from these formulas by setting  and replacing each  with  for :

### Cumulants and set-partitions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=11)\]

These polynomials have a remarkable [combinatorial](https://en.wikipedia.org/wiki/Combinatorics) interpretation: the coefficients count certain [partitions of sets](https://en.wikipedia.org/wiki/Partition_of_a_set).  A general form of these polynomials is
where

- *π* runs through the list of all partitions of a set of size *n*;
- "*B* ∈ π" means *B* is one of the "blocks" into which the set is partitioned; and
- |*B*| is the size of the set *B*.

Thus each [monomial](https://en.wikipedia.org/wiki/Monomial) is a constant times a product of cumulants in which the sum of the indices is *n* (e.g., in the term *κ*<sub>3</sub> *κ*<sub>2</sub><sup>2</sup> *κ*<sub>1</sub>, the sum of the indices is 3 + 2 + 2 + 1 = 8; this appears in the polynomial that expresses the 8th moment as a function of the first eight cumulants).  A partition of the [integer](https://en.wikipedia.org/wiki/Integer) *n*  corresponds to each term.  The *coefficient* in each term is the number of partitions of a set of *n* members that collapse to that partition of the integer *n* when the members of the set become indistinguishable.

### Cumulants and combinatorics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=12)\]

Further connection between cumulants and combinatorics can be found in the work of [Gian-Carlo Rota](https://en.wikipedia.org/wiki/Gian-Carlo_Rota), where links to [invariant theory](https://en.wikipedia.org/wiki/Invariant_theory), [symmetric functions](https://en.wikipedia.org/wiki/Symmetric_function), and binomial sequences are studied via [umbral calculus](https://en.wikipedia.org/wiki/Umbral_calculus).[\[11\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-11)

## Joint cumulants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=13)\]

The **joint cumulant** *κ* of several random variables *X*<sub>1</sub>, ..., *X*<sub>*n*</sub> is defined as the coefficient *κ*<sub>1,...,1</sub>(*X*<sub>*1*</sub>, ..., *X*<sub>*n*</sub>) in the Maclaurin series of the multivariate cumulant generating function, see Section 3.1 in,<sup>[\[12\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-link.springer.com-12)</sup>
Note that
and, in particular
As with a single variable, the generating function and cumulant can instead be defined via 
in which case
and

### Repeated random variables and relation between the coefficients *κ*<sub>*k*<sub>1</sub>, ..., *k*<sub>*n*</sub></sub>

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=14)\]

Observe that can also be written as from which we conclude that For example and In particular, the last equality shows that the cumulants of a single random variable are the joint cumulants of multiple copies of that random variable.

### Relation with mixed moments

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=15)\]

The joint cumulant of random variables can be expressed as an alternate sum of products of their [mixed moments](<https://en.wikipedia.org/wiki/Moment_(mathematics)#Mixed_moments>), see Equation (3.2.7) in,<sup>[\[12\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-link.springer.com-12)</sup> 
where π runs through the list of all partitions of {1, ..., *n*}; where *B* runs through the list of all blocks of the partition π; and where |π| is the number of parts in the partition.

For example,
is the expected value of ,
is the [covariance](https://en.wikipedia.org/wiki/Covariance)  of  and , and

For zero-mean random variables , any mixed moment of the form vanishes if is a partition of which contains a singleton . Hence, the expression of their joint cumulant in terms of mixed moments simplifies. For example, if X,Y,Z,W are zero mean random variables, we have

More generally, any coefficient of the Maclaurin series can also be expressed in terms of mixed moments, although there are no concise formulae. Indeed, as noted above, one can write it as a joint cumulant by repeating random variables appropriately, and then apply the above formula to express it in terms of mixed moments. For example

If some of the random variables are independent of all of the others, then any cumulant involving two (or more) independent random variables is zero.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The combinatorial meaning of the expression of mixed moments in terms of cumulants is easier to understand than that of cumulants in terms of mixed moments,  see Equation (3.2.6) in:[\[12\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-link.springer.com-12)

For example:

### Further properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=16)\]

Another important property of joint cumulants is multilinearity:

Just as the second cumulant is the variance, the joint cumulant of just two random variables is the [covariance](https://en.wikipedia.org/wiki/Covariance).  The familiar identity
generalizes to cumulants:

### Conditional cumulants and the law of total cumulance

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=17)\]

The [law of total expectation](https://en.wikipedia.org/wiki/Law_of_total_expectation) and the [law of total variance](https://en.wikipedia.org/wiki/Law_of_total_variance) generalize naturally to conditional cumulants.  The case *n* = 3, expressed in the language of (central) [moments](<https://en.wikipedia.org/wiki/Moment_(mathematics)>) rather than that of cumulants, says

In general,<sup>[\[13\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-13)</sup>
where

- the sum is over all [partitions](https://en.wikipedia.org/wiki/Partition_of_a_set) π of the set {1, ..., *n*} of indices, and
- π<sub>1</sub>, ..., π<sub>b</sub> are all of the "blocks" of the partition π; the expression *κ*(*X*<sub>π<sub>*m*</sub></sub>) indicates that the joint cumulant of the random variables whose indices are in that block of the partition.

### Conditional cumulants and the conditional expectation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=18)\]

For certain settings, a derivative identity can be established between the conditional cumulant and the [conditional expectation](https://en.wikipedia.org/wiki/Conditional_expectation). For example, suppose that *Y* = *X* + *Z* where *Z* is standard normal independent of *X*, then for any *X* it holds that<sup>[\[14\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-14)</sup> 
The results can also be extended to the exponential family.[\[15\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-15)

## Relation to statistical physics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=19)\]

In [statistical physics](https://en.wikipedia.org/wiki/Statistical_physics) many [extensive quantities](https://en.wikipedia.org/wiki/Extensive_quantities) – that is quantities that are proportional to the volume or size of a given system – are related to cumulants of random variables.  The deep connection is that in a large system an extensive quantity like the energy or number of particles can be thought of as the sum of (say) the energy associated with a number of nearly independent regions.  The fact that the cumulants of these nearly independent random variables will (nearly) add make it reasonable that extensive quantities should be expected to be related to cumulants.

A system in equilibrium with a thermal bath at temperature *T*  has a fluctuating internal energy *E*, which can be considered a random variable drawn from a distribution .  The [partition function](<https://en.wikipedia.org/wiki/Partition_function_(statistical_mechanics)>) of the system is
where [*β*](https://en.wikipedia.org/wiki/Thermodynamic_beta) = 1/(*kT*) and *k* is the [Boltzmann constant](https://en.wikipedia.org/wiki/Boltzmann_constant) and the notation  has been used rather than  for the expectation value to avoid confusion with the energy, *E*. Hence the first and second cumulant for the energy *E* give the average energy and heat capacity.

The [Helmholtz free energy](https://en.wikipedia.org/wiki/Helmholtz_free_energy) expressed in terms of
further connects thermodynamic quantities with cumulant generating function for the energy. Thermodynamics properties that are derivatives of the free energy, such as its [internal energy](https://en.wikipedia.org/wiki/Internal_energy), [entropy](https://en.wikipedia.org/wiki/Entropy), and [specific heat](https://en.wikipedia.org/wiki/Specific_heat) capacity, all can be readily expressed in terms of these cumulants. Other free energies can be a function of other variables such as the magnetic field or chemical potential , e.g.
where *N* is the number of particles and  is the [grand potential](https://en.wikipedia.org/wiki/Grand_potential).   Again the close relationship between the definition of the free energy and the cumulant generating function implies that various derivatives of this free energy can be written in terms of joint cumulants of *E* and *N*.

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=20)\]

The history of cumulants is discussed by [Anders Hald](https://en.wikipedia.org/wiki/Anders_Hald).[\[16\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-16)[\[17\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-17)

Cumulants were first introduced by [Thorvald N. Thiele](https://en.wikipedia.org/wiki/Thorvald_N._Thiele), in 1889, who called them *semi-invariants*.<sup>[\[18\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-18)</sup>  They were first called *cumulants* in a 1932 paper by [Ronald Fisher](https://en.wikipedia.org/wiki/Ronald_Fisher) and [John Wishart](<https://en.wikipedia.org/wiki/John_Wishart_(statistician)>).<sup>[\[19\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-19)</sup> Fisher was publicly reminded of Thiele's work by Neyman, who also notes previous published citations of Thiele brought to Fisher's attention.[\[20\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-20)[Stephen Stigler](https://en.wikipedia.org/wiki/Stephen_Stigler) has said<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> that the name *cumulant* was suggested to Fisher in a letter from [Harold Hotelling](https://en.wikipedia.org/wiki/Harold_Hotelling).  In a paper published in 1929, Fisher had called them *cumulative moment functions*.[\[21\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-21)

The partition function in statistical physics was introduced by [Josiah Willard Gibbs](https://en.wikipedia.org/wiki/Josiah_Willard_Gibbs) in 1901.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> The free energy is often called [Gibbs free energy](https://en.wikipedia.org/wiki/Gibbs_free_energy). In [statistical mechanics](https://en.wikipedia.org/wiki/Statistical_mechanics), cumulants are also known as [Ursell functions](https://en.wikipedia.org/wiki/Ursell_function) relating to a publication in 1927.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Cumulants in generalized settings

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=21)\]

### Formal cumulants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=22)\]

More generally, the cumulants of a sequence { *m*<sub>*n*</sub> : *n* = 1, 2, 3, ... }, not necessarily the moments of any probability distribution, are, by definition,
where the values of *κ*<sub>*n*</sub> for *n* = 1, 2, 3, ... are found formally, i.e., by algebra alone, in disregard of questions of whether any series converges.  All of the difficulties of the "problem of cumulants" are absent when one works formally.  The simplest example is that the second cumulant of a probability distribution must always be nonnegative, and is zero only if all of the higher cumulants are zero.  Formal cumulants are subject to no such constraints.

### Bell numbers

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=23)\]

In [combinatorics](https://en.wikipedia.org/wiki/Combinatorics), the *n*th [Bell number](https://en.wikipedia.org/wiki/Bell_number) is the number of partitions of a set of size *n*.  All of the [cumulants of the sequence of Bell numbers are equal to 1](https://en.wikipedia.org/wiki/Bell_number#Generating_function).  The Bell numbers are the [moments of the Poisson distribution with expected value 1](https://en.wikipedia.org/wiki/Moment-generating_function#Examples).

### Cumulants of a polynomial sequence of binomial type

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=24)\]

For any sequence { *κ*<sub>*n*</sub> : *n* = 1, 2, 3, ... } of [scalars](<https://en.wikipedia.org/wiki/Scalar_(mathematics)>) in a [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>) of characteristic zero, being considered formal cumulants, there is a corresponding sequence { *μ*′ : *n* = 1, 2, 3, ... } of formal moments, given by the polynomials above.<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup><sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> For those polynomials, construct a [polynomial sequence](https://en.wikipedia.org/wiki/Polynomial_sequence) in the following way.  Out of the polynomial
make a new polynomial in these plus one additional variable *x*:
and then generalize the pattern.  The pattern is that the numbers of blocks in the aforementioned partitions are the exponents on *x*.  Each coefficient is a polynomial in the cumulants; these are the [Bell polynomials](https://en.wikipedia.org/wiki/Bell_polynomials), named after [Eric Temple Bell](https://en.wikipedia.org/wiki/Eric_Temple_Bell).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

This sequence of polynomials is of [binomial type](https://en.wikipedia.org/wiki/Binomial_type).  In fact, no other sequences of binomial type exist; every polynomial sequence of binomial type is completely determined by its sequence of formal cumulants.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

### Free cumulants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=25)\]

In the above moment-cumulant formula
for joint cumulants, one sums over *all* partitions of the set { 1, ..., *n* }.  If instead, one sums only over the [noncrossing partitions](https://en.wikipedia.org/wiki/Noncrossing_partition), then, by solving these formulae for the  in terms of the moments, one gets **free cumulants** rather than conventional cumulants treated above. These free cumulants were introduced by Roland Speicher and play a central role in [free probability](https://en.wikipedia.org/wiki/Free_probability) theory.[\[22\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-22)<sup>[\[23\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-Novak-Śniady-23)</sup>  In that theory, rather than considering [independence](https://en.wikipedia.org/wiki/Statistical_independence) of [random variables](https://en.wikipedia.org/wiki/Random_variable), defined in terms of [tensor products of algebras](https://en.wikipedia.org/wiki/Tensor_product_of_algebras) of random variables, one considers instead [free independence](https://en.wikipedia.org/wiki/Free_independence) of random variables, defined in terms of [free products](https://en.wikipedia.org/wiki/Free_product) of algebras.[\[23\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-Novak-Śniady-23)

The ordinary cumulants of degree higher than 2 of the [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution) are zero.  The *free* cumulants of degree higher than 2 of the [Wigner semicircle distribution](https://en.wikipedia.org/wiki/Wigner_semicircle_distribution) are zero.<sup>[\[23\]](https://en.wikipedia.org/wiki/Cumulant#cite_note-Novak-Śniady-23)</sup> This is one respect in which the role of the Wigner distribution in free probability theory is analogous to that of the normal distribution in conventional probability theory.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=26)\]

- [Entropic value at risk](https://en.wikipedia.org/wiki/Entropic_value_at_risk)
- [Cumulant generating function from a multiset](https://en.wikipedia.org/wiki/Multiset#Cumulant_generating_function)
- [Cornish–Fisher expansion](https://en.wikipedia.org/wiki/Cornish–Fisher_expansion)
- [Edgeworth expansion](https://en.wikipedia.org/wiki/Edgeworth_expansion)
- [Polykay](https://en.wikipedia.org/wiki/Polykay)
- [k-statistic](https://en.wikipedia.org/wiki/K-statistic), a minimum-variance [unbiased estimator](https://en.wikipedia.org/wiki/Unbiased_estimator) of a cumulant
- [Ursell function](https://en.wikipedia.org/wiki/Ursell_function)
- [Total position spread](https://en.wikipedia.org/wiki/Total_position_spread) tensor as an application of cumulants to analyse the electronic [wave function](https://en.wikipedia.org/wiki/Wave_function) in [quantum chemistry](https://en.wikipedia.org/wiki/Quantum_chemistry).

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=27)\]

1. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-1) Weisstein, Eric W. "Cumulant". From MathWorld – A Wolfram Web Resource. [http://mathworld.wolfram.com/Cumulant.html](http://mathworld.wolfram.com/Cumulant.html)
2. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-2) Kendall, M. G., Stuart, A. (1969) *The Advanced Theory of Statistics*, Volume 1 (3rd Edition). Griffin, London. (Section 3.12)
3. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-3) Lukacs, E. (1970) *Characteristic Functions* (2nd Edition). Griffin, London. (Page 27)
4. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-4) Aapo Hyvarinen, Juha Karhunen, and Erkki Oja (2001) *Independent Component Analysis*, [John Wiley & Sons](https://en.wikipedia.org/wiki/John_Wiley_&_Sons). (Section 2.7.2)
5. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-5) Lukacs, E. (1970) *Characteristic Functions* (2nd Edition). Griffin, London. (Section 2.4)
6. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-6) Cont, Rama; Tankov, Peter (2004). *Financial Modelling With Jump Processes*. Chapman & Hall/CRC.
7. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-7) Hamedani, G. G.; Volkmer, Hans; Behboodian, J. (2012-03-01). "A note on sub-independent random variables and a class of bivariate mixtures". *Studia Scientiarum Mathematicarum Hungarica*. **49** (1): 19–25. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1556/SScMath.2011.1183](https://doi.org/10.1556%2FSScMath.2011.1183).
8. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-8) Lukacs, E. (1970) Characteristic Functions (2nd Edition), Griffin, London. (Theorem 7.3.5)
9. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-9) Bazant, Martin (February 4, 2005). ["MIT 18.366 | Fall 2006 | Graduate | Random Walks and Diffusion, Lecture 2: Moments, Cumulants, and Scaling"](https://ocw.mit.edu/courses/18-366-random-walks-and-diffusion-fall-2006/resources/lec02/). *MIT OpenCourseWare*. [Archived](https://web.archive.org/web/20221007061116/https://ocw.mit.edu/courses/18-366-random-walks-and-diffusion-fall-2006/resources/lec02/) from the original on 2022-10-07. Retrieved 2023-09-03.
10. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-10) Smith, Peter J. (May 1995). ["A Recursive Formulation of the Old Problem of Obtaining Moments from Cumulants and Vice Versa"](https://www.jstor.org/stable/2684642). *The American Statistician*. **49** (2): 217–218. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/2684642](https://doi.org/10.2307%2F2684642). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2684642](https://www.jstor.org/stable/2684642).
11. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-11) Rota, G.-C.; Shen, J. (2000). ["On the Combinatorics of Cumulants"](https://doi.org/10.1006%2Fjcta.1999.3017). *Journal of Combinatorial Theory, Series A*. **91** (1–2): 283–304. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1006/jcta.1999.3017](https://doi.org/10.1006%2Fjcta.1999.3017).
12. [1](https://en.wikipedia.org/wiki/Cumulant#cite_ref-link.springer.com_12-0) [2](https://en.wikipedia.org/wiki/Cumulant#cite_ref-link.springer.com_12-1) [3](https://en.wikipedia.org/wiki/Cumulant#cite_ref-link.springer.com_12-2) Peccati, Giovanni; Taqqu, Murad S. (2011). ["Wiener Chaos: Moments, Cumulants and Diagrams"](https://link.springer.com/book/10.1007/978-88-470-1679-8). *Bocconi & Springer Series*. **1**. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-88-470-1679-8](https://doi.org/10.1007%2F978-88-470-1679-8). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-88-470-1678-1](https://en.wikipedia.org/wiki/Special:BookSources/978-88-470-1678-1). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2039-1471](https://search.worldcat.org/issn/2039-1471).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: periodical has ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_periodical_has_ISBN))
13. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-13) Brillinger, D.R. (1969). "The Calculation of Cumulants via Conditioning". *Annals of the Institute of Statistical Mathematics*. **21**: 215–218. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bf02532246](https://doi.org/10.1007%2Fbf02532246). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [122673823](https://api.semanticscholar.org/CorpusID:122673823).
14. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-14) Dytso, Alex; Poor, H. Vincent; Shamai Shitz, Shlomo (2023). "Conditional Mean Estimation in Gaussian Noise: A Meta Derivative Identity with Applications". *IEEE Transactions on Information Theory*. **69** (3): 1883–1898. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.2022.3216012](https://doi.org/10.1109%2FTIT.2022.3216012). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [253308274](https://api.semanticscholar.org/CorpusID:253308274).
15. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-15) Dytso, Alex; Cardone, Martina; Zieder, Ian (2023). "Meta Derivative Identity for the Conditional Expectation". *IEEE Transactions on Information Theory*. **69** (7): 4284–4302. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.2023.3249163](https://doi.org/10.1109%2FTIT.2023.3249163). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [257247930](https://api.semanticscholar.org/CorpusID:257247930).
16. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-16) [Hald, A.](https://en.wikipedia.org/wiki/Anders_Hald) (2000) "The early history of the cumulants and the [Gram–Charlier series](https://en.wikipedia.org/wiki/Gram–Charlier_series)" *International Statistical Review*, 68 (2): 137–153. (Reprinted in [Lauritzen, Steffen L.](https://en.wikipedia.org/wiki/Steffen_Lauritzen), ed. (2002). [*Thiele: Pioneer in Statistics*](https://en.wikipedia.org/wiki/Thorvald_N._Thiele). Oxford U. P. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-19-850972-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-19-850972-1).)
17. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-17) [Hald, Anders](https://en.wikipedia.org/wiki/Anders_Hald) (1998). *A History of Mathematical Statistics from 1750 to 1930*. New York: Wiley. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-471-17912-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-471-17912-2).
18. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-18) H. Cramér (1946) Mathematical Methods of Statistics, Princeton University Press, Section 15.10, p. 186.
19. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-19) [Fisher, R.A.](https://en.wikipedia.org/wiki/Ronald_Fisher), [John Wishart, J.](<https://en.wikipedia.org/wiki/John_Wishart_(statistician)>) (1932) [*The derivation of the pattern formulae of two-way partitions from those of simpler patterns*](http://plms.oxfordjournals.org/content/s2-33/1/195.full.pdf+html), Proceedings of the [London Mathematical Society](https://en.wikipedia.org/wiki/London_Mathematical_Society), Series 2, v. 33, pp. 195–208 [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1112/plms/s2-33.1.195](https://doi.org/10.1112%2Fplms%2Fs2-33.1.195)
20. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-20) Neyman, J. (1956): ‘Note on an Article by Sir Ronald Fisher,’ *Journal of the Royal Statistical Society*, Series B (Methodological), 18, pp. 288–94.
21. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-21) Fisher, R. A. (1929). ["Moments and Product Moments of Sampling Distributions"](https://digital.library.adelaide.edu.au/dspace/bitstream/2440/15200/1/74pt2.pdf) (PDF). *Proceedings of the London Mathematical Society*. **30**: 199–238. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1112/plms/s2-30.1.199](https://doi.org/10.1112%2Fplms%2Fs2-30.1.199). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[2440/15200](https://hdl.handle.net/2440%2F15200).
22. [↑](https://en.wikipedia.org/wiki/Cumulant#cite_ref-22) Speicher, Roland (1994). "Multiplicative functions on the lattice of non-crossing partitions and free convolution". *[Mathematische Annalen](https://en.wikipedia.org/wiki/Mathematische_Annalen)*. **298** (4): 611–628. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF01459754](https://doi.org/10.1007%2FBF01459754). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [123022311](https://api.semanticscholar.org/CorpusID:123022311).
23. [1](https://en.wikipedia.org/wiki/Cumulant#cite_ref-Novak-Śniady_23-0) [2](https://en.wikipedia.org/wiki/Cumulant#cite_ref-Novak-Śniady_23-1) [3](https://en.wikipedia.org/wiki/Cumulant#cite_ref-Novak-Śniady_23-2) Novak, Jonathan; Śniady, Piotr (2011). "What Is a Free Cumulant?". *[Notices of the American Mathematical Society](https://en.wikipedia.org/wiki/Notices_of_the_American_Mathematical_Society)*. **58** (2): 300–301. [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0002-9920](https://search.worldcat.org/issn/0002-9920).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Cumulant&action=edit&section=28)\]
