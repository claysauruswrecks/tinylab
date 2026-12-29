---
source_url: https://en.wikipedia.org/wiki/Hopf_fibration
ingested: 2026-12-28
kind: web-capture
title: "Hopf fibration"
sha256: 70e74699d89c97829ad55e88f71c5832fe24ddf8f07ac9eec5714b336ebccb2f
---
# Hopf fibration

In [differential topology](https://en.wikipedia.org/wiki/Differential_topology), the **Hopf fibration** (also known as the **Hopf bundle** or **Hopf map**) describes a [3-sphere](https://en.wikipedia.org/wiki/3-sphere) (a [hypersphere](https://en.wikipedia.org/wiki/Hypersphere) in [four-dimensional space](https://en.wikipedia.org/wiki/Four-dimensional_space)) in terms of [circles](https://en.wikipedia.org/wiki/Circles) and an ordinary [sphere](https://en.wikipedia.org/wiki/Sphere). Discovered by [Heinz Hopf](https://en.wikipedia.org/wiki/Heinz_Hopf) in 1931, it is an influential early example of a [fiber bundle](https://en.wikipedia.org/wiki/Fiber_bundle). Technically, Hopf found a many-to-one [continuous function](https://en.wikipedia.org/wiki/Continuous_function) (or "map") from the 3-sphere onto the 2-sphere such that each distinct *point* of the 2-sphere is mapped from a distinct [great circle](https://en.wikipedia.org/wiki/Great_circle) of the 3-sphere ([Hopf 1931](https://en.wikipedia.org/wiki/Hopf_fibration#CITEREFHopf1931)).<sup>[\[1\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-1)</sup> Thus the 3-sphere is composed of fibers, where each fiber is a circle — one for each point of the 2-sphere.

This fiber bundle structure is denoted

meaning that the fiber space  (a circle) is [embedded](https://en.wikipedia.org/wiki/Embedding) in the total space  (the 3-sphere), and  (Hopf's map) projects  onto the base space  (the ordinary 2-sphere). The Hopf fibration, like any fiber bundle, has the important property that it is [locally](https://en.wikipedia.org/wiki/Locally_trivial) a [product space](https://en.wikipedia.org/wiki/Product_space). However it is not a *trivial* fiber bundle, i.e.  is not *globally* a product of  and  although locally it is indistinguishable from it.

This has many implications: for example the existence of this bundle shows that the higher [homotopy groups of spheres](https://en.wikipedia.org/wiki/Homotopy_groups_of_spheres) are not trivial in general. It also provides a basic example of a [principal bundle](https://en.wikipedia.org/wiki/Principal_bundle), by identifying the fiber with the [circle group](https://en.wikipedia.org/wiki/Circle_group).

[Stereographic projection](https://en.wikipedia.org/wiki/Stereographic_projection) of the Hopf fibration induces a remarkable structure on , in which all of 3-dimensional space, except for the z-axis, is filled with nested [tori](https://en.wikipedia.org/wiki/Torus) made of linking [Villarceau circles](https://en.wikipedia.org/wiki/Villarceau_circles). Here each fiber projects to a [circle](https://en.wikipedia.org/wiki/Circle) in space (one of which is a line, thought of as a "circle through infinity"). Each torus is the stereographic projection of the [inverse image](https://en.wikipedia.org/wiki/Inverse_image) of a [circle of latitude](https://en.wikipedia.org/wiki/Circle_of_latitude) of the 2-sphere. (Topologically, a torus is the product of two circles.)  These tori are illustrated in the images at right.  When  is compressed to the boundary of a ball, some geometric structure is lost although the topological structure is retained (see [Topology and geometry](https://en.wikipedia.org/wiki/Geometry#Topology)).  The loops are [homeomorphic](https://en.wikipedia.org/wiki/Homeomorphic) to circles, although they are not geometric [circles](https://en.wikipedia.org/wiki/Circle).

There are numerous generalizations of the Hopf fibration. The unit sphere in [complex coordinate space](https://en.wikipedia.org/wiki/Complex_coordinate_space)  fibers naturally over the [complex projective space](https://en.wikipedia.org/wiki/Complex_projective_space)  with circles as fibers, and there are also [real](https://en.wikipedia.org/wiki/Real_number), [quaternionic](https://en.wikipedia.org/wiki/Quaternion),<sup>[\[2\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-quaternionic_Hopf_Fibration_on_nLab-2)</sup> and [octonionic](https://en.wikipedia.org/wiki/Octonion) versions of these fibrations. In particular, the Hopf fibration belongs to a family of four fiber bundles in which the total space, base space, and fiber space are all spheres:

By  [Adams's theorem](https://en.wikipedia.org/wiki/Hopf_invariant#Properties) such fibrations can occur only in these dimensions.

## Definition and construction

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=1)\]

For any [natural number](https://en.wikipedia.org/wiki/Natural_number) *n*, an *n*-dimensional sphere, or [n-sphere](https://en.wikipedia.org/wiki/N-sphere), can be defined as the set of points in an -dimensional [space](https://en.wikipedia.org/wiki/Euclidean_space) which are a fixed distance from a central [point](<https://en.wikipedia.org/wiki/Point_(mathematics)>). For concreteness, the central point can be taken to be the [origin](<https://en.wikipedia.org/wiki/Origin_(mathematics)>), and the distance of the points on the sphere from this origin can be assumed to be a unit length. With this convention, the *n*-sphere, , consists of the points  in  with . For example, the 3-sphere consists of the points  in  with .

The Hopf fibration of the 3-sphere over the 2-sphere can be defined in several ways.

### Direct construction

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=2)\]

Identify  with  (where  denotes the [complex numbers](https://en.wikipedia.org/wiki/Complex_number)) by writing:

and identify with by writing

Thus  is identified with the [subset](https://en.wikipedia.org/wiki/Subset) of all  in  such that , and  is identified with the subset of all  in  such that . (Here, for a complex number , its squared absolute value is , where the star denotes the [complex conjugate](https://en.wikipedia.org/wiki/Complex_conjugate).) Then the Hopf fibration  is defined by

The first component is a complex number, whereas the second component is real. Any point on the 3-sphere must have the property that . If that is so, then lies on the unit 2-sphere in , as may be shown by adding the squares of the absolute values of the complex and real components of :

Furthermore, if two points on the 3-sphere map to the same point on the 2-sphere, i.e., if , then must equal for some complex number with . The converse is also true; any two points on the 3-sphere that differ by a common complex factor map to the same point on the 2-sphere. These conclusions follow, because the complex factor cancels with its complex conjugate in both parts of : in the complex component and in the real component .

Since the set of complex numbers  with  form the unit circle in the complex plane, it follows that for each point  in , the [inverse image](https://en.wikipedia.org/wiki/Inverse_image)  is a circle, i.e., . Thus the 3-sphere is realized as a [disjoint union](https://en.wikipedia.org/wiki/Disjoint_union) of these circular fibers.

A direct parametrization of the 3-sphere employing the Hopf map is as follows.[\[3\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-3)

or in Euclidean

Where  runs over the range from  to ,  runs over the range from  to , and  can take any value from  to .  Every value of , except  and  which specify circles, specifies a separate [flat torus](https://en.wikipedia.org/wiki/Flat_torus) in the 3-sphere, and one round trip ( to ) of either  or  causes you to make one full circle of both limbs of the torus.

A mapping of the above parametrization to the 2-sphere is as follows, with points on the circles parametrized by .

#### Geometric interpretation using the complex projective line

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=3)\]

A geometric interpretation of the fibration may be obtained using the [complex projective line](https://en.wikipedia.org/wiki/Complex_projective_line), , which is defined to be the set of all complex one-dimensional [subspaces](https://en.wikipedia.org/wiki/Vector_subspace) of . Equivalently,  is the [quotient](<https://en.wikipedia.org/wiki/Quotient_space_(topology)>) of  by the [equivalence relation](https://en.wikipedia.org/wiki/Equivalence_relation) which identifies  with  for any nonzero complex number . On any [complex line](https://en.wikipedia.org/wiki/Complex_line) in  there is a circle of unit norm, and so the restriction of the [quotient map](<https://en.wikipedia.org/wiki/Quotient_map_(topology)>) to the points of unit norm is a fibration of  over .

is diffeomorphic to a 2-sphere: indeed it can be identified with the [Riemann sphere](https://en.wikipedia.org/wiki/Riemann_sphere) , which is the [one point compactification](https://en.wikipedia.org/wiki/One_point_compactification) of  (obtained by adding a [point at infinity](https://en.wikipedia.org/wiki/Point_at_infinity)). The formula given for  above defines an explicit diffeomorphism between the complex projective line and the ordinary 2-sphere in 3-dimensional space. Alternatively, the point  can be mapped to the ratio  in the Riemann sphere .

#### Fiber bundle structure

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=4)\]

The Hopf fibration defines a [fiber bundle](https://en.wikipedia.org/wiki/Fiber_bundle), with bundle projection . This means that it has a  "local product structure", in the sense that every point of the 2-sphere has some [neighborhood](<https://en.wikipedia.org/wiki/Neighborhood_(topology)>)  whose inverse image in the 3-sphere can be [identified](https://en.wikipedia.org/wiki/Homeomorphism) with the [product](https://en.wikipedia.org/wiki/Product_space) of  and a circle: . Such a fibration is said to be [locally trivial](https://en.wikipedia.org/wiki/Locally_trivial).

For the Hopf fibration, it is enough to remove a single point *m* from  and the corresponding circle  from ; thus one can take , and any point in  has a neighborhood of this form.

### Geometric interpretation using rotations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=5)\]

Another geometric interpretation of the Hopf fibration can be obtained by considering rotations of the 2-sphere in ordinary 3-dimensional space. The [rotation group SO(3)](<https://en.wikipedia.org/wiki/Rotation_group_SO(3)>) has a [double cover](https://en.wikipedia.org/wiki/Double_covering_group), the [spin group](https://en.wikipedia.org/wiki/Spin_group) Spin(3), [diffeomorphic](https://en.wikipedia.org/wiki/Diffeomorphic) to the 3-sphere. The spin group acts [transitively](https://en.wikipedia.org/wiki/Transitive_group_action) on  by rotations. The [stabilizer](<https://en.wikipedia.org/wiki/Group_action_(mathematics)#Orbits_and_stabilizers>) of a point is isomorphic to the [circle group](https://en.wikipedia.org/wiki/Circle_group); its elements are angles of rotation leaving the given point unmoved, all sharing the axis connecting that point to the sphere's center. It follows easily that the 3-sphere is a [principal circle bundle](https://en.wikipedia.org/wiki/Principal_circle_bundle) over the 2-sphere, and this is the Hopf fibration.

To make this more explicit, there are two approaches: the group Spin(3) can either be identified with the group [Sp(1)](<https://en.wikipedia.org/wiki/Symplectic_group#Sp(n)>) of [unit quaternions](https://en.wikipedia.org/wiki/Unit_quaternion), or with the [special unitary group](https://en.wikipedia.org/wiki/Special_unitary_group) [SU(2)](<https://en.wikipedia.org/wiki/SU(2)>).

In the first approach, a vector in is interpreted as a quaternion by writing

The 3-sphere is then identified with the [versors](https://en.wikipedia.org/wiki/Versor), the quaternions of unit norm, those  for which , where , which is equal to  for  as above.

On the other hand, a vector in can be interpreted as a pure quaternion

Then, as is well-known since [Cayley (1845)](https://en.wikipedia.org/wiki/Hopf_fibration#CITEREFCayley1845), the mapping

is a rotation in : indeed it is clearly an [isometry](https://en.wikipedia.org/wiki/Isometry), since , and it is not hard to check that it preserves orientation.

In fact, this identifies the group of [versors](https://en.wikipedia.org/wiki/Versor) with the group of rotations of , modulo the fact that the versors  and  determine the same rotation. As noted above, the rotations act transitively on , and the set of versors  which fix a given right versor  have the form , where  and  are real numbers with . This is a circle subgroup. For concreteness, one can take , and then the Hopf fibration can be defined as the map sending a versor  to . All the quaternions , where  is one of the circle of versors that fix , get mapped to the same thing (which happens to be one of the two 180° rotations rotating  to the same place as  does).

Another way to look at this fibration is that every versor moves the plane spanned by to a new plane spanned by . Any quaternion , where is one of the circle of versors that fix , will have the same effect. We put all these into one fibre, and the fibres can be mapped one-to-one to the 2-sphere of 180° rotations which is the range of .

This approach is related to the direct construction by identifying a quaternion with the 2×2 matrix:

This identifies the group of versors with SU(2), and the imaginary quaternions with the skew-hermitian 2×2 matrices (isomorphic to ).

#### Explicit formulae

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=6)\]

The rotation induced by a unit quaternion  is given explicitly by the [orthogonal matrix](https://en.wikipedia.org/wiki/Orthogonal_matrix)

Here we find an explicit real formula for the bundle projection by noting that the fixed [unit vector](https://en.wikipedia.org/wiki/Unit_vector) along the  axis, , rotates to another unit vector,

which is a continuous function of . That is, the image of is the point on the 2-sphere where it sends the unit vector along the axis. The fiber for a given point on consists of all those unit quaternions that send the unit vector there.

We can also write an explicit formula for the fiber over a point in . Multiplication of unit quaternions produces composition of rotations, and

is a rotation by  around the  axis. As  varies, this sweeps out a [great circle](https://en.wikipedia.org/wiki/Great_circle) of , our prototypical fiber. So long as the base point, , is not the antipode, , the quaternion

will send to . Thus the fiber of is given by quaternions of the form , which are the points

Since multiplication by acts as a rotation of quaternion space, the fiber is not merely a topological circle, it is a geometric circle.

The final fiber, for , can be given by defining to equal , producing

which completes the bundle. But note that this one-to-one mapping between and is not continuous on this circle, reflecting the fact that is not topologically equivalent to .

Thus, a simple way of visualizing the Hopf fibration is as follows. Any point on the 3-sphere is equivalent to a [quaternion](https://en.wikipedia.org/wiki/Quaternion), which in turn is equivalent to a particular rotation of a [Cartesian coordinate frame](https://en.wikipedia.org/wiki/Cartesian_coordinate_system) in three dimensions.  The set of all possible quaternions produces the set of all possible rotations, which moves the tip of one unit vector of such a coordinate frame (say, the  vector) to all possible points on a unit 2-sphere.  However, fixing the tip of the  vector does not specify the rotation fully; a further rotation is possible about the  axis.  Thus, the 3-sphere is mapped onto the 2-sphere, plus a single rotation.

The rotation can be represented using the [Euler angles](https://en.wikipedia.org/wiki/Euler_angles) , , and . The Hopf mapping maps the rotation to the point on the 2-sphere given by  and , and the associated circle is parametrized by . Note that when  the Euler angles  and  are not well defined individually, so we do not have a one-to-one mapping (or a one-to-two mapping) between the [3-torus](https://en.wikipedia.org/wiki/3-torus) of  and .

### Fluid mechanics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=7)\]

If the Hopf fibration is treated as a [vector field](https://en.wikipedia.org/wiki/Vector_field) in 3 dimensional space then there is a solution to the (compressible, non-viscous) [Navier–Stokes equations](https://en.wikipedia.org/wiki/Navier–Stokes_equations) of [fluid dynamics](https://en.wikipedia.org/wiki/Fluid_dynamics) in which the fluid flows along the circles of the projection of the Hopf fibration in 3 dimensional space. The size of the velocities, the density and the pressure can be chosen at each point to satisfy the equations. All these quantities fall to zero going away from the centre. If a is the distance to the inner ring, the velocities, pressure and density fields are given by:

for arbitrary constants  and . Similar patterns of fields are found as [soliton](https://en.wikipedia.org/wiki/Soliton) solutions of [magnetohydrodynamics](https://en.wikipedia.org/wiki/Magnetohydrodynamics):[\[4\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-4)

## Generalizations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=8)\]

The Hopf construction, viewed as a fiber bundle , admits several generalizations, which are also often known as Hopf fibrations. First, one can replace the projective line by an *n*-dimensional [projective space](https://en.wikipedia.org/wiki/Projective_space). Second, one can replace the complex numbers by any (real) [division algebra](https://en.wikipedia.org/wiki/Division_algebra), including (for *n* = 1) the [octonions](https://en.wikipedia.org/wiki/Octonion).

### Real Hopf fibrations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=9)\]

A real version of the Hopf fibration is obtained by regarding the circle  as a subset of  in the usual way and by identifying antipodal points. This gives a fiber bundle  over the [real projective line](https://en.wikipedia.org/wiki/Real_projective_line) with fiber . Just as  is diffeomorphic to a sphere,  *is diffeomorphic to a circle.*

More generally, the *n*-sphere  fibers over [real projective space](https://en.wikipedia.org/wiki/Real_projective_space)  *with fiber .*

### Complex Hopf fibrations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=10)\]

The Hopf construction gives circle bundles  over [complex projective space](https://en.wikipedia.org/wiki/Complex_projective_space). This is actually the restriction of the [tautological line bundle](https://en.wikipedia.org/wiki/Tautological_line_bundle) over  to the unit sphere in .

### Quaternionic Hopf fibrations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=11)\]

Similarly, one can regard  as lying in  ([quaternionic](https://en.wikipedia.org/wiki/Quaternion) *n*-space) and factor out by unit quaternion (= ) multiplication to get the [quaternionic projective space](https://en.wikipedia.org/wiki/Quaternionic_projective_space) . In particular, since , there is a bundle  with fiber *.*

### Octonionic Hopf fibrations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=12)\]

A similar construction with the [octonions](https://en.wikipedia.org/wiki/Octonion) yields a bundle  with fiber , but the sphere  does not fiber over  with fiber . One can regard  as the [octonionic projective line](https://en.wikipedia.org/wiki/Octonionic_projective_line?action=edit&redlink=1) . Although one can also define an [octonionic projective plane](https://en.wikipedia.org/wiki/Cayley_plane) , the sphere  does not fiber over  with fiber *.*[\[5\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-5)[\[6\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-6)

### Fibrations between spheres

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=13)\]

Sometimes the term "Hopf fibration" is restricted to the fibrations between spheres obtained above, which are

- *S*<sup>1</sup> → *S*<sup>1</sup> with fiber *S*<sup>0</sup>
- *S*<sup>3</sup> → *S*<sup>2</sup> with fiber *S*<sup>1</sup>
- *S*<sup>7</sup> → *S*<sup>4</sup> with fiber *S*<sup>3</sup>
- *S*<sup>15</sup> → *S*<sup>8</sup> with fiber *S*<sup>7</sup>

As a consequence of  [Adams's theorem](https://en.wikipedia.org/wiki/Hopf_invariant#Properties), fiber bundles with [spheres](https://en.wikipedia.org/wiki/Sphere) as total space, base space, and fiber can occur only in these dimensions. 
Fiber bundles with similar properties, but different from the Hopf fibrations, were used by [John Milnor](https://en.wikipedia.org/wiki/John_Milnor) to construct [exotic spheres](https://en.wikipedia.org/wiki/Exotic_sphere).

### Twistor fibration

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=14)\]

There is also a fibration of  over  known in some circles as the [twistor](https://en.wikipedia.org/wiki/Twistor_theory) fibration.<sup>[\[7\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-7)</sup> The fibre is . Here the  is realized as a quotient of  by a maximal commutative subfield of the quaternions.

More generally, [Robert Bryant](<https://en.wikipedia.org/wiki/Robert_Bryant_(mathematician)>) identified all homogeneous fibrations over [Riemannian symmetric spaces](https://en.wikipedia.org/wiki/Riemannian_symmetric_space), whose total spaces are [complex manifolds](https://en.wikipedia.org/wiki/Complex_manifold), which he calls twistor spaces.<sup>[\[8\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-8)</sup> The case described here is the fibration of  over

In general, whenever there is a tower of (closed) Lie subgroups , there is a fibration of over . For the classical Hopf fibration, , , and .

## Geometry and applications

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=15)\]

The Hopf fibration has many implications, some purely attractive, others deeper. For example, [stereographic projection](https://en.wikipedia.org/wiki/Stereographic_projection)  induces a remarkable structure in , which in turn illuminates the topology of the bundle ([Lyons 2003](https://en.wikipedia.org/wiki/Hopf_fibration#CITEREFLyons2003)). Stereographic projection preserves circles and maps the Hopf fibers to geometrically perfect circles in  which fill space. Here there is one exception: the Hopf circle containing the projection point maps to a straight line in  — a "circle through infinity".

The fibers over a circle of latitude on  form a [torus](https://en.wikipedia.org/wiki/Torus) in  (topologically, a torus is the product of two circles) and these project to nested [toruses](https://en.wikipedia.org/wiki/Torus) in  which also fill space. The individual fibers map to linking [Villarceau circles](https://en.wikipedia.org/wiki/Villarceau_circles) on these tori, with the exception of the circle through the projection point and the one through its [opposite point](https://en.wikipedia.org/wiki/Antipodal_point): the former maps to a straight line, the latter to a unit circle perpendicular to, and centered on, this line, which may be viewed as a degenerate torus whose minor radius has shrunken to zero. Every other fiber image encircles the line as well, and so, by symmetry, each circle is linked through *every* circle, both in  and in . Two such linking circles form a [Hopf link](https://en.wikipedia.org/wiki/Hopf_link) in *.*

Hopf himself proved that the Hopf map has [Hopf invariant](https://en.wikipedia.org/wiki/Hopf_invariant) 1, and therefore is not [null-homotopic](https://en.wikipedia.org/wiki/Null-homotopic). In fact it generates the [homotopy group](https://en.wikipedia.org/wiki/Homotopy_group) π<sub>3</sub>(*S*<sup>2</sup>) and has infinite order.

In [quantum mechanics](https://en.wikipedia.org/wiki/Quantum_mechanics), the Riemann sphere is known as the [Bloch sphere](https://en.wikipedia.org/wiki/Bloch_sphere), and the Hopf fibration describes the topological structure of a quantum mechanical [two-level system](https://en.wikipedia.org/wiki/Two-level_system) or [qubit](https://en.wikipedia.org/wiki/Qubit). Similarly, the topology of a pair of entangled two-level systems is given by the Hopf fibration

([Mosseri & Dandoloff 2001](https://en.wikipedia.org/wiki/Hopf_fibration#CITEREFMosseriDandoloff2001)). Moreover, the Hopf fibration is equivalent to the fiber bundle structure of the [Dirac monopole](https://en.wikipedia.org/wiki/Magnetic_monopole).[\[9\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-9)

Hopf fibration also found applications in [robotics](https://en.wikipedia.org/wiki/Robotics), where it was used to generate uniform samples on [SO(3)](<https://en.wikipedia.org/wiki/Rotation_group_SO(3)>) for the [probabilistic roadmap](https://en.wikipedia.org/wiki/Probabilistic_roadmap) algorithm in [motion planning](https://en.wikipedia.org/wiki/Motion_planning).<sup>[\[10\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-10)</sup> It also found application in the [automatic control](https://en.wikipedia.org/wiki/Automation) of [quadrotors](https://en.wikipedia.org/wiki/Quadcopter).[\[11\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-11)[\[12\]](https://en.wikipedia.org/wiki/Hopf_fibration#cite_note-12)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=16)\]

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=17)\]

1. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-1) This partition of the 3-sphere into disjoint great circles is possible because, unlike with the 2-sphere, distinct great circles of the 3-sphere need not intersect.
2. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-quaternionic_Hopf_Fibration_on_nLab_2-0) quaternionic Hopf Fibration, ncatlab.org. [https://ncatlab.org/nlab/show/quaternionic+Hopf+fibration](https://ncatlab.org/nlab/show/quaternionic+Hopf+fibration)
3. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-3) Smith, Benjamin. ["Benjamin H. Smith's Hopf fibration notes"](https://web.archive.org/web/20160914093230/http://www.math.mcgill.ca/bsmith/HopfFibration.pdf) (PDF). Archived from [the original](https://www.math.mcgill.ca/bsmith/HopfFibration.pdf) (PDF) on September 14, 2016.
4. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-4) Kamchatnov, A. M. (1982), ["Topological solitons in magnetohydrodynamics"](https://web.archive.org/web/20160128200456/http://www.jetp.ac.ru/cgi-bin/dn/e_055_01_0069.pdf) (PDF), *Soviet Journal of Experimental and Theoretical Physics*, **55** (1): 69, [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1982JETP...55...69K](https://scixplorer.org/abs/1982JETP...55...69K), archived from [the original](http://www.jetp.ac.ru/cgi-bin/dn/e_055_01_0069.pdf) (PDF) on 2016-01-28, retrieved 2011-08-03
5. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-5) [Besse, Arthur](https://en.wikipedia.org/wiki/Arthur_Besse) (1978). *Manifolds all of whose Geodesics are Closed*. Springer-Verlag. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-08158-6](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-08158-6). (§0.26 on page 6)
6. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-6) [sci.math.research 1993 thread "Spheres fibred by spheres"](https://groups.google.com/group/sci.math.research/browse_thread/thread/3e4152e24122022c/)
7. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-7) John Armstrong, Simon Salamon, Twistor Topology of the Fermat Cubic, SIGMA 10 (2014), 061, 12 pages (arXiv:1310.7150)
8. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-8) Bryant, Robert L. (March 1985). "Lie Groups and Twistor Spaces". *Duke Mathematical Journal*. **52** (1). Duke University Press: 223–261. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1215/S0012-7094-85-05211-4](https://doi.org/10.1215%2FS0012-7094-85-05211-4) (inactive 16 November 2026).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: DOI inactive as of November 2026 ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_DOI_inactive_as_of_November_2026))
9. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-9) Friedman, John L. (June 2015). "Historical note on fiber bundles". *Physics Today*. **68** (6): 11. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2015PhT....68f..11F](https://scixplorer.org/abs/2015PhT....68f..11F). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1063/PT.3.2799](https://doi.org/10.1063%2FPT.3.2799).
10. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-10) Yershova, Anna; Jain, Swati; LaValle, Steven M.; Mitchell, Julie C. (2010). ["Generating Uniform Incremental Grids on SO (3) Using the Hopf Fibration"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2896220). *The International Journal of Robotics Research*. **29** (7): 801–812. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2010IJRR...29..801Y](https://scixplorer.org/abs/2010IJRR...29..801Y). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1177/0278364909352700](https://doi.org/10.1177%2F0278364909352700). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0278-3649](https://search.worldcat.org/issn/0278-3649). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2896220](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2896220). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [20607113](https://pubmed.ncbi.nlm.nih.gov/20607113).
11. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-11) Watterson, Michael; Kumar, Vijay (2020). Amato, Nancy M.; Hager, Greg; Thomas, Shawna; Torres-Torriti, Miguel (eds.). ["Control of Quadrotors Using the Hopf Fibration on SO(3)"](https://link.springer.com/chapter/10.1007/978-3-030-28619-4_20). *Robotics Research*. Springer Proceedings in Advanced Robotics. **10**. Cham: Springer International Publishing: 199–215. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-030-28619-4\_20](https://doi.org/10.1007%2F978-3-030-28619-4_20). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-030-28619-4](https://en.wikipedia.org/wiki/Special:BookSources/978-3-030-28619-4). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [195852176](https://api.semanticscholar.org/CorpusID:195852176).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: periodical has ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_periodical_has_ISBN))
12. [↑](https://en.wikipedia.org/wiki/Hopf_fibration#cite_ref-12) Jia, Jindou; Guo, Kexin; Yu, Xiang; Zhao, Weihua; Guo, Lei (2022). "Accurate High-Maneuvering Trajectory Tracking for Quadrotors: A Drag Utilization Method". *IEEE Robotics and Automation Letters*. **7** (3): 6966–6973. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2022IRAL....7.6966J](https://scixplorer.org/abs/2022IRAL....7.6966J). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/LRA.2022.3176449](https://doi.org/10.1109%2FLRA.2022.3176449). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2377-3766](https://search.worldcat.org/issn/2377-3766). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [249550496](https://api.semanticscholar.org/CorpusID:249550496).

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=18)\]

- [Cayley, Arthur](https://en.wikipedia.org/wiki/Arthur_Cayley) (1845), ["On certain results relating to quaternions"](https://zenodo.org/records/1431045/files/article.pdf) (PDF), *[Philosophical Magazine](https://en.wikipedia.org/wiki/Philosophical_Magazine)*, **26** (171): 141–145, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/14786444508562684](https://doi.org/10.1080%2F14786444508562684); reprinted as article 20 in [Cayley, Arthur](https://en.wikipedia.org/wiki/Arthur_Cayley) (1889), [*The collected mathematical papers of Arthur Cayley*](http://www.hti.umich.edu/cgi/t/text/pageviewer-idx?c=umhistmath;cc=umhistmath;rgn=full%20text;idno=ABS3153.0001.001;didno=ABS3153.0001.001;view=image;seq=00000140), vol. (1841–1853), [Cambridge University Press](https://en.wikipedia.org/wiki/Cambridge_University_Press), pp. 123–126
- [Hopf, Heinz](https://en.wikipedia.org/wiki/Heinz_Hopf) (1931), "Über die Abbildungen der dreidimensionalen Sphäre auf die Kugelfläche", *[Mathematische Annalen](https://en.wikipedia.org/wiki/Mathematische_Annalen)*, **104** (1), Berlin: [Springer](https://en.wikipedia.org/wiki/Springer_Science+Business_Media): 637–665, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF01457962](https://doi.org/10.1007%2FBF01457962), [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0025-5831](https://search.worldcat.org/issn/0025-5831), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [123533891](https://api.semanticscholar.org/CorpusID:123533891)
- [Hopf, Heinz](https://en.wikipedia.org/wiki/Heinz_Hopf) (1935), "Über die Abbildungen von Sphären auf Sphären niedrigerer Dimension", *[Fundamenta Mathematicae](https://en.wikipedia.org/wiki/Fundamenta_Mathematicae)*, **25**, Warsaw: Polish Acad. Sci.: 427–440, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4064/fm-25-1-427-440](https://doi.org/10.4064%2Ffm-25-1-427-440), [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0016-2736](https://search.worldcat.org/issn/0016-2736)
- Lyons, David W. (April 2003), ["An Elementary Introduction to the Hopf Fibration"](https://quantum.lvc.edu/lyons/pubs/hopf_paper_preprint.pdf) (PDF), *[Mathematics Magazine](https://en.wikipedia.org/wiki/Mathematics_Magazine)*, **76** (2): 87–98, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2212.01642](https://arxiv.org/abs/2212.01642), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/3219300](https://doi.org/10.2307%2F3219300), [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0025-570X](https://search.worldcat.org/issn/0025-570X), [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [3219300](https://www.jstor.org/stable/3219300)
- Mosseri, R.; Dandoloff, R. (2001), "Geometry of entangled states, Bloch spheres and Hopf fibrations", *[Journal of Physics A: Mathematical and Theoretical](https://en.wikipedia.org/wiki/Journal_of_Physics_A)*, **34** (47): 10243–10252, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[quant-ph/0108137](https://arxiv.org/abs/quant-ph/0108137), [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2001JPhA...3410243M](https://scixplorer.org/abs/2001JPhA...3410243M), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1088/0305-4470/34/47/324](https://doi.org/10.1088%2F0305-4470%2F34%2F47%2F324), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119462869](https://api.semanticscholar.org/CorpusID:119462869).
- [Steenrod, Norman](https://en.wikipedia.org/wiki/Norman_Steenrod) (1999), [*The Topology of Fibre Bundles*](https://books.google.com/books?id=m_wrjoweDTgC&q=%22The+Topology+of+Fibre+Bundles%22), PMS 14, [Princeton University Press](https://en.wikipedia.org/wiki/Princeton_University_Press), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-691-00548-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-691-00548-5) `{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
: Check date values in: `|year=` / `|publication-date=` mismatch ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#bad_date))
- Urbantke, H.K. (2003), "The Hopf fibration-seven times in physics", *[Journal of Geometry and Physics](https://en.wikipedia.org/wiki/Journal_of_Geometry_and_Physics)*, **46** (2): 125–150, [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2003JGP....46..125U](https://scixplorer.org/abs/2003JGP....46..125U), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0393-0440(02)00121-3](https://doi.org/10.1016%2FS0393-0440%2802%2900121-3)
- Zamboj, Michal (8 Jan 2021). "Synthetic construction of the Hopf fibration in a double orthogonal projection of 4-space". *Journal of Computational Design and Engineering*. **8** (3): 836–854. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2003.09236v2](https://arxiv.org/abs/2003.09236v2). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/jcde/qwab018](https://doi.org/10.1093%2Fjcde%2Fqwab018).
- Banchoff, Thomas (1988). "Geometry of the Hopf Mapping and Pinkall's Tori of Given Conformal Type". In Tangora, Martin (ed.). *Computers in Algebra*. New York and Basel: Marcel Dekker. pp. 57–62.

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Hopf_fibration&action=edit&section=19)\]

- ["Hopf fibration"](https://www.encyclopediaofmath.org/index.php?title=Hopf_fibration), *[Encyclopedia of Mathematics](https://en.wikipedia.org/wiki/Encyclopedia_of_Mathematics)*, EMS Press, 2001 \[1994\]
- Rowland, Todd. ["Hopf fibration"](https://mathworld.wolfram.com/HopfMap.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*.
- [Dimensions Math](http://dimensions-math.org/Dim_reg_AM.htm) Chapters 7  and 8 illustrate the Hopf fibration with animated computer graphics.
- [An Elementary Introduction to the Hopf Fibration](https://nilesjohnson.net/hopf-articles/Lyons_Elem-intro-Hopf-fibration.pdf) by David W. Lyons ([PDF](https://en.wikipedia.org/wiki/PDF))
- [YouTube animation showing dynamic mapping of points on the 2-sphere to circles in the 3-sphere, by Professor Niles Johnson.](https://www.youtube.com/watch?v=AKotMPGFJYk/)
- [YouTube animation of the construction of the 120-cell](https://www.youtube.com/watch?v=MFXRRW9goTs/) By Gian Marco Todesco shows the Hopf fibration of the 120-cell.
- [Video of one 30-cell ring of the 600-cell](http://page.math.tu-berlin.de/~gunn/Movies/600cell.mp4) from [http://page.math.tu-berlin.de/\~gunn/](http://page.math.tu-berlin.de/~gunn/).
- [Interactive visualization of the mapping of points on the 2-sphere to circles in the 3-sphere](https://wgxli.github.io/hopf-fibration/)
