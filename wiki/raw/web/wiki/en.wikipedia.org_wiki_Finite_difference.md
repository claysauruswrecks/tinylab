---
source_url: https://en.wikipedia.org/wiki/Finite_difference
ingested: 2026-12-28
kind: web-capture
title: "Finite difference"
sha256: 3fa57a2bc0fc8a67495e24cfcc105644039470bbf203c7ed664f401f3eebb193
---
# Finite difference


A **finite difference** is a mathematical expression of the form *f*(*x* + *b*) − *f*(*x* + *a*). Finite differences (or the associated [difference quotients](https://en.wikipedia.org/wiki/Difference_quotient)) are often used as approximations of derivatives, such as in [numerical differentiation](https://en.wikipedia.org/wiki/Numerical_differentiation).

The [difference operator](https://en.wikipedia.org/wiki/Difference_operator), commonly denoted  (uppercase [Delta](<https://en.wikipedia.org/wiki/Delta_(letter)>)), is the [operator](<https://en.wikipedia.org/wiki/Operator_(mathematics)>) that maps a function f to the function  defined by
A [difference equation](https://en.wikipedia.org/wiki/Difference_equation) is a [functional equation](https://en.wikipedia.org/wiki/Functional_equation)  that involves the finite difference operator in the same way as a [differential equation](https://en.wikipedia.org/wiki/Differential_equation) involves [derivatives](https://en.wikipedia.org/wiki/Derivative). There are many similarities between difference equations and differential equations. Certain [recurrence relations](https://en.wikipedia.org/wiki/Recurrence_relation#Relationship_to_difference_equations_narrowly_defined) can be written as difference equations by replacing iteration notation with finite differences.

In [numerical analysis](https://en.wikipedia.org/wiki/Numerical_analysis), finite differences are widely used for [approximating derivatives](https://en.wikipedia.org/wiki/Finite_difference#Relation_with_derivatives), and the term "finite difference" is often used as an abbreviation of "finite difference approximation of derivatives".[\[1\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-WilmottHowison1995-1)[\[2\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Olver2013-2)[\[3\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Chaudhry2007-3)

Finite differences were introduced by [Brook Taylor](https://en.wikipedia.org/wiki/Brook_Taylor) in 1715 and have also been studied as abstract self-standing mathematical objects in works by [George Boole](https://en.wikipedia.org/wiki/George_Boole) (1860), [L. M. Milne-Thomson](https://en.wikipedia.org/wiki/L._M._Milne-Thomson) (1933), and [Károly Jordan](https://en.wikipedia.org/wiki/Károly_Jordan?action=edit&redlink=1) (1939). Finite differences trace their origins back to one of [Jost Bürgi](https://en.wikipedia.org/wiki/Jost_Bürgi)'s algorithms (c. 1592) and work by others including [Isaac Newton](https://en.wikipedia.org/wiki/Isaac_Newton). The formal calculus of finite differences can be viewed as an alternative to the [calculus](https://en.wikipedia.org/wiki/Calculus) of [infinitesimals](https://en.wikipedia.org/wiki/Infinitesimal).[\[4\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-4)

## Basic types

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=1)\]

Three basic types are commonly considered: *forward*, *backward*, and *central* finite differences.[\[1\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-WilmottHowison1995-1)[\[2\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Olver2013-2)[\[3\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Chaudhry2007-3)

A **forward difference**, denoted  of a [function](<https://en.wikipedia.org/wiki/Function_(mathematics)>) f is a function defined as

Depending on the application, the spacing h may be variable or constant. When not specified, the default value for h is 1; that is,

A **backward difference** uses the function values at  x  and  *x* − *h*, instead of the values at *x* + *h* and x:

Finally, the **central difference** is given by

## Relation with derivatives

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=2)\]

The approximation of [derivatives](https://en.wikipedia.org/wiki/Derivative) by finite differences plays a central role in [finite difference methods](https://en.wikipedia.org/wiki/Finite_difference_method) for the [numerical](https://en.wikipedia.org/wiki/Numerical_analysis) solution of [differential equations](https://en.wikipedia.org/wiki/Differential_equation), especially [boundary value problems](https://en.wikipedia.org/wiki/Boundary_value_problem).

The [derivative](https://en.wikipedia.org/wiki/Derivative) of a function f at a point x  is defined by the [limit](https://en.wikipedia.org/wiki/Limit_of_a_function)

If h has a fixed (non-zero) value instead of approaching zero, then the right-hand side of the above equation would be written

Hence, the forward difference divided by h approximates the derivative when h is small. The error in this approximation can be derived from [Taylor's theorem](https://en.wikipedia.org/wiki/Taylor's_theorem). Assuming that f is twice differentiable, we have

The same formula holds for the backward difference:

However, the central (also called centered) difference yields a more accurate approximation. If f is three times differentiable,

The main<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> problem with the central difference method, however, is that oscillating functions can yield derivatives equal to zero. If  *f*(*nh*) = 1 for n odd, and *f*(*nh*) = 2  for n even, then *f*′(*nh*) = 0 if it is calculated with the [central difference scheme](https://en.wikipedia.org/wiki/Central_difference_scheme). This is particularly troublesome if the domain of f is discrete. See also [Symmetric derivative](https://en.wikipedia.org/wiki/Symmetric_derivative).

Authors for whom finite differences mean finite difference approximations define the forward/backward/central differences as the quotients given in this section (instead of employing the definitions given in the previous section).[\[1\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-WilmottHowison1995-1)[\[2\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Olver2013-2)[\[3\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Chaudhry2007-3)

## Higher-order differences

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=3)\]

In an analogous way, one can obtain finite difference approximations to higher order derivatives and differential operators. For example, by using  the above central difference formula for *f* ′(*x* + *h*/2) and *f* ′(*x* − *h*/2) and applying a central difference formula for the derivative of *f* ′ at x, we obtain the central difference approximation of the second derivative of   f :

- Second-order central

Similarly we can apply other differencing formulas in a recursive manner.

- Second-order forward
- Second-order backward

More generally, the **n-th order forward, backward, and central** differences are given by, respectively,

- Forward
- Backward
- Central

These equations use [binomial coefficients](https://en.wikipedia.org/wiki/Binomial_coefficient) after the summation sign shown as  Each row of [Pascal's triangle](https://en.wikipedia.org/wiki/Pascal's_triangle) provides the coefficient for each value of   j .

Note that the central difference will, for odd n, have h multiplied by non-integers. This is often a problem because it amounts to changing the interval of discretization. This may be remedied by substituting the average of and

Forward differences applied to a [sequence](https://en.wikipedia.org/wiki/Sequence) are sometimes called the [binomial transform](https://en.wikipedia.org/wiki/Binomial_transform) of the sequence, and have a number of interesting combinatorial properties. Forward differences may be evaluated using the [Nörlund–Rice integral](https://en.wikipedia.org/wiki/Nörlund–Rice_integral). The integral representation for these types of series is interesting, because the integral can often be evaluated using [asymptotic expansion](https://en.wikipedia.org/wiki/Asymptotic_expansion) or [saddle-point](https://en.wikipedia.org/wiki/Saddle-point) techniques; by contrast, the forward difference series can be extremely hard to evaluate numerically, because the binomial coefficients grow rapidly for large n.

The relationship of these higher-order differences with the respective derivatives is straightforward,

Higher-order differences can also be used to construct better approximations. As mentioned above, the first-order difference approximates the first-order derivative up to a term of order h. However, the combination
approximates *f* ′(*x*) up to a term of order *h*<sup>2</sup>. This can be proven by expanding the above expression in [Taylor series](https://en.wikipedia.org/wiki/Taylor_series), or by using the calculus of finite differences, explained below.

If necessary, the finite difference can be centered about any point by mixing forward, backward, and central differences.

Sometimes, the low order derivatives of a function may be analytically known, but high order derivatives are not. In these cases, the high order derivatives can be approximated by finite difference of low order derivatives, which is often more accurate and numerically more stable than finite difference of the function *f* (*x*) itself. This is sometimes called seminumerical differentiation.<sup>[\[5\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-5)</sup> For example, when the first order derivative *f* ′(*x*) is available but the second order derivative *f* ′′(*x*) is not, the latter can be approximated by second-order central difference of *f* ′(*x*):

## Polynomials

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=4)\]

For a given [polynomial](https://en.wikipedia.org/wiki/Polynomial) of degree *n* ≥ 1, expressed in the function *P*(*x*), with real numbers *a* ≠ 0 and *b* and *lower order terms* (if any) marked as l.o.t.:

After *n* pairwise differences, the following result can be achieved, where *h* ≠ 0 is a [real number](https://en.wikipedia.org/wiki/Real_number) marking the arithmetic difference:[\[6\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-6)

Only the coefficient of the highest-order term remains. As this result is constant with respect to *x*, any further pairwise differences will have the value 0.

### Inductive proof

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=5)\]

#### Base case

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=6)\]

Let *Q*(*x*) be a polynomial of degree 1:

This proves it for the base case.

#### Inductive step

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=7)\]

Let *R*(*x*) be a polynomial of degree *m* − 1 where *m* ≥ 2 and the coefficient of the highest-order term be *a* ≠ 0. Assuming the following holds true for all polynomials of degree *m* − 1:

Let *S*(*x*) be a polynomial of degree *m*. With one pairwise difference:

As *ahm* ≠ 0, this results in a polynomial *T*(*x*) of degree *m* − 1, with *ahm* as the coefficient of the highest-order term. Given the assumption above and *m* − 1 pairwise differences (resulting in a total of *m* pairwise differences for *S*(*x*)), it can be found that:

This completes the proof.

### Application

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=8)\]

This identity can be used to find the lowest-degree polynomial that intercepts a number of points (*x*, *y*) where the difference on the *x*-axis from one point to the next is a constant *h* ≠ 0. For example, given the following points:

| *x* | *y* | 
|---|---|
| 1 | 4 | 
| 4 | 109 | 
| 7 | 772 | 
| 10 | 2641 | 
| 13 | 6364 | 

We can use a differences table, where for all cells to the right of the first *y*, the following relation to the cells in the column immediately to the left exists for a cell (*a* + 1, *b* + 1), with the top-leftmost cell being at coordinate (0, 0):

To find the first term, the following table can be used:

| *x* | *y* | Δ *y* | Δ <sup>2</sup>*y* | Δ <sup>3</sup>*y* | 
|---|---|---|---|---|
| 1 | 4 |  |  |  | 
| 4 | 109 | 105 |  |  | 
| 7 | 772 | 663 | 558 |  | 
| 10 | 2641 | 1869 | 1206 | 648 | 
| 13 | 6364 | 3723 | 1854 | 648 | 

This arrives at a constant 648. The arithmetic difference is *h* = 3, as established above. Given the number of pairwise differences needed to reach the constant, it can be surmised this is a polynomial of degree 3. Thus, using the identity above:

Solving for *a*, it can be found to have the value 4. Thus, the first term of the polynomial is 4*x*<sup>3</sup>.

Then, subtracting out the first term, which lowers the polynomial's degree, and finding the finite difference again:

| x | y | Δ *y* | Δ <sup>2</sup>*y* | 
|---|---|---|---|
| 1 | 4 − 4(1) <sup>3</sup> = 4 − 4 = 0 |  |  | 
| 4 | 109 − 4(4) <sup>3</sup> = 109 − 256 = −147 | −147 |  | 
| 7 | 772 − 4(7) <sup>3</sup> = 772 − 1372 = −600 | −453 | −306 | 
| 10 | 2641 − 4(10) <sup>3</sup> = 2641 − 4000 = −1359 | −759 | −306 | 
| 13 | 6364 − 4(13) <sup>3</sup> = 6364 − 8788 = −2424 | −1065 | −306 | 

Here, the constant is achieved after only two pairwise differences, thus the following result:

Solving for *a*, which is −17, the polynomial's second term is −17*x*<sup>2</sup>.

Moving on to the next term, by subtracting out the second term:

| *x* | *y* | Δ *y* | 
|---|---|---|
| 1 | 0 − (−17(1) <sup>2</sup>) = 0 + 17 = 17 |  | 
| 4 | −147 − (−17(4) <sup>2</sup>) = −147 + 272 = 125 | 108 | 
| 7 | −600 − (−17(7) <sup>2</sup>) = −600 + 833 = 233 | 108 | 
| 10 | −1359 − (−17(10) <sup>2</sup>) = −1359 + 1700 = 341 | 108 | 
| 13 | −2424 − (−17(13) <sup>2</sup>) = −2424 + 2873 = 449 | 108 | 

Thus the constant is achieved after only one pairwise difference:

It can be found that *a* = 36 and thus the third term of the polynomial is **36*x***. Subtracting out the third term:

| *x* | *y* | 
|---|---|
| 1 | 17 − 36(1) = 17 − 36 = −19 | 
| 4 | 125 − 36(4) = 125 − 144 = −19 | 
| 7 | 233 − 36(7) = 233 − 252 = −19 | 
| 10 | 341 − 36(10) = 341 − 360 = −19 | 
| 13 | 449 − 36(13) = 449 − 468 = −19 | 

Without any pairwise differences, it is found that the 4th and final term of the polynomial is the constant −19. Thus, the lowest-degree polynomial intercepting all the points in the first table is found:

## Arbitrarily sized kernels

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=9)\]

Using [linear algebra](https://en.wikipedia.org/wiki/Linear_algebra) one can construct finite difference approximations which utilize an arbitrary number of points to the left and a (possibly different) number of points to the right of the evaluation point, for any order derivative. This involves solving a linear system such that the [Taylor expansion](https://en.wikipedia.org/wiki/Taylor_expansion) of the sum of those points around the evaluation point best approximates the Taylor expansion of the desired derivative. Such formulas can be represented graphically on a hexagonal or diamond-shaped grid.<sup>[\[7\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-7)</sup>
This is useful for differentiating a function on a grid, where, as one approaches the edge of the grid, one must sample fewer and fewer points on one side.<sup>[\[8\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-8)</sup>
Finite difference approximations for non-standard (and even non-integer) stencils given an arbitrary stencil and a desired derivative order may be constructed.[\[9\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-9)

### Properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=10)\]

- For all positive k and n
- [Leibniz rule](<https://en.wikipedia.org/wiki/Leibniz_rule_(generalized_product_rule)>):

## In differential equations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=11)\]

An important application of finite differences is in [numerical analysis](https://en.wikipedia.org/wiki/Numerical_analysis), especially in [numerical differential equations](https://en.wikipedia.org/wiki/Numerical_partial_differential_equations), which aim at the numerical solution of [ordinary](https://en.wikipedia.org/wiki/Ordinary_differential_equation) and [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equation). The idea is to replace the derivatives appearing in the differential equation by finite differences that approximate them. The resulting methods are called [finite difference methods](https://en.wikipedia.org/wiki/Finite_difference_method).

Common applications of the finite difference method are in computational science and engineering disciplines, such as [thermal engineering](https://en.wikipedia.org/wiki/Thermal_engineering), [fluid mechanics](https://en.wikipedia.org/wiki/Fluid_mechanics), etc.

## Newton's series

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=12)\]

The **[Newton series](https://en.wikipedia.org/wiki/Newton_polynomial)** consists of the terms of the **Newton forward difference equation**, named after [Isaac Newton](https://en.wikipedia.org/wiki/Isaac_Newton);  in essence, it is  the **Gregory–Newton interpolation formula**<sup>[\[10\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-10)</sup> (named after [Isaac Newton](https://en.wikipedia.org/wiki/Isaac_Newton) and [James Gregory](<https://en.wikipedia.org/wiki/James_Gregory_(mathematician)>)), first published in his *[Principia Mathematica](https://en.wikipedia.org/wiki/Philosophiæ_Naturalis_Principia_Mathematica)* in 1687,[\[11\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-11)<sup>[\[12\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-12)</sup> namely the discrete analog of the continuous Taylor expansion,

which holds for any [polynomial](https://en.wikipedia.org/wiki/Polynomial) function f and for many (but not all)  [analytic functions](https://en.wikipedia.org/wiki/Analytic_function). (It does not hold when f is [exponential type](https://en.wikipedia.org/wiki/Exponential_type) . This is easily seen, as the sine function vanishes at integer multiples of ; the corresponding Newton series is identically zero, as all finite differences are zero in this case. Yet clearly, the sine function is not zero.) Here, the expression
is the [binomial coefficient](https://en.wikipedia.org/wiki/Binomial_coefficient), and
is the "[falling factorial](https://en.wikipedia.org/wiki/Falling_factorial)" or "lower factorial", while  the [empty product](https://en.wikipedia.org/wiki/Empty_product) (*x*)<sub>0</sub> is defined to be 1.  In this particular case, there is an assumption of unit steps for the changes in the values of *x*, *h* = 1 of the generalization below.

Note the formal correspondence of this result to [Taylor's theorem](https://en.wikipedia.org/wiki/Taylor's_theorem).  Historically, this, as well as the [Chu–Vandermonde identity](https://en.wikipedia.org/wiki/Chu–Vandermonde_identity),  
(following from it, and corresponding to the [binomial theorem](https://en.wikipedia.org/wiki/Binomial_theorem)),  are included in the observations that matured to the system of [umbral calculus](https://en.wikipedia.org/wiki/Umbral_calculus).

Newton series expansions can be superior to Taylor series expansions when applied to discrete quantities like quantum spins (see [Holstein–Primakoff transformation](https://en.wikipedia.org/wiki/Holstein–Primakoff_transformation)), [bosonic operator functions](https://en.wikipedia.org/wiki/Normal_order#Bosonic_operator_functions) or discrete counting statistics.[\[13\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-Hucht-13)

To illustrate how one may use Newton's formula in actual practice, consider the first few terms of doubling the [Fibonacci sequence](https://en.wikipedia.org/wiki/Fibonacci_sequence) *f* = 2, 2, 4, ... One can find a [polynomial](https://en.wikipedia.org/wiki/Polynomial) that reproduces these values, by first computing a difference table, and then substituting the differences that correspond to *x*<sub>0</sub> (underlined) into the formula as follows,

For the case of nonuniform steps in the values of x, Newton computes the [divided differences](https://en.wikipedia.org/wiki/Divided_differences),
the series of products,
and the resulting polynomial is the [scalar product](https://en.wikipedia.org/wiki/Scalar_product),[\[14\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-14)

In analysis with [p-adic numbers](https://en.wikipedia.org/wiki/P-adic_number), [Mahler's theorem](https://en.wikipedia.org/wiki/Mahler's_theorem) states that the assumption that f is a polynomial function can be weakened all the way to the assumption that f is merely continuous.

[Carlson's theorem](https://en.wikipedia.org/wiki/Carlson's_theorem) provides necessary and sufficient conditions for a Newton series to be unique, if it exists. However, a Newton series does not, in general, exist.

The Newton series, together with the [Stirling series](https://en.wikipedia.org/wiki/Stirling_series) and the [Selberg series](https://en.wikipedia.org/wiki/Selberg_class), is a special case of the general [difference series](https://en.wikipedia.org/wiki/Difference_series), all of which are defined in terms of suitably scaled forward differences.

In a compressed and slightly more general form and equidistant nodes the formula reads

## Calculus of finite differences

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=13)\]

The forward difference can be considered as an [operator](<https://en.wikipedia.org/wiki/Operator_(mathematics)>), called the [difference operator](https://en.wikipedia.org/wiki/Difference_operator), which maps the function f to Δ<sub>*h*</sub>\[*f*\].[\[15\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-15)<sup>[\[16\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-16)</sup> This operator amounts to  where T<sub>*h*</sub> is the [shift operator](https://en.wikipedia.org/wiki/Shift_operator) with step h, defined by T<sub>*h*</sub>\[*f*\](*x*) = *f*(*x* + *h*),  and I is the [identity operator](https://en.wikipedia.org/wiki/Identity_operator).

The finite difference of higher orders can be defined in recursive manner as Δ*n*

<sub>*h*</sub> ≡ Δ<sub>*h*</sub>(Δ*n* − 1

<sub>*h*</sub>). Another equivalent definition is Δ*n*

<sub>*h*</sub> ≡ \[T<sub>*h*</sub> − I\]<sup>*n*</sup>.

The difference operator Δ<sub>*h*</sub> is a [linear operator](https://en.wikipedia.org/wiki/Linear_operator), as such it satisfies Δ<sub>*h*</sub>\[*α f* + *β g*\](*x*) = *α* Δ<sub>*h*</sub>\[*f*\](*x*) + *β* Δ<sub>*h*</sub>\[*g*\](*x*).

It also satisfies a special [Leibniz rule](<https://en.wikipedia.org/wiki/Leibniz_rule_(generalized_product_rule)>):

Similar Leibniz rules hold for the backward and central differences.

Formally applying the [Taylor series](https://en.wikipedia.org/wiki/Taylor_series) with respect to h, yields the operator equation
where D denotes the conventional, continuous derivative operator, mapping f to its derivative *f*′. The expansion is valid when both sides act on [analytic functions](https://en.wikipedia.org/wiki/Analytic_function), for sufficiently small h; in the special case that the series of derivatives terminates (when the function operated on is a finite [polynomial](https://en.wikipedia.org/wiki/Polynomial)) the expression is exact, for *all* finite stepsizes,  h . Thus  T<sub>*h*</sub> = *e*<sup>*h* D</sup>, and formally inverting the exponential yields 
This formula holds in the sense that both operators give the same result when applied to a polynomial.

Even for analytic functions, the series on the right is not guaranteed to converge; it may be an [asymptotic series](https://en.wikipedia.org/wiki/Asymptotic_series). However, it can be used to obtain more accurate approximations for the derivative. For instance, retaining the first two terms of the series yields the second-order approximation to *f* ′(*x*) mentioned at the end of the section *[§ Higher-order differences](https://en.wikipedia.org/wiki/Finite_difference#Higher-order_differences)*.

The analogous formulas for the backward and central difference operators are

The calculus of finite differences is related to the [umbral calculus](https://en.wikipedia.org/wiki/Umbral_calculus) of combinatorics. This remarkably systematic correspondence is due to the identity of the [commutators](https://en.wikipedia.org/wiki/Commutators) of the umbral quantities to their continuum analogs (*h* → 0 limits),

A large number of formal differential relations of standard calculus involving 
functions *f*(*x*) thus *systematically map to umbral finite-difference analogs* involving *f*( *x* T<sup>−1</sup>

<sub>*h*</sub> ).

For instance, the umbral analog of a monomial x<sup>n</sup> is a generalization of the above falling factorial ([Pochhammer k-symbol](https://en.wikipedia.org/wiki/Pochhammer_k-symbol)),  
 
so that 
hence the above Newton interpolation formula (by matching coefficients in the expansion of an arbitrary function *f*(*x*) in such symbols), and so on.

For example, the umbral sine is

As in the [continuum limit](https://en.wikipedia.org/wiki/Continuum_limit), the [eigenfunction](https://en.wikipedia.org/wiki/Eigenfunction) of Δ<sub>*h*</sub>/*h* also happens to be an exponential,

and hence *Fourier sums of continuum functions are readily, faithfully mapped to umbral Fourier sums*, i.e., involving the same Fourier coefficients multiplying these umbral basis exponentials.<sup>[\[17\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-17)</sup> This umbral exponential thus amounts to the exponential [generating function](https://en.wikipedia.org/wiki/Generating_function) of the [Pochhammer symbols](https://en.wikipedia.org/wiki/Pochhammer_symbol).

Thus, for instance,  the [Dirac delta function](https://en.wikipedia.org/wiki/Dirac_delta_function) maps to its umbral correspondent, the [cardinal sine function](https://en.wikipedia.org/wiki/Sinc_function) 
and so forth.[\[18\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-18)[Difference equations](https://en.wikipedia.org/wiki/Difference_equation) can often be solved with techniques very similar to those for solving [differential equations](https://en.wikipedia.org/wiki/Differential_equation).

The inverse operator of the forward difference operator, so then the umbral integral, is the [indefinite sum](https://en.wikipedia.org/wiki/Indefinite_sum) or antidifference operator.

### Rules for calculus of finite difference operators

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=14)\]

Analogous to [rules for finding the derivative](https://en.wikipedia.org/wiki/Differentiation_rules), we have:

All of the above rules apply equally well to any difference operator as to Δ, including δ and ∇.

## Generalizations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=15)\]

- A **generalized finite difference** is usually defined as  where *μ* = (*μ*<sub>0</sub>, …, *μ<sub>N</sub>*) is its coefficient vector. An **infinite difference** is a further generalization, where the finite sum above is replaced by an [infinite series](<https://en.wikipedia.org/wiki/Series_(mathematics)>). Another way of generalization is making coefficients *μ<sub>k</sub>* depend on point x: *μ<sub>k</sub>* = *μ<sub>k</sub>*(*x*), thus considering **weighted finite difference**. Also one may make the step h depend on point x: *h* = *h*(*x*). Such generalizations are useful for constructing different [modulus of continuity](https://en.wikipedia.org/wiki/Modulus_of_continuity).
- The generalized difference can be seen as the polynomial rings *R*\[*T<sub>h</sub>*\]. It leads to difference algebras.
- Difference operator generalizes to [Möbius inversion](https://en.wikipedia.org/wiki/Möbius_inversion) over a [partially ordered set](https://en.wikipedia.org/wiki/Partially_ordered_set).
- As a convolution operator: Via the formalism of [incidence algebras](https://en.wikipedia.org/wiki/Incidence_algebra), difference operators and other Möbius inversion can be represented by [convolution](https://en.wikipedia.org/wiki/Convolution) with a function on the poset, called the [Möbius function](<https://en.wikipedia.org/wiki/Möbius_function_(combinatorics)>) μ; for the difference operator, μ is the sequence (1, −1, 0, 0, 0, …).

## Multivariate finite differences

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=16)\]

Finite differences can be considered in more than one variable. They are analogous to [partial derivatives](https://en.wikipedia.org/wiki/Partial_derivative) in several variables.

Some partial derivative approximations are:

Alternatively, for applications in which the computation of f  is the most costly step, and both first and second derivatives must be computed, a more efficient formula for the last case is
since the only values to compute that are not already needed for the previous four equations are *f*(*x* + *h*, *y* + *k*)   and *f*(*x* − *h*, *y* − *k*).

For functions with  variables , evaluating the full -th order derivative tensor via finite difference requires  calls of the function  (where we have used the [Big O notation](https://en.wikipedia.org/wiki/Big_O_notation) to denote the asymptotic scaling behavior), or  calls of the -th order derivative of the function  (where ). However, for many classes of functions, the -th order derivative tensor is sparse, or its off-diagonal blocks may have low rank. In these cases, algorithms may exist that can numerically estimate the -th order derivative tensor using less than  calls of the -th order derivative, for example when  and ; in the latter case it is possible to estimate the [Hessian matrix](https://en.wikipedia.org/wiki/Hessian_matrix) using only  [gradients](https://en.wikipedia.org/wiki/Gradient), instead of  gradients as would be required by the conventional finite difference algorithm.[\[23\]](https://en.wikipedia.org/wiki/Finite_difference#cite_note-23)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=17)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=18)\]

1. [1](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-WilmottHowison1995_1-0) [2](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-WilmottHowison1995_1-1) [3](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-WilmottHowison1995_1-2) Paul Wilmott; Sam Howison; Jeff Dewynne (1995). [*The Mathematics of Financial Derivatives: A Student Introduction*](https://archive.org/details/mathematicsoffin00wilm/page/137). Cambridge University Press. p. [137](https://archive.org/details/mathematicsoffin00wilm/page/137). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-49789-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-49789-3).
2. [1](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Olver2013_2-0) [2](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Olver2013_2-1) [3](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Olver2013_2-2) [Peter Olver](https://en.wikipedia.org/wiki/Peter_J._Olver) (2013). *Introduction to Partial Differential Equations*. Springer Science & Business Media. p. 182. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-319-02099-0](https://en.wikipedia.org/wiki/Special:BookSources/978-3-319-02099-0).
3. [1](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Chaudhry2007_3-0) [2](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Chaudhry2007_3-1) [3](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Chaudhry2007_3-2) M Hanif Chaudhry (2007). *Open-Channel Flow*. Springer. p. 369. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-68648-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-68648-6).
4. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-4) Jordán, op. cit., p. 1 and Milne-Thomson, p. xxi. Milne-Thomson,  Louis Melville (2000): *The Calculus of Finite Differences* (Chelsea Pub Co, 2000) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0821821077](https://en.wikipedia.org/wiki/Special:BookSources/978-0821821077)
5. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-5) Wang, Bo; Luo, Shaohang; Wang, Zikuan; Liu, Wenjian (2025). "O1NumHess: A fast and accurate seminumerical Hessian algorithm using only *O* (1) gradients". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2508.07544](https://arxiv.org/abs/2508.07544) \[[physics.chem-ph](https://arxiv.org/archive/physics.chem-ph)\].
6. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-6) ["Finite differences of polynomials"](https://divisbyzero.com/2018/02/13/finite-differences-of-polynomials/). *divisbyzero.com*. February 13, 2018.
7. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-7) Fraser, Duncan C. (January 1, 1909). ["On the Graphic Delineation of Interpolation Formulæ"](https://archive.org/stream/journal43instuoft#page/236/mode/2up). *Journal of the Institute of Actuaries*. **43** (2): 235–241. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1017/S002026810002494X](https://doi.org/10.1017%2FS002026810002494X). Retrieved April 17, 2017.
8. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-8) [notes](https://commons.wikimedia.org/wiki/File:FDnotes.djvu)
9. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-9) [Finite Difference Coefficients Calculator](http://web.media.mit.edu/~crtaylor/calculator.html)
10. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-10) [Burkard Polster](https://en.wikipedia.org/wiki/Burkard_Polster)/Mathologer (2021). [" Why don't they teach Newton's calculus of 'What comes next?' " on YouTube](https://www.youtube.com/watch?v=4AuV93LOPcE&t=964s)
11. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-11) Newton, Isaac, (1687).  [*Principia*, Book III, Lemma V, Case 1](https://archive.org/details/bub_gb_KaAIAAAAIAAJ/page/n459)
12. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-12) Iaroslav V. Blagouchine (2018). ["Three notes on Ser's and Hasse's representations for the zeta-functions"](http://math.colgate.edu/~integers/sjs3/sjs3.pdf) (PDF). *Integers (Electronic Journal of Combinatorial Number Theory)*. **18A**: 1–45. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1606.02044](https://arxiv.org/abs/1606.02044). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.5281/zenodo.10581385](https://doi.org/10.5281%2Fzenodo.10581385).
13. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-Hucht_13-0) König, Jürgen; Hucht, Fred (2021). ["Newton series expansion of bosonic operator functions"](https://doi.org/10.21468%2FSciPostPhys.10.1.007). *SciPost Physics*. **10** (1): 007. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2008.11139](https://arxiv.org/abs/2008.11139). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2021ScPP...10....7K](https://scixplorer.org/abs/2021ScPP...10....7K). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.21468/SciPostPhys.10.1.007](https://doi.org/10.21468%2FSciPostPhys.10.1.007). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [221293056](https://api.semanticscholar.org/CorpusID:221293056).
14. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-14) [Richtmeyer, D.](https://en.wikipedia.org/wiki/Robert_D._Richtmyer) and  Morton, K.W., (1967). *Difference Methods for Initial Value Problems*, 2nd ed., Wiley, New York.
15. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-15) [Boole, George](https://en.wikipedia.org/wiki/George_Boole) (1872). [*A Treatise on the Calculus of Finite Differences*](https://archive.org/details/cu31924031240934) (2nd ed.). Macmillan and Company – via [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive). Also, a Dover reprint edition, 1960.
16. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-16) Jordan, Charles (1965) \[1939\]. [*Calculus of Finite Differences*](https://books.google.com/books?id=3RfZOsDAyQsC&pg=PA1). Chelsea Publishing. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8284-0033-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8284-0033-6) – via Google books.
17. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-17) [Zachos, C.](https://en.wikipedia.org/wiki/Cosmas_Zachos) (2008). "Umbral deformations on discrete space-time". *International Journal of Modern Physics A*. **23** (13): 200–214. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0710.2306](https://arxiv.org/abs/0710.2306). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008IJMPA..23.2005Z](https://scixplorer.org/abs/2008IJMPA..23.2005Z). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1142/S0217751X08040548](https://doi.org/10.1142%2FS0217751X08040548). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16797959](https://api.semanticscholar.org/CorpusID:16797959).
18. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-18) Curtright, T. L.; Zachos, C. K. (2013). ["Umbral Vade Mecum"](https://doi.org/10.3389%2Ffphy.2013.00015). *Frontiers in Physics*. **1**: 15. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1304.0429](https://arxiv.org/abs/1304.0429). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2013FrP.....1...15C](https://scixplorer.org/abs/2013FrP.....1...15C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3389/fphy.2013.00015](https://doi.org/10.3389%2Ffphy.2013.00015). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14106142](https://api.semanticscholar.org/CorpusID:14106142).
19. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-19) Levy, H.; Lessman, F. (1992). *Finite Difference Equations*. Dover. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-486-67260-3](https://en.wikipedia.org/wiki/Special:BookSources/0-486-67260-3).
20. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-20) Ames, W.F. (1977). *Numerical Methods for Partial Differential Equations*. New York, NY: Academic Press. Section 1.6. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-12-056760-1](https://en.wikipedia.org/wiki/Special:BookSources/0-12-056760-1).
21. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-21) [Hildebrand, F.B.](https://en.wikipedia.org/wiki/Francis_B._Hildebrand) (1968). *Finite-Difference Equations and Simulations*. Englewood Cliffs, NJ: Prentice-Hall. Section 2.2.
22. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-22) Flajolet, Philippe; [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1995). ["Mellin transforms and asymptotics: Finite differences and Rice's integrals"](http://algo.inria.fr/flajolet/Publications/FlSe95.pdf) (PDF). *Theoretical Computer Science*. **144** (1–2): 101–124. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0304-3975(94)00281-M](https://doi.org/10.1016%2F0304-3975%2894%2900281-M).
23. [↑](https://en.wikipedia.org/wiki/Finite_difference#cite_ref-23) Wang, Bo; Luo, Shaohang; Wang, Zikuan; Liu, Wenjian (2025). "O1NumHess: A fast and accurate seminumerical Hessian algorithm using only O(1) gradients". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2508.07544](https://arxiv.org/abs/2508.07544) \[[physics.chem-ph](https://arxiv.org/archive/physics.chem-ph)\].

- Richardson, C. H. (1954): *An Introduction to the Calculus of Finite Differences* (Van Nostrand (1954) [online copy](http://babel.hathitrust.org/cgi/pt?id=mdp.39015000982945;view=1up;seq=5)
- Mickens, R. E. (1991): *Difference Equations: Theory and Applications* (Chapman and Hall/CRC) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0442001360](https://en.wikipedia.org/wiki/Special:BookSources/978-0442001360)

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Finite_difference&action=edit&section=19)\]
