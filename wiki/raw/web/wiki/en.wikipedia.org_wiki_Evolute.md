---
source_url: https://en.wikipedia.org/wiki/Evolute
ingested: 2026-12-28
kind: web-capture
title: "Evolute"
sha256: d5c41058feae6bcc4bc2295ff0a526969fe0d4f2bbfc919c79fcfbdb1ea9ce50
---
# Evolute

In the [differential geometry of curves](https://en.wikipedia.org/wiki/Differential_geometry_of_curves), the **evolute** of a [curve](https://en.wikipedia.org/wiki/Curve) is the [locus](<https://en.wikipedia.org/wiki/Locus_(mathematics)>) of all its [centers of curvature](https://en.wikipedia.org/wiki/Center_of_curvature). That is to say that when the center of curvature of each point on a curve is drawn, the resultant shape will be the evolute of that curve. The evolute of a circle is therefore a single point at its center.<sup>[\[1\]](https://en.wikipedia.org/wiki/Evolute#cite_note-1)</sup>  Equivalently, an evolute is the [envelope](<https://en.wikipedia.org/wiki/Envelope_(mathematics)>) of the [normals](https://en.wikipedia.org/wiki/Perpendicular) to a curve.

The evolute of a curve, a surface, or more generally a [submanifold](https://en.wikipedia.org/wiki/Submanifold), is the [caustic](<https://en.wikipedia.org/wiki/Caustic_(mathematics)>) of the normal map. Let M be a smooth, regular submanifold in **R**<sup>*n*</sup>. For each point p in M and each vector **v**, based at p and normal to M, we associate the point *p* + **v**. This defines a [Lagrangian map](https://en.wikipedia.org/wiki/Lagrangian_map), called the normal map. The caustic of the normal map is the evolute of M.[\[2\]](https://en.wikipedia.org/wiki/Evolute#cite_note-Arnold-2)

Evolutes are closely connected to [involutes](https://en.wikipedia.org/wiki/Involute): A curve is the evolute of any of its involutes.

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=1)\]

[Apollonius](https://en.wikipedia.org/wiki/Apollonius_of_Perga) (c. 200 BC) discussed evolutes in Book V of his *Conics*. However, [Huygens](https://en.wikipedia.org/wiki/Christiaan_Huygens) is sometimes credited with being the first to study them (1673). Huygens formulated his theory of evolutes sometime around 1659 to help solve the problem of finding the [tautochrone curve](https://en.wikipedia.org/wiki/Tautochrone_curve), which in turn helped him construct an isochronous pendulum. This was because the tautochrone curve is a [cycloid](https://en.wikipedia.org/wiki/Cycloid), and the cycloid has the unique property that its evolute is also a cycloid. The theory of evolutes, in fact, allowed Huygens to achieve many results that would later be found using calculus.[\[3\]](https://en.wikipedia.org/wiki/Evolute#cite_note-3)

## Evolute of a parametric curve

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=2)\]

If  is the parametric representation of a [regular curve](https://en.wikipedia.org/wiki/Regular_curve) in the plane with its curvature nowhere 0 and  its curvature radius and  the unit normal pointing to the curvature center, then
describes the  **evolute** of the given curve.

For and one gets and

## Evolute of an implicit curve

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=3)\]

For a curve expressed implicitly in the form , the Evolute can be determined through a system of equations that relates the original curve to its normal lines. At each point on the curve , the direction of the normal vector is given by:

where and . These components describe the direction of the normal vector at each point on the curve.

The Evolute can be obtained by solving the following system (see <sup>[\[4\]](https://en.wikipedia.org/wiki/Evolute#cite_note-PieneEtAl2025-4)</sup> for details):

where and represent the components of the normal vector. Eliminating the variables and from this system yields a single algebraic equation in terms of and , which defines the evolute of the curve.

## Properties of the evolute

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=4)\]

In order to derive properties of a regular curve it is advantageous to use the [arc length](https://en.wikipedia.org/wiki/Arc_length)  of the given curve as  its parameter, because of  and  (see [Frenet–Serret formulas](https://en.wikipedia.org/wiki/Frenet–Serret_formulas)). Hence the tangent vector of the evolute  is:
From this equation one gets the following properties of the evolute:

- At points with  the evolute is *not regular*. That means: at points with maximal or minimal curvature ([vertices](<https://en.wikipedia.org/wiki/Vertex_(curve)>) of the given curve) the evolute has *cusps*. (See the diagrams of the evolutes of the parabola, the ellipse, the cycloid and the nephroid.)
- For any arc of the evolute that does not include a cusp, the length of the arc equals the difference between the radii of curvature at its endpoints. This fact leads to an easy proof of the [Tait–Kneser theorem](https://en.wikipedia.org/wiki/Tait–Kneser_theorem) on nesting of [osculating circles](https://en.wikipedia.org/wiki/Osculating_circle).<sup>[\[5\]](https://en.wikipedia.org/wiki/Evolute#cite_note-5)</sup>
- The normals of the given curve at points of nonzero curvature are tangents to the evolute, and the normals of the curve at points of zero curvature are asymptotes to the evolute. Hence: the evolute is the *envelope of the normals* of the given curve.
- At sections of the curve with  or  the curve is an *involute* of its evolute. (In the diagram: The blue parabola is an involute of the red semicubic parabola, which is actually the evolute of the blue parabola.)

*Proof* of the last property:

Let be  at the section of consideration. An [involute](https://en.wikipedia.org/wiki/Involute) of the evolute can be described as follows:
where  is a fixed string extension (see [Involute of a parameterized curve](https://en.wikipedia.org/wiki/Involute#Involute_of_a_parameterized_curve) ).

With  and  one gets 
That means: For the string extension  the given curve is reproduced.

- *Parallel curves* have the same evolute.

*Proof:* A parallel curve with distance  off the given curve has the parametric representation  and the radius of curvature  (see [parallel curve](https://en.wikipedia.org/wiki/Parallel_curve#Parallel_curve_of_a_parametrically_given_curve)). Hence the evolute of the parallel curve is

### Real algebraic properties and Singularities

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=5)\]

From the perspective of singularity theory, evolutes are envelopes of smooth families of lines and can exhibit typical singularities such as [cusps](<https://en.wikipedia.org/wiki/Cusp_(singularity)>). These singularities correspond to critical points of curvature and degeneracies in the family of normals. Evolutes are classic examples of [caustics](https://en.wikipedia.org/wiki/Caustics) in Lagrangian and [symplectic geometry](https://en.wikipedia.org/wiki/Symplectic_geometry). [Ragni Piene](https://en.wikipedia.org/wiki/Ragni_Piene), Cordian Riener, and Boris Shapiro conducted a detailed study of the evolutes of plane real-algebraic curves, focusing on their real and complex geometric properties and bounds on the possible singularities that can arise.<sup>[\[4\]](https://en.wikipedia.org/wiki/Evolute#cite_note-PieneEtAl2025-4)</sup> They show that for the real setup

- The maximal number of times a real line can intersect the evolute of a real-algebraic curve of degree is at least .
- The maximal number of real cusps (vertices) on such an evolute is at least .
- The maximal number of crunodes (real transverse self-intersections) on the evolute and on its dual curve were also studied, with polynomial lower bounds in terms of .<sup>[\[4\]](https://en.wikipedia.org/wiki/Evolute#cite_note-PieneEtAl2025-4)</sup>

## Examples

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=6)\]

### Evolute of a parabola

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=7)\]

For the parabola with the parametric representation  one gets from the formulae above the equations:
which describes a [semicubic parabola](https://en.wikipedia.org/wiki/Semicubic_parabola)

### Evolute of an ellipse

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=8)\]

For the ellipse with the parametric representation  one gets:<sup>[\[6\]](https://en.wikipedia.org/wiki/Evolute#cite_note-6)</sup>
These are the equations of a non symmetric [astroid](https://en.wikipedia.org/wiki/Astroid). 
Eliminating parameter  leads to the implicit representation

### Evolute of a cycloid

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=9)\]

For the [cycloid](https://en.wikipedia.org/wiki/Cycloid) with the parametric representation  the evolute will be:<sup>[\[7\]](https://en.wikipedia.org/wiki/Evolute#cite_note-7)</sup>
which describes a transposed replica of itself.

### Evolute of log-aesthetic curves

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=10)\]

The evolute of a [log-aesthetic curve](https://en.wikipedia.org/wiki/Cesàro_equation) is another log-aesthetic curve.<sup>[\[8\]](https://en.wikipedia.org/wiki/Evolute#cite_note-8)</sup> One instance of this relation is that the evolute of an [Euler spiral](https://en.wikipedia.org/wiki/Euler_spiral) is a spiral with [Cesàro equation](https://en.wikipedia.org/wiki/Cesàro_equation) .[\[9\]](https://en.wikipedia.org/wiki/Evolute#cite_note-9)

## Evolutes of some curves

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=11)\]

The evolute

- of a [parabola](https://en.wikipedia.org/wiki/Parabola) is a semicubic parabola (see above),
- of an [ellipse](https://en.wikipedia.org/wiki/Ellipse) is a non symmetric astroid (see above),
- of a [line](<https://en.wikipedia.org/wiki/Line_(geometry)>) is an [ideal point](https://en.wikipedia.org/wiki/Ideal_point),
- of a [nephroid](https://en.wikipedia.org/wiki/Nephroid) is a nephroid (half as large, see diagram),
- of an [astroid](https://en.wikipedia.org/wiki/Astroid) is an astroid (twice as large),
- of a [cardioid](https://en.wikipedia.org/wiki/Cardioid) is a cardioid (one third as large),
- of a [circle](https://en.wikipedia.org/wiki/Circle) is its center,
- of a [deltoid](https://en.wikipedia.org/wiki/Deltoid_curve) is a deltoid (three times as large),
- of a [cycloid](https://en.wikipedia.org/wiki/Cycloid) is a congruent cycloid,
- of a [logarithmic spiral](https://en.wikipedia.org/wiki/Logarithmic_spiral) is the same logarithmic spiral,
- of a [tractrix](https://en.wikipedia.org/wiki/Tractrix) is a catenary.

## Radial curve

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=12)\]

A curve with a similar definition is the **radial** of a given curve. For each point on the curve take the vector from the point to the center of curvature and translate it so that it begins at the origin. Then the locus of points at the end of such vectors is called the radial of the curve. The equation for the radial is obtained by removing the x and y terms from the equation of the evolute. This produces

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Evolute&action=edit&section=13)\]

1. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-1) [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Circle Evolute"](https://mathworld.wolfram.com/CircleEvolute.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*.
2. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-Arnold_2-0) [Arnold, V. I.](https://en.wikipedia.org/wiki/Vladimir_Arnold); Varchenko, A. N.; Gusein-Zade, S. M. (1985). *The Classification of Critical Points, Caustics and Wave Fronts: Singularities of Differentiable Maps, Vol 1*. [Birkhäuser](https://en.wikipedia.org/wiki/Birkhäuser). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8176-3187-9](https://en.wikipedia.org/wiki/Special:BookSources/0-8176-3187-9).
3. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-3) [Yoder, Joella G.](https://en.wikipedia.org/wiki/Joella_Yoder) (2004). *Unrolling Time: Christiaan Huygens and the Mathematization of Nature*. [Cambridge University Press](https://en.wikipedia.org/wiki/Cambridge_University_Press).
4. [1](https://en.wikipedia.org/wiki/Evolute#cite_ref-PieneEtAl2025_4-0) [2](https://en.wikipedia.org/wiki/Evolute#cite_ref-PieneEtAl2025_4-1) [3](https://en.wikipedia.org/wiki/Evolute#cite_ref-PieneEtAl2025_4-2) Ragni Piene, Cordian Riener & Boris Shapiro (2025). *Return of the Plane Evolute*, *Annales de l’Institut Fourier*, 75(4):1685–1751. [doi:10.5802/aif.3703](https://doi.org/10.5802/aif.3703)
5. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-5) [Ghys, Étienne](https://en.wikipedia.org/wiki/Étienne_Ghys); [Tabachnikov, Sergei](https://en.wikipedia.org/wiki/Sergei_Tabachnikov); Timorin, Vladlen (2013). "Osculating curves: around the Tait-Kneser theorem". *The Mathematical Intelligencer*. **35** (1): 61–66. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1207.5662](https://arxiv.org/abs/1207.5662). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00283-012-9336-6](https://doi.org/10.1007%2Fs00283-012-9336-6). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [3041992](https://mathscinet.ams.org/mathscinet-getitem?mr=3041992).
6. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-6) R.Courant: *Vorlesungen über Differential- und Integralrechnung.* Band 1, Springer-Verlag, 1955, S. 268.
7. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-7) [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Cycloid Evolute"](https://mathworld.wolfram.com/CycloidEvolute.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*.
8. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-8) Yoshida, N., & Saito, T. (2012). "The Evolutes of Log-Aesthetic Planar Curves and the Drawable Boundaries of the Curve Segments". *Computer-Aided Design and Applications*. **9** (5): 721–731. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3722/cadaps.2012.721-731](https://doi.org/10.3722%2Fcadaps.2012.721-731).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
9. [↑](https://en.wikipedia.org/wiki/Evolute#cite_ref-9) ["Evolute of the Euler spiral"](https://linebender.org/wiki/curves/euler-spiral-evolute/). *Linebender wiki*. 2024-03-11.

- [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Evolute"](https://mathworld.wolfram.com/Evolute.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*.
- Sokolov, D.D. (2001) \[1994\], ["Evolute"](https://www.encyclopediaofmath.org/index.php?title=Evolute), *[Encyclopedia of Mathematics](https://en.wikipedia.org/wiki/Encyclopedia_of_Mathematics)*, EMS Press
- Yates, R. C.: *A Handbook on Curves and Their Properties*, J. W. Edwards (1952), "Evolutes." pp. 86ff
- [Evolute on 2d curves.](http://www.2dcurves.com/derived/curvature.html#evolute)
- Piene, Ragni, Riener, Cordian, Shapiro, Boris. ["Return of the Plane Evolute"](https://doi.org/10.5802/aif.3703), Annales de l’Institut Fourier\*, 75(4), 2025.
