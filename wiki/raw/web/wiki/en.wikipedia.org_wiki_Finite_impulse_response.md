---
source_url: http://en.wikipedia.org/wiki/Finite_impulse_response
ingested: 2026-12-28
kind: web-capture
title: "Finite impulse response"
sha256: 9690ca87b56a15481d252f38ea128a2e741e10ae067eff7303974c771c5a0c50
---
# Finite impulse response

In [signal processing](https://en.wikipedia.org/wiki/Signal_processing), a **finite impulse response** (**FIR**) **filter** is a [filter](<https://en.wikipedia.org/wiki/Filter_(signal_processing)>) whose [impulse response](https://en.wikipedia.org/wiki/Impulse_response) (or response to any finite length input) is of *finite* duration, because it settles to zero in finite time. This is in contrast to [infinite impulse response](https://en.wikipedia.org/wiki/Infinite_impulse_response) (IIR) filters, which may have internal feedback and may continue to respond indefinitely (usually decaying).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The [impulse response](https://en.wikipedia.org/wiki/Impulse_response) (that is, the output in response to a [Kronecker delta](https://en.wikipedia.org/wiki/Kronecker_delta) input) of an N<sup>th</sup>-order discrete-time FIR filter lasts exactly  samples (from first nonzero element through last nonzero element) before it then settles to zero.

FIR filters can be [discrete-time](https://en.wikipedia.org/wiki/Discrete-time) or [continuous-time](https://en.wikipedia.org/wiki/Discrete_time_and_continuous_time), and [digital](https://en.wikipedia.org/wiki/Digital_data) or [analog](https://en.wikipedia.org/wiki/Analog_circuits).

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=1)\]

For a [causal](https://en.wikipedia.org/wiki/Causal_filter) [discrete-time](https://en.wikipedia.org/wiki/Discrete-time) FIR filter of order *N*, each value of the output sequence is a weighted sum of the most recent input values**:**

where**:**

- is the input signal,
- is the output signal,
-  is the filter order; an <sup>th</sup>-order filter has  terms on the right-hand side
-  is the value of the impulse response at the *i'*th instant for  of an -order FIR filter.  If the filter is a direct form FIR filter then  is also a coefficient of the filter.

This computation is also known as [discrete convolution](https://en.wikipedia.org/wiki/Discrete_convolution).

The  in these terms are commonly referred to as *taps*, based on the structure of a [tapped delay line](https://en.wikipedia.org/wiki/Digital_delay_line) that in many implementations or block diagrams provides the delayed inputs to the multiplication operations.  One may speak of a *5th order/6-tap filter*, for instance.

The impulse response of the filter as defined is nonzero over a finite duration. Including zeros, the impulse response is the infinite sequence**:**

If an FIR filter is non-causal, the range of nonzero values in its impulse response can start before , with the defining formula appropriately generalized.

## Properties

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=2)\]

An FIR filter has a number of useful properties which sometimes make it preferable to an [infinite impulse response](https://en.wikipedia.org/wiki/Infinite_impulse_response) (IIR) filter. FIR filters:

- Require no feedback. This means that any rounding errors are not compounded by summed iterations. The same relative error occurs in each calculation. This also makes implementation simpler.
- Are inherently [stable](https://en.wikipedia.org/wiki/BIBO_stability), since the output is a sum of a finite number of finite multiples of the input values, so can be no greater than  times the largest value appearing in the input.
- Can easily be designed to be [linear phase](https://en.wikipedia.org/wiki/Linear_phase) by making the coefficient sequence symmetric. This property is sometimes desired for phase-sensitive applications, for example data communications, [seismology](https://en.wikipedia.org/wiki/Seismology), [crossover filters](https://en.wikipedia.org/wiki/Audio_crossover), and [mastering](https://en.wikipedia.org/wiki/Audio_mastering).

The main disadvantage of FIR filters is that considerably more computation power in a general purpose processor is required compared to an IIR filter with similar sharpness or [selectivity](<https://en.wikipedia.org/wiki/Selectivity_(radio)>), especially when low frequency (relative to the sample rate) cutoffs are needed.  However, many digital signal processors provide specialized hardware features to make FIR filters approximately as efficient as IIR for many applications.


A symmetric impulse response provides a mathematical condition for achieving a linear phase response. For a symmetric FIR filter of order N, the impulse response coefficients satisfy:

Under this condition, the frequency response can be expressed as:

where is a real-valued function. This expression shows that the filter has a linear phase response and a constant group delay of samples, except at frequencies where the frequency response is zero.

The constant group delay means that all frequency components are delayed by the same amount of time. Consequently, the relative phase relationships between frequency components are preserved. This property is particularly useful in audio signal processing, where preserving the waveform shape is important.[\[1\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-1)[\[2\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-2)

## Frequency response

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=3)\]

The filter's effect on the sequence  is described in the frequency domain by the [convolution theorem](https://en.wikipedia.org/wiki/Convolution_theorem)**:**

  and

where operators  and  respectively denote the [discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform) (DTFT) and its inverse. Therefore, the complex-valued, multiplicative function  is the filter's [frequency response](https://en.wikipedia.org/wiki/Frequency_response).  It is defined by a [Fourier series](https://en.wikipedia.org/wiki/Fourier_series)**:**

where the added subscript denotes -periodicity. Here  represents frequency in [normalized units](<https://en.wikipedia.org/wiki/Normalized_frequency_(digital_signal_processing)>) (*radians per sample*). The function  has a periodicity of  with  in units of *cycles per sample*, which is favored by many filter design applications.<sup>[\[A\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-3)</sup>  The value , called [Nyquist frequency](https://en.wikipedia.org/wiki/Nyquist_frequency), corresponds to    When the sequence   has a known sampling-rate  (in *samples per second*), ordinary frequency is related to normalized frequency by  *cycles per second* ([Hz](https://en.wikipedia.org/wiki/Hz)).  Conversely, if one wants to design a filter for ordinary frequencies   etc., using an application that expects *cycles per sample*, one would enter     etc.

can also be expressed in terms of the [Z-transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Relationship_to_the_Z-transform) of the filter impulse response:

## Filter design

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=4)\]

FIR filters are designed by finding the coefficients and filter order that meet certain specifications, which can be in the time domain (e.g. a [matched filter](https://en.wikipedia.org/wiki/Matched_filter)) or the frequency domain (most common).  Matched filters perform a cross-correlation between the input signal and a known pulse shape.  The FIR convolution is a cross-correlation between the input signal and a time-reversed copy of the impulse response.  Therefore, the matched filter's impulse response is "designed" by sampling the known pulse-shape and using those samples in reverse order as the coefficients of the filter.[\[3\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-4)

When a particular frequency response is desired, several different design methods are common:

1. [Window design method](http://en.wikipedia.org/wiki/Finite_impulse_response#Window_design_method)
2. Frequency sampling method
3. Least MSE (mean square error) method
4. [Parks–McClellan method](https://en.wikipedia.org/wiki/Parks–McClellan_method) (also known as the equiripple, optimal, or minimax method).  The [Remez exchange algorithm](https://en.wikipedia.org/wiki/Remez_algorithm) is commonly used to find an optimal equiripple set of coefficients.  Here the user specifies a desired frequency response, a weighting function for errors from this response, and a filter order *N*.  The algorithm then finds the set of  coefficients that minimize the maximum deviation from the ideal.  Intuitively, this finds the filter that is as close as possible to the desired response given that only  coefficients can be used.  This method is particularly easy in practice since at least one text<sup>[\[4\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-5)</sup> includes a program that takes the desired filter and *N*, and returns the optimum coefficients.
5. Equiripple FIR filters can be designed using the DFT algorithms as well.<sup>[\[5\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-6)</sup> The algorithm is iterative in nature. The DFT of an initial filter design is computed using the FFT algorithm (if an initial estimate is not available, h\[n\]=delta\[n\] can be used). In the Fourier domain, or DFT domain, the frequency response is corrected according to the desired specs, and the inverse DFT is then computed. In the time-domain, only the first N coefficients are kept (the other coefficients are set to zero). The process is then repeated iteratively: the DFT is computed once again, correction applied in the frequency domain and so on.

Software packages such as [MATLAB](https://en.wikipedia.org/wiki/MATLAB), [GNU Octave](https://en.wikipedia.org/wiki/GNU_Octave), [Scilab](https://en.wikipedia.org/wiki/Scilab), and [SciPy](https://en.wikipedia.org/wiki/SciPy) provide convenient ways to apply these different methods.

### Window design method

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=5)\]

In the window design method, one first designs an ideal IIR filter and then truncates the infinite impulse response by multiplying it with a finite length [window function](https://en.wikipedia.org/wiki/Window_function). The result is a finite impulse response filter whose frequency response is modified from that of the IIR filter. Multiplying the infinite impulse by the window function in the time domain results in the frequency response of the IIR being [convolved](https://en.wikipedia.org/wiki/Convolved) with the Fourier transform (or DTFT) of the window function. If the window's main lobe is narrow, the composite frequency response remains close to that of the ideal IIR filter.[\[6\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-7)

The ideal frequency response is often an ideal, rectangular low-pass, and the corresponding IIR is a [sinc function](https://en.wikipedia.org/wiki/Sinc_function).  The result of the frequency domain convolution is that the edges of the rectangle are tapered, and ripples appear in the passband and stopband.  Working backward, one can specify the slope (or width) of the tapered region (*[transition band](https://en.wikipedia.org/wiki/Transition_band)*) and the height of the ripples, and thereby derive the frequency-domain parameters of an appropriate window function.  Continuing backward to an impulse response can be done by iterating a filter design program to find the minimum filter order.  Another method is to restrict the solution set to the parametric family of [Kaiser windows](https://en.wikipedia.org/wiki/Kaiser_window), which provides closed form relationships between the time-domain and frequency domain parameters.  In general, that method will not achieve the minimum possible filter order, but it is particularly convenient for automated applications that require dynamic, on-the-fly, filter design.

The window design method is also advantageous for creating efficient [half-band filters](https://en.wikipedia.org/wiki/Half-band_filter), because the corresponding sinc function is zero at every other sample point (except the center one).  The product with the window function does not alter the zeros, so almost half of the coefficients of the final impulse response are zero.  An appropriate implementation of the FIR calculations can exploit that property to double the filter's efficiency.

### Least mean square error (MSE) method

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=6)\]

**Goal:**

  To design FIR filter in the MSE sense, we minimize the mean square error between the filter we obtained and the desired filter.
    , where is sampling frequency, is the spectrum of the filter we obtained, and is the spectrum of the desired filter.

**Method:**

  Given an *N*-point FIR filter , and .
  Step 1: Suppose even symmetric. Then, the discrete time Fourier transform of  is defined as 
  Step 2: Calculate mean square error.
    Therefore,
  Step 3: Minimize the mean square error by doing partial derivative of MSE with respect to 
    After organization, we have
  Step 4: Change  back to the presentation of 
    and

In addition, we can treat the importance of passband and stopband differently according to our needs by adding a weighted function, Then, the MSE error becomes

## Moving average example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=7)\]

A [moving average](https://en.wikipedia.org/wiki/Moving_average) filter is a very simple FIR filter. It is sometimes called a [boxcar](https://en.wikipedia.org/wiki/Boxcar_function) filter, especially when followed by [decimation](<https://en.wikipedia.org/wiki/Decimation_(signal_processing)>), or a [sinc-in-frequency](https://en.wikipedia.org/wiki/Sinc_filter#Frequency-domain_sinc). The filter coefficients, , are found via the following equation:

To provide a more specific example, we select the filter order:

The impulse response of the resulting filter is**:**

The block diagram on the right shows the second-order moving-average filter discussed below. The transfer function is**:**

The next figure shows the corresponding [pole–zero diagram](https://en.wikipedia.org/wiki/Pole–zero_diagram).  Zero frequency (DC) corresponds to (1, 0), positive frequencies advancing counterclockwise around the circle to the Nyquist frequency at (−1, 0).  Two poles are located at the origin, and two zeros are located at , .

The frequency response, in terms of [normalized frequency](<https://en.wikipedia.org/wiki/Normalized_frequency_(digital_signal_processing)>) *ω*, is**:**

The magnitude and phase components of  are plotted in the figure. But plots like these can also be generated by doing a [discrete Fourier transform](https://en.wikipedia.org/wiki/Discrete_Fourier_transform) (DFT) of the impulse response.<sup>[\[B\]](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_note-8)</sup> 
And because of symmetry, filter design or viewing software often displays only the \[0, π\] region. The magnitude plot indicates that the moving-average filter passes low frequencies with a gain near 1 and attenuates high frequencies, and is thus a crude [low-pass filter](https://en.wikipedia.org/wiki/Low-pass_filter). The phase plot is linear except for discontinuities at the two frequencies where the magnitude goes to zero.  The size of the discontinuities is π, representing a sign reversal. They do not affect the property of linear phase, as illustrated in the final figure.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=8)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=9)\]

1. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-3) An exception is MATLAB, which prefers a periodicity of  because the Nyquist frequency in units of *half-cycles/sample* is , a convenient choice for plotting software that displays the interval from 0 to the Nyquist frequency.
2. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-8) See [§ Sampling the DTFT](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Sampling_the_DTFT).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Finite_impulse_response&action=edit&section=10)\]

1. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-1) "Linear Phase Filters". [*Signal Processing Toolbox User's Guide*](https://web.stanford.edu/class/ee262/software/signal_tb.pdf) (PDF). The MathWorks. 2001. pp. 2–18.
2. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-2) "Digital Signal Processing Techniques". [*Mixed Signal Processing Design Seminar*](https://www.analog.com/media/en/training-seminars/design-handbooks/Mixed-Signal-Design-Seminar-1991/Section7.pdf) (PDF). Analog Devices.
3. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-4) Oppenheim, Alan V., Willsky, Alan S., and Young, Ian T.,1983: Signals and Systems, p. 256 (Englewood Cliffs, New Jersey: Prentice-Hall, Inc.) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-809731-3](https://en.wikipedia.org/wiki/Special:BookSources/0-13-809731-3)
4. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-5) Rabiner, Lawrence R., and Gold, Bernard, 1975: Theory and Application of Digital Signal Processing (Englewood Cliffs, New Jersey: Prentice-Hall, Inc.) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-914101-4](https://en.wikipedia.org/wiki/Special:BookSources/0-13-914101-4)
5. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-6) A. E. Cetin, O.N. Gerek, Y. Yardimci, "Equiripple FIR filter design by the FFT algorithm," IEEE Signal Processing Magazine, pp. 60–64, March 1997.
6. [↑](http://en.wikipedia.org/wiki/Finite_impulse_response#cite_ref-7) Proakis, John G.; Manolakis, Dimitris G. (2007). *Digital signal processing: principles, algorithms, and applications* (4th ed.). Upper Saddle River, NJ: Pearson/Prentice Hall. pp. 664–671. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-187374-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-187374-2).
