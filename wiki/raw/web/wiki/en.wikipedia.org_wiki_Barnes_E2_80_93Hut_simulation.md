---
source_url: https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation
ingested: 2026-12-28
kind: web-capture
title: "Barnes–Hut simulation"
sha256: ddd38b898618a0a0338ebb0eeda8310475403e3cb03c6864256e42ff0b0a4ec5
---
# Barnes–Hut simulation

The **Barnes–Hut simulation** (named after Joshua Barnes and [Piet Hut](https://en.wikipedia.org/wiki/Piet_Hut)) is an [approximation algorithm](https://en.wikipedia.org/wiki/Approximation_algorithm) for performing an [*n*-body simulation](https://en.wikipedia.org/wiki/N-body_simulation). It is notable for having [order](https://en.wikipedia.org/wiki/Big_O_notation) O(*n* log *n*) compared to a direct-sum algorithm which would be O(*n*<sup>2</sup>).[\[1\]](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation#cite_note-1)

The simulation volume is usually divided up into cubic cells via an [octree](https://en.wikipedia.org/wiki/Octree) (in a three-dimensional space), so that only [particles](https://en.wikipedia.org/wiki/Point_particle) from nearby cells need to be treated individually, and particles in distant cells can be treated as a single large particle centered at the cell's [center of mass](https://en.wikipedia.org/wiki/Center_of_mass) (or as a low-order [multipole expansion](https://en.wikipedia.org/wiki/Multipole_expansion)). This can dramatically reduce the number of particle pair interactions that must be computed.

Some of the most demanding [high-performance computing](https://en.wikipedia.org/wiki/High-performance_computing) projects perform [computational astrophysics](https://en.wikipedia.org/wiki/Computational_astrophysics) using the Barnes–Hut treecode algorithm, such as [DEGIMA](https://en.wikipedia.org/wiki/DEGIMA).[\[2\]](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation#cite_note-2)<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=1)\]

### The Barnes–Hut tree

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=2)\]

In a three-dimensional [*N*-body simulation](https://en.wikipedia.org/wiki/N-body_simulation), the Barnes–Hut algorithm [recursively](<https://en.wikipedia.org/wiki/Recursion_(computer_science)>) divides the *n* bodies into groups by storing them in an [octree](https://en.wikipedia.org/wiki/Octree) (or a [quad-tree](https://en.wikipedia.org/wiki/Quadtree) in a 2D simulation). Each [node](<https://en.wikipedia.org/wiki/Node_(graph_theory)>) in this tree represents a region of the three-dimensional space. 
The topmost node represents the whole space, and its eight children represent the eight [octants](https://en.wikipedia.org/wiki/Cartesian_coordinate_system#Quadrants_and_octants) of the space. The space is recursively subdivided into octants until each subdivision contains 0 or 1 bodies (some regions do not have bodies in all of their octants). 
There are two types of nodes in the octree: internal and external nodes. An external node has no children and is either empty or represents a single body. Each internal node represents the group of bodies beneath it, and stores the [center of mass](https://en.wikipedia.org/wiki/Center_of_mass) and the total mass of all its children bodies.

- Particle distribution resembling two neighboring galaxies.
- Complete Barnes–Hut tree. (Nodes that do not contain particles are not drawn)
- Nodes of the Barnes–Hut tree used for calculating the force acting on a particle at the point of origin.
- N-body simulation based on the Barnes–Hut algorithm.

### Calculating the force acting on a body

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=3)\]

To calculate the [net force](https://en.wikipedia.org/wiki/Net_force) on a particular body, the nodes of the tree are traversed, starting from the root. If the center of mass of an internal node is sufficiently far from the body, the bodies contained in that part of the tree are treated as a single particle whose position and mass is respectively the center of mass and total mass of the internal node. If the internal node is sufficiently close to the body, the process is repeated for each of its children.

Whether a node is or isn't sufficiently far away from a body, depends on the quotient , where *s* is the width of the region represented by the internal node, and *d* is the distance between the body and the node's center of mass. The node is sufficiently far away when this ratio is smaller than a threshold value *θ*. The parameter *θ* determines the accuracy of the simulation; larger values of *θ* increase the speed of the simulation but decreases its accuracy. If *θ* = 0, no internal node is treated as a single body and the algorithm degenerates to a direct-sum algorithm.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=4)\]

## References and sources

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=5)\]

- References

1. [↑](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation#cite_ref-1) Pfalzner, Susanne; Gibbon, Paul (1996). [*Many-body tree methods in physics*](https://archive.org/details/manybodytreemeth00pfal_902). Cambridge \[u.a.\]: [Cambridge Univ. Press](https://en.wikipedia.org/wiki/Cambridge_Univ._Press). pp. [2](https://archive.org/details/manybodytreemeth00pfal_902/page/n9), 3. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-49564-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-49564-6).
2. [↑](https://en.wikipedia.org/wiki/Barnes%E2%80%93Hut_simulation#cite_ref-2) Hamada, Tsuyoshi; Nitadori, Keigo; Benkrid, Khaled; Ohno, Yousuke; Morimoto, Gentaro; Masada, Tomonari; Shibata, Yuichiro; Oguri, Kiyoshi; Taiji, Makoto (2009). ["A novel multiple-walk parallel algorithm for the Barnes–Hut treecode on GPUs – towards cost effective, high performance N-body simulation"](http://link.springer.com/10.1007/s00450-009-0089-1). *Computer Science - Research and Development*. **24** (1–2): 21–31. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00450-009-0089-1](https://doi.org/10.1007%2Fs00450-009-0089-1). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1865-2034](https://search.worldcat.org/issn/1865-2034). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [31071570](https://api.semanticscholar.org/CorpusID:31071570).

- Sources

- J. Barnes & P. Hut (December 1986). "A hierarchical O(*N* log *N*) force-calculation algorithm". *Nature*. **324** (4): 446–449. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1986Natur.324..446B](https://scixplorer.org/abs/1986Natur.324..446B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1038/324446a0](https://doi.org/10.1038%2F324446a0). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [4267861](https://api.semanticscholar.org/CorpusID:4267861).
- J. Dubinski (October 1996). "A Parallel Tree Code". *New Astronomy*. **1** (2): 133–147. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[astro-ph/9603097v1](https://arxiv.org/abs/astro-ph/9603097v1). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1996NewA....1..133D](https://scixplorer.org/abs/1996NewA....1..133D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S1384-1076(96)00009-7](https://doi.org/10.1016%2FS1384-1076%2896%2900009-7). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119464486](https://api.semanticscholar.org/CorpusID:119464486).
- U. Becciani; R. Ansalonib; V. Antonuccio-Delogua; G. Erbaccic; M. Gamberaa & A. Pagliarod (October 1997). "A parallel tree code for large *N*-body simulation: dynamic load balance and data distribution on a CRAY T3D system". *Computer Physics Communications*. **106** (1–2): 105–113. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[physics/9709003](https://arxiv.org/abs/physics/9709003). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1997CoPhC.106..105B](https://scixplorer.org/abs/1997CoPhC.106..105B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0010-4655(97)00102-1](https://doi.org/10.1016%2FS0010-4655%2897%2900102-1). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [18428101](https://api.semanticscholar.org/CorpusID:18428101).
- T. Ventimiglia & K. Wayne. ["The Barnes–Hut Algorithm"](http://arborjs.org/docs/barnes-hut). Retrieved 30 March 2012.

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Barnes%E2%80%93Hut_simulation&action=edit&section=6)\]

- [Treecodes, J. Barnes](http://ifa.hawaii.edu/~barnes/software.html)
- [Parallel TreeCode](http://www.cita.utoronto.ca/~dubinski/treecode/treecode.html) [Archived](https://web.archive.org/web/20130402125257/http://www.cita.utoronto.ca/~dubinski/treecode/treecode.html) 2013-04-02 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [HTML5/JavaScript Example Graphical Barnes–Hut Simulation](https://web.archive.org/web/20140413142523/http://www.andrew.cmu.edu/user/sameera/demos/BNtree/)
- [PEPC – The Pretty Efficient Parallel Coulomb solver](http://www.fz-juelich.de/ias/jsc/pepc), an open-source parallel Barnes–Hut tree code with exchangeable interaction kernel for a multitude of applications
- [Parallel GPU N-body simulation program with fast stackless particles tree traversal](https://github.com/drons/nbody)
- at beltoforion.de
