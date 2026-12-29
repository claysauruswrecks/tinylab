---
source_url: http://en.wikipedia.org/wiki/Discrete_Fourier_transform
ingested: 2026-12-28
kind: web-capture
title: "Discrete Fourier transform"
sha256: 2ff6422405da280ca92cac291934babcfe843ac4a5ca4e495daca538cd919da2
---
# Discrete Fourier transform

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), the **discrete Fourier transform** (**DFT**) is a discrete version of the [Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform) that converts a finite sequence of numbers into another sequence of the same length, representing the amplitude and phase of different [frequency](https://en.wikipedia.org/wiki/Frequency) components. In this way, it changes data from a description in terms of sampled values to a description in terms of oscillations. The inverse discrete Fourier transform reverses this process and recovers the original sequence.

For data sampled at equally spaced points, the DFT can be understood more precisely as converting between sample values and the coefficients of a [trigonometric polynomial](https://en.wikipedia.org/wiki/Trigonometric_polynomial) that interpolates those values. It is therefore a basic tool for numerical work with smooth [periodic functions](https://en.wikipedia.org/wiki/Periodic_function), which can often be approximated well by trigonometric polynomials. In practice, the DFT is usually computed by efficient [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform) (FFT) algorithms.

| [Fourier transforms](https://en.wikipedia.org/wiki/Fourier_transform) | 
|---|

The DFT is used in many practical applications of [Fourier analysis](https://en.wikipedia.org/wiki/Fourier_analysis).<sup>[\[1\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Strang-1)</sup> In [digital signal processing](https://en.wikipedia.org/wiki/Digital_signal_processing), the input is often a sampled quantity or [signal](<https://en.wikipedia.org/wiki/Signal_(information_theory)>) that varies over time, such as the pressure of a [sound wave](https://en.wikipedia.org/wiki/Sound_wave), a [radio](https://en.wikipedia.org/wiki/Radio) signal, or daily [temperature](https://en.wikipedia.org/wiki/Temperature) readings, sampled over a finite time interval (often defined by a [window function](https://en.wikipedia.org/wiki/Window_function)<sup>[\[2\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Sahidullah-2)</sup>). In [image processing](https://en.wikipedia.org/wiki/Image_processing), the samples can be the values of [pixels](https://en.wikipedia.org/wiki/Pixel) along a row or column of a [raster image](https://en.wikipedia.org/wiki/Raster_image). The DFT is also used to efficiently solve [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations), and to perform other operations such as [convolutions](https://en.wikipedia.org/wiki/Convolution) or multiplying large integers.

Since the DFT deals with a finite amount of data, it can be implemented in [computers](https://en.wikipedia.org/wiki/Computer) by [numerical algorithms](https://en.wikipedia.org/wiki/Numerical_algorithm) or even dedicated [hardware](https://en.wikipedia.org/wiki/Digital_circuit). These implementations usually employ efficient [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform) (FFT) algorithms;<sup>[\[3\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Cooley-3)</sup> so much so that the terms "FFT" and "DFT" are often used interchangeably. Prior to its current usage, the "FFT" [initialism](https://en.wikipedia.org/wiki/Initialism) may have also been used for the ambiguous term "[finite Fourier transform](<https://en.wikipedia.org/wiki/Finite_Fourier_transform_(disambiguation)>)".

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=1)\]

The *discrete Fourier transform* transforms a [sequence](https://en.wikipedia.org/wiki/Sequence) of *N* [complex numbers](https://en.wikipedia.org/wiki/Complex_number)  into another sequence of complex numbers,   which is defined by:


The transform is sometimes denoted by the symbol , as in or or .

As a [linear transformation](https://en.wikipedia.org/wiki/Linear_transformation) on a [finite-dimensional vector space](<https://en.wikipedia.org/wiki/Dimension_(vector_space)>), the DFT expression can also be written in terms of a [DFT matrix](https://en.wikipedia.org/wiki/DFT_matrix). When scaled appropriately, it becomes a [unitary matrix](https://en.wikipedia.org/wiki/Unitary_matrix), and the DFT can thus be viewed as a transformation from one [orthonormal basis](https://en.wikipedia.org/wiki/Orthonormal_basis) to another.

The inverse transform is given by:

**[Eq.2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#math_Eq.2)** is also -periodic (in index ).  In **[Eq.2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#math_Eq.2)**, each  is a complex number whose polar coordinates are the amplitude and phase of a complex sinusoidal component  of the function . (See [Discrete Fourier series](https://en.wikipedia.org/wiki/Discrete_Fourier_series).) The sinusoid's [frequency](https://en.wikipedia.org/wiki/Frequency) is  cycles per  samples.

The normalization factor multiplying the DFT and inverse DFT (IDFT), here 1 and , and the signs of the exponents are the most common [conventions](https://en.wikipedia.org/wiki/Sign_convention). The only actual requirements of these conventions are that the DFT and IDFT have opposite-sign exponents and that the product of their normalization factors be  An uncommon  normalization of  for both the DFT and IDFT makes the transform-pair unitary.

**[Eq.1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#math_Eq.1)** can also be evaluated outside the domain , and that extended sequence is -[periodic](https://en.wikipedia.org/wiki/Periodic_sequence). Accordingly, other sequences of  indices are sometimes used,  such as  (if  is even) and  (if  is odd), which amounts to swapping the left and right halves of the result of the transform.[\[4\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-mathworks-4)

### DFT including sampling interval

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=2)\]

Using the standard definition of the DFT omits the sampling interval (or sampling distance) in cases where the index corresponds to time via .

To relate the DFT coefficients to the continuous Fourier transform of sampled data, the sampling interval can be included explicitly as

Most software libraries compute the unscaled DFT coefficients , including their corresponding [FFT](https://en.wikipedia.org/wiki/Fast_Fourier_transform) implementations. The scaled coefficients can therefore be obtained as .

The corresponding inverse transform then becomes:

Where .

Using the inverse discrete Fourier transform as implemented in most software libraries, this can equivalently be written as:

When applying the DFT to physical data, the sampling interval (or equivalently ) is an essential part of the signal definition. Including the sampling interval ensures correct amplitude, energy, and frequency interpretation, particularly when combining or comparing data from different sources.

### Interpretations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=3)\]

The DFT can be regarded as transforming a finite sequence of equally-spaced [samples](<https://en.wikipedia.org/wiki/Sampling_(signal_processing)>) of a [function](<https://en.wikipedia.org/wiki/Function_(mathematics)>) into a same-length sequence of equally-spaced samples of the [discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform) (DTFT), which is a [complex-valued](https://en.wikipedia.org/wiki/Complex_number) function of frequency. The interval at which the DTFT is sampled is the reciprocal of the duration of the input sequence.[\[A\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-5)<sup>[\[5\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-6)</sup> An inverse DFT (IDFT) is a [Fourier series](https://en.wikipedia.org/wiki/Fourier_series), using the DTFT samples as coefficients of [complex](https://en.wikipedia.org/wiki/Complex_number) [sinusoids](https://en.wikipedia.org/wiki/Sine_wave) at the corresponding DTFT frequencies. It has the same sample-values as the original input sequence. The DFT is therefore said to be a [frequency domain](https://en.wikipedia.org/wiki/Frequency_domain) representation of the original input sequence.  If the original sequence spans all the non-zero values of a function, its DTFT is continuous (and periodic), and the DFT provides discrete samples of one cycle. If the original sequence is one cycle of a [periodic function](https://en.wikipedia.org/wiki/Periodic_function), the DFT provides all the non-zero values of one DTFT cycle.

**[Eq.1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#math_Eq.1)** can be interpreted or derived in various ways, for example:

- It completely describes the [discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform) (DTFT) of an -periodic sequence, which comprises only discrete frequency components.<sup>[\[B\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-7)</sup> ([Using the DTFT with periodic data](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Periodic_data))
- It can also provide uniformly spaced samples of the continuous DTFT of a finite length sequence.  ([§ Sampling the DTFT](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Sampling_the_DTFT))
- It is the [cross correlation](https://en.wikipedia.org/wiki/Cross_correlation) of the *input* sequence, , and a complex sinusoid at frequency  Thus it acts like a [matched filter](https://en.wikipedia.org/wiki/Matched_filter) for that frequency.
- It is the discrete analog of the formula for the coefficients of a [Fourier series](https://en.wikipedia.org/wiki/Fourier_series):

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=4)\]

This example demonstrates how to apply the DFT to a sequence of length and the input vector

Calculating the DFT of  using [Eq.1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#math_Eq.1)

results in

## Properties

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=5)\]

### Linearity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=6)\]

The DFT is a linear transform, i.e. if and , then for any complex numbers :

### Time and frequency reversal

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=7)\]

Reversing the time (i.e. replacing  by )<sup>[\[C\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-8)</sup> in  corresponds to reversing the frequency (i.e.  by ).[\[6\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-ProakisManolakis-9)<sup>: p.421</sup>  Mathematically, if  represents the vector **x** then

  if
  then

### Conjugation in time

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=8)\]

If  then .[\[6\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-ProakisManolakis-9)<sup>: p.423</sup> 

### Real and imaginary part

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=9)\]

This table shows some mathematical operations on  in the [time domain](https://en.wikipedia.org/wiki/Time_domain) and the corresponding effects on its DFT  in the frequency domain.

| Property | Time domain | Frequency domain | 
|---|---|---|
| Real part in time |  |  | 
| Imaginary part in time |  |  | 
| Real part in frequency |  |  | 
| Imaginary part in frequency |  |  | 

### Orthogonality

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=10)\]

The vectors , for , form an [orthogonal basis](https://en.wikipedia.org/wiki/Orthogonal_basis) over the set of *N*-dimensional complex vectors:

where  is the [Kronecker delta](https://en.wikipedia.org/wiki/Kronecker_delta). (In the last step, the summation is trivial if , where it is 1 + 1 + ⋯ = *N*, and otherwise is a [geometric series](https://en.wikipedia.org/wiki/Geometric_series) that can be explicitly summed to obtain zero.)  This orthogonality condition can be used to derive the formula for the IDFT from the definition of the DFT, and is equivalent to the unitarity property below.

### The Plancherel theorem and Parseval's theorem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=11)\]

If  and  are the DFTs of  and  respectively then [Parseval's theorem](https://en.wikipedia.org/wiki/Parseval's_theorem) states:

where the star denotes [complex conjugation](https://en.wikipedia.org/wiki/Complex_conjugate).<sup>[\[7\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Gbur-10)</sup> The [Plancherel theorem](https://en.wikipedia.org/wiki/Plancherel_theorem) is a special case of Parseval's theorem and states:

These theorems are also equivalent to the unitary condition below.

### Periodicity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=12)\]

The periodicity can be shown directly from the definition:

Similarly, it can be shown that the IDFT formula leads to a periodic extension of .

### Shift theorem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=13)\]

Multiplying  by a *linear phase*  for some integer *m* corresponds to a *circular shift* of the output :  is replaced by , where the subscript is interpreted [modulo](https://en.wikipedia.org/wiki/Modular_arithmetic) *N* (i.e., periodically).<sup>[\[7\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Gbur-10)</sup> Similarly, a [circular shift](https://en.wikipedia.org/wiki/Circular_shift) of the input  corresponds to multiplying the output  by a [linear phase](https://en.wikipedia.org/wiki/Linear_phase). Mathematically, if  represents the vector **x** then

  if
  then
  and

### Circular convolution theorem and cross-correlation theorem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=14)\]


The [convolution theorem](https://en.wikipedia.org/wiki/DTFT#Convolution) for the [discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform) (DTFT) indicates that a convolution of two sequences can be obtained as the inverse transform of the product of the individual transforms. An important simplification occurs when one of sequences is N-periodic, denoted here by  because  is non-zero at only discrete frequencies (see [DTFT § Periodic data](https://en.wikipedia.org/wiki/DTFT#Periodic_data)), and therefore so is its product with the [continuous function](https://en.wikipedia.org/wiki/Continuous_function)  That leads to a considerable simplification of the inverse transform.

where  is a [periodic summation](https://en.wikipedia.org/wiki/Periodic_summation) of the  sequence**:**

Customarily, the DFT and inverse DFT summations are taken over the domain . Defining those DFTs as  and , the result is**:**

In practice, the  sequence is usually length *N* or less, and  is a periodic extension of an N-length -sequence, which can also be expressed as a *circular function***:**

Then the convolution can be written as**:**

which gives rise to the interpretation as a *circular* convolution of  and [\[8\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Oppenheim-11)<sup>[\[9\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-McGillem-12)</sup> It is often used to efficiently compute their linear convolution. (see [Circular convolution](https://en.wikipedia.org/wiki/Circular_convolution#Example), [Fast convolution algorithms](https://en.wikipedia.org/wiki/Convolution#Fast_convolution_algorithms), and [Overlap-save](https://en.wikipedia.org/wiki/Overlap-save_method))

Similarly, the [cross-correlation](https://en.wikipedia.org/wiki/Cross-correlation) of  and  is given by**:**

### Uniqueness of the Discrete Fourier Transform

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=15)\]

As seen above, the discrete Fourier transform has the fundamental property of carrying convolution into componentwise product. A natural question is whether it is the only one with this ability. It has been shown [\[10\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-13)<sup>[\[11\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Baraquin-Ratier-14)</sup> that any linear transform that turns convolution into pointwise product is the DFT up to a permutation of coefficients. Since the number of permutations of n elements equals n!, there exist exactly n! linear and invertible maps with the same fundamental property as the DFT with respect to convolution.

### Convolution theorem duality

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=16)\]

It can also be shown that**:**

    which is the circular convolution of and .

### Trigonometric interpolation polynomial

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=17)\]

The [trigonometric interpolation polynomial](https://en.wikipedia.org/wiki/Trigonometric_interpolation_polynomial)

where the coefficients *X*<sub>*k*</sub> are given by the DFT of *x*<sub>*n*</sub> above, satisfies the interpolation property  for .

For even *N*, notice that the [Nyquist component](https://en.wikipedia.org/wiki/Nyquist_frequency)  is handled specially.

This interpolation is *not unique*: aliasing implies that one could add *N* to any of the complex-sinusoid frequencies (e.g. changing  to ) without changing the interpolation property, but giving *different* values in between the  points.  The choice above, however, is typical because it has two useful properties.  First, it consists of sinusoids whose frequencies have the smallest possible magnitudes: the interpolation is [bandlimited](https://en.wikipedia.org/wiki/Bandlimited). Second, if the   are real numbers, then  is real as well.

In contrast, the most obvious trigonometric interpolation polynomial is the one in which the frequencies range from 0 to  (instead of roughly  to  as above), similar to the inverse DFT formula. This interpolation does *not* minimize the slope, and is *not* generally real-valued for real ; its use is a common mistake.

### The unitary DFT

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=18)\]

Another way of looking at the DFT is to note that in the above discussion, the DFT can be expressed as the [DFT matrix](https://en.wikipedia.org/wiki/DFT_matrix), a [Vandermonde matrix](https://en.wikipedia.org/wiki/Vandermonde_matrix),
[introduced by Sylvester](https://en.wikipedia.org/wiki/Generalizations_of_Pauli_matrices#Construction:_The_clock_and_shift_matrices) in 1867,

where  is a primitive [*N*th root of unity](https://en.wikipedia.org/wiki/Roots_of_unity).

For example, in the case when , , and

(which is a [Hadamard matrix](https://en.wikipedia.org/wiki/Hadamard_matrix)) or when   as in the [Discrete Fourier transform § Example](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#Example) above, , and

The inverse transform is then given by the inverse of the above matrix,

With [unitary](https://en.wikipedia.org/wiki/Unitary_operator) normalization constants , the DFT becomes a [unitary transformation](https://en.wikipedia.org/wiki/Unitary_transformation), defined by a unitary matrix:

where  is the [determinant](https://en.wikipedia.org/wiki/Determinant) function. The determinant is the product of the eigenvalues, which are always  or  as described below.  In a real vector space, a unitary transformation can be thought of as simply a rigid rotation of the coordinate system, and all of the properties of a rigid rotation can be found in the unitary DFT.

The orthogonality of the DFT is now expressed as an [orthonormality](https://en.wikipedia.org/wiki/Orthonormal) condition (which arises in many areas of mathematics as described in [root of unity](https://en.wikipedia.org/wiki/Root_of_unity)):

If **X**  is defined as the unitary DFT of the vector **x**, then

and the [Parseval's theorem](https://en.wikipedia.org/wiki/Parseval's_theorem) is expressed as

If we view the DFT as just a coordinate transformation which simply specifies the components of a vector in a new coordinate system, then the above is just the statement that the [dot product](https://en.wikipedia.org/wiki/Dot_product) of two vectors is preserved under a unitary DFT transformation. For the special case , this implies that the length of a vector is preserved as well — this is just [Plancherel theorem](https://en.wikipedia.org/wiki/Plancherel_theorem),

A consequence of the [circular convolution theorem](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#Circular_convolution_theorem_and_cross-correlation_theorem) is that the DFT matrix F diagonalizes any [circulant matrix](https://en.wikipedia.org/wiki/Circulant_matrix).

### Expressing the inverse DFT in terms of the DFT

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=19)\]

A useful property of the DFT is that the inverse DFT can be easily expressed in terms of the (forward) DFT, via several well-known "tricks". (For example, in computations, it is often convenient to only implement a fast Fourier transform corresponding to one transform direction and then to get the other transform direction from the first.)

First, we can compute the inverse DFT by reversing all but one of the inputs:[\[12\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Duhamel-15)

(As usual, the subscripts are interpreted [modulo](https://en.wikipedia.org/wiki/Modular_arithmetic) *N*; thus, for , we have .)

Second, one can also conjugate the inputs and outputs:

Third, a variant of this conjugation trick, which is sometimes preferable because it requires no modification of the data values, involves swapping real and imaginary parts (which can be done on a computer simply by modifying [pointers](<https://en.wikipedia.org/wiki/Pointer_(computer_programming)>)). Define  as  with its real and imaginary parts swapped—that is, if  then  is .  Equivalently,  equals .  Then

That is, the inverse transform is the same as the forward transform with the real and imaginary parts swapped for both input and output, up to a normalization.[\[12\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Duhamel-15)

The conjugation trick can also be used to define a new transform, closely related to the DFT, that is [involutory](<https://en.wikipedia.org/wiki/Involution_(mathematics)>)—that is, which is its own inverse.  In particular,  is clearly its own inverse: .  A closely related involutory transformation (by a factor of ) is , since the  factors in  cancel the 2.  For real inputs , the real part of  is none other than the [discrete Hartley transform](https://en.wikipedia.org/wiki/Discrete_Hartley_transform), which is also involutory.

### Eigenvalues and eigenvectors

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=20)\]

The [eigenvalues](https://en.wikipedia.org/wiki/Eigenvalue) of the DFT matrix are simple and well-known, whereas the [eigenvectors](https://en.wikipedia.org/wiki/Eigenvector) are complicated, not unique, and are the subject of ongoing research. Explicit formulas are given with a significant amount of [number theory](https://en.wikipedia.org/wiki/Number_theory).[\[13\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-16)

Consider the unitary form  defined above for the DFT of length *N*, where

This matrix satisfies the [matrix polynomial](https://en.wikipedia.org/wiki/Matrix_polynomial) equation:

This can be seen from the inverse properties above: operating  twice gives the original data in reverse order, so operating  four times gives back the original data and is thus the [identity matrix](https://en.wikipedia.org/wiki/Identity_matrix).  This means that the eigenvalues  satisfy the equation:

Therefore, the eigenvalues of  are the fourth [roots of unity](https://en.wikipedia.org/wiki/Roots_of_unity):  is +1, −1, +*i*,  or −*i*.

Since there are only four distinct eigenvalues for this  matrix, they have some [multiplicity](https://en.wikipedia.org/wiki/Algebraic_multiplicity).  The multiplicity gives the number of [linearly independent](https://en.wikipedia.org/wiki/Linearly_independent) eigenvectors corresponding to each eigenvalue.  (There are *N* independent eigenvectors; a unitary matrix is never [defective](https://en.wikipedia.org/wiki/Defective_matrix).)

The problem of their multiplicity was solved by McClellan and Parks (1972), although it was later shown to have been equivalent to a problem solved by [Gauss](https://en.wikipedia.org/wiki/Carl_Friedrich_Gauss) (Dickinson and Steiglitz, 1982).  The multiplicity depends on the value of *N* [modulo](https://en.wikipedia.org/wiki/Modular_arithmetic) 4, and is given by the following table:

| Multiplicities of the eigenvalues λ of the unitary DFT matrix  U  as a function of the transform size  N  (in terms of an integer  m ). |  |  |  |  | 
|---|---|---|---|---|
| size *N* | λ = +1 | λ = −1 | λ = − *i* | λ = + *i* | 
|---|---|---|---|---|
| 4 *m* | *m* + 1 | *m* | *m* | *m* − 1 | 
| 4 *m* + 1 | *m* + 1 | *m* | *m* | *m* | 
| 4 *m* + 2 | *m* + 1 | *m* + 1 | *m* | *m* | 
| 4 *m* + 3 | *m* + 1 | *m* + 1 | *m* + 1 | *m* | 

Otherwise stated, the [characteristic polynomial](https://en.wikipedia.org/wiki/Characteristic_polynomial) of  is:

No simple analytical formula for general eigenvectors is known.   Moreover, the eigenvectors are not unique because any [linear combination](https://en.wikipedia.org/wiki/Linear_combination) of eigenvectors for the same eigenvalue is also an eigenvector for that eigenvalue.  Various researchers have proposed different choices of eigenvectors, selected to satisfy useful properties like [orthogonality](https://en.wikipedia.org/wiki/Orthogonality) and to have "simple" forms (e.g., McClellan and Parks, 1972; Dickinson and Steiglitz, 1982; Grünbaum, 1982; Candan *et al.*, 2000; Hanna *et al.*, 2004; Gurevich and Hadani, 2008).[\[14\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-:0-17)

One method to construct DFT eigenvectors to an eigenvalue  is based on the linear combination of operators:[\[15\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-18)[\[16\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-candan-19)[\[17\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-pei-20)

For an arbitrary vector , vector satisfies:

hence, vector  is, indeed, the eigenvector of DFT matrix . Operators  project vectors onto subspaces which are orthogonal for each value of .<sup>[\[16\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-candan-19)</sup> That is, for two eigenvectors,  and  we have:

However, in general, projection operator method does not produce orthogonal eigenvectors within one subspace.<sup>[\[17\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-pei-20)</sup> The operator  can be seen as a matrix, whose columns are eigenvectors of , but they are not orthogonal. When a set of vectors , spanning -dimensional space (where  is the multiplicity of eigenvalue ) is chosen to generate the set of eigenvectors  to eigenvalue , the mutual orthogonality of  is not guaranteed. However, the orthogonal set can be obtained by further applying orthogonalization algorithm to the set , e.g. [Gram-Schmidt process](https://en.wikipedia.org/wiki/Gram-Schmidt_process).[\[18\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-21)

A straightforward approach to obtain DFT eigenvectors is to discretize an eigenfunction of the continuous [Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform), of which the most famous is the [Gaussian function](https://en.wikipedia.org/wiki/Gaussian_function). Since [periodic summation](https://en.wikipedia.org/wiki/Periodic_summation) of the function means discretizing its frequency spectrum and discretization means periodic summation of the spectrum, the discretized and periodically summed Gaussian function yields an eigenvector of the discrete transform:

The closed form expression for the series can be expressed by [Jacobi theta functions](https://en.wikipedia.org/wiki/Jacobi_theta_function) as

Several other simple closed-form analytical eigenvectors for special DFT period *N* were found (Casper-Yakimov, 2024):[\[19\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-22)

For DFT period *N* = 2*L* + 1 = 4*K* + 1, where *K* is an integer, the following is an eigenvector of DFT:

For DFT period *N* = 2*L* = 4*K*, where *K* is an integer, the following are eigenvectors of DFT:

For DFT period *N* = 4*K* - 1, where *K* is an integer, the following are eigenvectors of DFT:

The choice of eigenvectors of the DFT matrix has become important in recent years in order to define a discrete analogue of the [fractional Fourier transform](https://en.wikipedia.org/wiki/Fractional_Fourier_transform)—the DFT matrix can be taken to fractional powers by exponentiating the eigenvalues.<sup>[\[20\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-:1-23)</sup> For the [continuous Fourier transform](https://en.wikipedia.org/wiki/Continuous_Fourier_transform), the natural orthogonal eigenfunctions are the [Hermite functions](https://en.wikipedia.org/wiki/Hermite_function), so various discrete analogues of these have been employed as the eigenvectors of the DFT, such as the [Kravchuk polynomials](https://en.wikipedia.org/wiki/Kravchuk_polynomials).<sup>[\[14\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-:0-17)</sup>  The "best" choice of eigenvectors to define a fractional discrete Fourier transform remains an open question, however. Attempts were made to perform the [fractional Fourier transform](https://en.wikipedia.org/wiki/Fractional_Fourier_transform) using [confluent Vandermonde matrix](https://en.wikipedia.org/wiki/Vandermonde_matrix#Confluent_Vandermonde_matrices).[\[21\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-24)

### Uncertainty principles

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=21)\]

#### Probabilistic uncertainty principle

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=22)\]

If the random variable *X*<sub>*k*</sub> is constrained by

then

may be considered to represent a discrete [probability mass function](https://en.wikipedia.org/wiki/Probability_mass_function) of n, with an associated probability mass function constructed from the transformed variable,

For the case of continuous functions  and , the [Heisenberg uncertainty principle](https://en.wikipedia.org/wiki/Heisenberg_uncertainty_principle) states that

where  and  are the variances of  and  respectively, with the equality attained in the case of a suitably normalized [Gaussian distribution](https://en.wikipedia.org/wiki/Gaussian_distribution). Although the variances may be analogously defined for the DFT, an analogous uncertainty principle is not useful, because the uncertainty will not be shift-invariant. Still, a meaningful uncertainty principle has been introduced by Massar and Spindel.[\[22\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Massar-25)

However, the Hirschman [entropic uncertainty](https://en.wikipedia.org/wiki/Entropic_uncertainty) will have a useful analog for the case of the DFT.<sup>[\[23\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-DeBrunner-26)</sup> The Hirschman uncertainty principle is expressed in terms of the [Shannon entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of the two probability functions.

In the discrete case, the Shannon entropies are defined as

and

and the [entropic uncertainty](https://en.wikipedia.org/wiki/Entropic_uncertainty) principle becomes[\[23\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-DeBrunner-26)

The equality is obtained for  equal to translations and modulations of a suitably normalized [Kronecker comb](https://en.wikipedia.org/wiki/Kronecker_comb) of period  where  is any exact integer divisor of . The probability mass function  will then be proportional to a suitably translated Kronecker comb of period .[\[23\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-DeBrunner-26)

#### Deterministic uncertainty principle

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=23)\]

There is also a well-known deterministic uncertainty principle that uses signal sparsity (or the number of non-zero coefficients).<sup>[\[24\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Donoho-27)</sup> Let  and  be the number of non-zero elements of the time and frequency sequences  and , respectively. Then,

As an immediate consequence of the [inequality of arithmetic and geometric means](https://en.wikipedia.org/wiki/Arithmetic–geometric_mean), one also has . Both uncertainty principles were shown to be tight for specifically chosen "picket-fence" sequences (discrete impulse trains), and find practical use for signal recovery applications.[\[24\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Donoho-27)

### DFT of real and purely imaginary signals

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=24)\]

- If  are [real numbers](https://en.wikipedia.org/wiki/Real_number), as they often are in practical applications, then the DFT  is [even symmetric](https://en.wikipedia.org/wiki/Even_and_odd_functions):

  , where  denotes [complex conjugation](https://en.wikipedia.org/wiki/Complex_conjugate).

It follows that for even and are real-valued, and the remainder of the DFT is completely specified by just complex numbers.

- If  are purely imaginary numbers, then the DFT  is [odd symmetric](https://en.wikipedia.org/wiki/Even_and_odd_functions):

  , where  denotes [complex conjugation](https://en.wikipedia.org/wiki/Complex_conjugate).

## Generalized DFT (shifted and non-linear phase)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=25)\]

It is possible to shift the transform sampling in time and/or frequency domain by some real shifts *a* and *b*, respectively. This is sometimes known as a **generalized DFT** (or **GDFT**), also called the **shifted DFT** or **offset DFT**, and has analogous properties to the ordinary DFT:

Most often, shifts of  (half a sample) are used. While the ordinary DFT corresponds to a periodic signal in both time and frequency domains,  produces a signal that is anti-periodic in frequency domain () and vice versa for . Thus, the specific case of  is known as an *odd-time odd-frequency* discrete Fourier transform (or O<sup>2</sup> DFT). Such shifted transforms are most often used for symmetric data, to represent different boundary symmetries, and for real-symmetric data they correspond to different forms of the discrete [cosine](https://en.wikipedia.org/wiki/Discrete_cosine_transform) and [sine](https://en.wikipedia.org/wiki/Discrete_sine_transform) transforms.

Another interesting choice is , which is called the **centered DFT** (or **CDFT**). The centered DFT has the useful property that, when *N* is a multiple of four, all four of its eigenvalues (see above) have equal multiplicities.[\[25\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Santhanam-28)[\[20\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-:1-23)

The term GDFT is also used for the non-linear phase extensions of DFT. Hence, GDFT method provides a generalization for constant amplitude orthogonal block transforms including linear and non-linear phase types. GDFT is a framework to improve time and frequency domain properties of the traditional DFT, e.g. auto/cross-correlations, by the addition of the properly designed phase shaping function (non-linear, in general) to the original linear phase functions.[\[26\]](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_note-Akansu-29)

The discrete Fourier transform can be viewed as a special case of the [z-transform](https://en.wikipedia.org/wiki/Z-transform), evaluated on the [unit circle](https://en.wikipedia.org/wiki/Unit_circle) in the complex plane; more general z-transforms correspond to *complex* shifts *a* and *b* above.

## Multidimensional DFT

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=26)\]

The ordinary DFT transforms a one-dimensional sequence or [array](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>)  that is a function of exactly one discrete variable *n*.  The multidimensional DFT of a multidimensional array  that is a function of *d* discrete variables  for  in  is defined by:

where  as above and the *d* output indices run from .  This is more compactly expressed in [vector](https://en.wikipedia.org/wiki/Coordinate_vector) notation, where we define  and  as *d*-dimensional vectors of indices from 0 to , which we define as :

where the division is defined as to be performed element-wise, and the sum denotes the set of nested summations above.

The inverse of the multi-dimensional DFT is, analogous to the one-dimensional case, given by:

As the one-dimensional DFT expresses the input  as a superposition of sinusoids, the multidimensional DFT expresses the input as a superposition of [plane waves](https://en.wikipedia.org/wiki/Plane_wave), or multidimensional sinusoids. The direction of oscillation in space is . The amplitudes  are .  This decomposition is of great importance for everything from [digital image processing](https://en.wikipedia.org/wiki/Digital_image_processing) (two-dimensional) to solving [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations). The solution is broken up into plane waves.

The multidimensional DFT can be computed by the [composition](https://en.wikipedia.org/wiki/Function_composition) of a sequence of one-dimensional DFTs along each dimension.  In the two-dimensional case  the  independent DFTs of the rows (i.e., along ) are computed first to form a new array . Then the  independent DFTs of *y* along the columns (along ) are computed to form the final result .  Alternatively the columns can be computed first and then the rows. The order is immaterial because the nested summations above [commute](https://en.wikipedia.org/wiki/Commutative_operation).

An algorithm to compute a one-dimensional DFT is thus sufficient to efficiently compute a multidimensional DFT.  This approach is known as the *row-column* algorithm. There are also intrinsically [multidimensional FFT algorithms](https://en.wikipedia.org/wiki/Fast_Fourier_transform#Multidimensional_FFTs).

### The real-input multidimensional DFT

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=27)\]

For input data  consisting of [real numbers](https://en.wikipedia.org/wiki/Real_numbers), the DFT outputs have a conjugate symmetry similar to the one-dimensional case above:

where the star again denotes complex conjugation and the -th subscript is again interpreted modulo (for ).

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=28)\]

The DFT has seen wide usage across a large number of fields; we only sketch a few examples below (see also the references at the end). All applications of the DFT depend crucially on the availability of a fast algorithm to compute discrete Fourier transforms and their inverses, a [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform).

### Spectral analysis

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=29)\]

When the DFT is used for [signal spectral analysis](https://en.wikipedia.org/wiki/Signal_spectral_analysis), the  sequence usually represents a [finite set](https://en.wikipedia.org/wiki/Finite_set) of uniformly spaced time-samples of some signal , where  represents time.  The conversion from continuous time to samples (discrete-time) changes the underlying [Fourier transform](https://en.wikipedia.org/wiki/Continuous_Fourier_transform) of  into a [discrete-time Fourier transform](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform) (DTFT), which generally entails a type of distortion called [aliasing](https://en.wikipedia.org/wiki/Aliasing).  Choice of an appropriate sample-rate (see *[Nyquist rate](https://en.wikipedia.org/wiki/Nyquist_rate)*) is the key to minimizing that distortion.  Similarly, the conversion from a very long (or infinite) sequence to a manageable size entails a type of distortion called *[leakage](https://en.wikipedia.org/wiki/Spectral_leakage)*, which is manifested as a loss of detail (a.k.a. resolution) in the DTFT.  Choice of an appropriate sub-sequence length is the primary key to minimizing that effect.  When the available data (and time to process it) is more than the amount needed to attain the desired frequency resolution, a standard technique is to perform multiple DFTs, for example to create a [spectrogram](https://en.wikipedia.org/wiki/Spectrogram).  If the desired result is a power spectrum and noise or randomness is present in the data, averaging the magnitude components of the multiple DFTs is a useful procedure to reduce the [variance](https://en.wikipedia.org/wiki/Variance) of the spectrum (also called a [periodogram](https://en.wikipedia.org/wiki/Periodogram) in this context); two examples of such techniques are the [Welch method](https://en.wikipedia.org/wiki/Welch_method) and the [Bartlett method](https://en.wikipedia.org/wiki/Bartlett_method); the general subject of estimating the power spectrum of a noisy signal is called [spectral estimation](https://en.wikipedia.org/wiki/Spectral_estimation).

A final source of distortion (or perhaps *illusion*) is the DFT itself, because it is just a discrete sampling of the DTFT, which is a function of a continuous frequency domain.  That can be mitigated by increasing the resolution of the DFT.  That procedure is illustrated at [§ Sampling the DTFT](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Sampling_the_DTFT).

- The procedure is sometimes referred to as *zero-padding*, which is a particular implementation used in conjunction with the [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform) (FFT) algorithm.  The inefficiency of performing multiplications and additions with zero-valued "samples" is more than offset by the inherent efficiency of the FFT.
- As already stated, leakage imposes a limit on the inherent resolution of the DTFT, so there is a practical limit to the benefit that can be obtained from a fine-grained DFT.

### Optics, diffraction, and tomography

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=30)\]

The discrete Fourier transform is widely used with spatial frequencies in modeling the way that light, electrons, and other probes travel through optical systems and scatter from objects in two and three dimensions. The dual (direct/reciprocal) vector space of three dimensional objects further makes available a three dimensional [reciprocal lattice](https://en.wikipedia.org/wiki/Reciprocal_lattice), whose construction from translucent object shadows (via the [Fourier slice theorem](https://en.wikipedia.org/wiki/Projection-slice_theorem)) allows [tomographic reconstruction](https://en.wikipedia.org/wiki/Tomographic_reconstruction) of three dimensional objects with a wide range of applications e.g. in modern medicine.

### Filter bank

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=31)\]

See [§ FFT filter banks](https://en.wikipedia.org/wiki/Filter_bank#FFT_filter_banks) and [§ Sampling the DTFT](https://en.wikipedia.org/wiki/Discrete-time_Fourier_transform#Sampling_the_DTFT).

### Data compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=32)\]

The field of digital signal processing relies heavily on operations in the frequency domain (i.e. on the Fourier transform). For example, several [lossy](https://en.wikipedia.org/wiki/Lossy_compression) image and sound compression methods employ the discrete Fourier transform: the signal is cut into short segments, each is transformed, and then the Fourier coefficients of high frequencies, which are assumed to be unnoticeable, are discarded. The decompressor computes the inverse transform based on this reduced number of Fourier coefficients. (Compression applications often use a specialized form of the DFT, the [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) or sometimes the [modified discrete cosine transform](https://en.wikipedia.org/wiki/Modified_discrete_cosine_transform).)

Some relatively recent compression algorithms, however, use [wavelet transforms](https://en.wikipedia.org/wiki/Wavelet_transform), which give a more uniform compromise between time and frequency domain than obtained by chopping data into segments and transforming each segment.  In the case of [JPEG2000](https://en.wikipedia.org/wiki/JPEG2000), this avoids the spurious image features that appear when images are highly compressed with the original [JPEG](https://en.wikipedia.org/wiki/JPEG).

### Partial differential equations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=33)\]

Discrete Fourier transforms are often used to solve [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations), where again the DFT is used as an approximation for the [Fourier series](https://en.wikipedia.org/wiki/Fourier_series) (which is recovered in the limit of infinite *N*). The advantage of this approach is that it expands the signal in complex exponentials , which are eigenfunctions of differentiation: . Thus, in the Fourier representation, differentiation is simple—we just multiply by .  (However, the choice of  is not unique due to aliasing; for the method to be convergent, a choice similar to that in the [trigonometric interpolation](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#Trigonometric_interpolation_polynomial) section above should be used.) A [linear differential equation](https://en.wikipedia.org/wiki/Linear_differential_equation) with constant coefficients is transformed into an easily solvable [algebraic equation](https://en.wikipedia.org/wiki/Algebraic_equation). One then uses the inverse DFT to transform the result back into the ordinary spatial representation. Such an approach is called a [spectral method](https://en.wikipedia.org/wiki/Spectral_method).

### Polynomial multiplication

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=34)\]

Suppose we wish to compute the polynomial product *c*(*x*) = *a*(*x*) · *b*(*x*).  The ordinary product expression for the coefficients of *c* involves a linear (acyclic) convolution, where indices do not "wrap around."  This can be rewritten as a cyclic convolution by taking the coefficient vectors for *a*(*x*) and *b*(*x*) with constant term first, then appending zeros so that the resultant coefficient vectors **a** and **b** have dimension *d* > deg(*a*(*x*)) + deg(*b*(*x*)).  Then,

Where **c** is the vector of coefficients for *c*(*x*), and the convolution operator  is defined so

But convolution becomes multiplication under the DFT:

Here the vector product is taken elementwise.  Thus the coefficients of the product polynomial *c*(*x*) are just the terms 0, ..., deg(*a*(*x*)) + deg(*b*(*x*)) of the coefficient vector

With a [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform), the resulting algorithm takes *O*(*N* log *N*) arithmetic operations.  Due to its simplicity and speed, the [Cooley–Tukey FFT algorithm](https://en.wikipedia.org/wiki/Cooley–Tukey_FFT_algorithm), which is limited to [composite](https://en.wikipedia.org/wiki/Composite_number) sizes, is often chosen for the transform operation.  In this case, *d* should be chosen as the smallest integer greater than the sum of the input polynomial degrees that is factorizable into small prime factors (e.g. 2, 3, and 5, depending upon the FFT implementation).

#### Multiplication of large integers

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=35)\]

The fastest known [algorithms](https://en.wikipedia.org/wiki/Multiplication_algorithms) for the multiplication of very large [integers](https://en.wikipedia.org/wiki/Integer) use the polynomial multiplication method outlined above.  Integers can be treated as the value of a polynomial evaluated specifically at the number base, with the coefficients of the polynomial corresponding to the digits in that base (ex. ).  After polynomial multiplication, a relatively low-complexity carry-propagation step completes the multiplication.

#### Convolution

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=36)\]

When data is [convolved](https://en.wikipedia.org/wiki/Convolution) with a function with wide support, such as for downsampling by a large sampling ratio, because of the [convolution theorem](https://en.wikipedia.org/wiki/Convolution_theorem) and the FFT algorithm, it may be faster to transform it, multiply pointwise by the transform of the filter and then reverse transform it.  Alternatively, a good filter is obtained by simply truncating the transformed data and re-transforming the shortened data set.

## Some discrete Fourier transform pairs

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=37)\]

| Some DFT pairs |  |  | 
|---|---|---|
|  |  | Note | 
|---|---|---|
|  |  | Frequency shift theorem | 
|  |  | Time shift theorem | 
|  |  | Real DFT | 
|  |  | from the [geometric progression](https://en.wikipedia.org/wiki/Geometric_progression) formula | 
|  |  | from the [binomial theorem](https://en.wikipedia.org/wiki/Binomial_theorem) | 
|  |  | is a rectangular [window function](https://en.wikipedia.org/wiki/Window_function) of *W* points centered on *n*=0, where *W* is an [odd integer](https://en.wikipedia.org/wiki/Odd_integer), and  is a [sinc](https://en.wikipedia.org/wiki/Sinc)-like function (specifically,  is a [Dirichlet kernel](https://en.wikipedia.org/wiki/Dirichlet_kernel)) | 
|  |  | [Discretization](https://en.wikipedia.org/wiki/Discretization) and [periodic summation](https://en.wikipedia.org/wiki/Periodic_summation) of the scaled [Gaussian functions](https://en.wikipedia.org/wiki/Gaussian_function) for . Since either  or  is larger than one and thus warrants fast convergence of one of the two series, for large  you may choose to compute the frequency spectrum and convert to the time domain using the discrete Fourier transform. | 

## Generalizations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=38)\]

### Representation theory

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=39)\]

The DFT can be interpreted as a complex-valued [representation](https://en.wikipedia.org/wiki/Representation_theory) of the finite [cyclic group](https://en.wikipedia.org/wiki/Cyclic_group). In other words, a sequence of  complex numbers can be thought of as an element of -dimensional complex space  or equivalently a function  from the finite cyclic group of order  to the complex numbers, . So   is a [class function](https://en.wikipedia.org/wiki/Class_function) on the finite cyclic group, and thus can be expressed as a linear combination of the irreducible characters of this group, which are the roots of unity.

From this point of view, one may generalize the DFT to representation theory generally, or more narrowly to the [representation theory of finite groups](https://en.wikipedia.org/wiki/Representation_theory_of_finite_groups).

More narrowly still, one may generalize the DFT by either changing the target (taking values in a field other than the complex numbers), or the domain (a group other than a finite cyclic group), as detailed in the sequel.

### Other fields

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=40)\]

Many of the properties of the DFT only depend on the fact that  is a [primitive root of unity](https://en.wikipedia.org/wiki/Primitive_root_of_unity), sometimes denoted  or  (so that ).  Such properties include the completeness, orthogonality, Plancherel/Parseval, periodicity, shift, convolution, and unitarity properties above, as well as many FFT algorithms. For this reason, the discrete Fourier transform can be defined by using roots of unity in [fields](<https://en.wikipedia.org/wiki/Field_(mathematics)>) other than the complex numbers, and such generalizations are commonly called *number-theoretic transforms* (NTTs) in the case of [finite fields](https://en.wikipedia.org/wiki/Finite_field). For more information, see [number-theoretic transform](https://en.wikipedia.org/wiki/Number-theoretic_transform) and [discrete Fourier transform (general)](<https://en.wikipedia.org/wiki/Discrete_Fourier_transform_(general)>).

### Other finite groups

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=41)\]

The standard DFT acts on a sequence *x*<sub>0</sub>, *x*<sub>1</sub>, ..., *x*<sub>*N*−1</sub> of complex numbers, which can be viewed as a function {0, 1, ..., *N* − 1} → **C**. The multidimensional DFT acts on multidimensional sequences, which can be viewed as functions

This suggests the generalization to [Fourier transforms on arbitrary finite groups](https://en.wikipedia.org/wiki/Fourier_transform_on_finite_groups), which act on functions *G* → **C** where *G* is a [finite group](https://en.wikipedia.org/wiki/Finite_group). In this framework, the standard DFT is seen as the Fourier transform on a [cyclic group](https://en.wikipedia.org/wiki/Cyclic_group), while the multidimensional DFT is a Fourier transform on a direct sum of cyclic groups.

Further, Fourier transform can be on cosets of a group.

## Alternatives

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=42)\]

There are various alternatives to the DFT for various applications, prominent among which are [wavelets](https://en.wikipedia.org/wiki/Wavelet). The analog of the DFT is the [discrete wavelet transform](https://en.wikipedia.org/wiki/Discrete_wavelet_transform) (DWT). From the point of view of [time–frequency analysis](https://en.wikipedia.org/wiki/Time–frequency_analysis), a key limitation of the Fourier transform is that it does not include *location* information, only *frequency* information, and thus has difficulty in representing transients. As wavelets have location as well as frequency, they are better able to represent location, at the expense of greater difficulty representing frequency. For details, see [comparison of the discrete wavelet transform with the discrete Fourier transform](https://en.wikipedia.org/wiki/Discrete_wavelet_transform#Comparison_with_Fourier_transform).

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=43)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=44)\]

1. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-5) Equivalently, it is the ratio of the sampling frequency and the number of samples.
2. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-7) The non-zero components of a DTFT of a periodic sequence is a discrete set of frequencies identical to the DFT.
3. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-8) Time reversal for the DFT means replacing  by  and not  by  to avoid negative indices.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=45)\]

1. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Strang_1-0) Strang, Gilbert (May–June 1994). "Wavelets". *American Scientist*. **82** (3): 250–255. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1994AmSci..82..250S](https://scixplorer.org/abs/1994AmSci..82..250S). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [29775194](https://www.jstor.org/stable/29775194). This is the most important numerical algorithm of our lifetime...
2. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Sahidullah_2-0) Sahidullah, Md.; Saha, Goutam (Feb 2013). "A Novel Windowing Technique for Efficient Computation of MFCC for Speaker Recognition". *IEEE Signal Processing Letters*. **20** (2): 149–152. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1206.2437](https://arxiv.org/abs/1206.2437). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2013ISPL...20..149S](https://scixplorer.org/abs/2013ISPL...20..149S). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/LSP.2012.2235067](https://doi.org/10.1109%2FLSP.2012.2235067). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10900793](https://api.semanticscholar.org/CorpusID:10900793).
3. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Cooley_3-0) [J. Cooley](https://en.wikipedia.org/wiki/James_Cooley), P. Lewis, and P. Welch (1969). "The finite Fourier transform". *IEEE Transactions on Audio and Electroacoustics*. **17** (2): 77–85. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1969ITAuE..17...77C](https://scixplorer.org/abs/1969ITAuE..17...77C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TAU.1969.1162036](https://doi.org/10.1109%2FTAU.1969.1162036).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
4. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-mathworks_4-0) ["Shift zero-frequency component to center of spectrum – MATLAB fftshift"](http://www.mathworks.com/help/matlab/ref/fftshift.html). *mathworks.com*. Natick, MA 01760: The MathWorks, Inc. Retrieved 10 March 2014.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: location ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_location))
5. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-6) ["Discrete Fourier Transform frequencies"](https://www.statlect.com/matrix-algebra/discrete-Fourier-transform-frequencies). *www.statlect.com*. Retrieved 2025-11-25.
6. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-ProakisManolakis_9-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-ProakisManolakis_9-1) Proakis, John G.; Manolakis, Dimitri G. (1996), [*Digital Signal Processing: Principles, Algorithms and Applications*](https://archive.org/details/digitalsignalpro00proa) (3 ed.), Upper Saddle River, NJ: Prentice-Hall International, [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1996dspp.book.....P](https://scixplorer.org/abs/1996dspp.book.....P), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-394289-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-394289-7), sAcfAQAAIAAJ
7. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Gbur_10-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Gbur_10-1) [Gbur, Greg](https://en.wikipedia.org/wiki/Greg_Gbur) (2011). *Mathematical Methods for Optical Physics and Engineering*. Cambridge University Press. p. 432. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-51610-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-51610-5).
8. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Oppenheim_11-0) [Oppenheim, Alan V.](https://en.wikipedia.org/wiki/Alan_V._Oppenheim); [Schafer, Ronald W.](https://en.wikipedia.org/wiki/Ronald_W._Schafer); Buck, John R. (1999). [*Discrete-time signal processing*](https://archive.org/details/discretetimesign00alan) (2nd ed.). Upper Saddle River, N.J.: Prentice Hall. p. [571](https://archive.org/details/discretetimesign00alan/page/571). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-754920-2](https://en.wikipedia.org/wiki/Special:BookSources/0-13-754920-2).
9. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-McGillem_12-0) McGillem, Clare D.; Cooper, George R. (1984). *Continuous and Discrete Signal and System Analysis* (2 ed.). Holt, Rinehart and Winston. pp. 171–172. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-03-061703-0](https://en.wikipedia.org/wiki/Special:BookSources/0-03-061703-0).
10. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-13) Amiot, Emmanuel (2016). [*Music through Fourier Space*](https://link.springer.com/book/10.1007/978-3-319-45581-5). Computational Music Science. Zürich: Springer. p. 8. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-319-45581-5](https://doi.org/10.1007%2F978-3-319-45581-5). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-319-45581-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-319-45581-5). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [6224021](https://api.semanticscholar.org/CorpusID:6224021).
11. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Baraquin-Ratier_14-0) Isabelle Baraquin; Nicolas Ratier (2023). ["Uniqueness of the discrete Fourier transform"](https://doi.org/10.1016%2Fj.sigpro.2023.109041). *Signal Processing*. **209** 109041. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2023SigPr.20909041B](https://scixplorer.org/abs/2023SigPr.20909041B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.sigpro.2023.109041](https://doi.org/10.1016%2Fj.sigpro.2023.109041). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0165-1684](https://search.worldcat.org/issn/0165-1684).
12. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Duhamel_15-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Duhamel_15-1) P. Duhamel; B. Piron; J. M. Etcheto (1988). "On computing the inverse DFT". *IEEE Transactions on Acoustics, Speech, and Signal Processing*. **36** (2): 285–286. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1988ITASS..36..285D](https://scixplorer.org/abs/1988ITASS..36..285D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/29.1519](https://doi.org/10.1109%2F29.1519).
13. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-16) Morton, Patrick (1980). "On the eigenvectors of Schur's matrix". *Journal of Number Theory*. **12** (1): 122–127. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0022-314X(80)90083-9](https://doi.org/10.1016%2F0022-314X%2880%2990083-9). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[2027.42/23371](https://hdl.handle.net/2027.42%2F23371).
14. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-:0_17-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-:0_17-1) Natig M. Atakishiyev; Kurt Bernardo Wolf (1997). "Fractional Fourier-Kravchuk transform". *Journal of the Optical Society of America A*. **14** (7): 1467–1477. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1997JOSAA..14.1467A](https://scixplorer.org/abs/1997JOSAA..14.1467A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1364/JOSAA.14.001467](https://doi.org/10.1364%2FJOSAA.14.001467).
15. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-18) Bose, N. K. "Eigenvectors and eigenvalues of 1-D and nD DFT matrices." [AEU: International Journal of Electronics and Communications](https://en.wikipedia.org/wiki/AEU:_International_Journal_of_Electronics_and_Communications) 55.2 (2001): 131-133.
16. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-candan_19-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-candan_19-1) Candan, Ç. (2011). On the eigenstructure of DFT matrices \[DSP education\]. IEEE Signal Processing Magazine, 28(2), 105-108.
17. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-pei_20-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-pei_20-1) Pei, S. C., Ding, J. J., Hsue, W. L., & Chang, K. W. (2008). Generalized commuting matrices and their eigenvectors for DFTs, offset DFTs, and other periodic operations. IEEE Transactions on Signal Processing, 56(8), 3891-3904.
18. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-21) Erseghe, T., & Cariolaro, G. (2003). An orthonormal class of exact and simple DFT eigenvectors with a high degree of symmetry. IEEE transactions on signal processing, 51(10), 2527-2539.
19. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-22) F.N. Kong (2008). "Analytic Expressions of Two Discrete Hermite-Gaussian Signals". *IEEE Transactions on Circuits and Systems II: Express Briefs*. **55** (1): 56–60. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008ITCSE..55...56K](https://scixplorer.org/abs/2008ITCSE..55...56K). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TCSII.2007.909865](https://doi.org/10.1109%2FTCSII.2007.909865). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5154718](https://api.semanticscholar.org/CorpusID:5154718).
20. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-:1_23-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-:1_23-1) Juan G. Vargas-Rubio; Balu Santhanam (2005). "On the multiangle centered discrete fractional Fourier transform". *IEEE Signal Processing Letters*. **12** (4): 273–276. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2005ISPL...12..273V](https://scixplorer.org/abs/2005ISPL...12..273V). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/LSP.2005.843762](https://doi.org/10.1109%2FLSP.2005.843762). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1499353](https://api.semanticscholar.org/CorpusID:1499353).
21. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-24) Moya-Cessa, H.; Soto-Eguibar, F. (2018). "Discrete fractional Fourier transform: Vandermonde approach". *IMA Journal of Applied Mathematics*. **83** (6): 908–916. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1604.06686](https://arxiv.org/abs/1604.06686). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/imamat/hxy028](https://doi.org/10.1093%2Fimamat%2Fhxy028).
22. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Massar_25-0) Massar, S.; Spindel, P. (2008). "Uncertainty Relation for the Discrete Fourier Transform". *Physical Review Letters*. **100** (19) 190401. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0710.0723](https://arxiv.org/abs/0710.0723). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008PhRvL.100s0401M](https://scixplorer.org/abs/2008PhRvL.100s0401M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1103/PhysRevLett.100.190401](https://doi.org/10.1103%2FPhysRevLett.100.190401). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [18518426](https://pubmed.ncbi.nlm.nih.gov/18518426). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10076374](https://api.semanticscholar.org/CorpusID:10076374).
23. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-DeBrunner_26-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-DeBrunner_26-1) [3](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-DeBrunner_26-2) DeBrunner, Victor; Havlicek, Joseph P.; Przebinda, Tomasz; Özaydin, Murad (2005). ["Entropy-Based Uncertainty Measures for , and  With a Hirschman Optimal Transform for "](http://redwood.berkeley.edu/w/images/9/95/2002-26.pdf) (PDF). *IEEE Transactions on Signal Processing*. **53** (8): 2690. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2005ITSP...53.2690D](https://scixplorer.org/abs/2005ITSP...53.2690D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TSP.2005.850329](https://doi.org/10.1109%2FTSP.2005.850329). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [206796625](https://api.semanticscholar.org/CorpusID:206796625). Retrieved 2011-06-23.
24. [1](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Donoho_27-0) [2](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Donoho_27-1) Donoho, D.L.; Stark, P.B (1989). "Uncertainty principles and signal recovery". *SIAM Journal on Applied Mathematics*. **49** (3): 906–931. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1989SJAM...49..906D](https://scixplorer.org/abs/1989SJAM...49..906D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0149053](https://doi.org/10.1137%2F0149053). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [115142886](https://api.semanticscholar.org/CorpusID:115142886).
25. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Santhanam_28-0) Santhanam, Balu; Santhanam, Thalanayar S. ["*Discrete Gauss-Hermite functions and eigenvectors of the centered discrete Fourier transform*"](https://ieeexplore.ieee.org/document/4217977), Proceedings of the 32nd IEEE *International Conference on Acoustics, Speech, and Signal Processing* (ICASSP 2007, SPTM-P12.4), vol. III, pp. 1385-1388.
26. [↑](http://en.wikipedia.org/wiki/Discrete_Fourier_transform#cite_ref-Akansu_29-0) Akansu, Ali N.; Agirman-Tosun, Handan ["*Generalized Discrete Fourier Transform With Nonlinear Phase*"](http://web.njit.edu/~akansu/PAPERS/AkansuIEEE-TSP2010.pdf), IEEE *Transactions on Signal Processing*, vol. 58, no. 9, pp. 4547–4556, Sept. 2010.

## Further reading

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=46)\]

- Brigham, E. Oran (1988). *The fast Fourier transform and its applications*. Englewood Cliffs, N.J.: Prentice Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-307505-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-307505-2).
- Smith, Steven W. (1999). ["Chapter 8: The Discrete Fourier Transform"](http://www.dspguide.com/ch8/1.htm). *The Scientist and Engineer's Guide to Digital Signal Processing* (Second ed.). San Diego, Calif.: California Technical Publishing. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-9660176-3-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-9660176-3-2).
- [Cormen, Thomas H.](https://en.wikipedia.org/wiki/Thomas_H._Cormen); [Charles E. Leiserson](https://en.wikipedia.org/wiki/Charles_E._Leiserson); [Ronald L. Rivest](https://en.wikipedia.org/wiki/Ronald_L._Rivest); [Clifford Stein](https://en.wikipedia.org/wiki/Clifford_Stein) (2001). "Chapter 30: Polynomials and the FFT". [*Introduction to Algorithms*](https://en.wikipedia.org/wiki/Introduction_to_Algorithms) (Second ed.). MIT Press and McGraw-Hill. pp. [822](https://archive.org/details/introductiontoal00corm_691/page/n844)–848. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-262-03293-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-262-03293-3). esp. section 30.2: The DFT and FFT, pp. 830–838.
- J. H. McClellan; T. W. Parks (1972). "Eigenvalues and eigenvectors of the discrete Fourier transformation". *IEEE Transactions on Audio and Electroacoustics*. **20** (1): 66–74. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TAU.1972.1162342](https://doi.org/10.1109%2FTAU.1972.1162342).
- Bradley W. Dickinson; Kenneth Steiglitz (1982). ["Eigenvectors and functions of the discrete Fourier transform"](http://www.cs.princeton.edu/~ken/Eigenvectors82.pdf) (PDF). *IEEE Transactions on Acoustics, Speech, and Signal Processing*. **30** (1): 25–31. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1982ITASS..30...25D](https://scixplorer.org/abs/1982ITASS..30...25D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TASSP.1982.1163843](https://doi.org/10.1109%2FTASSP.1982.1163843). (Note that this paper has an apparent typo in its table of the eigenvalue multiplicities: the +*i*/−*i* columns are interchanged.  The correct table can be found in McClellan and Parks, 1972, and is easily confirmed numerically.)
- F. A. Grünbaum (1982). ["The eigenvectors of the discrete Fourier transform"](https://doi.org/10.1016%2F0022-247X%2882%2990199-8). *Journal of Mathematical Analysis and Applications*. **88** (2): 355–363. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0022-247X(82)90199-8](https://doi.org/10.1016%2F0022-247X%2882%2990199-8).
- C. Candan; M. A. Kutay; H. M.Ozaktas (2000). ["The discrete fractional Fourier transform"](http://www.ee.bilkent.edu.tr/~haldun/publications/ozaktas166.pdf) (PDF). *IEEE Transactions on Signal Processing*. **48** (5): 1329–1337. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2000ITSP...48.1329C](https://scixplorer.org/abs/2000ITSP...48.1329C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/78.839980](https://doi.org/10.1109%2F78.839980). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[11693/11130](https://hdl.handle.net/11693%2F11130). [Archived](https://web.archive.org/web/20170921231500/http://www.ee.bilkent.edu.tr/~haldun/publications/ozaktas166.pdf) (PDF) from the original on 2017-09-21.
- Magdy Tawfik Hanna, Nabila Philip Attalla Seif, and Waleed Abd El Maguid Ahmed (2004). "Hermite-Gaussian-like eigenvectors of the discrete Fourier transform matrix based on the singular-value decomposition of its orthogonal projection matrices". *IEEE Transactions on Circuits and Systems I: Regular Papers*. **51** (11): 2245–2254. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2004ITCSE..51.2245H](https://scixplorer.org/abs/2004ITCSE..51.2245H). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TCSI.2004.836850](https://doi.org/10.1109%2FTCSI.2004.836850). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14468134](https://api.semanticscholar.org/CorpusID:14468134).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
- Shamgar Gurevich; Ronny Hadani (2009). "On the diagonalization of the discrete Fourier transform". *Applied and Computational Harmonic Analysis*. **27** (1): 87–99. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0808.3281](https://arxiv.org/abs/0808.3281). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.acha.2008.11.003](https://doi.org/10.1016%2Fj.acha.2008.11.003). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14833478](https://api.semanticscholar.org/CorpusID:14833478). preprint at.
- Shamgar Gurevich; Ronny Hadani; Nir Sochen (2008). "The finite harmonic oscillator and its applications to sequences, communication and radar". *IEEE Transactions on Information Theory*. **54** (9): 4239–4253. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0808.1495](https://arxiv.org/abs/0808.1495). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008arXiv0808.1495G](https://scixplorer.org/abs/2008arXiv0808.1495G). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.2008.926440](https://doi.org/10.1109%2FTIT.2008.926440). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [6037080](https://api.semanticscholar.org/CorpusID:6037080). preprint at.
- Casper, William; Yakimov, Milen (2024). "The restricted discrete Fourier transform". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2407.20379](https://arxiv.org/abs/2407.20379) \[[math.CA](https://arxiv.org/archive/math.CA)\].

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Discrete_Fourier_transform&action=edit&section=47)\]
