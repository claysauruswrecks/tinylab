---
source_url: https://en.wikipedia.org/wiki/Fermat%27s_spiral
ingested: 2026-12-28
kind: web-capture
title: "Fermat's spiral"
sha256: a46ca62147273d7743c54ee424fea3b39dc1feb10a40dfdd0814c57535b32221
---
# Fermat's spiral

A **Fermat's spiral** or **parabolic spiral** is a [plane curve](https://en.wikipedia.org/wiki/Plane_curve) with the property that the [area](https://en.wikipedia.org/wiki/Area) between any two consecutive full turns around the spiral is constant. As a result, the distance between turns grows in [inverse proportion](https://en.wikipedia.org/wiki/Inverse_proportion) to their distance from the spiral center, contrasting with the [Archimedean spiral](https://en.wikipedia.org/wiki/Archimedean_spiral) (for which this distance is constant) and the [logarithmic spiral](https://en.wikipedia.org/wiki/Logarithmic_spiral) (for which the distance between turns is proportional to the distance from the center). Fermat spirals are named after [Pierre de Fermat](https://en.wikipedia.org/wiki/Pierre_de_Fermat).[\[1\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-Lekkas-1)

Their applications include curvature continuous blending of curves,<sup>[\[1\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-Lekkas-1)</sup> modeling [plant growth](https://en.wikipedia.org/wiki/Phyllotaxis) and the shapes of certain [spiral galaxies](https://en.wikipedia.org/wiki/Spiral_galaxy), and the design of [variable capacitors](https://en.wikipedia.org/wiki/Variable_capacitor), [solar power](https://en.wikipedia.org/wiki/Solar_power) reflector arrays, and [cyclotrons](https://en.wikipedia.org/wiki/Cyclotron).

## Coordinate representation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=1)\]

### Polar

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=2)\]

The representation of the Fermat spiral in [polar coordinates](https://en.wikipedia.org/wiki/Polar_coordinates) (*r*, *φ*) is given by the equation
for *φ* ≥ 0.

The parameter is a scaling factor affecting the size of the spiral but not its shape.

The two choices of sign give the two branches of the spiral, which meet smoothly at the origin. If the same variables were reinterpreted as [Cartesian coordinates](https://en.wikipedia.org/wiki/Cartesian_coordinates), this would be the equation of a [parabola](https://en.wikipedia.org/wiki/Parabola) with horizontal axis, which again has two branches above and below the axis, meeting at the origin.

### Cartesian

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=3)\]

The Fermat spiral with polar equation
can be converted to the [Cartesian coordinates](https://en.wikipedia.org/wiki/Cartesian_coordinates) (*x*, *y*) by using the standard conversion formulas *x* = *r* cos *φ* and *y* = *r* sin *φ*. Using the polar equation for the spiral to eliminate r from these conversions produces [parametric equations](https://en.wikipedia.org/wiki/Parametric_equation) for one branch of the curve:

and the second one

They generate the points of branches of the curve as the parameter φ ranges over the positive real numbers.

For any (*x*, *y*) generated in this way, dividing x by y cancels the *a*√*φ* parts of the parametric equations, leaving the simpler equation *x*/*y* = [cot](https://en.wikipedia.org/wiki/Cotangent) *φ*. From this equation, substituting φ by *φ* = *r*<sup>2</sup>/*a*<sup>2</sup> (a rearranged form of the polar equation for the spiral) and then substituting r by *r* = √*x*<sup>2</sup> + *y*<sup>2</sup> (the conversion from Cartesian to polar) leaves an equation for the Fermat spiral in terms of only x and y:
Because the sign of a is lost when it is squared, this equation covers both branches of the curve.

## Geometric properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=4)\]

### Division of the plane

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=5)\]

A complete Fermat's spiral (both branches) is a smooth curve with no [double points](https://en.wikipedia.org/wiki/Double_point), in contrast with the Archimedean and [hyperbolic spiral](https://en.wikipedia.org/wiki/Hyperbolic_spiral). Like a line or circle or parabola, it divides the plane into two connected regions.

### Polar slope

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=6)\]

From [vector calculus in polar coordinates](https://en.wikipedia.org/wiki/Polar_coordinate_system#Vector_calculus) one gets the formula

for the *polar slope* and its angle α between the tangent of a curve and the corresponding polar circle (see diagram and [Pitch angle of a spiral](https://en.wikipedia.org/wiki/Pitch_angle_of_a_spiral)).

For Fermat's spiral *r* = *a*√*φ* one gets

Hence the slope angle is monotonely decreasing.

### Curvature

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=7)\]

From the [formula](https://en.wikipedia.org/wiki/Curvature#Graph_of_a_function)

for the curvature of a curve with polar equation *r* = *r*(*φ*) and its derivatives

one gets the *curvature* of a Fermat's spiral:

At the origin the curvature is 0. Hence the complete curve has at the origin an [inflection point](https://en.wikipedia.org/wiki/Inflection_point) and the x-axis is its tangent there.

### Area between arcs

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=8)\]

The area of a *sector* of Fermat's spiral between two points (*r*(*φ*<sub>1</sub>), *φ*<sub>1</sub>) and (*r*(*φ*<sub>2</sub>), *φ*<sub>2</sub>) is

After raising both angles by 2*π* one gets

Hence the area A of the region *between* two neighboring arcs is 
A only depends on the *difference* of the two angles, not on the angles themselves.

For the example shown in the diagram, all neighboring stripes have the same area: *A*<sub>1</sub> = *A*<sub>2</sub> = *A*<sub>3</sub>.

This property is used in [electrical engineering](https://en.wikipedia.org/wiki/Electrical_engineering) for the construction of [variable capacitors](https://en.wikipedia.org/wiki/Variable_capacitor).[\[2\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-2)

#### Special case due to Fermat

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=9)\]

In 1636, Fermat wrote a letter <sup>[\[3\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-Fermat-3)</sup> to [Marin Mersenne](https://en.wikipedia.org/wiki/Marin_Mersenne) which contains the following special case:

Let *φ*<sub>1</sub> = 0, *φ*<sub>2</sub> = 2*π*; then the area of the black region (see diagram) is *A*<sub>0</sub> = *a*<sup>2</sup>*π*<sup>2</sup>, which is half of the area of the circle *K*<sub>0</sub> with radius *a*√(2*π*). The regions between neighboring curves (white, blue, yellow) have the same area *A* = **2***a*<sup>2</sup>*π*<sup>2</sup>. Hence:

- The area between two arcs of the spiral after a full turn equals the area of the circle *K*<sub>0</sub>.

### Arc length

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=10)\]

The [length of the arc](https://en.wikipedia.org/wiki/Arc_length) of Fermat's spiral between two points (*r*(*φ*<sub>i</sub>), *φ*<sub>i</sub>) can be calculated [by the integral](https://en.wikipedia.org/wiki/Area#Area_in_calculus):

This integral leads to an [elliptical integral](https://en.wikipedia.org/wiki/Elliptical_integral), which can be solved numerically.

The arc length of the positive branch of the Fermat's spiral from the origin can also be defined by [hypergeometric functions](https://en.wikipedia.org/wiki/Hypergeometric_function) <sub>2</sub>F<sub>1</sub>(*a*, *b*; *c*; *z*) and the [incomplete beta function](https://en.wikipedia.org/wiki/Incomplete_beta_function) B(*z*; *a*, *b*):[\[4\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-4)

### Circle inversion

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=11)\]

The [inversion at the unit circle](https://en.wikipedia.org/wiki/Circle_inversion) has in polar coordinates the simple description (*r*, *φ*) ↦ (1/*r*, *φ*).

- The image of Fermat's spiral *r* = *a*√*φ* under the inversion at the unit circle is a [lituus](<https://en.wikipedia.org/wiki/Lituus_(mathematics)>) spiral with polar equation  When *φ* = 1/*a*<sup>2</sup>, both curves intersect at a fixed point on the unit circle.
- The tangent (x-axis) at the inflection point (origin) of Fermat's spiral is mapped onto itself and is the [asymptotic line](https://en.wikipedia.org/wiki/Asymptotic_line) of the lituus spiral.

## The golden ratio and the golden angle

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=12)\]

In disc [phyllotaxis](https://en.wikipedia.org/wiki/Phyllotaxis), as in the [sunflower](https://en.wikipedia.org/wiki/Sunflower) and daisy, the mesh of spirals occurs in [Fibonacci numbers](https://en.wikipedia.org/wiki/Fibonacci_number) because divergence (angle of succession in a single spiral arrangement) approaches the [golden ratio](https://en.wikipedia.org/wiki/Golden_ratio). The shape of the spirals depends on the growth of the elements generated sequentially. In mature-disc [phyllotaxis](https://en.wikipedia.org/wiki/Phyllotaxis), when all the elements are the same size, the shape of the spirals is that of Fermat spirals—ideally. That is because Fermat's spiral traverses equal [annuli](<https://en.wikipedia.org/wiki/Annulus_(mathematics)>) in equal turns. The full model proposed by H. Vogel in 1979<sup>[\[5\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-5)</sup> is

where θ is the angle, r is the radius or distance from the center, and n is the index number of the floret and c is a constant scaling factor. The angle 137.508° is the [golden angle](https://en.wikipedia.org/wiki/Golden_angle) which is approximated by ratios of [Fibonacci numbers](https://en.wikipedia.org/wiki/Fibonacci_number).[\[6\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-6)

The resulting spiral pattern of [unit disks](https://en.wikipedia.org/wiki/Unit_disk) should be distinguished from the [Doyle spirals](https://en.wikipedia.org/wiki/Doyle_spiral), patterns formed by tangent disks of geometrically increasing radii placed on [logarithmic spirals](https://en.wikipedia.org/wiki/Logarithmic_spiral).

## Solar plants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=13)\]

Fermat's spiral has also been found to be an efficient layout for the mirrors of [concentrated solar power](https://en.wikipedia.org/wiki/Concentrated_solar_power) plants.[\[7\]](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_note-7)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=14)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=15)\]

1. [1](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-Lekkas_1-0) [2](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-Lekkas_1-1) Lekkas, Anastasios M.; Dahl, Andreas R.; Breivik, Morten; Fossen, Thor I. (2013). ["Continuous-Curvature Path Generation Using Fermat's Spiral"](https://web.archive.org/web/20201028173234/https://www.mic-journal.no/PDF/2013/MIC-2013-4-3.pdf) (PDF). *Modeling, Identification and Control*. **34** (4): 183–198. [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1890-1328](https://search.worldcat.org/issn/1890-1328). Archived from [the original](http://www.mic-journal.no/pdf/2013/MIC-2013-4-3.pdf) (PDF) on 2020-10-28.
2. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-2) Wicke, Fritz (2013). *Einführung in die höhere Mathematik*. Springer-Verlag. p. 414. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-662-36804-6](https://en.wikipedia.org/wiki/Special:BookSources/978-3-662-36804-6).
3. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-Fermat_3-0) Tannery, Paul (ed.). ["Lettre de Fermat à Mersenne du 3 juin 1636"](https://gallica.bnf.fr/ark:/12148/bpt6k62145354/f303.vertical). *Œuvres de Fermat*. Vol. 3. p. 277.
4. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-4) [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Fermat's Spiral"](https://mathworld.wolfram.com/FermatsSpiral.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*. Retrieved 2023-02-04.
5. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-5) Vogel, H. (1979). "A better way to construct the sunflower head". *Mathematical Biosciences*. **44** (3–4): 179–189. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0025-5564(79)90080-4](https://doi.org/10.1016%2F0025-5564%2879%2990080-4).
6. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-6) [Prusinkiewicz, Przemyslaw](https://en.wikipedia.org/wiki/Przemyslaw_Prusinkiewicz); [Lindenmayer, Aristid](https://en.wikipedia.org/wiki/Aristid_Lindenmayer) (1990). [*The Algorithmic Beauty of Plants*](https://archive.org/details/algorithmicbeaut0000prus/page/101). Springer-Verlag. pp. [101–107](https://archive.org/details/algorithmicbeaut0000prus/page/101). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-97297-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-97297-8).
7. [↑](https://en.wikipedia.org/wiki/Fermat%27s_spiral#cite_ref-7) Noone, Corey J.; Torrilhon, Manuel; Mitsos, Alexander (December 2011). "Heliostat Field Optimization: A New Computationally Efficient Model and Biomimetic Layout". *Solar Energy*. **86** (2): 792–803. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.solener.2011.12.007](https://doi.org/10.1016%2Fj.solener.2011.12.007).

## Further reading

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=16)\]

- Lawrence, J. Dennis (1972). [*A Catalog of Special Plane Curves*](https://archive.org/details/catalogofspecial00lawr/). Dover Publications. pp. [31](https://archive.org/details/catalogofspecial00lawr/page/31), [186](https://archive.org/details/catalogofspecial00lawr/page/186). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-486-60288-5](https://en.wikipedia.org/wiki/Special:BookSources/0-486-60288-5).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fermat%27s_spiral&action=edit&section=17)\]
