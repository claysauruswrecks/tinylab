---
source_url: https://en.wikipedia.org/wiki/Kuramoto_model
ingested: 2026-12-28
kind: web-capture
title: "Kuramoto model"
sha256: d51de714e40320bb2886692a254ea4848ca2956ccf08d17458d6486ea9390d62
---
# Kuramoto model

The **Kuramoto model** (or **Kuramoto–Daido model**), first proposed by [Yoshiki Kuramoto](https://en.wikipedia.org/wiki/Yoshiki_Kuramoto) (蔵本 由紀, *Kuramoto Yoshiki*),[\[1\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-1)<sup>[\[2\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-2)</sup> is a [mathematical model](https://en.wikipedia.org/wiki/Mathematical_model) used in describing [synchronization](https://en.wikipedia.org/wiki/Synchronization). More specifically, it is a model for the behavior of a large set of coupled [oscillators](https://en.wikipedia.org/wiki/Oscillators).[\[3\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-Strogatz-2000-3)<sup>[\[4\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-4)</sup> Its formulation was motivated by the behavior of systems of [chemical](https://en.wikipedia.org/wiki/Chemical) and [biological](https://en.wikipedia.org/wiki/Biological_process) oscillators, and it has found widespread applications in areas such as [neuroscience](https://en.wikipedia.org/wiki/Neural_oscillation#Mathematical_description)[\[5\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-Understanding_the_dynamics_of_biolo-5)[\[6\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-6)[\[7\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-7)<sup>[\[8\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-8)</sup> and oscillating flame dynamics.[\[9\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-9)<sup>[\[10\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-10)</sup> Kuramoto was quite surprised when the behavior of some physical systems, namely coupled arrays of [Josephson junctions](https://en.wikipedia.org/wiki/Josephson_junctions), followed his model.[\[11\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-11)

The model makes several assumptions, including that there is weak coupling, that the oscillators are identical or nearly identical, and that interactions depend sinusoidally on the phase difference between each pair of objects.

## Definition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=1)\]

In the most popular version of the Kuramoto model, each of the oscillators is considered to have its own intrinsic [natural frequency](https://en.wikipedia.org/wiki/Natural_frequency) , and each is [coupled](<https://en.wikipedia.org/wiki/Coupling_(physics)>) equally to all other oscillators. Surprisingly, this fully [nonlinear](https://en.wikipedia.org/wiki/Nonlinear_system) model can be solved exactly in the limit of infinite oscillators, *N* → ∞;<sup>[\[5\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-Understanding_the_dynamics_of_biolo-5)</sup> alternatively, using self-consistency arguments, one may obtain [steady-state](https://en.wikipedia.org/wiki/Steady-state) solutions of the [order parameter](https://en.wikipedia.org/wiki/Order_parameter).<sup>[\[3\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-Strogatz-2000-3)</sup> 
The most popular form of the model has the following [governing equations](https://en.wikipedia.org/wiki/Governing_equation):
where the system is composed of *N* [limit-cycle](https://en.wikipedia.org/wiki/Limit-cycle) oscillators, with phases  and coupling constant *K*.

Noise can be added to the system. In that case, the original equation is altered to where is the fluctuation and a function of time. If the noise is considered to be white noise, then with denoting the strength of noise.

## Transformation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=2)\]

The transformation that allows this model to be solved exactly (at least in the *N* → ∞ limit) is as follows:

Define the "order" parameters *r* and *ψ* as

  .

Here *r* represents the phase-[coherence](<https://en.wikipedia.org/wiki/Coherence_(physics)>) of the population of oscillators and *ψ* indicates the average phase. Substituting in the equation gives

  .

Thus the oscillators' equations are no longer explicitly coupled; instead the order parameters govern the behavior. A further transformation is usually done, to a rotating frame in which the statistical average of phases over all oscillators is zero (i.e. ). Finally, the governing equation becomes

  .

## Large *N* limit

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=3)\]

Now consider the case as *N* tends to infinity. Take the distribution of intrinsic natural frequencies as *g*(*ω*) (assumed [normalized](https://en.wikipedia.org/wiki/Normalization_constant)).  Then assume that the density of oscillators at a given phase *θ*, with given natural frequency *ω*, at time *t* is .  Normalization requires that

The [continuity equation](https://en.wikipedia.org/wiki/Continuity_equation) for oscillator density will be

where *v* is the [drift velocity](https://en.wikipedia.org/wiki/Drift_velocity) of the oscillators given by taking the infinite-*N* limit in the transformed governing equation, such that

Finally, the definition of the order parameters must be rewritten for the continuum (infinite *N*) limit.  must be replaced by its ensemble average (over all ) and the sum must be replaced by an integral, to give

### Solutions for the large *N* limit

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=4)\]

The [incoherent](<https://en.wikipedia.org/wiki/Coherence_(physics)>) state with all oscillators drifting randomly corresponds to the solution . In that case , and there is no coherence among the oscillators. They are uniformly distributed across all possible phases, and the population is in a statistical [steady-state](https://en.wikipedia.org/wiki/Steady-state) (although individual oscillators continue to change phase in accordance with their intrinsic *ω*).

When coupling *K* is sufficiently strong, a fully synchronized solution is possible. In the fully synchronized state, all the oscillators share a common frequency, although their phases can be different.

A solution for the case of partial synchronization yields a state in which only some oscillators (those near the ensemble's mean natural frequency) synchronize; other oscillators drift incoherently. Mathematically, the state has

for locked oscillators, and

for drifting oscillators. The cutoff occurs when .

When  is unimodal and symmetric, then a stable state solution for the system is As coupling increases, there is a critical value  such that when , the long-term average of , but when , where  is small, then .[\[12\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-12)[\[3\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-Strogatz-2000-3)

## Small *N* cases

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=5)\]

When N is small, the solutions given above breaks down, as the continuum approximation cannot be used.

The N=2 case is trivial. In the rotating frame , and so the system is described exactly by the angle between the two oscillators: . When , the angle cycles around the circle (that is, the fast oscillator keeps lapping around the slow oscillator). When , the angle falls into a stable attractor (that is, the two oscillators lock in phase). Similarly, the state space of the N=3 case is a 2-dimensional torus, and so the system evolves as a flow on the 2-torus, which cannot be chaotic.

Chaos first occurs when N=4. For some settings of , the system has a [strange attractor](https://en.wikipedia.org/wiki/Strange_attractor).[\[13\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-13)

A related case for N=2 is the [circle map](https://en.wikipedia.org/wiki/Circle_map) or [phase-locked loop](https://en.wikipedia.org/wiki/Phase-locked_loop). In this model, one of the oscillators is driven at a fixed frequency (and thus no longer free to vary), while the other, weakly coupled to the driver, is free to spin arbitrarily.

## Connection to Hamiltonian systems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=6)\]

The dissipative Kuramoto model is contained<sup>[\[14\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-14)</sup> in certain conservative [Hamiltonian systems](https://en.wikipedia.org/wiki/Hamiltonian_mechanics) with [Hamiltonian](https://en.wikipedia.org/wiki/Hamilton_function) of the form

After a [canonical transformation](https://en.wikipedia.org/wiki/Canonical_transformation) to action-angle variables with actions  and angles (phases) , exact Kuramoto dynamics emerges on [invariant manifolds](https://en.wikipedia.org/wiki/Invariant_manifold) of constant . With the transformed Hamiltonian

Hamilton's equation of motion become

and

So the manifold with  is invariant because  and the phase dynamics  becomes the dynamics of the Kuramoto model (with the same coupling constants for ). The class of Hamiltonian systems characterizes certain quantum-classical systems including [Bose–Einstein condensates](https://en.wikipedia.org/wiki/Bose–Einstein_condensate).

## Variations of the models

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=7)\]

There are a number of types of variations that can be applied to the original model presented above. Some models change the [topological structure](https://en.wikipedia.org/wiki/Topological_space), others allow for heterogeneous weights, and other changes are more related to models that are inspired by the Kuramoto model but do not have the same functional form.

### Variations of network topology

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=8)\]

Beside the original model, which has an all-to-all topology, a sufficiently dense [complex network](https://en.wikipedia.org/wiki/Complex_network)-like topology is amenable to the mean-field treatment used in the solution of the original model<sup>[\[15\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-15)</sup> (see [Transformation](https://en.wikipedia.org/wiki/Kuramoto_model#Transformation) and [Large *N* limit](https://en.wikipedia.org/wiki/Kuramoto_model#Large_N_limit) above for more info). Network topologies such as rings and coupled populations support chimera states.<sup>[\[16\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-16)</sup> One also may ask for the behavior of models in which there are intrinsically local, like one-dimensional topologies which the chain and the ring are prototypical examples. In such topologies, in which the coupling is not scalable according to 1/*N*, it is not possible to apply the canonical mean-field approach, so one must rely upon case-by-case analysis, making use of symmetries whenever it is possible, which may give basis for abstraction of general principles of solutions.

Uniform synchrony, waves and spirals can readily be observed in two-dimensional Kuramoto networks with diffusive local coupling. The stability of waves in these models can be determined analytically using the methods of Turing stability analysis.<sup>[\[17\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-17)</sup> Uniform synchrony tends to be stable when the local coupling is everywhere positive whereas waves arise when the long-range connections are negative (inhibitory surround coupling). Waves and synchrony are connected by a topologically distinct branch of solutions known as ripple.<sup>[\[18\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-18)</sup> These are low-amplitude spatially-periodic deviations that emerge from the uniform state (or the wave state) via a [Hopf bifurcation](https://en.wikipedia.org/wiki/Hopf_bifurcation).<sup>[\[19\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-19)</sup> The existence of ripple solutions was predicted (but not observed) by Wiley, Strogatz and [Girvan](https://en.wikipedia.org/wiki/Michelle_Girvan),<sup>[\[20\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-:0-20)</sup> who called them multi-twisted q-states.

The topology on which the Kuramoto model is studied can be made adaptive<sup>[\[21\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-21)</sup> by use of [fitness model](<https://en.wikipedia.org/wiki/Fitness_model_(network_theory)>) showing enhancement of synchronization and [percolation](https://en.wikipedia.org/wiki/Neuropercolation) in a self-organised way.

A graph with the minimal degree at least  will be connected nevertheless for a graph to synchronize a little more it is required for such case it is known that there is critical connectivity threshold  such that any graph on  nodes with minimum degree  must globally synchronise.for  large enough. The minimum[\[20\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-:0-20)<sup>[\[22\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-22)</sup> maximum<sup>[\[23\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-23)</sup> are known to lie between .

Similarly it is known that [Erdős-Rényi graphs](https://en.wikipedia.org/wiki/Erdős–Rényi_model) with edge probability precisely  as  goes to infinity will be connected and it has been conjectured<sup>[\[24\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-24)</sup> that this value is too the number at which these random graphs undergo synchronization which a 2022 preprint claims to have proved.[\[25\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-25)[\[26\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-26)

### Variations of network topology and network weights: from vehicle coordination to brain synchronization

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=9)\]

Some works in the control community have focused on the Kuramoto model on networks and with heterogeneous weights (i.e. the interconnection strength between any two oscillators can be arbitrary). The dynamics of this model reads as follows:

where  is a nonzero positive real number if oscillator  is connected to oscillator . Such model allows for a more realistic study of, e.g., power grids,<sup>[\[28\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-28)</sup> flocking, schooling, and vehicle coordination.<sup>[\[29\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-29)</sup> In the work from Dörfler and colleagues, several theorems provide rigorous conditions for phase and frequency synchronization of this model. Further studies, motivated by experimental observations in neuroscience, focus on deriving analytical conditions for cluster synchronization of heterogeneous Kuramoto oscillators on arbitrary network topologies.[\[30\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-30)

Since the Kuramoto model seems to play a key role in assessing synchronization phenomena in the brain,<sup>[\[31\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-31)</sup> theoretical conditions that support empirical findings may pave the way for a deeper understanding of neuronal synchronization phenomena.

### Variations of the phase interaction function

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=10)\]

Kuramoto approximated the phase interaction between any two oscillators by its first Fourier component, namely , where . Better approximations can be obtained by including higher-order Fourier components,

  ,

where parameters  and  must be estimated. For example, synchronization among a network of weakly-coupled [Hodgkin–Huxley neurons](https://en.wikipedia.org/wiki/Hodgkin–Huxley_model) can be replicated using coupled oscillators that retain the first four Fourier components of the interaction function.<sup>[\[32\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-32)</sup> The introduction of higher-order phase interaction terms can also induce interesting dynamical phenomena such as partially synchronized states,[\[33\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-33)[heteroclinic cycles](https://en.wikipedia.org/wiki/Heteroclinic_cycle),<sup>[\[34\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-34)</sup> and [chaotic dynamics](https://en.wikipedia.org/wiki/Chaos_theory).[\[35\]](https://en.wikipedia.org/wiki/Kuramoto_model#cite_note-35)

## Availability

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=11)\]

- [pyclustering](https://github.com/annoviko/pyclustering) library includes a Python and C++ implementation of the Kuramoto model and its modifications. Also the library consists of oscillatory networks (for [cluster analysis](https://en.wikipedia.org/wiki/Cluster_analysis), pattern recognition, [graph coloring](https://en.wikipedia.org/wiki/Graph_coloring), [image segmentation](https://en.wikipedia.org/wiki/Image_segmentation)) that are based on the Kuramoto model and phase oscillator.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=12)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=13)\]

1. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-1) Kuramoto, Yoshiki (1975). H. Araki (ed.). *Lecture Notes in Physics, International Symposium on Mathematical Problems in Theoretical Physics*. Vol. 39. Springer-Verlag, New York. p. 420.
2. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-2) Kuramoto Y (1984). *Chemical Oscillations, Waves, and Turbulence*. New York, NY: Springer-Verlag.
3. [1](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-Strogatz-2000_3-0) [2](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-Strogatz-2000_3-1) [3](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-Strogatz-2000_3-2) [Strogatz, Steven H.](https://en.wikipedia.org/wiki/Steven_Strogatz) (2000). ["From Kuramoto to Crawford: Exploring the onset of synchronization in populations of coupled oscillators"](https://www.stevenstrogatz.com/articles/from-kuramoto-to-crawford-exploring-the-onset-of-synchronization-in-populations-of-coupled-oscillators-pdf). *Physica D*. **143** (1–4): 1–20. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2000PhyD..143....1S](https://scixplorer.org/abs/2000PhyD..143....1S). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0167-2789(00)00094-4](https://doi.org/10.1016%2FS0167-2789%2800%2900094-4). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16668746](https://api.semanticscholar.org/CorpusID:16668746). Retrieved 2024-01-04.
4. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-4) Acebrón, Juan A.; Bonilla, L. L.; Vicente, Pérez; Conrad, J.; Ritort, Félix; Spigler, Renato (2005). ["The Kuramoto model: A simple paradigm for synchronization phenomena"](http://scala.uc3m.es/publications_MANS/PDF/finalKura.pdf) (PDF). *Reviews of Modern Physics*. **77** (1): 137–185. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2005RvMP...77..137A](https://scixplorer.org/abs/2005RvMP...77..137A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/RevModPhys.77.137](https://doi.org/10.1103%2FRevModPhys.77.137). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[2445/12768](https://hdl.handle.net/2445%2F12768).
5. [1](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-Understanding_the_dynamics_of_biolo_5-0) [2](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-Understanding_the_dynamics_of_biolo_5-1) Bick, Christian; Goodfellow, Marc; Laing, Carlo R.; Martens, Erik A. (2020). ["Understanding the dynamics of biological and neural oscillator networks through exact mean-field reductions: a review"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7253574). *Journal of Mathematical Neuroscience*. **10** (1): 9. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1902.05307](https://arxiv.org/abs/1902.05307). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1186/s13408-020-00086-9](https://doi.org/10.1186%2Fs13408-020-00086-9). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [7253574](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7253574). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [32462281](https://pubmed.ncbi.nlm.nih.gov/32462281).
6. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-6) Cumin, D.; Unsworth, C. P. (2007). "Generalising the Kuromoto model for the study of neuronal synchronisation in the brain". *Physica D*. **226** (2): 181–196. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2007PhyD..226..181C](https://scixplorer.org/abs/2007PhyD..226..181C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.physd.2006.12.004](https://doi.org/10.1016%2Fj.physd.2006.12.004). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[2292/2666](https://hdl.handle.net/2292%2F2666).
7. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-7) Breakspear M, Heitmann S, Daffertshofer A (2010). ["Generative models of cortical oscillations: Neurobiological implications of the Kuramoto model"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2995481). *Front Hum Neurosci*. **4** (190): 190. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3389/fnhum.2010.00190](https://doi.org/10.3389%2Ffnhum.2010.00190). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2995481](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2995481). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [21151358](https://pubmed.ncbi.nlm.nih.gov/21151358).
8. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-8) Cabral J, Luckhoo H, Woolrich M, Joensson M, Mohseni H, Baker A, Kringelbach ML, Deco G (2014). ["Exploring mechanisms of spontaneous functional connectivity in MEG: How delayed network interactions lead to structured amplitude envelopes of band-pass filtered oscillations"](https://doi.org/10.1016%2Fj.neuroimage.2013.11.047). *NeuroImage*. **90**: 423–435. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.neuroimage.2013.11.047](https://doi.org/10.1016%2Fj.neuroimage.2013.11.047). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[10230/23081](https://hdl.handle.net/10230%2F23081). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [24321555](https://pubmed.ncbi.nlm.nih.gov/24321555).
9. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-9) Sivashinsky, G.I. (1977). "Diffusional-thermal theory of cellular flames". *Combust. Sci. Technol*. **15** (3–4): 137–146. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/00102207708946779](https://doi.org/10.1080%2F00102207708946779).
10. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-10) Forrester, D.M. (2015). ["Arrays of coupled chemical oscillators"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4652215). *Scientific Reports*. **5** 16994. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1606.01556](https://arxiv.org/abs/1606.01556). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2015NatSR...516994F](https://scixplorer.org/abs/2015NatSR...516994F). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1038/srep16994](https://doi.org/10.1038%2Fsrep16994). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [4652215](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4652215). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [26582365](https://pubmed.ncbi.nlm.nih.gov/26582365).
11. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-11) Steven Strogatz, *Sync: The Emerging Science of Spontaneous Order*, Hyperion, 2003.
12. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-12) Strogatz, Steven H. (1994). ["Norbert Wiener's Brain Waves"](https://link.springer.com/chapter/10.1007/978-3-642-50124-1_7). In Levin, Simon A. (ed.). *Frontiers in Mathematical Biology*. Lecture Notes in Biomathematics. Vol. 100. Berlin, Heidelberg: Springer. pp. 122–138. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-642-50124-1\_7](https://doi.org/10.1007%2F978-3-642-50124-1_7). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-642-50124-1](https://en.wikipedia.org/wiki/Special:BookSources/978-3-642-50124-1).
13. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-13) Maistrenko, Yuri L.; Popovych, Oleksandr V.; Tass, Peter A. (November 2005). ["Chaotic Attractor in the Kuramoto Model"](https://www.worldscientific.com/doi/abs/10.1142/S0218127405014155). *International Journal of Bifurcation and Chaos*. **15** (11): 3457–3466. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2005IJBC...15.3457M](https://scixplorer.org/abs/2005IJBC...15.3457M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1142/S0218127405014155](https://doi.org/10.1142%2FS0218127405014155). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0218-1274](https://search.worldcat.org/issn/0218-1274).
14. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-14) Witthaut, Dirk; Timme, Marc (2014). "Kuramoto Dynamics in Hamiltonian Systems". *Phys. Rev. E*. **90** (3) 032917. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1305.1742](https://arxiv.org/abs/1305.1742). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2014PhRvE..90c2917W](https://scixplorer.org/abs/2014PhRvE..90c2917W). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRevE.90.032917](https://doi.org/10.1103%2FPhysRevE.90.032917). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [25314514](https://pubmed.ncbi.nlm.nih.gov/25314514). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7510614](https://api.semanticscholar.org/CorpusID:7510614).
15. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-15) Rodrigues, F. A.; Peron, T. K.; Jie, P.; Kurths, J. (2016). "The Kuramoto model in complex networks". *Physics Reports*. **610** (1): 1–98. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1511.07139](https://arxiv.org/abs/1511.07139). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2016PhR...610....1R](https://scixplorer.org/abs/2016PhR...610....1R). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.physrep.2015.10.008](https://doi.org/10.1016%2Fj.physrep.2015.10.008). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119290926](https://api.semanticscholar.org/CorpusID:119290926).
16. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-16) Abrams, D. M.; Strogatz, S. H. (2004). "Chimera states for coupled oscillators". *Physical Review Letters*. **93** (17) 174102. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[nlin/0407045](https://arxiv.org/abs/nlin/0407045). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2004PhRvL..93q4102A](https://scixplorer.org/abs/2004PhRvL..93q4102A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/physrevlett.93.174102](https://doi.org/10.1103%2Fphysrevlett.93.174102). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [15525081](https://pubmed.ncbi.nlm.nih.gov/15525081). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [8615112](https://api.semanticscholar.org/CorpusID:8615112).
17. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-17) Kazanci, F.; Ermentrout, B. (2006). "Pattern formation in an array of oscillators with electrical and chemical coupling". *SIAM J Appl Math*. **67** (2): 512–529. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/060661041](https://doi.org/10.1137%2F060661041).
18. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-18) Heitmann, S.; Gong, P.; Breakspear, M. (2012). ["A computational role for bistability and traveling waves in motor cortex"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3438483). *Front Comput Neurosci*. **6** (67): 67. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3389/fncom.2012.00067](https://doi.org/10.3389%2Ffncom.2012.00067). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [3438483](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3438483). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [22973223](https://pubmed.ncbi.nlm.nih.gov/22973223).
19. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-19) Heitmann, S.; Ermentrout, B. (2015). "Synchrony, waves and ripple in spatially coupled Kuramoto oscillators with Mexican hat connectivity". *Biological Cybernetics*. **109** (3): 1–15. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00422-015-0646-6](https://doi.org/10.1007%2Fs00422-015-0646-6). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [25677527](https://pubmed.ncbi.nlm.nih.gov/25677527). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [18561153](https://api.semanticscholar.org/CorpusID:18561153).
20. [1](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-:0_20-0) [2](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-:0_20-1) Wiley, D.; Strogatz, S.; [Girvan, M.](https://en.wikipedia.org/wiki/Michelle_Girvan) (2006). "The size of the sync basin". *Chaos*. **16** (1): 015103. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2006Chaos..16a5103W](https://scixplorer.org/abs/2006Chaos..16a5103W). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1063/1.2165594](https://doi.org/10.1063%2F1.2165594). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [16599769](https://pubmed.ncbi.nlm.nih.gov/16599769). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [21173189](https://api.semanticscholar.org/CorpusID:21173189).
21. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-21) Eom, Y.-H.; Boccaletti, S.; Caldarelli, G. (2016). ["Concurrent enhancement of percolation and synchronization in adaptive networks"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4890019). *Scientific Reports*. **7** 27111: 015103. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1511.05468](https://arxiv.org/abs/1511.05468). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2016NatSR...627111E](https://scixplorer.org/abs/2016NatSR...627111E). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1038/srep27111](https://doi.org/10.1038%2Fsrep27111). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [4890019](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4890019). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [27251577](https://pubmed.ncbi.nlm.nih.gov/27251577).
22. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-22) Canale, Eduardo A. (2022). "From weighted to unweighted graphs in Synchronizing Graph Theory". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2209.06362](https://arxiv.org/abs/2209.06362) \[[math.CO](https://arxiv.org/archive/math.CO)\].
23. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-23) Kassabov, Martin; Strogatz, Steven H.; Townsend, Alex (2021-07-01). ["Sufficiently dense Kuramoto networks are globally synchronizing"](https://pubs.aip.org/cha/article/31/7/073135/342231/Sufficiently-dense-Kuramoto-networks-are-globally). *Chaos: An Interdisciplinary Journal of Nonlinear Science*. **31** (7): 073135. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2105.11406](https://arxiv.org/abs/2105.11406). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2021Chaos..31g3135K](https://scixplorer.org/abs/2021Chaos..31g3135K). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1063/5.0057659](https://doi.org/10.1063%2F5.0057659). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1054-1500](https://search.worldcat.org/issn/1054-1500). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [34340322](https://pubmed.ncbi.nlm.nih.gov/34340322). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [235166315](https://api.semanticscholar.org/CorpusID:235166315).
24. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-24) Ling, Shuyang; Xu, Ruitu; Bandeira, Afonso S. (January 2019). ["On the Landscape of Synchronization Networks: A Perspective from Nonconvex Optimization"](https://epubs.siam.org/doi/10.1137/18M1217644). *SIAM Journal on Optimization*. **29** (3): 1879–1907. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1809.11083](https://arxiv.org/abs/1809.11083). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/18M1217644](https://doi.org/10.1137%2F18M1217644). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1052-6234](https://search.worldcat.org/issn/1052-6234). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [53067184](https://api.semanticscholar.org/CorpusID:53067184).
25. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-25) Abdalla, Pedro; Bandeira, Afonso S.; Kassabov, Martin; Souza, Victor; Strogatz, Steven H.; Townsend, Alex (2026). "Expander graphs are globally synchronizing". *Advances in Mathematics*. **488** 110773. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2210.12788](https://arxiv.org/abs/2210.12788). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.aim.2025.110773](https://doi.org/10.1016%2Fj.aim.2025.110773).
26. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-26) Sloman, Leila (24 July 2023). ["New Proof Shows That 'Expander' Graphs Synchronize"](https://www.quantamagazine.org/new-proof-shows-that-expander-graphs-synchronize-20230724/). *[Quanta Magazine](https://en.wikipedia.org/wiki/Quanta_Magazine)*.
27. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-27) Pantaleone, James (October 2002). ["Synchronization of metronomes"](http://www.math.pitt.edu/~bard/classes/mth3380/syncpapers/metronome.pdf) (PDF). *American Journal of Physics*. **70** (10): 992–1000. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2002AmJPh..70..992P](https://scixplorer.org/abs/2002AmJPh..70..992P). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1119/1.1501118](https://doi.org/10.1119%2F1.1501118).
28. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-28) Filatrella, G.; Nielsen, A.H.; Pedersen, N.F. (2008). ["Analysis of a power grid using a Kuramoto-like model"](https://link.springer.com/article/10.1140/epjb/e2008-00098-8). *The European Physical Journal B*. **61** (4): 485–491. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0705.1305](https://arxiv.org/abs/0705.1305). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1140/epjb/e2008-00098-8](https://doi.org/10.1140%2Fepjb%2Fe2008-00098-8).
29. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-29) Dorfler, F.; Bullo, F. (2014). "Synchronization in complex networks of phase oscillators: A survey". *Automatica*. **50** (6): 1539–1564. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.automatica.2014.04.012](https://doi.org/10.1016%2Fj.automatica.2014.04.012).
30. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-30) Menara, T.; Baggio, G.; Bassett, D.; Pasqualetti, F. (2020). "Stability Conditions for Cluster Synchronizations in Networks of Heterogeneous Kuramoto Oscillators". *IEEE Transactions on Control of Network Systems*. **7** (1): 302–314. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1806.06083](https://arxiv.org/abs/1806.06083). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TCNS.2019.2903914](https://doi.org/10.1109%2FTCNS.2019.2903914). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [73729229](https://api.semanticscholar.org/CorpusID:73729229).
31. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-31) Cabral, J.; Hugues, E.; Sporns, O.; Deco, G. (2011). "Role of local network oscillations in resting-state functional connectivity". *NeuroImage*. **57** (1): 130–139. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.neuroimage.2011.04.010](https://doi.org/10.1016%2Fj.neuroimage.2011.04.010). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [21511044](https://pubmed.ncbi.nlm.nih.gov/21511044). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [13959959](https://api.semanticscholar.org/CorpusID:13959959).
32. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-32) Hansel, D.; Mato, G.; Meunier, C (1993). "Phase Dynamics for Weakly Coupled Hodgkin-Huxley Neurons". *Europhysics Letters*. **23** (5): 367–372. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1993EL.....23..367H](https://scixplorer.org/abs/1993EL.....23..367H). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1209/0295-5075/23/5/011](https://doi.org/10.1209%2F0295-5075%2F23%2F5%2F011). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [250884499](https://api.semanticscholar.org/CorpusID:250884499).
33. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-33) Clusella, Pau; Politi, Antonio; Rosenblum, Michael (2016). "A minimal model of self-consistent partial synchrony". *New Journal of Physics*. **18** (9) 093037. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1607.07178](https://arxiv.org/abs/1607.07178). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2016NJPh...18i3037C](https://scixplorer.org/abs/2016NJPh...18i3037C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1088/1367-2630/18/9/093037](https://doi.org/10.1088%2F1367-2630%2F18%2F9%2F093037). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1367-2630](https://search.worldcat.org/issn/1367-2630). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [126227664](https://api.semanticscholar.org/CorpusID:126227664).
34. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-34) Hansel, D.; Mato, G.; Meunier, C (1993). ["Clustering and slow switching in globally coupled phase oscillators"](https://hal.science/hal-02387163/file/Hansel1993.pdf) (PDF). *Physical Review E*. **48** (5): 3470–3477. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1993PhRvE..48.3470H](https://scixplorer.org/abs/1993PhRvE..48.3470H). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/physreve.48.3470](https://doi.org/10.1103%2Fphysreve.48.3470). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [9961005](https://pubmed.ncbi.nlm.nih.gov/9961005).
35. [↑](https://en.wikipedia.org/wiki/Kuramoto_model#cite_ref-35) Bick, C.; Timme, M.; Paulikat, D.; Rathlev, D.; Ashwin, P. (2011). "Chaos in Symmetric Phase Oscillator Networks". *Physical Review Letters*. **107** (24) 244101. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1105.2230](https://arxiv.org/abs/1105.2230). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2011PhRvL.107x4101B](https://scixplorer.org/abs/2011PhRvL.107x4101B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRevLett.107.244101](https://doi.org/10.1103%2FPhysRevLett.107.244101). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [22243002](https://pubmed.ncbi.nlm.nih.gov/22243002). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16144737](https://api.semanticscholar.org/CorpusID:16144737).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kuramoto_model&action=edit&section=14)\]

- [Interactive Kuramoto model simulation](https://mikaberidze.github.io/kuramoto/) – Interactive explorer of synchronization in the Kuramoto model on networks and complete graphs; allows adjustment of coupling strength, frequency distribution, and topology.
