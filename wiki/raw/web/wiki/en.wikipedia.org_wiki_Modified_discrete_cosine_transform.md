---
source_url: http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform
ingested: 2026-12-28
kind: web-capture
title: "Modified discrete cosine transform"
sha256: 640c54317960ae6afc65732334950b3582b8b537c57891a139187dfa234e723e
---
# Modified discrete cosine transform

The **modified discrete cosine transform** (**MDCT**) is a transform based on the type-IV [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) (DCT-IV), with the additional property of being [lapped](https://en.wikipedia.org/wiki/Lapped_transform): it is designed to be performed on consecutive blocks of a larger [dataset](https://en.wikipedia.org/wiki/Dataset), where subsequent blocks are overlapped so that the last half of one block coincides with the first half of the next block. This overlapping, in addition to the energy-compaction qualities of the DCT, makes the MDCT especially attractive for signal compression applications, since it helps to avoid [artifacts](https://en.wikipedia.org/wiki/Compression_artifact) stemming from the block boundaries. As a result of these advantages, the MDCT is the most widely used [lossy compression](https://en.wikipedia.org/wiki/Lossy_compression) technique in [audio data compression](https://en.wikipedia.org/wiki/Audio_data_compression). It is employed in most modern [audio coding standards](https://en.wikipedia.org/wiki/Audio_coding_standards), including [MP3](https://en.wikipedia.org/wiki/MP3), [Dolby Digital](https://en.wikipedia.org/wiki/Dolby_Digital) (AC-3), [Vorbis](https://en.wikipedia.org/wiki/Vorbis) (Ogg), [Windows Media Audio](https://en.wikipedia.org/wiki/Windows_Media_Audio) (WMA), [ATRAC](https://en.wikipedia.org/wiki/ATRAC), [Cook](https://en.wikipedia.org/wiki/Cook_codec), [Advanced Audio Coding](https://en.wikipedia.org/wiki/Advanced_Audio_Coding) (AAC),[\[1\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-Luo-1)[High-Definition Coding](https://en.wikipedia.org/wiki/High-Definition_Coding) (HDC),[\[2\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-2)[LDAC](<https://en.wikipedia.org/wiki/LDAC_(codec)>), [Dolby AC-4](https://en.wikipedia.org/wiki/Dolby_AC-4),<sup>[\[3\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-3)</sup> and [MPEG-H 3D Audio](https://en.wikipedia.org/wiki/MPEG-H_3D_Audio),<sup>[\[4\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-4)</sup> as well as [speech coding](https://en.wikipedia.org/wiki/Speech_coding) standards such as [AAC-LD](https://en.wikipedia.org/wiki/AAC-LD) (LD-MDCT),[\[5\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-5)[G.722.1](https://en.wikipedia.org/wiki/G.722.1),[\[6\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-6)[G.729.1](https://en.wikipedia.org/wiki/G.729.1),[\[7\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-Nagireddi-7)[CELT](https://en.wikipedia.org/wiki/CELT),<sup>[\[8\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-presentation-8)</sup> and [Opus](<https://en.wikipedia.org/wiki/Opus_(audio_format)>).[\[9\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-homepage-9)[\[10\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-ars-role-10)

The [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) (DCT) was first proposed by [Nasir Ahmed](https://en.wikipedia.org/wiki/N._Ahmed) in 1972,<sup>[\[11\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-Ahmed-11)</sup> and demonstrated by Ahmed with T. Natarajan and [K. R. Rao](https://en.wikipedia.org/wiki/K._R._Rao) in 1974.<sup>[\[12\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-pubDCT-12)</sup> The MDCT was later proposed by John P. Princen, A.W. Johnson and Alan B. Bradley at the [University of Surrey](https://en.wikipedia.org/wiki/University_of_Surrey) in 1987,<sup>[\[13\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-13)</sup> following earlier work by Princen and Bradley (1986)<sup>[\[14\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-14)</sup> to develop the MDCT's underlying principle of **time-domain aliasing cancellation** (TDAC), described below. (There also exists an analogous transform, the MDST, based on the [discrete sine transform](https://en.wikipedia.org/wiki/Discrete_sine_transform), as well as other, rarely used, forms of the MDCT based on different types of DCT or DCT/DST combinations.)

In MP3, the MDCT is not applied to the audio signal directly, but rather to the output of a 32-band [polyphase quadrature filter](https://en.wikipedia.org/wiki/Polyphase_quadrature_filter) (PQF) bank. The output of this MDCT is postprocessed by an alias reduction formula to reduce the typical aliasing of the PQF filter bank. Such a combination of a filter bank with an MDCT is called a *hybrid* filter bank or a *subband* MDCT.   AAC, on the other hand, normally uses a pure MDCT; only the (rarely used) [MPEG-4 AAC-SSR](https://en.wikipedia.org/wiki/MPEG-4_AAC-SSR) variant (by [Sony](https://en.wikipedia.org/wiki/Sony)) uses a four-band PQF bank followed by an MDCT. Similar to MP3, [ATRAC](https://en.wikipedia.org/wiki/ATRAC) uses stacked [quadrature mirror filters](https://en.wikipedia.org/wiki/Quadrature_mirror_filter) (QMF) followed by an MDCT.

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=1)\]

As a lapped transform, the MDCT is somewhat unusual compared to other Fourier-related transforms in that it has half as many outputs as inputs (instead of the same number).  In particular, it is a [linear function](https://en.wikipedia.org/wiki/Linear_function)  (where **R** denotes the set of [real numbers](https://en.wikipedia.org/wiki/Real_number)).  The 2*N* real numbers *x*<sub>0</sub>, ..., *x*<sub>2*N*−1</sub> are transformed into the *N* real numbers *X*<sub>0</sub>, ..., *X*<sub>*N*−1</sub> according to the formula

The normalization coefficient in front of this transform, here unity, is an arbitrary convention and differs between treatments. Only the product of the normalizations of the MDCT and the IMDCT, below, is constrained.

### Inverse transform

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=2)\]

The inverse MDCT is known as the **IMDCT**.  Because there are different numbers of inputs and outputs, at first glance it might seem that the MDCT should not be invertible.  However, perfect invertibility is achieved by *adding* the overlapped IMDCTs of subsequent overlapping blocks, causing the errors to *cancel* and the original data to be retrieved; this technique is known as *time-domain aliasing cancellation* (**TDAC**).

The IMDCT transforms *N* real numbers *X*<sub>0</sub>, ..., *X*<sub>*N*−1</sub> into 2*N* real numbers *y*<sub>0</sub>, ..., *y*<sub>2*N*−1</sub> according to the formula

Like for the [DCT-IV](https://en.wikipedia.org/wiki/Discrete_cosine_transform#DCT-IV), an orthogonal transform, the inverse has the same form as the forward transform.

In the case of a windowed MDCT with the usual window normalization (see below), the normalization coefficient in front of the IMDCT should be multiplied by 2 (i.e., becoming 2/*N*).

### Computation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=3)\]

Although the direct application of the MDCT formula would require O(*N*<sup>2</sup>) operations, it is possible to compute the same thing with only O(*N* log *N*) complexity by recursively factorizing the computation, as in the [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform) (FFT).  One can also compute MDCTs via other transforms, typically a DFT (FFT) or a DCT, combined with O(*N*) pre- and post-processing steps.  Also, as described below, any algorithm for the DCT-IV immediately provides a method to compute the MDCT and IMDCT of even size.

## Window functions

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=4)\]

In typical signal-compression applications, the transform properties are further improved by using a [window function](https://en.wikipedia.org/wiki/Window_function) *w*<sub>*n*</sub> (*n* = 0, ..., 2*N* − 1) that is multiplied with *x*<sub>*n*</sub> in the MDCT and with *y*<sub>*n*</sub> in the IMDCT formulas above, in order to avoid discontinuities at the *n* = 0 and 2*N* boundaries by making the function go smoothly to zero at those points.  (That is, the window function is applied to the data *before* the MDCT or *after* the IMDCT.)  In principle, *x* and *y* could have different window functions, and the window function could also change from one block to the next (especially for the case where data blocks of different sizes are combined), but for simplicity we consider the common case of identical window functions for equal-sized blocks.

The transform remains invertible (that is, TDAC works), for a symmetric window *w*<sub>*n*</sub> = *w*<sub>2*N*−1−*n*</sub>, as long as *w* satisfies the Princen–Bradley condition:

Various window functions are used. A window that produces a form known as a modulated lapped transform (MLT)[\[15\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-15)<sup>[\[16\]](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_note-16)</sup> is given by

and is used for MP3 and MPEG-2 AAC, and

for Vorbis.  AC-3 uses a [Kaiser–Bessel derived (KBD) window](<https://en.wikipedia.org/wiki/Kaiser_window#Kaiser–Bessel-derived_(KBD)_window>), and MPEG-4 AAC can also use a KBD window.

Note that windows applied to the MDCT are different from windows used for some other types of signal analysis, since they must fulfill the Princen–Bradley condition. One of the reasons for this difference is that MDCT windows are applied twice, for both the MDCT (analysis) and the IMDCT (synthesis).

## Relationship to DCT-IV and origin of TDAC

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=5)\]

As can be seen by inspection of the definitions, for *even N* the MDCT is essentially equivalent to a DCT-IV, where the input is shifted by *N*/2 and two *N*-blocks of data are transformed at once.  By examining this equivalence more carefully, important properties like TDAC can be easily derived.

In order to define the precise relationship to the DCT-IV, one must realize that the DCT-IV corresponds to alternating even/odd boundary conditions: even at its left boundary (around *n* = −1/2), odd at its right boundary (around *n* = *N* − 1/2), and so on (instead of periodic boundaries as for a [DFT](https://en.wikipedia.org/wiki/Discrete_Fourier_transform)).  This follows from the identities

and

Thus, if its inputs are an array *x* of length *N*, we can imagine extending this array to (*x*, −*x*<sub>*R*</sub>, −*x*, *x*<sub>*R*</sub>, ...) and so on, where *x*<sub>*R*</sub> denotes *x* in reverse order.

Consider an MDCT with 2*N* inputs and *N* outputs, where we divide the inputs into four blocks (*a*, *b*, *c*, *d*) each of size *N*/2.  If we shift these to the right by *N*/2 (from the +*N*/2 term in the MDCT definition), then (*b*, *c*, *d*) extend past the end of the *N* DCT-IV inputs, so we must "fold" them back according to the boundary conditions described above.

  Thus, the MDCT of 2*N* inputs (*a*, *b*, *c*, *d*) is *exactly* equivalent to a DCT-IV of the *N* inputs: (−*c*<sub>*R*</sub> − *d*, *a* − *b*<sub>*R*</sub>), where *R* denotes reversal as above.

In this way, any algorithm to compute the DCT-IV can be trivially applied to the MDCT.

Similarly, the IMDCT formula above is precisely 1/2 of the DCT-IV (which is its own inverse), where the output is extended (via the boundary conditions) to a length 2*N* and shifted back to the left by *N*/2.  The inverse DCT-IV would simply give back the inputs (−*c*<sub>*R*</sub> − *d*, *a* − *b*<sub>*R*</sub>) from above.  When this is extended via the boundary conditions and shifted, one obtains

  IMDCT(MDCT(*a*, *b*, *c*, *d*)) = (*a* − *b*<sub>*R*</sub>, *b* − *a*<sub>*R*</sub>, *c* + *d*<sub>*R*</sub>, *d* + *c*<sub>*R*</sub>)/2.

Half of the IMDCT outputs are thus redundant, as *b* − *a*<sub>*R*</sub> = −(*a* − *b*<sub>*R*</sub>)<sub>*R*</sub>, and likewise for the last two terms. If we group the input into bigger blocks *A*,*B* of size *N*, where *A* = (*a*, *b*) and *B* = (*c*, *d*), we can write this result in a simpler way:

  IMDCT(MDCT(*A*, *B*)) = (*A* − *A*<sub>*R*</sub>, *B* + *B*<sub>*R*</sub>)/2.

One can now understand how TDAC works.  Suppose that one computes the MDCT of the subsequent, 50% overlapped, 2*N* block (*B*, *C*).  The IMDCT will then yield, analogous to the above: (*B* − *B*<sub>*R*</sub>, *C* + *C*<sub>*R*</sub>)/2.  When this is added with the previous IMDCT result in the overlapping half, the reversed terms cancel and one obtains simply *B*, recovering the original data.

### Origin of TDAC

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=6)\]

The origin of the term "time-domain aliasing cancellation" is now clear.  The use of input data that extend beyond the boundaries of the logical DCT-IV causes the data to be *aliased* in the same way that frequencies beyond the [Nyquist frequency](https://en.wikipedia.org/wiki/Nyquist_frequency) are [aliased](https://en.wikipedia.org/wiki/Aliasing) to lower frequencies, except that this aliasing occurs in the time domain instead of the frequency domain: we cannot distinguish the contributions of
*a* and of *b*<sub>*R*</sub> to the MDCT of (*a*, *b*, *c*, *d*), or equivalently, to
the result of

  IMDCT(MDCT(*a*, *b*, *c*, *d*))= (*a* − *b*<sub>*R*</sub>, *b* − *a*<sub>*R*</sub>, *c* + *d*<sub>*R*</sub>, *d* + *c*<sub>*R*</sub>)/2.

The combinations *c* − *d*<sub>*R*</sub> and so on have precisely the right signs for the combinations to cancel when they are added.

For *odd N* (which are rarely used in practice), *N*/2 is not an integer, so the MDCT is not simply a shift permutation of a DCT-IV.  In this case, the additional shift by half a sample means that the MDCT/IMDCT becomes equivalent to the DCT-III/II, and the analysis is analogous to the above.

### Smoothness and discontinuities

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=7)\]

We have seen above that the MDCT of 2*N* inputs (*a*, *b*, *c*, *d*) is equivalent to a DCT-IV of the *N* inputs (−*c*<sub>*R*</sub> − *d*, *a* − *b*<sub>*R*</sub>).
The DCT-IV is designed for the case where the function at the right boundary is odd, and therefore the values near the right boundary are close to 0. If the input signal is smooth, this is the case: the rightmost components of *a* and *b*<sub>*R*</sub> are consecutive in the input sequence (*a*, *b*, *c*, *d*), and therefore their difference is small.
Let us look at the middle of the interval: if we rewrite the above expression as (−*c*<sub>*R*</sub> − *d*, *a* − *b*<sub>*R*</sub>) = (−*d*, *a*) − (*b*, *c*)<sub>*R*</sub>, the second term, (*b*, *c*)<sub>*R*</sub>, gives a smooth transition in the middle.
However, in the first term, (−*d*, *a*), there is a potential discontinuity where the right end of −*d* meets the left end of *a*.
This is the reason for using a window function that reduces the components near the boundaries of the input sequence (*a*, *b*, *c*, *d*) towards 0.

### TDAC for the windowed MDCT

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=8)\]

Above, the TDAC property was proved for the ordinary MDCT, showing that adding IMDCTs of subsequent blocks in their overlapping half recovers the original data. The derivation of this inverse property for the windowed MDCT is only slightly more complicated.

Consider two overlapping consecutive sets of 2*N* inputs (*A*,*B*) and (*B*,*C*), for blocks *A*,*B*,*C* of size *N*.
Recall from above that when  and  are MDCTed, IMDCTed, and added in their overlapping half, we obtain , the original data.

Now we suppose that we multiply *both* the MDCT inputs *and* the IMDCT outputs by a window function of length 2*N*.  As above, we assume a symmetric window function, which is therefore of the form  where *W* is a length-*N* vector and *R* denotes reversal as before.  Then the Princen-Bradley condition can be written as , with the squares and additions performed elementwise.

Therefore, instead of MDCTing , we now MDCT  (with all multiplications performed elementwise).  When this is IMDCTed and multiplied again (elementwise) by the window function, the last-*N* half becomes:

  .

(Note that we no longer have the multiplication by 1/2, because the IMDCT normalization differs by a factor of 2 in the windowed case.)

Similarly, the windowed MDCT and IMDCT of  yields, in its first-*N* half:

  .

When we add these two halves together, we obtain:

recovering the original data.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=9)\]

- [Discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform)
- Other overlapping windowed Fourier transforms include:
- [Audio coding format](https://en.wikipedia.org/wiki/Audio_coding_format)
- [Audio compression (data)](<https://en.wikipedia.org/wiki/Audio_compression_(data)>)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=10)\]

1. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-Luo_1-0) Luo, Fa-Long (2008). [*Mobile Multimedia Broadcasting Standards: Technology and Practice*](https://books.google.com/books?id=l6PovWat8SMC&pg=PA590). [Springer Science & Business Media](https://en.wikipedia.org/wiki/Springer_Science_&_Business_Media). p. 590. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780387782638](https://en.wikipedia.org/wiki/Special:BookSources/9780387782638).
2. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-2) Jones, Graham A.; Layer, David H.; Osenkowsky, Thomas G. (2013). [*National Association of Broadcasters Engineering Handbook: NAB Engineering Handbook*](https://books.google.com/books?id=K9N1TVhf82YC&pg=PA558). [Taylor & Francis](https://en.wikipedia.org/wiki/Taylor_&_Francis). pp. 558–9. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-136-03410-7](https://en.wikipedia.org/wiki/Special:BookSources/978-1-136-03410-7).
3. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-3) ["Dolby AC-4: Audio Delivery for Next-Generation Entertainment Services"](https://www.dolby.com/us/en/technologies/ac-4/Next-Generation-Entertainment-Services.pdf) (PDF). *[Dolby Laboratories](https://en.wikipedia.org/wiki/Dolby_Laboratories)*. June 2015. Retrieved 11 November 2019.
4. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-4) Bleidt, R. L.; Sen, D.; Niedermeier, A.; Czelhan, B.; Füg, S.; et al. (2017). ["Development of the MPEG-H TV Audio System for ATSC 3.0"](https://www.iis.fraunhofer.de/content/dam/iis/en/doc/ame/Conference-Paper/BleidtR-IEEE-2017-Development-of-MPEG-H-TV-Audio-System-for-ATSC-3-0.pdf) (PDF). *IEEE Transactions on Broadcasting*. **63** (1): 202–236. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TBC.2017.2661258](https://doi.org/10.1109%2FTBC.2017.2661258). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [30821673](https://api.semanticscholar.org/CorpusID:30821673).
5. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-5) Schnell, Markus; Schmidt, Markus; Jander, Manuel; Albert, Tobias; Geiger, Ralf; Ruoppila, Vesa; Ekstrand, Per; Bernhard, Grill (October 2008). [*MPEG-4 Enhanced Low Delay AAC - A New Standard for High Quality Communication*](https://www.iis.fraunhofer.de/content/dam/iis/de/doc/ame/conference/AES-125-Convention_AAC-ELD-NewStandardForHighQualityCommunication_AES7503.pdf) (PDF). 125th AES Convention. *[Fraunhofer IIS](https://en.wikipedia.org/wiki/Fraunhofer_IIS)*. [Audio Engineering Society](https://en.wikipedia.org/wiki/Audio_Engineering_Society). Retrieved 20 October 2019.
6. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-6) Lutzky, Manfred; Schuller, Gerald; Gayer, Marc; Krämer, Ulrich; Wabnik, Stefan (May 2004). [*A guideline to audio codec delay*](https://www.iis.fraunhofer.de/content/dam/iis/de/doc/ame/conference/AES-116-Convention_guideline-to-audio-codec-delay_AES116.pdf) (PDF). 116th AES Convention. *[Fraunhofer IIS](https://en.wikipedia.org/wiki/Fraunhofer_IIS)*. [Audio Engineering Society](https://en.wikipedia.org/wiki/Audio_Engineering_Society). Retrieved 24 October 2019.
7. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-Nagireddi_7-0) Nagireddi, Sivannarayana (2008). [*VoIP Voice and Fax Signal Processing*](https://books.google.com/books?id=5AneeZFE71MC&pg=PA69). [John Wiley & Sons](https://en.wikipedia.org/wiki/John_Wiley_&_Sons). p. 69. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780470377864](https://en.wikipedia.org/wiki/Special:BookSources/9780470377864).
8. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-presentation_8-0) [Presentation of the CELT codec](http://people.xiph.org/~greg/video/linux_conf_au_CELT_2.ogv) [Archived](https://web.archive.org/web/20110807182250/http://people.xiph.org/~greg/video/linux_conf_au_CELT_2.ogv) 2011-08-07 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) by Timothy B. Terriberry (65 minutes of video, see also [presentation slides](http://www.celt-codec.org/presentations/misc/lca-celt.pdf) [Archived](https://web.archive.org/web/20231116105544/http://www.celt-codec.org/presentations/misc/lca-celt.pdf) 2023-11-16 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) in PDF)
9. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-homepage_9-0) ["Opus Codec"](http://opus-codec.org/). *Opus* (Home page). Xiph.org Foundation. Retrieved July 31, 2012.
10. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-ars-role_10-0) Bright, Peter (2012-09-12). ["Newly standardized Opus audio codec fills every role from online chat to music"](https://arstechnica.com/gadgets/2012/09/newly-standardized-opus-audio-codec-fills-every-role-from-online-chat-to-music/). *[Ars Technica](https://en.wikipedia.org/wiki/Ars_Technica)*. Retrieved 2014-05-28.
11. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-Ahmed_11-0) [Ahmed, Nasir](https://en.wikipedia.org/wiki/N._Ahmed) (January 1991). ["How I Came Up With the Discrete Cosine Transform"](https://www.cse.iitd.ac.in/~pkalra/col783-2017/DCT-History.pdf) (PDF). *[Digital Signal Processing](<https://en.wikipedia.org/wiki/Digital_Signal_Processing_(journal)>)*. **1** (1): 4–5. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1991DSP.....1....4A](https://scixplorer.org/abs/1991DSP.....1....4A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/1051-2004(91)90086-Z](https://doi.org/10.1016%2F1051-2004%2891%2990086-Z).
12. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-pubDCT_12-0) [Ahmed, Nasir](https://en.wikipedia.org/wiki/N._Ahmed); Natarajan, T.; Rao, K. R. (January 1974), "Discrete Cosine Transform", *IEEE Transactions on Computers*, **C-23** (1): 90–93, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/T-C.1974.223784](https://doi.org/10.1109%2FT-C.1974.223784), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [149806273](https://api.semanticscholar.org/CorpusID:149806273)
13. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-13) Princen, John P.; Johnson, A.W.; Bradley, Alan B. (1987). "Subband/Transform coding using filter bank designs based on time domain aliasing cancellation". *ICASSP '87. IEEE International Conference on Acoustics, Speech, and Signal Processing*. Vol. 12. pp. 2161–2164. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ICASSP.1987.1169405](https://doi.org/10.1109%2FICASSP.1987.1169405). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [58446992](https://api.semanticscholar.org/CorpusID:58446992).
14. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-14) John P. Princen, Alan B. Bradley: *Analysis/synthesis filter bank design based on time domain aliasing cancellation*, IEEE Trans. Acoust. Speech Signal Processing, *ASSP-34* (5), 1153–1161, 1986.  Described a precursor to the MDCT using a combination of discrete cosine and sine transforms.
15. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-15) H. S. Malvar, "Lapped Transforms for Efficient Transform/Subband Coding", *IEEE Trans. on Acoustics, Speech, and Signal Processing*, vol. 38, no. 6, pp. 969–978 (Equation 22), June 1990.
16. [↑](http://en.wikipedia.org/wiki/Modified_discrete_cosine_transform#cite_ref-16) H. S. Malvar, "Modulated QMF Filter Banks with Perfect Reconstruction", *Electronics Letters*, vol. 26, no. 13, pp. 906–907 (Equation 13), June 1990.

## Bibliography

\[
[edit](http://en.wikipedia.org/w/index.php?title=Modified_discrete_cosine_transform&action=edit&section=11)\]

- Henrique S. Malvar, *Signal Processing with Lapped Transforms* (Artech House: Norwood MA, 1992).
- A. W. Johnson and A. B. Bradley, "Adaptive transform coding incorporating time domain aliasing cancellation," *Speech Comm.* **6**, 299-308 (1987).
- For algorithms, see examples:
  - Chi-Min Liu and Wen-Chieh Lee, "[A unified fast algorithm for cosine modulated filterbanks in current audio standards](http://wenchiehlee1020.googlepages.com/AES-paper-vol.47.PDF)<sup>\[*[permanent dead link](https://en.wikipedia.org/wiki/Wikipedia:Link_rot)*\]</sup>", *J. Audio Engineering* **47** (12), 1061-1075 (1999).
  - V. Britanak and K. R. Rao, "A new fast algorithm for the unified forward and inverse MDCT/MDST computation," *Signal Processing* **82**, 433-459 (2002)
  - Vladimir Nikolajevic and Gerhard Fettweis, "Computation of forward and inverse MDCT using Clenshaw's recurrence formula," *IEEE Trans. Sig. Proc.* **51** (5), 1439-1444 (2003)
  - Che-Hong Chen, Bin-Da Liu, and Jar-Ferr Yang, "Recursive architectures for realizing modified discrete cosine transform and its inverse," *IEEE Trans. Circuits Syst. II: Analog Dig. Sig. Proc.* **50** (1), 38-45 (2003)
  - J.S. Wu, H.Z. Shu, L. Senhadji, and L.M. Luo, "Mixed-radix algorithm for the computation of forward and inverse MDCTs," *IEEE Trans. Circuits Syst. I: Reg. Papers* **56** (4), 784-794 (2009)
  - V. Britanak, "A survey of efficient MDCT implementations in MP3 audio coding standard: retrospective and state-of-the-art," *Signal. Process.* **91** (4), 624-672(2011)
