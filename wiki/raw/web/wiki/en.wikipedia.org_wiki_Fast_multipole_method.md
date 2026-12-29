---
source_url: https://en.wikipedia.org/wiki/Fast_multipole_method
ingested: 2026-12-28
kind: web-capture
title: "Fast multipole method"
sha256: c5edb90308d567f68fde90479ee6937edc7fb4fed502ea78037b21e855e8bfd6
---
# Fast multipole method

The **fast multipole method** (**FMM**) is a [numerical](https://en.wikipedia.org/wiki/Numerical_analysis) technique that was developed to speed up the calculation of long-ranged forces in the [*n*-body problem](https://en.wikipedia.org/wiki/N-body_problem). It does this by expanding the system [Green's function](<https://en.wikipedia.org/wiki/Green's_function_(many-body_theory)>) using a [multipole expansion](https://en.wikipedia.org/wiki/Multipole_expansion), which allows one to group sources that lie close together and treat them as if they were a single source.[\[1\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-1)

The FMM has also been applied in accelerating the [iterative solver](https://en.wikipedia.org/wiki/Iterative_solver) in the [method of moments](<https://en.wikipedia.org/wiki/Method_of_moments_(electromagnetics)>) (MoM) as applied to [computational electromagnetics](https://en.wikipedia.org/wiki/Computational_electromagnetics) problems,<sup>[\[2\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-2)</sup> and in particular in [computational bioelectromagnetism](https://en.wikipedia.org/wiki/Charge_based_boundary_element_fast_multipole_method). The FMM was first introduced in this manner by [Leslie Greengard](https://en.wikipedia.org/wiki/Leslie_Greengard) and [Vladimir Rokhlin Jr.](https://en.wikipedia.org/wiki/Vladimir_Rokhlin_Jr.)<sup>[\[3\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-3)</sup> and is based on the [multipole expansion](https://en.wikipedia.org/wiki/Multipole_expansion) of the vector [Helmholtz equation](https://en.wikipedia.org/wiki/Helmholtz_equation). By treating the interactions between far-away basis functions using the FMM, the corresponding matrix elements do not need to be explicitly stored, resulting in a significant reduction in required memory. If the FMM is then applied in a hierarchical manner, it can improve the complexity of matrix-vector products in an iterative solver from  to  in finite arithmetic, i.e., given a tolerance , the matrix-vector product is guaranteed to be within a tolerance  The dependence of the complexity on the tolerance  is , i.e., the complexity of FMM is . This has expanded the area of applicability of the MOM to far greater problems than were previously possible.

The FMM, introduced by Rokhlin Jr. and Greengard has been said to be one of the top ten [algorithms](https://en.wikipedia.org/wiki/Algorithm) of the 20th century.<sup>[\[4\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-4)</sup> The FMM algorithm reduces the complexity of matrix-vector multiplication involving a certain type of dense matrix which can arise out of many physical systems.

The FMM has also been applied for efficiently treating the Coulomb interaction in the [Hartree–Fock method](https://en.wikipedia.org/wiki/Hartree–Fock_method) and [density functional theory](https://en.wikipedia.org/wiki/Density_functional_theory) calculations in [quantum chemistry](https://en.wikipedia.org/wiki/Quantum_chemistry).[\[5\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-5)[\[6\]](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_note-6)

## Sketch of the algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=1)\]

In its simplest form, the fast multipole method seeks to evaluate the following function: where are a set of poles, and are the corresponding pole weights on a set of points with . This is the one-dimensional form of the problem, but the algorithm can be easily generalized to multiple dimensions and kernels other than .

Naively, evaluating  on  points requires  operations. The crucial observation behind the fast multipole method is that if the distance between  and  is large enough, then  is well-approximated by a [polynomial](https://en.wikipedia.org/wiki/Polynomial). Specifically, let  be the [Chebyshev nodes](https://en.wikipedia.org/wiki/Chebyshev_nodes) of order  and let  be the corresponding [Lagrange basis polynomials](https://en.wikipedia.org/wiki/Lagrange_polynomial). One can show that the interpolating polynomial
converges quickly with polynomial order, , provided that the pole is far enough away from the region of interpolation,  and . This is known as the "local expansion".

The speed-up of the fast multipole method derives from this interpolation: provided that all the poles are "far away", we evaluate the sum only on the Chebyshev nodes at a cost of , and then interpolate it onto all the desired points at a cost of :

Since , where is the numerical tolerance, the total cost is .

To ensure that the poles are indeed well-separated, one recursively subdivides the unit interval such that only poles end up in each interval. One then uses the explicit formula within each interval and interpolation for all intervals that are well-separated. This does not spoil the scaling, since one needs at most levels within the given tolerance.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=2)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=3)\]

1. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-1) Rokhlin, Vladimir (1985). "[Rapid Solution of Integral Equations of Classic Potential Theory](https://www.sciencedirect.com/science/article/pii/0021999185900026)." J. Computational Physics Vol. 60, pp. 187–207.
2. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-2) [Nader Engheta](https://en.wikipedia.org/wiki/Nader_Engheta), William D. Murphy, [Vladimir Rokhlin](<https://en.wikipedia.org/wiki/Vladimir_Rokhlin_(American_scientist)>), and [Marius Vassiliou](https://en.wikipedia.org/wiki/Marius_Vassiliou) (1992), “The Fast Multipole Method for Electromagnetic Scattering Computation,” IEEE Transactions on Antennas and Propagation 40, 634–641.
3. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-3) ["The Fast Multipole Method"](https://web.archive.org/web/20110603231158/http://www-theor.ch.cam.ac.uk/people/ross/thesis/node97.html). Archived from [the original](http://www-theor.ch.cam.ac.uk/people/ross/thesis/node97.html) on 2011-06-03. Retrieved 2010-12-10.
4. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-4) [Cipra, Barry Arthur](https://en.wikipedia.org/wiki/Barry_Arthur_Cipra) (May 16, 2000). ["The Best of the 20th Century: Editors Name Top 10 Algorithms"](https://web.archive.org/web/20180920011143/https://archive.siam.org/news/news.php?id=637). *SIAM News*. **33** (4). [Society for Industrial and Applied Mathematics](https://en.wikipedia.org/wiki/Society_for_Industrial_and_Applied_Mathematics): 2. Archived from [the original](https://archive.siam.org/news/news.php?id=637) on September 20, 2018. Retrieved February 27, 2019.
5. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-5) White, Christopher A.; Johnson, Benny G.; Gill, Peter M.W.; Head-Gordon, Martin (November 1994). "The continuous fast multipole method". *Chemical Physics Letters*. **230** (1–2): 8–16. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0009-2614(94)01128-1](https://doi.org/10.1016%2F0009-2614%2894%2901128-1).
6. [↑](https://en.wikipedia.org/wiki/Fast_multipole_method#cite_ref-6) White, Christopher A.; Johnson, Benny G.; Gill, Peter M.W.; Head-Gordon, Martin (May 1996). "Linear scaling density functional calculations via the continuous fast multipole method". *Chemical Physics Letters*. **253** (3–4): 268–278. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0009-2614(96)00175-3](https://doi.org/10.1016%2F0009-2614%2896%2900175-3).

## Further reading

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=4)\]

- Yijun Liu: *Fast Multipole Boundary Element Method: Theory and Applications in Engineering*, Cambridge Univ. Press, ISBN 978-0-521-11659-6 (2009).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=5)\]

- Gibson, Walton C. *The Method of Moments in Electromagnetics* (3rd ed.), Chapman & Hall/CRC, 2021. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780367365066](https://en.wikipedia.org/wiki/Special:BookSources/9780367365066).
- [Abstract of Greengard and Rokhlin's original paper](http://portal.acm.org/citation.cfm?id=36901)
- [A short course on fast multipole methods](http://math.nyu.edu/faculty/greengar/shortcourse_fmm.pdf) by Rick Beatson and Leslie Greengard.
- [JAVA Animation of the Fast Multipole Method](http://www.umiacs.umd.edu/~ramani/cmsc878R/fmmdemo2.jar) Nice animation of the Fast Multipole Method with different adaptations.

### Free software

\[
[edit](https://en.wikipedia.org/w/index.php?title=Fast_multipole_method&action=edit&section=6)\]

- [Puma-EM](https://sourceforge.net/projects/puma-em/) A high performance, parallelized, open source Method of Moments / Multilevel Fast Multipole Method electromagnetics code.
- [KIFMM3d](http://www.harperlangston.com/kifmm3d/documentation/index.html) The Kernel-Independent Fast Multipole 3d Method (kifmm3d) is a new FMM implementation which does not require the explicit multipole expansions of the underlying kernel, and it is based on kernel evaluations.
- [PVFMM](https://github.com/dmalhotra/pvfmm) An optimized parallel implementation of KIFMM for computing potentials from particle and volume sources.
- [FastBEM](http://www.yijunliu.com/Software) Free fast multipole boundary element programs for solving 2D/3D potential, elasticity, stokes flow and acoustic problems.
- [FastFieldSolvers](http://www.fastfieldsolvers.com) maintains the distribution of the tools, called FastHenry and FastCap, developed at M.I.T. for the solution of Maxwell equations and extraction of circuit parasites (inductance and capacitance) using the FMM.
- [ExaFMM](https://github.com/exafmm/exafmm) ExaFMM is a CPU/GPU capable 3D FMM code for Laplace/Helmholtz kernels that focuses on parallel scalability.
- [ScalFMM](http://scalfmm-public.gforge.inria.fr/doc/) [Archived](https://web.archive.org/web/20170502145137/http://scalfmm-public.gforge.inria.fr/doc/) 2017-05-02 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) ScalFMM is a C++ software library developed at [Inria](https://en.wikipedia.org/wiki/Inria) Bordeaux with high emphasis on genericity and parallelization (using [OpenMP](https://en.wikipedia.org/wiki/OpenMP)/[MPI](https://en.wikipedia.org/wiki/Message_Passing_Interface)).
- [DASHMM](https://jacksondebuhr.github.io/dashmm/) DASHMM is a C++ Software library developed at Indiana University using Asynchronous Multi-Tasking HPX-5 [runtime system](https://en.wikipedia.org/wiki/Runtime_system). It provides a unified execution on shared and distributed memory computers and provides 3D Laplace, Yukawa, and Helmholtz kernels.
- [RECFMM](https://zhang416.github.io/recfmm/) Adaptive FMM with dynamic parallelism on multicores.
- [FMM3D](https://fmm3d.readthedocs.io/en/latest/) A library for efficient 3D N-body interaction computation on multicore machines.
