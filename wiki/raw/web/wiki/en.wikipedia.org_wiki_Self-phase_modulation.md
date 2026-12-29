---
source_url: https://en.wikipedia.org/wiki/Self-phase_modulation
ingested: 2026-12-28
kind: web-capture
title: "Self-phase modulation"
sha256: 91bfd3e9e8ad66f400ed9e1d1dfaca0191b4bd6feb098e2c1eac2e26a0749097
---
# Self-phase modulation

**Self-phase modulation** (SPM) is a [nonlinear optical](https://en.wikipedia.org/wiki/Nonlinear_optics) effect of [light–matter interaction](https://en.wikipedia.org/wiki/Light–matter_interaction).
An [ultrashort pulse](https://en.wikipedia.org/wiki/Ultrashort_pulse) of light, when travelling in a medium, will induce a varying [refractive index](https://en.wikipedia.org/wiki/Refractive_index) of the medium due to the [optical Kerr effect](https://en.wikipedia.org/wiki/Optical_Kerr_effect).<sup>[\[1\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-1)</sup> This variation in [refractive index](https://en.wikipedia.org/wiki/Refractive_index) will produce a [phase](<https://en.wikipedia.org/wiki/Phase_(waves)>) shift in the pulse, leading to a change of the pulse's [frequency spectrum](https://en.wikipedia.org/wiki/Frequency_spectrum).

Self-phase modulation is an important effect in [optical](https://en.wikipedia.org/wiki/Optics) systems that use short, intense pulses of light, such as [lasers](https://en.wikipedia.org/wiki/Laser) and [optical fiber](https://en.wikipedia.org/wiki/Optical_fiber) communications systems.[\[2\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-2)

Self-phase modulation has also been reported for [nonlinear sound waves](https://en.wikipedia.org/wiki/Nonlinear_acoustics) propagating in biological thin films, where the phase modulation results from varying elastic properties of the lipid films.[\[3\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-3)

## Theory with Kerr nonlinearity

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=1)\]

The evolution along distance *z* of the [equivalent lowpass](https://en.wikipedia.org/wiki/Equivalent_lowpass_signal) [electric field](https://en.wikipedia.org/wiki/Electric_field) *A(z)* obeys the [nonlinear Schrödinger equation](https://en.wikipedia.org/wiki/Nonlinear_Schrödinger_equation) which, in absence of [dispersion](<https://en.wikipedia.org/wiki/Dispersion_(optics)>), is:[\[4\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-NonlinearAgrawal-4)

with *j* the imaginary unit and *γ* the nonlinear coefficient of the medium. The cubic nonlinear term on the right hand side is called [Kerr effect](https://en.wikipedia.org/wiki/Kerr_effect), and is multiplied by *-j* according to the engineer's notation used in the definition of [Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform#Definition).

The power of the electric field is invariant along *z*, since:

with \* denoting conjugation.

Since the power is invariant, the Kerr effect can manifest only as a phase rotation. In polar coordinates, with , it is:

such that:

The phase *φ* at coordinate *z* therefore is:

Such a relation highlights that SPM is induced by the power of the electric field.

In presence of [attenuation](https://en.wikipedia.org/wiki/Attenuation#Optics) *α* the propagation equation is:

and the solution is:

where  is called *effective length* <sup>[\[4\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-NonlinearAgrawal-4)</sup> and is defined by:

Hence, with attenuation the SPM does not grow indefinitely along distance in a homogeneous medium, but eventually saturates to:

In presence of [dispersion](<https://en.wikipedia.org/wiki/Dispersion_(optics)>) the Kerr effect manifests as a phase shift only over short distances, depending on the amount of dispersion.

## SPM Frequency shift

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=2)\]

For an ultrashort pulse with a [Gaussian](https://en.wikipedia.org/wiki/Gaussian_function) shape and constant phase, the intensity at time *t* is given by *I*(*t*):

where *I*<sub>0</sub> is the peak intensity, and τ is half the pulse duration.

If the pulse is travelling in a medium, the [optical Kerr effect](https://en.wikipedia.org/wiki/Optical_Kerr_effect) produces a refractive index change with intensity:

where *n*<sub>0</sub> is the linear refractive index, and *n*<sub>2</sub> is the second-order nonlinear refractive index of the medium.

As the pulse propagates, the intensity at any one point in the medium rises and then falls as the pulse goes past. This will produce a time-varying refractive index:

This variation in refractive index produces a shift in the instantaneous phase of the pulse:

where  and  are the carrier frequency and (vacuum) [wavelength](https://en.wikipedia.org/wiki/Wavelength) of the pulse, and  is the distance the pulse has propagated.

The phase shift results in a frequency shift of the pulse. The instantaneous frequency ω(*t*) is given by:

and from the equation for *dn*/*dt* above, this is:

Plotting ω(*t*) shows the frequency shift of each part of the pulse. The leading edge shifts to lower frequencies ("redder" wavelengths), [trailing edge](https://en.wikipedia.org/wiki/Trailing_edge) to higher frequencies ("bluer") and the very peak of the pulse is not shifted. For the centre portion of the pulse (between *t* = ±τ/2), there is an approximately linear frequency shift ([chirp](https://en.wikipedia.org/wiki/Chirp)) given by:

where α is:

It is clear that the extra frequencies generated through SPM broaden the frequency spectrum of the pulse symmetrically. In the time domain, the envelope of the pulse is not changed, however in any real medium the effects of [dispersion](<https://en.wikipedia.org/wiki/Dispersion_(optics)>) will simultaneously act on the pulse.[\[5\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-5)<sup>[\[6\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-6)</sup> In regions of normal dispersion, the "redder" portions of the pulse have a higher velocity than the "blue" portions, and thus the front of the pulse moves faster than the back, broadening the pulse in time. In regions of [anomalous dispersion](https://en.wikipedia.org/wiki/Anomalous_dispersion), the opposite is true, and the pulse is compressed temporally and becomes shorter. This effect can be exploited to some degree (until it digs holes into the spectrum) to produce ultrashort pulse compression.

A similar analysis can be carried out for any pulse shape, such as the [hyperbolic secant](https://en.wikipedia.org/wiki/Hyperbolic_functions)-squared (sech<sup>2</sup>) pulse profile generated by most [ultrashort pulse](https://en.wikipedia.org/wiki/Ultrashort_pulse) lasers.

If the pulse is of sufficient intensity, the spectral broadening process of SPM can balance with the temporal compression due to anomalous dispersion and reach an equilibrium state. The resulting pulse is called an optical [soliton](<https://en.wikipedia.org/wiki/Soliton_(optics)>).

## Applications of SPM

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=3)\]

Self-phase modulation has stimulated many applications in the field of ultrashort pulse including to cite a few:

- spectral broadening<sup>[\[7\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-OE_Parmigiani-7)</sup> and [supercontinuum](https://en.wikipedia.org/wiki/Supercontinuum)
- temporal pulse compression<sup>[\[8\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-8)</sup>
- spectral pulse compression<sup>[\[9\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-9)</sup>

The nonlinear properties of Kerr nonlinearity has also been beneficial for various optical pulse processing techniques such as optical regeneration<sup>[\[10\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-ECOC_Mamyshev-10)</sup> or wavelength conversion.[\[11\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-PTL_Parmigiani-11)

## Mitigation strategies in DWDM systems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=4)\]

In long-haul single-channel and [DWDM](https://en.wikipedia.org/wiki/DWDM) (dense [wavelength-division multiplexing](https://en.wikipedia.org/wiki/Wavelength-division_multiplexing)) systems, SPM is one of the most important reach-limiting nonlinear effects. It can be reduced by:[\[12\]](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_note-12)

- Lowering the optical power at the expense of decreasing the optical [signal-to-noise ratio](https://en.wikipedia.org/wiki/Signal-to-noise_ratio)
- Dispersion management, because dispersion can partly mitigate the SPM effect

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=5)\]

Other non-linear effects:

- [Cross-phase modulation](https://en.wikipedia.org/wiki/Cross-phase_modulation) – XPM
- [Four-wave mixing](https://en.wikipedia.org/wiki/Four-wave_mixing) – FWM
- [Modulational instability](https://en.wikipedia.org/wiki/Modulational_instability) – MI
- [Stimulated Raman scattering](https://en.wikipedia.org/wiki/Raman_scattering) – SRS

Applications of SPM:

## Notes and references

\[
[edit](https://en.wikipedia.org/w/index.php?title=Self-phase_modulation&action=edit&section=6)\]

1. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-1) Vaziri, M R R (2015). "Comment on "Nonlinear refraction measurements of materials using the moiré deflectometry"". *Optics Communications*. **357**: 200–201. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2015OptCo.357..200R](https://scixplorer.org/abs/2015OptCo.357..200R). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.optcom.2014.09.017](https://doi.org/10.1016%2Fj.optcom.2014.09.017).
2. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-2) Stolen, R.; Lin, C. (April 1978). "Self-phase-modulation in silica optical fibers". *[Phys. Rev. A](https://en.wikipedia.org/wiki/Physical_Review_A)*. **17** (4): 1448–1453. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1978PhRvA..17.1448S](https://scixplorer.org/abs/1978PhRvA..17.1448S). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRevA.17.1448](https://doi.org/10.1103%2FPhysRevA.17.1448).
3. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-3) Shrivastava, Shamit; Schneider, Matthias (18 June 2014). ["Evidence for two dimensional solitary sound wave in a lipid controlled interface and its implications for biological signalling"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4078894). *Journal of the Royal Society Interface*. **11** (97) 20140098. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1098/rsif.2014.0098](https://doi.org/10.1098%2Frsif.2014.0098). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [4078894](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4078894). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [24942845](https://pubmed.ncbi.nlm.nih.gov/24942845).
4. [1](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-NonlinearAgrawal_4-0) [2](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-NonlinearAgrawal_4-1) Agrawal, Govind P. (2001). *Nonlinear Fiber Optics* (3rd ed.). San Diego, CA, USA: Academic Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-12-045143-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-12-045143-2).
5. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-5) Anderson, D.; Desaix, M.; Lisak, M.; Quiroga–Teixeiro, M. L. (1992). "Wave breaking in nonlinear-optical fibers". *[J. Opt. Soc. Am. B](https://en.wikipedia.org/wiki/Journal_of_the_Optical_Society_of_America_B)*. **9** (8): 1358–1361. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1992JOSAB...9.1358A](https://scixplorer.org/abs/1992JOSAB...9.1358A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1364/JOSAB.9.001358](https://doi.org/10.1364%2FJOSAB.9.001358).
6. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-6) Tomlinson, W. J. (1989). "Curious features of nonlinear pulse propagation in single-mode optical fibers". *[Optics News](https://en.wikipedia.org/wiki/Optics_&_Photonics_News)*. **15** (1): 7–11. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1364/ON.15.1.000007](https://doi.org/10.1364%2FON.15.1.000007). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [121636585](https://api.semanticscholar.org/CorpusID:121636585).
7. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-OE_Parmigiani_7-0) [Parmigiani, F.](https://en.wikipedia.org/wiki/Francesca_Parmigiani); Finot, C.; Mukasa, K.; Ibsen, M.; Roelens, M. A.; Petropoulos, P.; Richardson, D. J. (2006). ["Ultra-flat SPM-broadened spectra in a highly nonlinear fiber using parabolic pulses formed in a fiber Bragg grating"](https://doi.org/10.1364%2FOE.14.007617). *[Opt. Express](https://en.wikipedia.org/wiki/Optics_Express)*. **14** (17): 7617–7622. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2006OExpr..14.7617P](https://scixplorer.org/abs/2006OExpr..14.7617P). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1364/OE.14.007617](https://doi.org/10.1364%2FOE.14.007617). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [19529129](https://pubmed.ncbi.nlm.nih.gov/19529129).
8. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-8) Gustafson, T.; Kelley, P.; Fisher, R. (June 1969). "Subpicosecond pulse generation using the optical Kerr effect". *[IEEE J. Quantum Electron.](https://en.wikipedia.org/wiki/IEEE_Journal_of_Quantum_Electronics)* **5** (6): 325. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1969IJQE....5..325G](https://scixplorer.org/abs/1969IJQE....5..325G). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/JQE.1969.1081928](https://doi.org/10.1109%2FJQE.1969.1081928).
9. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-9) Planas, S. A.; Mansur, N. L. P.; Cruz, C. H. B.; Fragnito, H. L. (1993). ["Spectral narrowing in the propagation of chirped pulses in single-mode fibers"](http://repositorio.unicamp.br/jspui/handle/REPOSIP/72086). *[Opt. Lett.](https://en.wikipedia.org/wiki/Optics_Letters)* **18** (9): 699–701. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1993OptL...18..699P](https://scixplorer.org/abs/1993OptL...18..699P). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1364/OL.18.000699](https://doi.org/10.1364%2FOL.18.000699). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [19802244](https://pubmed.ncbi.nlm.nih.gov/19802244).
10. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-ECOC_Mamyshev_10-0) Mamyshev, P. V. (1998). "All-optical data regeneration based on self-phase modulation effect". *24th European Conference on Optical Communication. ECOC '98 (IEEE Cat. No.98TH8398)*. Vol. 1. pp. 475–476. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ECOC.1998.732666](https://doi.org/10.1109%2FECOC.1998.732666). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [84-89900-14-0](https://en.wikipedia.org/wiki/Special:BookSources/84-89900-14-0).
11. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-PTL_Parmigiani_11-0) [Parmigiani, F.](https://en.wikipedia.org/wiki/Francesca_Parmigiani); Ibsen, M.; Ng, T. T.; Provost, L.; Petropoulos, P.; Richardson, D. J. (September 2008). ["An Efficient Wavelength Converter Exploiting a Grating-Based Saw-Tooth Pulse Shaper"](https://web.archive.org/web/20200730161439/https://eprints.soton.ac.uk/63355/1/63355.pdf) (PDF). *IEEE Photonics Technology Letters*. **20** (17): 1461–1463. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008IPTL...20.1461P](https://scixplorer.org/abs/2008IPTL...20.1461P). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/LPT.2008.927887](https://doi.org/10.1109%2FLPT.2008.927887). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [24453190](https://api.semanticscholar.org/CorpusID:24453190). Archived from [the original](https://eprints.soton.ac.uk/63355/1/63355.pdf) (PDF) on 2020-07-30.
12. [↑](https://en.wikipedia.org/wiki/Self-phase_modulation#cite_ref-12) Ramaswami, Rajiv; Sivarajan, Kumar N. (1998). *Optical Networks: A Practical Perspective* (5th ed.). [Morgan Kaufmann Publishers](https://en.wikipedia.org/wiki/Morgan_Kaufmann_Publishers). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-55860-445-2](https://en.wikipedia.org/wiki/Special:BookSources/978-1-55860-445-2).
