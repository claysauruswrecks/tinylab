---
source_url: https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#Parallel_algorithm
ingested: 2026-12-28
kind: web-capture
title: "Algorithms for calculating variance"
sha256: 0ede9fabaeb3502f41f30dfb3f3e4ce8c2436d8c38b28f3e37d89ed98f419e3d
---
# Algorithms for calculating variance

**Algorithms for calculating variance** play a major role in [computational statistics](https://en.wikipedia.org/wiki/Computational_statistics). A key difficulty in the design of good [algorithms](https://en.wikipedia.org/wiki/Algorithm) for this problem is that formulas for the [variance](https://en.wikipedia.org/wiki/Variance) may involve sums of squares, which can lead to [numerical instability](https://en.wikipedia.org/wiki/Numerical_instability) as well as to [arithmetic overflow](https://en.wikipedia.org/wiki/Arithmetic_overflow) when dealing with large values.

## Naïve algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=1)\]

A formula for calculating the variance of an entire [population](https://en.wikipedia.org/wiki/Statistical_population) of size *N* is:

Using [Bessel's correction](https://en.wikipedia.org/wiki/Bessel's_correction) to calculate an [unbiased](https://en.wikipedia.org/wiki/Estimator_bias) estimate of the population variance from a finite [sample](https://en.wikipedia.org/wiki/Statistical_sample) of *n* observations, the formula is:

Therefore, a naïve algorithm to calculate the estimated variance is given by the following:

- Let *n* ← 0, Sum ← 0, SumSq ← 0
- For each datum x:
  - *n* ← *n* + 1
  - Sum ← Sum + *x*
  - SumSq ← SumSq + *x* × *x*
- Var = (SumSq − (Sum × Sum) / n) / (n − 1)

This algorithm can easily be adapted to compute the variance of a finite population: simply divide by *n* instead of *n* − 1 on the last line.

Because SumSq and (Sum×Sum)/*n* can be very similar numbers, [cancellation can lead to](https://en.wikipedia.org/wiki/Catastrophic_cancellation) the [precision](<https://en.wikipedia.org/wiki/Precision_(arithmetic)>) of the result to be much less than the inherent precision of the [floating-point arithmetic](https://en.wikipedia.org/wiki/Floating-point_arithmetic) used to perform the computation.  Thus this algorithm should not be used in practice,[\[1\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Einarsson2005-1)<sup>[\[2\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Chan1983-2)</sup> and several alternate, numerically stable, algorithms have been proposed.<sup>[\[3\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-:1-3)</sup> This is particularly bad if the standard deviation is small relative to the mean.

## Computing shifted data

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=2)\]

The variance is [invariant](<https://en.wikipedia.org/wiki/Invariant_(mathematics)>) with respect to changes in a [location parameter](https://en.wikipedia.org/wiki/Location_parameter), a property which can be used to avoid the catastrophic cancellation in this formula.

with any constant, which leads to the new formula

The closer  is to the mean value, the more accurate the result will be, but just choosing any value inside the sample range will provide the desired stability.
If the values  are small, then there are no problems with the sum of its squares; on the contrary, if they are large, it necessarily means that the variance is large as well.
In any case the second term in the formula is always smaller than the first one, therefore no cancellation may occur.[\[2\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Chan1983-2)

The algorithm can be written in [Python programming language](<https://en.wikipedia.org/wiki/Python_(programming_language)>) as

```
def shifted_data_variance(data: list[float], K: float) -> float:
    if len(data) < 2:
        return 0.0
    n = Ex = Ex2 = 0.0
    for x in data:
        n += 1
        Ex += x - K
        Ex2 += (x - K) ** 2
    variance = (Ex2 - Ex**2 / n) / (n - 1)
    # use n instead of (n-1) if want to compute the exact variance of the given data
    # use (n-1) if data are samples of a larger population
    return variance
```
### Two-pass algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=3)\]

An alternative approach, using a different formula for the variance, first computes the sample mean,

and then computes the sum of the squares of the differences from the mean,

where *s* is the standard deviation.  This is given by the following code:

```
def two_pass_variance(data):
    n = len(data)
    mean = sum(data) / n
    variance = sum((x - mean) ** 2 for x in data) / (n - 1)
    return variance
```
This piece of code, if run on [CPython](https://en.wikipedia.org/wiki/CPython) 3.12 and newer, is always numerically stable. This is because these versions use Neumaier's [compensated summation](https://en.wikipedia.org/wiki/Compensated_summation) scheme for the `sum()` function, making it resistant to repeated roundoff error.<sup>[\[4\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-4)</sup> Many numerically oriented languages provide similar constructs.

This algorithm, if implemented with a naive addition `sum = 0; for x in data: sum += x; mean = sum / n`, would only be numerically stable if *n* is small because of repeated [round-off](https://en.wikipedia.org/wiki/Round-off_error) when adding a small number to a much, much larger one.[\[1\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Einarsson2005-1)[\[5\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-5)

## Incremental algorithms

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=4)\]

It is often useful to be able to compute the variance in a [single pass](https://en.wikipedia.org/wiki/One-pass_algorithm), inspecting each value  only once; for example, when the data is being collected without enough storage to keep all the values, or when costs of memory access dominate those of computation.  For such an [online algorithm](https://en.wikipedia.org/wiki/Online_algorithm), a [recurrence relation](https://en.wikipedia.org/wiki/Recurrence_relation) is required between quantities from which the required statistics can be calculated in a numerically stable fashion.

### Incremental shifted data

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=5)\]

Our shifted-data algorithm from before includes the simple updating of data in a loop, which is naturally incremental. It can be expressed as:[\[2\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Chan1983-2)

```
class ShiftDataVariance:
    def __init__(self):
        self.K = 0.0
        self.n = 0
        self.Ex = 0.0
        self.Ex2 = 0.0
    def add_variable(self, x: float):
        if self.n == 0:
            self.K = x
        self.n += 1
        self.Ex += x - self.K
        self.Ex2 += (x - self.K) ** 2
    
    def remove_variable(self, x: float):
        self.n -= 1
        self.Ex -= x - self.K
        self.Ex2 -= (x - self.K) ** 2
    def add_variables(self, xs: list[float]):
        # Python uses Neumaier's algorithm for the builtin sum() function,
        # which is more accurate than a simple loop.
        if self.n == 0 and xs:
            self.K = xs[0]
        self.n += len(xs)
        self.Ex += sum(x - self.K for x in xs)
        self.Ex2 += sum((x - self.K) ** 2 for x in xs)
    
    def get_mean(self) -> float:
        return self.K + self.Ex / self.n
    
    def get_variance(self) -> float:
        return (self.Ex2 - self.Ex**2 / self.n) / (self.n - 1)
```
### Welford's online algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=6)\]

Analogous to the two-pass algorithm above, it remains desirable to use the actual [mean](https://en.wikipedia.org/wiki/Mean) of the data instead of just picking the first element. The following formulas can be used to update the [mean](https://en.wikipedia.org/wiki/Mean) and (estimated) variance of the sequence, for an additional element *x*<sub>*n*</sub>. Here,  denotes the sample mean of the first *n* samples ,  their [biased sample variance](https://en.wikipedia.org/wiki/Variance#Biased_sample_variance), and  their [unbiased sample variance](https://en.wikipedia.org/wiki/Variance#Unbiased_sample_variance).

These formulas suffer from numerical instability, as they repeatedly subtract a small number from a big number which scales with *n*. A better quantity for updating is the sum of squares of differences from the current mean, , here denoted :

The following algorithm was found by Welford,[\[6\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-6)<sup>[\[7\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-7)</sup> and it has been thoroughly analyzed.[\[2\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Chan1983-2)<sup>[\[8\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-8)</sup> It is also common to denote  and .<sup>[\[9\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-9)</sup> An example Python implementation for Welford's algorithm is given below, using the same framework as the above "shifted data" algorithm:

```
class WelfordVariance:
    def __init__(self):   # Comparison to ShiftDataVariance:
        self.mean = 0.0   # = K + Ex / n
        self.count = 0    # = n
        self.M2 = 0.0     # = Ex2 - (Ex)^2 / n
    def add_variable(self, x: float):
        self.count += 1
        old_mean = self.mean
        self.mean += (x - self.mean) / self.count
        self.M2 += (x - old_mean) * (x - self.mean)
    def remove_variable(self, x: float):
        self.count -= 1
        new_mean = self.mean
        self.mean -= (x - self.mean) / self.count
        self.M2 -= (x - new_mean) * (x - self.mean)
        
    def get_mean(self) -> float:
        return self.mean
    def get_variance(self) -> float:
        return self.M2 / self.count
    
    def get_sample_variance(self) -> float:
        return self.M2 / (self.count - 1)
```
This algorithm is much less prone to loss of precision due to [catastrophic cancellation](https://en.wikipedia.org/wiki/Catastrophic_cancellation), but might not be as efficient because of the division operation inside the loop.  For a particularly robust two-pass algorithm for computing the variance, one can first compute and subtract an estimate of the mean, and then use this algorithm on the residuals.

The [parallel algorithm](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#Parallel_algorithm) below illustrates how to merge multiple sets of statistics calculated online.

### Weighted incremental algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=7)\]

The algorithm can be extended to handle unequal sample weights, replacing the simple counter *n* with the sum of weights seen so far.  West (1979)<sup>[\[10\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-10)</sup> suggests this [incremental algorithm](https://en.wikipedia.org/wiki/Incremental_computing):

```
def weighted_incremental_variance(data_weight_pairs: list[tuple[float, float]]) -> tuple[float, float, float]:
    w_sum = w_sum2 = mean = S = 0
    for x, w in data_weight_pairs:
        w_sum = w_sum + w
        w_sum2 = w_sum2 + w**2
        mean_old = mean
        mean = mean_old + (w / w_sum) * (x - mean_old)
        S = S + w * (x - mean_old) * (x - mean)
    population_variance = S / w_sum
    # Bessel's correction for weighted samples
    # Frequency weights
    sample_frequency_variance = S / (w_sum - 1)
 
    # Reliability weights
    sample_reliability_variance = S / (w_sum - w_sum2 / w_sum)
    return (
        population_variance,
        sample_frequency_variance,
        sample_reliability_variance,
    )
```
## Parallel algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=8)\]

[Chan](https://en.wikipedia.org/wiki/Tony_F._Chan) et al.<sup>[\[11\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-:0-11)</sup> note that Welford's online algorithm detailed above is a special case of an algorithm that works for combining arbitrary sets  and :

  .

This may be useful when, for example, multiple processing units may be assigned to discrete parts of the input.

Chan's method for estimating the mean is numerically unstable when  and both are large, because the [numerical error](https://en.wikipedia.org/wiki/Numerical_error) in  is not scaled down in the way that it is in the  case. In such cases, prefer . Reusing the `WelfordVariance` class from above, we have:

```
def merge(a: WelfordVariance, b: WelfordVariance) -> WelfordVariance:
    ab = WelfordVariance()
    ab.count = a.count + b.count
    delta = b.mean - a.mean
    ab.mean = (a.count * a.mean + b.count * b.mean) / ab.count
    ab.M2 = a.M2 + b.M2 + delta**2 * a.count * b.count / ab.count
    return ab
    
# example:
ab = merge(a, b)
print(ab.get_sample_variance())
```
This algorithm allows one to divide a dataset into several pieces, run them in parallel, and then merge the results together. This enables parallelization in any way, including [AVX](https://en.wikipedia.org/wiki/Advanced_Vector_Extensions), with [GPUs](https://en.wikipedia.org/wiki/Graphics_processing_unit), and [computer clusters](https://en.wikipedia.org/wiki/Computer_cluster). The algorithm can also be adapted for higher-order statistics as well as covariance.[\[3\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-:1-3)[\[12\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Terriberry-12)

## Example

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=9)\]

Assume that all floating point operations use standard [IEEE 754 double-precision](https://en.wikipedia.org/wiki/Double-precision_floating-point_format) arithmetic. Consider the sample (4, 7, 13, 16) from an infinite population. Based on this sample, the estimated population mean is 10, and the unbiased estimate of population variance is 30.  Both the naïve algorithm and two-pass algorithm compute these values correctly.

Next consider the sample (10<sup>8</sup> + 4, 10<sup>8</sup> + 7, 10<sup>8</sup> + 13, 10<sup>8</sup> + 16), which gives rise to the same estimated variance as the first sample.  The two-pass algorithm computes this variance estimate correctly, but the naïve algorithm returns 29.333333333333332 instead of 30.

While this loss of precision may be tolerable and viewed as a minor flaw of the naïve algorithm, further increasing the offset makes the error catastrophic.  Consider the sample (10<sup>9</sup> + 4, 10<sup>9</sup> + 7, 10<sup>9</sup> + 13, 10<sup>9</sup> + 16).  Again the estimated population variance of 30 is computed correctly by the two-pass algorithm, but the naïve algorithm now computes it as −170.66666666666666.  This is a serious problem with naïve algorithm and is due to [catastrophic cancellation](https://en.wikipedia.org/wiki/Catastrophic_cancellation) in the subtraction of two similar numbers at the final stage of the algorithm.

## Higher-order statistics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=10)\]

Terriberry<sup>[\[12\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Terriberry-12)</sup> extends Chan's formulae to calculating the third and fourth [central moments](https://en.wikipedia.org/wiki/Central_moment), needed for example when estimating [skewness](https://en.wikipedia.org/wiki/Skewness) and [kurtosis](https://en.wikipedia.org/wiki/Kurtosis):

Here the are again the sums of powers of differences from the mean , giving

For the incremental case (i.e., ), this simplifies to:

By preserving the value , only one division operation is needed and the [higher-order statistics](https://en.wikipedia.org/wiki/Higher-order_statistics) can thus be calculated for little incremental cost.

An example of the online algorithm for kurtosis implemented as described is:

```
def online_kurtosis(data):
    n = mean = M2 = M3 = M4 = 0
    for x in data:
        n1 = n
        n = n + 1
        delta = x - mean
        delta_n = delta / n
        delta_n2 = delta_n**2
        term1 = delta * delta_n * n1
        mean = mean + delta_n
        M4 = M4 + term1 * delta_n2 * (n**2 - 3*n + 3) + 6 * delta_n2 * M2 - 4 * delta_n * M3
        M3 = M3 + term1 * delta_n * (n - 2) - 3 * delta_n * M2
        M2 = M2 + term1
    # Note, you may also calculate variance using M2, and skewness using M3
    # Caution: If all the inputs are the same, M2 will be 0, resulting in a division by 0.
    kurtosis = (n * M4) / (M2**2) - 3
    return kurtosis
```
Pébaÿ<sup>[\[13\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-13)</sup>
further extends these results to arbitrary-order [central moments](https://en.wikipedia.org/wiki/Central_moment), for the incremental and the pairwise cases, and subsequently Pébaÿ et al.<sup>[\[14\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-14)</sup>
for weighted and compound moments. One can also find there similar formulas for [covariance](https://en.wikipedia.org/wiki/Covariance).

Choi and Sweetman<sup>[\[15\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Choi2010-15)</sup>
offer two alternative methods to compute the skewness and kurtosis, each of which can save substantial [computer memory](https://en.wikipedia.org/wiki/Computer_memory) requirements and [CPU time](https://en.wikipedia.org/wiki/CPU_time) in certain applications. The first approach is to compute the statistical moments by separating the data into bins and then computing the moments from the geometry of the resulting [histogram](https://en.wikipedia.org/wiki/Histogram), which effectively becomes a [one-pass algorithm](https://en.wikipedia.org/wiki/One-pass_algorithm) for higher moments. One benefit is that the statistical moment calculations can be carried out to arbitrary accuracy such that the computations can be tuned to the precision of, e.g., the data storage format or the original measurement hardware.  A relative histogram of a [random variable](https://en.wikipedia.org/wiki/Random_variable) can be constructed in the conventional way: the range of potential values is divided into bins and the number of occurrences within each bin are counted and plotted such that the area of each rectangle equals the portion of the sample values within that bin:

where and represent the frequency and the relative frequency at bin and is the total area of the histogram. After this normalization, the raw moments and central moments of can be calculated from the relative histogram:

where the superscript indicates the moments are calculated from the histogram. For constant bin width these two expressions can be simplified using :

The second approach from Choi and Sweetman<sup>[\[15\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-Choi2010-15)</sup> is an analytical methodology to combine statistical moments from individual segments of a time-history such that the resulting overall moments are those of the complete time-history. This methodology could be used for parallel computation of statistical moments with subsequent combination of those moments, or for combination of statistical moments computed at sequential times.

If sets of statistical moments are known: for , then each can be expressed in terms of the equivalent raw moments:

where is generally taken to be the duration of the time-history, or the number of points if is constant.

The benefit of expressing the statistical moments in terms of is that the sets can be combined by addition, and there is no upper limit on the value of .

where the subscript represents the concatenated time-history or combined . These combined values of can then be inversely transformed into raw moments representing the complete concatenated time-history

Known relationships between the raw moments () and the central moments () are then used to compute the central moments of the concatenated time-history. Finally, the statistical moments of the concatenated history are computed from the central moments:

## Covariance

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=11)\]

Very similar algorithms can be used to compute the [covariance](https://en.wikipedia.org/wiki/Covariance).

### Naïve algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=12)\]

The naïve algorithm is

For the algorithm above, one could use the following Python code:

```
def naive_covariance(data1, data2):
    n = len(data1)
    sum1 = sum(data1)
    sum2 = sum(data2)
    sum12 = sum([i1 * i2 for i1, i2 in zip(data1, data2)])
    covariance = (sum12 - sum1 * sum2 / n) / n
    return covariance
```
### With estimate of the mean

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=13)\]

As for the variance, the covariance of two random variables is also shift-invariant, so given any two constant values and it can be written:

and again choosing a value inside the range of values will stabilize the formula against catastrophic cancellation as well as make it more robust against big sums. Taking the first value of each [data set](https://en.wikipedia.org/wiki/Data_set), the algorithm can be written as:

```
def shifted_data_covariance(data_x, data_y):
    n = len(data_x)
    if n < 2:
        return 0
    kx = data_x[0]
    ky = data_y[0]
    Ex = Ey = Exy = 0
    for ix, iy in zip(data_x, data_y):  # for higher precision, use sum():
        Ex += ix - kx                   # Ex = sum(ix - kx for ix in data_x)  # or sum(ix) - kx * n
        Ey += iy - ky                   # Ey = sum(iy - ky for iy in data_y)  # or sum(iy) - ky * n
        Exy += (ix - kx) * (iy - ky)    # Exy = sum((ix - kx) * (iy - ky) for ix, iy in zip(data_x, data_y)) 
    return (Exy - Ex * Ey / n) / n
```
### Two-pass

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=14)\]

The two-pass algorithm first computes the sample means, and then the covariance:

The two-pass algorithm may be written as:

```
def two_pass_covariance(data1, data2):
    n = len(data1)
    mean1 = sum(data1) / n
    mean2 = sum(data2) / n
    covariance = 0
    for i1, i2 in zip(data1, data2):    # for higher precision, use sum():
        a = i1 - mean1                  # covariance = sum((i1 - mean1) * (i2 - mean2) for i1, i2 in zip(data1, data2))
        b = i2 - mean2
        covariance += a * b / n
    return covariance
```
### Online

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=15)\]

A stable one-pass algorithm exists, similar to the online algorithm for computing the variance, that computes co-moment :

The apparent asymmetry in that last equation is due to the fact that , so both update terms are equal to . Even greater accuracy can be achieved by first computing the means, then using the stable one-pass algorithm on the residuals.

Thus the covariance can be computed as

```
def online_covariance(data1, data2):
    meanx = meany = C = n = 0
    for x, y in zip(data1, data2):
        n += 1
        dx = x - meanx
        meanx += dx / n
        meany += (y - meany) / n
        C += dx * (y - meany)
    # covariance and Bessel's correction for sample
    return (C / n, C / (n - 1))
```
A small modification can also be made to compute the weighted covariance:

```
def online_weighted_covariance(data1, data2, data3):
    meanx = meany = 0
    wsum = wsum2 = 0
    C = 0
    for x, y, w in zip(data1, data2, data3):
        wsum += w
        wsum2 += w * w
        dx = x - meanx
        meanx += (w / wsum) * dx
        meany += (w / wsum) * (y - meany)
        C += w * dx * (y - meany)
    population_covar = C / wsum
    # Bessel's correction for sample variance
    # Frequency weights
    sample_frequency_covar = C / (wsum - 1)
    # Reliability weights
    sample_reliability_covar = C / (wsum - wsum2 / wsum)
```
Likewise, there is a formula for combining the covariances of two sets that can be used to parallelize the computation:[\[3\]](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_note-:1-3)

### Weighted batched version

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=16)\]

A version of the weighted online algorithm that does batched updated also exists: let denote the weights, and write

The covariance can then be computed as

(This can be used with Python's `sum` for better accuracy. Block updating is also related to the parallel/merge algorithm.)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=17)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=18)\]

1. [1](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Einarsson2005_1-0) [2](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Einarsson2005_1-1) Einarsson, Bo (2005). [*Accuracy and Reliability in Scientific Computing*](https://books.google.com/books?id=8hrDV5EbrEsC). SIAM. p. 47. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-89871-584-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-89871-584-2).
2. [1](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Chan1983_2-0) [2](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Chan1983_2-1) [3](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Chan1983_2-2) [4](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Chan1983_2-3) [Chan, Tony F.](https://en.wikipedia.org/wiki/Tony_F._Chan); [Golub, Gene H.](https://en.wikipedia.org/wiki/Gene_H._Golub); LeVeque, Randall J. (1983). ["Algorithms for computing the sample variance: Analysis and recommendations"](http://cpsc.yale.edu/sites/default/files/files/tr222.pdf) (PDF). *The American Statistician*. **37** (3): 242–247. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/00031305.1983.10483115](https://doi.org/10.1080%2F00031305.1983.10483115). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2683386](https://www.jstor.org/stable/2683386). [Archived](https://ghostarchive.org/archive/20221009/http://cpsc.yale.edu/sites/default/files/files/tr222.pdf) (PDF) from the original on 9 October 2022.
3. [1](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-:1_3-0) [2](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-:1_3-1) [3](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-:1_3-2) Schubert, Erich; Gertz, Michael (9 July 2018). [*Numerically stable parallel computation of (co-)variance*](http://dl.acm.org/citation.cfm?id=3221269.3223036). ACM. p. 10. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/3221269.3223036](https://doi.org/10.1145%2F3221269.3223036). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781450365055](https://en.wikipedia.org/wiki/Special:BookSources/9781450365055). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [49665540](https://api.semanticscholar.org/CorpusID:49665540).
4. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-4)
   - [What's New in Python 3.12](https://docs.python.org/3.12/whatsnew/3.12.html#other-language-changes)
   - Hettinger, R. ["Improve accuracy of builtin sum() for float inputs · Issue #100425 · python/cpython"](https://github.com/python/cpython/issues/100425). *GitHub - CPython v3.12 Added Features*. Retrieved 7 October 2023.
5. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-5) Higham, Nicholas J. (2002). "Problem 1.10". [*Accuracy and Stability of Numerical Algorithms*](https://epubs.siam.org/doi/book/10.1137/1.9780898718027) (2nd ed.). Philadelphia, PA: Society for Industrial and Applied Mathematics. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9780898718027](https://doi.org/10.1137%2F1.9780898718027). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-898715-21-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-898715-21-7). e[ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-89871-802-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-89871-802-7), 2002075848. Metadata also listed at [ACM Digital Library](https://dl.acm.org/doi/10.5555/579525).
6. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-6) Welford, B. P. (1962). "Note on a method for calculating corrected sums of squares and products". *[Technometrics](https://en.wikipedia.org/wiki/Technometrics)*. **4** (3): 419–420. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/1266577](https://doi.org/10.2307%2F1266577). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [1266577](https://www.jstor.org/stable/1266577).
7. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-7) [Donald E. Knuth](https://en.wikipedia.org/wiki/Donald_E._Knuth) (1998). *[The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming)*, volume 2: *Seminumerical Algorithms*, 3rd edn., p. 232. Boston: Addison-Wesley.
8. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-8) Ling, Robert F. (1974). "Comparison of Several Algorithms for Computing Sample Means and Variances". *Journal of the American Statistical Association*. **69** (348): 859–866. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/2286154](https://doi.org/10.2307%2F2286154). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2286154](https://www.jstor.org/stable/2286154).
9. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-9) Cook, John D. (30 September 2022) \[1 November 2014\]. ["Accurately computing sample variance"](http://www.johndcook.com/standard_deviation.html). *John D. Cook Consulting: Expert consulting in applied mathematics & data privacy*.
10. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-10) West, D. H. D. (1979). ["Updating Mean and Variance Estimates: An Improved Method"](https://doi.org/10.1145%2F359146.359153). *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **22** (9): 532–535. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/359146.359153](https://doi.org/10.1145%2F359146.359153). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [30671293](https://api.semanticscholar.org/CorpusID:30671293).
11. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-:0_11-0) [Chan, Tony F.](https://en.wikipedia.org/wiki/Tony_F._Chan); [Golub, Gene H.](https://en.wikipedia.org/wiki/Gene_H._Golub); LeVeque, Randall J. (November 1979). ["Updating Formulae and a Pairwise Algorithm for Computing Sample Variances"](http://i.stanford.edu/pub/cstr/reports/cs/tr/79/773/CS-TR-79-773.pdf) (PDF). Department of Computer Science, Stanford University. Technical Report STAN-CS-79-773, supported in part by Army contract No. DAAGEI-‘E-G-013.
12. [1](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Terriberry_12-0) [2](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Terriberry_12-1) Terriberry, Timothy B. (15 October 2008) \[9 December 2007\]. ["Computing Higher-Order Moments Online"](https://web.archive.org/web/20140423031833/http://people.xiph.org/~tterribe/notes/homs.html). Archived from [the original](http://people.xiph.org/~tterribe/notes/homs.html) on 23 April 2014. Retrieved 5 May 2008.
13. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-13) Pébay, Philippe Pierre (September 2008). ["Formulas for Robust, One-Pass Parallel Computation of Covariances and Arbitrary-Order Statistical Moments"](https://digital.library.unt.edu/ark:/67531/metadc837537/). Sponsoring Org.: USDOE. Albuquerque, NM, and Livermore, CA (United States): Sandia National Laboratories (SNL). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2172/1028931](https://doi.org/10.2172%2F1028931). [OSTI](<https://en.wikipedia.org/wiki/OSTI_(identifier)>) [1028931](https://www.osti.gov/biblio/1028931). Technical Report SAND2008-6212, TRN: US201201%%57, DOE Contract Number: AC04-94AL85000 – via UNT Digital Library.
14. [↑](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-14) Pébaÿ, Philippe; Terriberry, Timothy; Kolla, Hemanth; Bennett, Janine (2016). ["Numerically Stable, Scalable Formulas for Parallel and Online Computation of Higher-Order Multivariate Central Moments with Arbitrary Weights"](https://zenodo.org/record/1232635). *Computational Statistics*. **31** (4). Springer: 1305–1325. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00180-015-0637-z](https://doi.org/10.1007%2Fs00180-015-0637-z). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [124570169](https://api.semanticscholar.org/CorpusID:124570169).
15. [1](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Choi2010_15-0) [2](https://en.wikipedia.org/wiki/Algorithms_for_calculating_variance#cite_ref-Choi2010_15-1) Choi, Myoungkeun; Sweetman, Bert (2010). "Efficient Calculation of Statistical Moments for Structural Health Monitoring". *Journal of Structural Health Monitoring*. **9** (1): 13–24. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1177/1475921709341014](https://doi.org/10.1177%2F1475921709341014). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [17534100](https://api.semanticscholar.org/CorpusID:17534100).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Algorithms_for_calculating_variance&action=edit&section=19)\]
