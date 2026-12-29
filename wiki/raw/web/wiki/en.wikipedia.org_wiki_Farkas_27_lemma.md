---
source_url: https://en.wikipedia.org/wiki/Farkas%27_lemma
ingested: 2026-12-28
kind: web-capture
title: "Farkas' lemma"
sha256: d92124f78e22fa978b4e43d4071ec4ab43f2dacebc0740541a526057578ee971
---
# Farkas' lemma

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), **Farkas' lemma** is a solvability [theorem](https://en.wikipedia.org/wiki/Theorem) for a [finite](https://en.wikipedia.org/wiki/Finite_set) [system](https://en.wikipedia.org/wiki/System_of_inequalities) of [linear inequalities](https://en.wikipedia.org/wiki/Linear_inequalities). It was originally proven by the Hungarian mathematician [Gyula Farkas](<https://en.wikipedia.org/wiki/Gyula_Farkas_(natural_scientist)>).<sup>[\[1\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-Farkas1902-1)</sup>
Farkas' [lemma](<https://en.wikipedia.org/wiki/Lemma_(mathematics)>) is the key result underpinning the [linear programming](https://en.wikipedia.org/wiki/Linear_programming) duality and has played a central role in the development of [mathematical optimization](https://en.wikipedia.org/wiki/Mathematical_optimization) (alternatively, [mathematical programming](https://en.wikipedia.org/wiki/Mathematical_programming)).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> Remarkably, in the area of the foundations of quantum theory, the lemma also underlies the complete set of [Bell inequalities](https://en.wikipedia.org/wiki/Bell's_theorem) in the form of necessary and sufficient conditions for the existence of a [local hidden-variable theory](https://en.wikipedia.org/wiki/Local_hidden-variable_theory), given data from any specific set of measurements.[\[2\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-Garg1984-2)

Generalizations of the Farkas' lemma are about the solvability theorem for convex inequalities,<sup>[\[3\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-Jeyakumar2014-3)</sup> i.e., infinite system of linear inequalities. Farkas' lemma belongs to a class of statements called "theorems of the alternative": a theorem stating that exactly one of two systems has a solution.[\[4\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-:0-4)

## Statement of the lemma

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=1)\]

There are a number of slightly different (but equivalent) formulations of the lemma in the literature. The one given here is due to Gale, Kuhn and Tucker (1951).[\[5\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-5)

**Farkas' lemma**— Let   and  Then exactly one of the following two assertions is true:

1. There exists an such that and
2. There exists a such that and

Here, the notation  means that all components of the [vector](https://en.wikipedia.org/wiki/Euclidean_vector)  are [nonnegative](https://en.wikipedia.org/wiki/Nonnegative).

## Example

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=2)\]

Let *m*, *n* = 2,  and  The lemma says that exactly one of the following two statements must be true (depending on *b*<sub>1</sub> and *b*<sub>2</sub>):

1. There exist *x*<sub>1</sub> ≥ 0, *x*<sub>2</sub> ≥ 0 such that 6*x*<sub>1</sub> + 4*x*<sub>2</sub> = *b*<sub>1</sub> and 3*x*<sub>1</sub> = *b*<sub>2</sub>,  or
2. There exist *y*<sub>1</sub>, *y*<sub>2</sub> such that 6*y*<sub>1</sub> + 3*y*<sub>2</sub> ≥ 0, 4*y*<sub>1</sub> ≥ 0, and *b*<sub>1</sub> *y*<sub>1</sub> + *b*<sub>2</sub> *y*<sub>2</sub> \< 0.

Here is a proof of the lemma in this special case:

- If *b*<sub>2</sub> ≥ 0 and *b*<sub>1</sub> − 2*b*<sub>2</sub> ≥ 0, then option 1 is true, since the solution of the linear equations is  and   Option 2 is false, since  so if the right-hand side is positive, the left-hand side must be positive too.
- Otherwise, option 1 is false, since the unique solution of the linear equations is not weakly positive. But in this case, option 2 is true:   
  - If *b*<sub>2</sub> \< 0, then we can take e.g. *y*<sub>1</sub> = 0 and *y*<sub>2</sub> = 1.
  - If *b*<sub>1</sub> − 2*b*<sub>2</sub> \< 0, then, for some number *B* > 0, *b*<sub>1</sub> = 2*b*<sub>2</sub> − *B*, so:  Thus we can take, for example, *y*<sub>1</sub> = 1, *y*<sub>2</sub> = −2.

## Geometric interpretation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=3)\]

Consider the [closed](https://en.wikipedia.org/wiki/Closed_set) [convex cone](https://en.wikipedia.org/wiki/Convex_cone)  spanned by the columns of **A**; that is,

Observe that  is the set of the vectors **b** for which the first assertion in the statement of Farkas' lemma holds. On the other hand, the vector **y** in the second assertion is orthogonal to a [hyperplane](https://en.wikipedia.org/wiki/Hyperplane) that separates **b** and  The lemma follows from the observation that **b** belongs to  [if and only if](https://en.wikipedia.org/wiki/If_and_only_if) there is no hyperplane that separates it from

More precisely, let  denote the columns of **A**. In terms of these vectors, Farkas' lemma states that exactly one of the following two statements is true:

1. There exist non-negative coefficients such that
2. There exists a vector such that for and

The sums  with nonnegative coefficients  form the cone spanned by the columns of **A**. Therefore, the first statement tells that **b** belongs to

The second statement tells that there exists a vector **y** such that the angle of **y** with the vectors **a**<sub>i</sub> is at most 90°, while the angle of **y** with the vector **b** is more than 90°. The hyperplane normal to this vector has the vectors **a**<sub>i</sub> on one side and the vector **b** on the other side. Hence, this hyperplane separates the cone spanned by  from the vector **b**.

For example, let *n*, *m* = 2, *a*<sub>1</sub> = (1, 0)<sup>T</sup>, and *a*<sub>2</sub> = (1, 1)<sup>T</sup>. The convex cone spanned by *a*<sub>1</sub> and *a*<sub>2</sub> can be seen as a wedge-shaped slice of the first quadrant in the xy plane. Now, suppose *b* = (0, 1). Certainly, b is not in the convex cone *a*<sub>1</sub>*x*<sub>1</sub> + *a*<sub>2</sub>*x*<sub>2</sub>. Hence, there must be a separating hyperplane. Let *y* = (1, −1)<sup>T</sup>. We can see that *a*<sub>1</sub> · *y* = 1, *a*<sub>2</sub> · *y* = 0, and *b* · *y* = −1. Hence, the hyperplane with normal y indeed separates the convex cone *a*<sub>1</sub>*x*<sub>1</sub> + *a*<sub>2</sub>*x*<sub>2</sub> from b.

## Logic interpretation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=4)\]

A particularly suggestive and easy-to-remember version is the following: if a set of linear inequalities has no solution, then a contradiction can be produced from it by [linear combination](https://en.wikipedia.org/wiki/Linear_combination) with nonnegative coefficients.  In formulas: if  is unsolvable then    has a solution.<sup>[\[6\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-6)</sup> Note that  is a combination of the left-hand sides,  a combination of the right-hand side of the inequalities.  Since the positive combination produces a zero vector on the left and a −1 on the right, the contradiction is apparent.

Thus, Farkas' lemma can be viewed as a theorem of [logical completeness](<https://en.wikipedia.org/wiki/Completeness_(logic)>):  is a set of "axioms", the linear combinations are the "derivation rules", and the lemma says that, if the set of axioms is inconsistent, then it can be refuted using the derivation rules.[\[7\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-gm06-7)<sup>: 92–94</sup> 

## Implications in complexity theory

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=5)\]

Farkas' lemma implies that the [decision problem](https://en.wikipedia.org/wiki/Decision_problem) "Given a [system of linear equations](https://en.wikipedia.org/wiki/System_of_linear_equations), does it have a non-negative solution?" is in the intersection of [NP](<https://en.wikipedia.org/wiki/NP_(complexity)>) and [co-NP](https://en.wikipedia.org/wiki/Co-NP). This is because, according to the lemma, both a "yes" answer and a "no" answer have a proof that can be verified in polynomial time. The problems in the intersection  are also called *well-characterized problems*. It is a long-standing open question whether  is equal to [P](<https://en.wikipedia.org/wiki/P_(complexity)>). In particular, the question of whether a system of linear equations has a non-negative solution was not known to be in P, until it was proved using the [ellipsoid method](https://en.wikipedia.org/wiki/Ellipsoid_method).[\[8\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-:1-8)<sup>: 25</sup> 

## Variants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=6)\]

The Farkas Lemma has several variants with different sign constraints (the first one is the original version):[\[7\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-gm06-7)<sup>: 92</sup> 

- Either has a solution or has a solution with
- Either has a solution or has a solution with
- Either has a solution or has a solution with .
- Either has a solution or has a solution with

The latter variant is mentioned for completeness; it is not actually a "Farkas lemma" since it contains only equalities. Its proof is an [exercise in linear algebra](https://en.wikipedia.org/wiki/Fredholm_alternative).

There are also Farkas-like lemmas for [integer](https://en.wikipedia.org/wiki/Integer) programs.[\[8\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-:1-8)<sup>: 12--14</sup>  For systems of equations, the lemma is simple:

- Assume that **A** and **b** have rational coefficients. Then either  has an *integral* solution  or there exists such that  is integral and  is not integral.

For system of inequalities, the lemma is much more complicated. It is based on the following two *rules of inference*:

1. Given inequalities and coefficients , infer the inequality .
2. Given an inequality , infer the inequality .

The lemma says that:

- Assume that **A** and **b** have rational coefficients. Then either  has an *integral* solution , or it is possible to infer from  using finitely many applications of inference rules 1,2 the inequality .

The variants are summarized in the table below.

| System | Constraints on x |  | Alternative system | Constraints on y | 
|---|---|---|---|---|
|  |  |  | , |  | 
|  |  |  | , | , | 
|  |  |  | , | , | 
|  |  |  | , |  | 
|  |  |  | integral, not integral |  | 
|  |  |  | can be inferred from |  | 

## Generalizations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=7)\]

**Generalized Farkas' lemma**— Let    is a closed convex cone in  and the [dual cone](https://en.wikipedia.org/wiki/Dual_cone) of  is  If convex cone  is closed, then exactly one of the following two statements is true:

1. There exists an such that and
2. There exists a such that and

Generalized Farkas' lemma can be interpreted geometrically as follows: either a vector is in a given closed [convex cone](<https://en.wikipedia.org/wiki/Cone_(linear_algebra)>), or there exists a [hyperplane](https://en.wikipedia.org/wiki/Hyperplane) separating the vector from the cone; there are no other possibilities. The closedness condition is necessary, see **Separation theorem I** in [Hyperplane separation theorem](https://en.wikipedia.org/wiki/Hyperplane_separation_theorem). For original Farkas' lemma,  is the nonnegative orthant  hence the closedness condition holds automatically. Indeed, for polyhedral convex cone, i.e., there  exists a   such that  the closedness condition holds automatically. In [convex optimization](https://en.wikipedia.org/wiki/Convex_optimization), various kinds of constraint qualification, e.g. [Slater's condition](https://en.wikipedia.org/wiki/Slater's_condition), are responsible for closedness of the underlying convex cone

By setting and in generalized Farkas' lemma, we obtain the following corollary about the solvability for a finite system of linear equalities:

**Corollary ([Fredholm alternative](https://en.wikipedia.org/wiki/Fredholm_alternative))**— Let  and  Then exactly one of the following two statements is true:

1. There exists an such that
2. There exists a such that and

## Further implications

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=8)\]

Farkas' lemma can be varied to many further theorems of alternative by simple modifications,<sup>[\[4\]](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_note-:0-4)</sup> such as [Gordan's theorem](https://en.wikipedia.org/wiki/Gordan's_theorem): Either  has a solution **x**, or  has a nonzero solution **y** with **y** ≥ 0.

Common applications of Farkas' lemma include proving the [strong duality theorem associated with linear programming](https://en.wikipedia.org/wiki/Dual_linear_program) and the [Karush–Kuhn–Tucker conditions](https://en.wikipedia.org/wiki/Karush–Kuhn–Tucker_conditions). An extension of Farkas' lemma can be used to analyze the strong duality conditions for and construct the dual of a [semidefinite program](https://en.wikipedia.org/wiki/Semidefinite_programming). It is sufficient to prove the existence of the Karush–Kuhn–Tucker conditions using the [Fredholm alternative](https://en.wikipedia.org/wiki/Fredholm_alternative) but for the condition to be necessary, one must apply von Neumann's [minimax theorem](https://en.wikipedia.org/wiki/Minimax_theorem) to show the equations derived by Cauchy are not violated.

This is used for [Dill's](https://en.wikipedia.org/wiki/David_L._Dill) Reluplex method for verifying deep neural networks.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=9)\]

- [Dual linear program](https://en.wikipedia.org/wiki/Dual_linear_program)
- [Fourier–Motzkin elimination](https://en.wikipedia.org/wiki/Fourier–Motzkin_elimination) – can be used to prove Farkas' lemma.

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=10)\]

1. [↑](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-Farkas1902_1-0) [Farkas, Julius (Gyula)](<https://en.wikipedia.org/wiki/Gyula_Farkas_(natural_scientist)>) (1902), ["Theorie der Einfachen Ungleichungen"](http://gdz.sub.uni-goettingen.de/en/dms/load/img/?PPN=PPN243919689_0124&DMDID=dmdlog4), *[Journal für die reine und angewandte Mathematik](https://en.wikipedia.org/wiki/Journal_für_die_reine_und_angewandte_Mathematik)*, **1902** (124): 1–27, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1515/crll.1902.124.1](https://doi.org/10.1515%2Fcrll.1902.124.1), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [115770124](https://api.semanticscholar.org/CorpusID:115770124)
2. [↑](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-Garg1984_2-0) [Garg, Anupam](https://en.wikipedia.org/wiki/Anupam_Garg); [Mermin, N. D.](https://en.wikipedia.org/wiki/N._David_Mermin) (1984), ["Farkas's Lemma and the Nature of Reality: Statistical Implications of Quantum Correlations"](https://link.springer.com/article/10.1007%2FBF00741645), *Foundations of Physics*, **14**: 1–39, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF00741645](https://doi.org/10.1007%2FBF00741645), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [123622613](https://api.semanticscholar.org/CorpusID:123622613)
3. [↑](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-Jeyakumar2014_3-0) [Dinh, N.](https://en.wikipedia.org/wiki/N._Dinh?action=edit&redlink=1); [Jeyakumar, V.](https://en.wikipedia.org/wiki/V._Jeyakumar?action=edit&redlink=1) (2014), "Farkas' lemma three decades of generalizations for mathematical optimization", *TOP*, **22** (1): 1–22, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s11750-014-0319-y](https://doi.org/10.1007%2Fs11750-014-0319-y), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119858980](https://api.semanticscholar.org/CorpusID:119858980)
4. [1](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-:0_4-0) [2](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-:0_4-1) Border, KC (2013). ["Alternative Linear Inequalities"](https://healy.econ.ohio-state.edu/kcb/Notes/Alternative.pdf) (PDF). Retrieved 2021-11-29.
5. [↑](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-5) [Gale, David](https://en.wikipedia.org/wiki/David_Gale); [Kuhn, Harold](https://en.wikipedia.org/wiki/Harold_Kuhn); [Tucker, Albert W.](https://en.wikipedia.org/wiki/Albert_W._Tucker) (1951), ["Linear Programming and the Theory of Games - Chapter XII"](http://cowles.econ.yale.edu/P/cm/m13/m13-19.pdf) (PDF), in Koopmans (ed.), *Activity Analysis of Production and Allocation*, Wiley.  See Lemma 1 on page 318.
6. [↑](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-6) Boyd, Stephen P.; Vandenberghe, Lieven (2004), ["Section 5.8.3"](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf#page=275) (pdf), *Convex Optimization*, Cambridge University Press, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-83378-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-83378-3), retrieved October 15, 2011.
7. [1](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-gm06_7-0) [2](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-gm06_7-1) Gärtner, Bernd; [Matoušek, Jiří](<https://en.wikipedia.org/wiki/Jiří_Matoušek_(mathematician)>) (2006). *Understanding and Using Linear Programming*. Berlin: Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-30697-8](https://en.wikipedia.org/wiki/Special:BookSources/3-540-30697-8). Pages 81–104.
8. [1](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-:1_8-0) [2](https://en.wikipedia.org/wiki/Farkas%27_lemma#cite_ref-:1_8-1) [Grötschel, Martin](https://en.wikipedia.org/wiki/Martin_Grötschel); [Lovász, László](https://en.wikipedia.org/wiki/László_Lovász); [Schrijver, Alexander](https://en.wikipedia.org/wiki/Alexander_Schrijver) (1993), [*Geometric algorithms and combinatorial optimization*](https://books.google.com/books?id=hWvmCAAAQBAJ&pg=PA281), Algorithms and Combinatorics, vol. 2 (2nd ed.), Springer-Verlag, Berlin, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-642-78240-4](https://doi.org/10.1007%2F978-3-642-78240-4), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-642-78242-8](https://en.wikipedia.org/wiki/Special:BookSources/978-3-642-78242-8), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1261419](https://mathscinet.ams.org/mathscinet-getitem?mr=1261419)

## Further reading

\[
[edit](https://en.wikipedia.org/w/index.php?title=Farkas%27_lemma&action=edit&section=11)\]

- Goldman, A. J.; Tucker, A. W. (1956). ["Polyhedral Convex Cones"](https://books.google.com/books?id=zfaUBDY33XkC&pg=PA19). In Kuhn, H. W.; Tucker, A. W. (eds.). *Linear Inequalities and Related Systems*. Princeton: Princeton University Press. pp. 19–40. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0691079994](https://en.wikipedia.org/wiki/Special:BookSources/0691079994). `{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
: ISBN / Date incompatibility ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#invalid_isbn_date))
- [Rockafellar, R. T.](https://en.wikipedia.org/wiki/R._T._Rockafellar) (1979). *Convex Analysis*. Princeton University Press. p. 200.
- [Kutateladze S.S.](https://en.wikipedia.org/wiki/Semen_Samsonovich_Kutateladze) [The Farkas lemma revisited.](https://link.springer.com/article/10.1007/s11202-010-0010-y) *Siberian Mathematical Journal*, 2010, Vol. 51, No. 1, 78–87.
