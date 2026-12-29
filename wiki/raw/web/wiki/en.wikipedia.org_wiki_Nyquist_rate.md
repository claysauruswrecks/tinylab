---
source_url: http://en.wikipedia.org/wiki/Nyquist_rate
ingested: 2026-12-28
kind: web-capture
title: "Nyquist rate"
sha256: b8b63b305ca6827e46afbb8328bd3d660bdea61de6345235b23b79547c15517c
---
# Nyquist rate


In [signal processing](https://en.wikipedia.org/wiki/Signal_processing), the **Nyquist rate** is a value equal to twice the highest frequency ([bandwidth](<https://en.wikipedia.org/wiki/Bandwidth_(signal_processing)>)) of a given function or signal. It is named after [Harry Nyquist](https://en.wikipedia.org/wiki/Harry_Nyquist). It has units of [samples](<https://en.wikipedia.org/wiki/Sampling_(signal_processing)>) per unit time, conventionally expressed as samples per second, or [hertz](https://en.wikipedia.org/wiki/Hertz) (Hz).<sup>[\[1\]](http://en.wikipedia.org/wiki/Nyquist_rate#cite_note-Oppenheim-1)</sup> When the signal is sampled at a higher [sample rate](<https://en.wikipedia.org/wiki/Sampling_(signal_processing)>) , the resulting [discrete-time](https://en.wikipedia.org/wiki/Discrete-time) sequence is said to be free of the distortion known as [aliasing](https://en.wikipedia.org/wiki/Aliasing).  Conversely, for a given sample rate the corresponding [Nyquist frequency](https://en.wikipedia.org/wiki/Nyquist_frequency) is one-half the sample rate.  Note that the *Nyquist rate* is a property of a [continuous-time signal](https://en.wikipedia.org/wiki/Continuous-time_signal), whereas *Nyquist frequency* is a property of a discrete-time system.

The term *Nyquist rate* is also used in a different context with units of symbols per second, which is actually the field in which Harry Nyquist was working.  In that context it is an upper bound for the [symbol rate](https://en.wikipedia.org/wiki/Symbol_rate) across a bandwidth-limited [baseband](https://en.wikipedia.org/wiki/Baseband) channel such as a [telegraph line](https://en.wikipedia.org/wiki/Electrical_telegraph)<sup>[\[2\]](http://en.wikipedia.org/wiki/Nyquist_rate#cite_note-Freeman-2)</sup> or [passband](https://en.wikipedia.org/wiki/Passband) channel such as a limited radio frequency band or a [frequency division multiplex](https://en.wikipedia.org/wiki/Frequency_division_multiplex) channel.

## Relative to sampling

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=1)\]

When a continuous function,  is sampled at a constant rate,  *samples/second*, there is always an unlimited number of other continuous functions that fit the same set of samples.  But only one of them is [bandlimited](https://en.wikipedia.org/wiki/Bandlimiting) to  *cycles/second* ([hertz](https://en.wikipedia.org/wiki/Hertz)),<sup>[\[A\]](http://en.wikipedia.org/wiki/Nyquist_rate#cite_note-3)</sup> which means that its [Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform),  is  for all   The mathematical algorithms that are typically used to recreate a continuous function from samples create arbitrarily good approximations to this theoretical, but infinitely long, function.  It follows that if the original function,  is bandlimited to  which is called the *Nyquist criterion*, then it is the one unique function the interpolation algorithms are approximating.  In terms of a function's own [bandwidth](<https://en.wikipedia.org/wiki/Bandwidth_(signal_processing)>)  as depicted here, the **Nyquist criterion** is often stated as   And  is called the **Nyquist rate** for functions with bandwidth   When the Nyquist criterion is not met say,  a condition called [aliasing](https://en.wikipedia.org/wiki/Aliasing) occurs, which results in some inevitable differences between  and a reconstructed function that has less bandwidth.  In most cases, the differences are viewed as distortion.

### Intentional aliasing

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=2)\]

Figure 3 depicts a type of function called [baseband or lowpass](https://en.wikipedia.org/wiki/Baseband), because its positive-frequency range of significant energy is \[0, *B*).  When instead, the frequency range is (*A*, *A*+*B*), for some *A* > *B*, it is called [bandpass](https://en.wikipedia.org/wiki/Bandpass), and a common desire (for various reasons) is to convert it to baseband.  One way to do that is frequency-mixing ([heterodyne](https://en.wikipedia.org/wiki/Heterodyne)) the bandpass function down to the frequency range (0, *B*).  One of the possible reasons is to reduce the Nyquist rate for more efficient storage.  And it turns out that one can directly achieve the same result by sampling the bandpass function at a sub-Nyquist sample-rate that is the smallest integer-sub-multiple of frequency *A* that meets the baseband Nyquist criterion:  f<sub>s</sub> > 2*B*.  For a more general discussion, see [bandpass sampling](https://en.wikipedia.org/wiki/Undersampling).

## Relative to signaling

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=3)\]

Long before [Harry Nyquist](https://en.wikipedia.org/wiki/Harry_Nyquist) had his name associated with sampling, the term *Nyquist rate* was used differently, with a meaning closer to what Nyquist actually studied.  Quoting [Harold S. Black's](https://en.wikipedia.org/wiki/Harold_Stephen_Black) 1953 book *Modulation Theory,* in the section ***Nyquist Interval*** of the opening chapter *Historical Background:*

  "If the essential frequency range is limited to *B* cycles per second, 2*B* was given by Nyquist as the maximum number of code elements per second that could be unambiguously resolved, assuming the peak interference is less than half a quantum step.  This rate is generally referred to as **signaling at the Nyquist rate** and 1/(2*B*) has been termed a *Nyquist interval*." (bold added for emphasis; italics from the original)

*B* in this context, related to the [Nyquist ISI criterion](https://en.wikipedia.org/wiki/Nyquist_ISI_criterion), referring to the one-sided bandwidth rather than the total as considered in later usage.

According to the [OED](https://en.wikipedia.org/wiki/Oxford_English_Dictionary), Black's statement regarding 2*B* may be the origin of the term *Nyquist rate*.[\[3\]](http://en.wikipedia.org/wiki/Nyquist_rate#cite_note-Black-4)

Nyquist's famous 1928 paper was a study on how many pulses (code elements) could be transmitted per second, and recovered, through a channel of limited bandwidth.[\[4\]](http://en.wikipedia.org/wiki/Nyquist_rate#cite_note-Nyquist-5)*Signaling at the Nyquist rate* meant putting as many code pulses through a telegraph channel as its bandwidth would allow.  Shannon used Nyquist's approach when he proved the [sampling theorem](https://en.wikipedia.org/wiki/Sampling_theorem) in 1948, but Nyquist did not work on sampling per se.

Black's later chapter on "The Sampling Principle" does give Nyquist some of the credit for some relevant math:

  "Nyquist (1928) pointed out that, if the function is substantially limited to the time interval *T*, 2*BT* values are sufficient to specify the function, basing his conclusions on a Fourier series representation of the function over the time interval *T*."

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=4)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=5)\]

1. [↑](http://en.wikipedia.org/wiki/Nyquist_rate#cite_ref-3) The factor of  has the units *cycles/sample* (see [Sampling](<https://en.wikipedia.org/wiki/Sampling_(signal_processing)#Theory>) and [Sampling theorem](https://en.wikipedia.org/wiki/Sampling_theorem)).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Nyquist_rate&action=edit&section=6)\]

1. [↑](http://en.wikipedia.org/wiki/Nyquist_rate#cite_ref-Oppenheim_1-0) [Oppenheim, Alan V.](https://en.wikipedia.org/wiki/Alan_V._Oppenheim); [Schafer, Ronald W.](https://en.wikipedia.org/wiki/Ronald_W._Schafer); Buck, John R. (1999). [*Discrete-time signal processing*](https://archive.org/details/discretetimesign00alan) (2nd ed.). Upper Saddle River, N.J.: Prentice Hall. p. 140. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-754920-2](https://en.wikipedia.org/wiki/Special:BookSources/0-13-754920-2). T is the sampling period, and its reciprocal, f<sub>s</sub>=1/T, is the sampling frequency, in samples per second.
2. [↑](http://en.wikipedia.org/wiki/Nyquist_rate#cite_ref-Freeman_2-0) Roger L. Freeman (2004). [*Telecommunication System Engineering*](https://books.google.com/books?id=Ga7PYE7E8kQC&dq=nyquist-rate+define+bandwidth+symbols&pg=PA399). John Wiley & Sons. p. 399. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-471-45133-9](https://en.wikipedia.org/wiki/Special:BookSources/0-471-45133-9).
3. [↑](http://en.wikipedia.org/wiki/Nyquist_rate#cite_ref-Black_4-0) [Black, H. S.](https://en.wikipedia.org/wiki/Harold_Stephen_Black), *Modulation Theory*, v. 65, 1953, cited in [OED](https://en.wikipedia.org/wiki/OED)
4. [↑](http://en.wikipedia.org/wiki/Nyquist_rate#cite_ref-Nyquist_5-0) Nyquist, Harry. "Certain topics in telegraph transmission theory", Trans. AIEE, vol. 47, pp. 617–644, Apr. 1928 [Reprint as classic paper in: *Proc. IEEE, Vol. 90, No. 2, Feb 2002*](https://web.archive.org/web/20060706192816/http://www.loe.ee.upatras.gr/Comes/Notes/Nyquist.pdf).
