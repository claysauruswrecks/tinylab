---
source_url: https://en.wikipedia.org/wiki/London_equations
ingested: 2026-12-28
kind: web-capture
title: "London equations"
sha256: 2a02032591c133e33020f9aadbb0fcbe5573325be46196bd31960432621809f1
---
# London equations

| [Electromagnetism](https://en.wikipedia.org/wiki/Electromagnetism) | 
|---|

The **London equations,** developed by brothers [Fritz](https://en.wikipedia.org/wiki/Fritz_London) and [Heinz London](https://en.wikipedia.org/wiki/Heinz_London) in 1935,<sup>[\[1\]](https://en.wikipedia.org/wiki/London_equations#cite_note-1)</sup> are [constitutive relations](https://en.wikipedia.org/wiki/Constitutive_relation) for a [superconductor](https://en.wikipedia.org/wiki/Superconductor) relating its superconducting current to [electromagnetic fields](https://en.wikipedia.org/wiki/Electromagnetic_fields) in and around it. Whereas [Ohm's law](https://en.wikipedia.org/wiki/Ohm's_law) is the simplest constitutive relation for an ordinary [conductor](https://en.wikipedia.org/wiki/Electrical_conductor), the London equations are the simplest meaningful description of superconducting phenomena, and form the genesis of almost any modern introductory text on the subject.[\[2\]](https://en.wikipedia.org/wiki/London_equations#cite_note-2)[\[3\]](https://en.wikipedia.org/wiki/London_equations#cite_note-3)<sup>[\[4\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Kittel-4)</sup> A major triumph of the equations is their ability to explain the [Meissner effect](https://en.wikipedia.org/wiki/Meissner_effect),<sup>[\[5\]](https://en.wikipedia.org/wiki/London_equations#cite_note-5)</sup> wherein a material exponentially expels all internal magnetic fields as it crosses the superconducting threshold.

## Description

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=1)\]

There are two London equations when expressed in terms of measurable fields:

Here  is the (superconducting) [current density](https://en.wikipedia.org/wiki/Current_density), **E** and **B** are respectively the electric and magnetic fields within the superconductor, 
 
is the charge of an electron or proton, 
 
is electron mass, and 
 
is a phenomenological constant loosely associated with a [number density](https://en.wikipedia.org/wiki/Number_density) of superconducting carriers.[\[6\]](https://en.wikipedia.org/wiki/London_equations#cite_note-James_F._Annett_2004_58-6)

The two equations can be combined into a single "London equation"
[\[6\]](https://en.wikipedia.org/wiki/London_equations#cite_note-James_F._Annett_2004_58-6)<sup>[\[7\]](https://en.wikipedia.org/wiki/London_equations#cite_note-7)</sup>
in terms of a specific [vector potential](https://en.wikipedia.org/wiki/Magnetic_vector_potential)  which has been [gauge fixed](https://en.wikipedia.org/wiki/Gauge_fixing) to the "London gauge", giving:
[\[8\]](https://en.wikipedia.org/wiki/London_equations#cite_note-London_1948-8)

In the London gauge, the vector potential obeys the following requirements, ensuring that it can be interpreted as a current density:[\[9\]](https://en.wikipedia.org/wiki/London_equations#cite_note-9)

- in the superconductor bulk,
-  where  is the [normal vector](https://en.wikipedia.org/wiki/Normal_vector) at the surface of the superconductor.

The first requirement, also known as [Coulomb gauge](https://en.wikipedia.org/wiki/Gauge_fixing) condition, leads to the constant superconducting electron density  as expected from the continuity equation. The second requirement is consistent with the fact that supercurrent flows near the surface. The third requirement ensures no accumulation of superconducting electrons on the surface. These requirements do away with all gauge freedom and uniquely determine the vector potential. One can also write the London equation in terms of an arbitrary gauge<sup>[\[10\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Bardeen_1951-10)</sup>  by simply defining , where  is a scalar function and  is the change in gauge which shifts the arbitrary gauge to the London gauge.
The vector potential expression holds for magnetic fields that vary slowly in space.[\[4\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Kittel-4)

## London penetration depth

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=2)\]

If the second of London's equations is manipulated by applying [Ampere's law](https://en.wikipedia.org/wiki/Ampere's_law),[\[11\]](https://en.wikipedia.org/wiki/London_equations#cite_note-11)

  ,

then it can be turned into the [Helmholtz equation](https://en.wikipedia.org/wiki/Helmholtz_equation) for magnetic field:

where the inverse of the [Laplacian](https://en.wikipedia.org/wiki/Laplacian) eigenvalue:

is the characteristic length scale, , over which external magnetic fields are exponentially suppressed: it is called the [London penetration depth](https://en.wikipedia.org/wiki/London_penetration_depth): typical values are from 50 to 500 [nm](https://en.wikipedia.org/wiki/Nanometers).

For example, consider a superconductor within free space where the magnetic field outside the superconductor is a constant value pointed parallel to the superconducting boundary plane in the *z* direction. If *x* leads perpendicular to the boundary then the solution inside the superconductor may be shown to be

From here the physical meaning of the London penetration depth can perhaps most easily be discerned.

## Rationale

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=3)\]

### Original arguments

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=4)\]

While the above equations cannot be formally derived,<sup>[\[12\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Michael_Tinkham_1996_5-12)</sup>
the Londons did follow a certain intuitive logic in the formulation of their theory. Substances across a stunningly wide range of composition behave roughly according to [Ohm's law](https://en.wikipedia.org/wiki/Ohm's_law), which states that current is proportional to electric field. However, such a linear relationship is impossible in a superconductor for, almost by definition, the electrons in a superconductor flow with no resistance whatsoever. To this end, the London brothers imagined electrons as if they were free electrons under the influence of a uniform external electric field. According to the [Lorentz force law](https://en.wikipedia.org/wiki/Lorentz_force_law)

these electrons should encounter a uniform force, and thus they should in fact accelerate uniformly. Assume that the electrons in the superconductor are now driven by an electric field, then according to the definition of current density we should have

This is the first London equation. To obtain the second equation, take the curl of the first London equation and apply [Faraday's law](https://en.wikipedia.org/wiki/Faraday's_law_of_induction),

  ,

to obtain

As it currently stands, this equation permits both constant and exponentially decaying solutions. The Londons recognized from the Meissner effect that constant nonzero solutions were nonphysical, and thus postulated that not only was the time derivative of the above expression equal to zero, but also that the expression in the parentheses must be identically zero:

This results in the second London equation and (up to a gauge transformation which is fixed by choosing "London gauge") since the magnetic field is defined through

Additionally, according to Ampere's law , one may derive that:

On the other hand, since , we have , which leads to the spatial distribution of magnetic field obeys :

with penetration depth . In one dimension, such [Helmholtz equation](https://en.wikipedia.org/wiki/Helmholtz_equation) has the solution form

Inside the superconductor , the magnetic field exponentially decay, which well explains the Meissner effect. With the magnetic field distribution, we can use Ampere's law again to see that the supercurrent also flows near the surface of superconductor, as expected from the requirement for interpreting as physical current.

While the above rationale holds for superconductor, one may also argue in the same way for a perfect conductor. However, one important fact that distinguishes the superconductor from perfect conductor is that perfect conductor does not exhibit Meissner effect for . In fact, the postulation does not hold for a perfect conductor. Instead, the time derivative must be kept and cannot be simply removed. This results in the fact that the time derivative of field (instead of field) obeys:

For , deep inside a perfect conductor we have rather than as the superconductor. Consequently, whether the magnetic flux inside a perfect conductor will vanish depends on the initial condition (whether it's zero-field cooled or not).

### Canonical momentum arguments

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=5)\]

It is also possible to justify the London equations by other means.[\[13\]](https://en.wikipedia.org/wiki/London_equations#cite_note-13)<sup>[\[14\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Tinkham-14)</sup>
Current density is defined according to the equation

Taking this expression from a classical description to a quantum mechanical one, we must replace values and by the expectation values of their operators. The velocity operator

is defined by dividing the gauge-invariant, kinematic momentum operator by the particle mass *m*.<sup>[\[15\]](https://en.wikipedia.org/wiki/London_equations#cite_note-15)</sup> Note we are using  as the electron charge.
We may then make this replacement in the equation above. However, an important assumption from the [microscopic theory of superconductivity](https://en.wikipedia.org/wiki/Bcs_theory) is that the superconducting state of a system is the ground state, and according to a theorem of Bloch's,<sup>[\[16\]](https://en.wikipedia.org/wiki/London_equations#cite_note-16)</sup>
in such a state the canonical momentum **p** is zero. This leaves

which is the London equation according to the second formulation above.

## Flux quantization

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=6)\]

The [quantization of the magnetic flux](https://en.wikipedia.org/wiki/Magnetic_flux_quantum) can be predicted using the London equations. For this, it is assumed that the density of superconducting electrons is governed by a bosonic [wavefunction](https://en.wikipedia.org/wiki/Wavefunction) , which satisfies

While the amplitude of is fixed by the number density, its phase can vary over space. Thus, it is possible to write

Using the canonical momentum, the velocity is written in terms of the wavefunction as

such that the current is

Flux quantization can be observed in a hollow superconducting cylinder, where an external magnetic field is applied inside the hole, and the cylinder itself is free of magnetic fields and currents due to the Meissner effect, so the phase is governed by the equation

Tracing a contour around the hole, the first term becomes

For the wavefunction to be single-valued, this must be a multiple of .
By [Stokes' theorem](https://en.wikipedia.org/wiki/Stokes'_theorem), the second term is

where is the magnetic flux inside the hole. Since these two terms must be equal, there is the requirement that

where  is an integer. Thus, the magnetic flux in the hole is quantized in terms of the magnetic flux quantum .[\[4\]](https://en.wikipedia.org/wiki/London_equations#cite_note-Kittel-4)<sup>: 279–281</sup> 

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=London_equations&action=edit&section=7)\]

1. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-1) [London, F.](https://en.wikipedia.org/wiki/Fritz_London); [London, H.](https://en.wikipedia.org/wiki/Heinz_London) (1935). ["The Electromagnetic Equations of the Supraconductor"](https://doi.org/10.1098%2Frspa.1935.0048). *Proceedings of the Royal Society A: Mathematical, Physical and Engineering Sciences*. **149** (866): 71. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1935RSPSA.149...71L](https://scixplorer.org/abs/1935RSPSA.149...71L). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1098/rspa.1935.0048](https://doi.org/10.1098%2Frspa.1935.0048).
2. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-2) Michael Tinkham (1996). *Introduction to Superconductivity*. McGraw-Hill. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-064878-6](https://en.wikipedia.org/wiki/Special:BookSources/0-07-064878-6).
3. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-3) [Neil Ashcroft](https://en.wikipedia.org/wiki/Neil_Ashcroft); [David Mermin](https://en.wikipedia.org/wiki/David_Mermin) (1976). [*Solid State Physics*](https://archive.org/details/solidstatephysic00ashc/page/738). Saunders College. p. [738](https://archive.org/details/solidstatephysic00ashc/page/738). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-03-083993-9](https://en.wikipedia.org/wiki/Special:BookSources/0-03-083993-9).
4. [1](https://en.wikipedia.org/wiki/London_equations#cite_ref-Kittel_4-0) [2](https://en.wikipedia.org/wiki/London_equations#cite_ref-Kittel_4-1) [3](https://en.wikipedia.org/wiki/London_equations#cite_ref-Kittel_4-2) Charles Kittel (2005). *[Introduction to Solid State Physics](https://en.wikipedia.org/wiki/Introduction_to_Solid_State_Physics)* (8th ed.). Wiley. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-471-41526-X](https://en.wikipedia.org/wiki/Special:BookSources/0-471-41526-X).
5. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-5) Meissner, W.; R. Ochsenfeld (1933). "Ein neuer Effekt bei Eintritt der Supraleitfähigkeit". *Naturwissenschaften*. **21** (44): 787. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1933NW.....21..787M](https://scixplorer.org/abs/1933NW.....21..787M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF01504252](https://doi.org/10.1007%2FBF01504252). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [37842752](https://api.semanticscholar.org/CorpusID:37842752).
6. [1](https://en.wikipedia.org/wiki/London_equations#cite_ref-James_F._Annett_2004_58_6-0) [2](https://en.wikipedia.org/wiki/London_equations#cite_ref-James_F._Annett_2004_58_6-1) James F. Annett (2004). [*Superconductivity, Superfluids and Condensates*](https://archive.org/details/superconductivit00anne_663). Oxford. p. [58](https://archive.org/details/superconductivit00anne_663/page/n60). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-19-850756-9](https://en.wikipedia.org/wiki/Special:BookSources/0-19-850756-9).
7. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-7) John David Jackson (1999). [*Classical Electrodynamics*](https://archive.org/details/classicalelectro00jack_697). John Wiley & Sons. p. [604](https://archive.org/details/classicalelectro00jack_697/page/n627). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-19-850756-9](https://en.wikipedia.org/wiki/Special:BookSources/0-19-850756-9).
8. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-London_1948_8-0) London, F. (September 1, 1948). ["On the Problem of the Molecular Theory of Superconductivity"](https://journals.aps.org/pr/abstract/10.1103/PhysRev.74.562). *Physical Review*. **74** (5): 562–573. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1948PhRv...74..562L](https://scixplorer.org/abs/1948PhRv...74..562L). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRev.74.562](https://doi.org/10.1103%2FPhysRev.74.562).
9. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-9) Michael Tinkham (1996). [*Introduction to Superconductivity*](https://archive.org/details/introductiontosu00tink_948). McGraw-Hill. p. [6](https://archive.org/details/introductiontosu00tink_948/page/n23). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-064878-6](https://en.wikipedia.org/wiki/Special:BookSources/0-07-064878-6).
10. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-Bardeen_1951_10-0) Bardeen, J. (February 1, 1951). ["Choice of Gauge in London's Approach to the Theory of Superconductivity"](https://link.aps.org/doi/10.1103/PhysRev.81.469.2). *Physical Review*. **81** (3): 469–470. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1951PhRv...81..469B](https://scixplorer.org/abs/1951PhRv...81..469B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRev.81.469.2](https://doi.org/10.1103%2FPhysRev.81.469.2).
11. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-11) (The displacement is ignored because it is assumed that electric field only varies slowly with respect to time, and the term is already suppressed by a factor of *c*.)
12. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-Michael_Tinkham_1996_5_12-0) Michael Tinkham (1996). [*Introduction to Superconductivity*](https://archive.org/details/introductiontosu00tink_948). McGraw-Hill. p. [5](https://archive.org/details/introductiontosu00tink_948/page/n22). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-064878-6](https://en.wikipedia.org/wiki/Special:BookSources/0-07-064878-6).
13. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-13) John David Jackson (1999). [*Classical Electrodynamics*](https://archive.org/details/classicalelectro00jack_449). John Wiley & Sons. pp. [603](https://archive.org/details/classicalelectro00jack_449/page/n602)–604. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-19-850756-9](https://en.wikipedia.org/wiki/Special:BookSources/0-19-850756-9).
14. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-Tinkham_14-0) Michael Tinkham (1996). [*Introduction to Superconductivity*](https://archive.org/details/introductiontosu00tink_948). McGraw-Hill. pp. [5](https://archive.org/details/introductiontosu00tink_948/page/n22)–6. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-064878-6](https://en.wikipedia.org/wiki/Special:BookSources/0-07-064878-6).
15. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-15) L. D. Landau and E. M. Lifshitz (1977). *Quantum Mechanics- Non-relativistic Theory*. Butterworth-Heinemann. pp. 455–458. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7506-3539-8](https://en.wikipedia.org/wiki/Special:BookSources/0-7506-3539-8).
16. [↑](https://en.wikipedia.org/wiki/London_equations#cite_ref-16) Tinkham p.5: "This theorem is apparently unpublished, though famous."
