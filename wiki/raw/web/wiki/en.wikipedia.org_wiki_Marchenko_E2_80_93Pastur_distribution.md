---
source_url: https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution
ingested: 2026-12-28
kind: web-capture
title: "Marchenko–Pastur distribution"
sha256: b5ea1a121065b68f806dea54049dccfff3f9a6be00a18ece9d949bd4a4bed8da
---
# Marchenko–Pastur distribution

| Marchenko-Pastur |  |  |  | 
|---|---|---|---|
| Notation |  |  |  | 
| [Parameters](https://en.wikipedia.org/wiki/Statistical_parameter) | aspect ratio (); scale (entry variance) |  |  | 
| [Support](<https://en.wikipedia.org/wiki/Support_(mathematics)>) | , with ; plus an atom at of mass when . |  |  | 
| [PDF](https://en.wikipedia.org/wiki/Probability_density_function) | for , and 0 otherwise. For add a point mass at . |  |  | 
| [CDF](https://en.wikipedia.org/wiki/Cumulative_distribution_function) | for ; for ; For , add a jump of size at . |  |  | 
| [Mean](https://en.wikipedia.org/wiki/Expected_value) |  |  |  | 
| [Mode](<https://en.wikipedia.org/wiki/Mode_(statistics)>) | if if |  |  | 
| [Variance](https://en.wikipedia.org/wiki/Variance) |  |  |  | 
| [Skewness](https://en.wikipedia.org/wiki/Skewness) |  |  |  | 
| [Excess kurtosis](https://en.wikipedia.org/wiki/Excess_kurtosis) | (excess ) |  |  | 
| [MGF](https://en.wikipedia.org/wiki/Moment-generating_function) | (continuous part). For , add  from the atom at . Bessel form (let , , , ): |  |  | 

In the mathematical theory of [random matrices](https://en.wikipedia.org/wiki/Random_matrix), the **Marchenko–Pastur distribution**, or **Marchenko–Pastur law**, describes the [asymptotic](https://en.wikipedia.org/wiki/Asymptotic) behavior of [singular values](https://en.wikipedia.org/wiki/Singular_value) of large rectangular [random matrices](https://en.wikipedia.org/wiki/Random_matrix).  The theorem is named after [Soviet](https://en.wikipedia.org/wiki/Soviet_Union) [Ukrainian](https://en.wikipedia.org/wiki/Ukrainians) mathematicians [Volodymyr Marchenko](https://en.wikipedia.org/wiki/Volodymyr_Marchenko) and [Leonid Pastur](https://en.wikipedia.org/wiki/Leonid_Pastur) who proved this result in 1967.

If denotes an random matrix whose entries are independent identically distributed random variables with mean 0 and variance , let

and let  be the [eigenvalues](https://en.wikipedia.org/wiki/Eigenvalue) of  (viewed as [random variables](https://en.wikipedia.org/wiki/Random_variable)).  Finally, consider the random measure

which is the empirical distribution, counting the number of eigenvalues in the subset included in .

**Theorem**. <sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> Assume that  so that the ratio .  Then  (in [weak\* topology](https://en.wikipedia.org/wiki/Weak_topology#Weak-*_topology) in [distribution](https://en.wikipedia.org/wiki/Convergence_in_distribution#Convergence_in_distribution)), where

and

with

The Marchenko–Pastur law also arises as the [free Poisson law](https://en.wikipedia.org/wiki/Poisson_distribution#Free_Poisson_distribution) in free probability theory, having rate  and jump size .

## Singular value bounds in the large system limit

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=1)\]

As the dimensions of a random matrix grow larger, the max/min singular values converge to .

These are useful *approximations* of singular value bounds for large matrices. For matrices of finite size as are typically encountered, they are more what you'd call "guidelines" than actual rules.

## Moments

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=2)\]

For each , its -th moment is[\[1\]](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_note-FOOTNOTEBaiSilverstein2010Section_3.1.1-1)

## Some transforms of this law

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=3)\]

The [Stieltjes transform](https://en.wikipedia.org/wiki/Stieltjes_transform) is given by

for complex numbers z of positive imaginary part, where the [complex square root](https://en.wikipedia.org/wiki/Complex_square_root) is also taken to have positive imaginary part.<sup>[\[2\]](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_note-FOOTNOTEBaiSilverstein2010Section_3.3.1-2)</sup> It satisfies the quadratic equation

The Stieltjes transform can be repackaged in the form of the R-transform, which is given by[\[3\]](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_note-FOOTNOTETulinoVerdú2004Section_2.2-3)

The S-transform is given by[\[3\]](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_note-FOOTNOTETulinoVerdú2004Section_2.2-3)

For the case of , the -transform <sup>[\[3\]](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_note-FOOTNOTETulinoVerdú2004Section_2.2-3)</sup> is given by  where  satisfies the Marchenko-Pastur law.

where

For exact analysis of high dimensional regression in the proportional asymptotic regime, a convenient form is often which simplifies to

The following functions and , where satisfies the Marchenko-Pastur law, show up in the limiting Bias and Variance respectively, of ridge regression and other regularized linear regression problems. One can show that and .

## Application to correlation matrices

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=4)\]

For the special case of correlation matrices, we know that and . This bounds the probability mass over the interval defined by

Since this distribution describes the spectrum of random matrices with mean 0, the eigenvalues of correlation matrices that fall inside of the aforementioned interval could be considered spurious or noise. For instance, obtaining a correlation matrix of 10 stock returns calculated over a 252 trading days period would render . Thus, out of 10 eigenvalues of said correlation matrix, only the values higher than 1.43 would be considered significantly different from random.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=5)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Marchenko%E2%80%93Pastur_distribution&action=edit&section=6)\]

1. [↑](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_ref-FOOTNOTEBaiSilverstein2010Section_3.1.1_1-0) [Bai & Silverstein 2010](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#CITEREFBaiSilverstein2010), Section 3.1.1.
2. [↑](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_ref-FOOTNOTEBaiSilverstein2010Section_3.3.1_2-0) [Bai & Silverstein 2010](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#CITEREFBaiSilverstein2010), Section 3.3.1.
3. [1](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_ref-FOOTNOTETulinoVerdú2004Section_2.2_3-0) [2](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_ref-FOOTNOTETulinoVerdú2004Section_2.2_3-1) [3](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#cite_ref-FOOTNOTETulinoVerdú2004Section_2.2_3-2) [Tulino & Verdú 2004](https://en.wikipedia.org/wiki/Marchenko%E2%80%93Pastur_distribution#CITEREFTulinoVerdú2004), Section 2.2.

- Bai, Zhidong; Silverstein, Jack W. (2010). *Spectral analysis of large dimensional random matrices*. Springer Series in Statistics (Second edition of 2006 original ed.). New York: [Springer](https://en.wikipedia.org/wiki/Springer_Publishing). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-1-4419-0661-8](https://doi.org/10.1007%2F978-1-4419-0661-8). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-0660-1](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-0660-1). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2567175](https://mathscinet.ams.org/mathscinet-getitem?mr=2567175). [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [1301.60002](https://zbmath.org/?format=complete&q=an:1301.60002).
- Epps, Brenden; Krivitzky, Eric M. (2019). "Singular value decomposition of noisy data: mode corruption". *Experiments in Fluids*. **60** (8): 1–30. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2019ExFl...60..121E](https://scixplorer.org/abs/2019ExFl...60..121E). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00348-019-2761-y](https://doi.org/10.1007%2Fs00348-019-2761-y). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [198436243](https://api.semanticscholar.org/CorpusID:198436243).
- Götze, F.; Tikhomirov, A. (2004). ["Rate of convergence in probability to the Marchenko–Pastur law"](https://doi.org/10.3150%2Fbj%2F1089206408). *Bernoulli*. **10** (3): 503–548. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3150/bj/1089206408](https://doi.org/10.3150%2Fbj%2F1089206408).
- Marchenko, V. A.; Pastur, L. A. (1967). "Распределение собственных значений в некоторых ансамблях случайных матриц" \[Distribution of eigenvalues for some sets of random matrices\]. *[Mat. Sb.](https://en.wikipedia.org/wiki/Matematicheskii_Sbornik)* N.S. (in Russian). **72** (114:4): 507–536. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1967SbMat...1..457M](https://scixplorer.org/abs/1967SbMat...1..457M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1070/SM1967v001n04ABEH001994](https://doi.org/10.1070%2FSM1967v001n04ABEH001994). [Link to free-access pdf of Russian version](https://www.mathnet.ru/php/archive.phtml?wshow=paper&jrnid=sm&paperid=4101&option_lang=eng)
- Nica, A.; [Speicher, R.](https://en.wikipedia.org/wiki/Roland_Speicher) (2006). [*Lectures on the Combinatorics of Free probability theory*](https://archive.org/details/lecturesoncombin00nica). Cambridge Univ. Press. pp. [204](https://archive.org/details/lecturesoncombin00nica/page/n220), 368. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-521-85852-6](https://en.wikipedia.org/wiki/Special:BookSources/0-521-85852-6). [Link to free download](http://rolandspeicher.com/literature/nica-speicher/) [Another free access site](https://www.google.com/search?tbs=bks:1&q=isbn:0521858526)
- [Tulino, Antonia M.](https://en.wikipedia.org/wiki/Antonia_Tulino); [Verdú, Sergio](https://en.wikipedia.org/wiki/Sergio_Verdú) (2004). "Random matrix theory and wireless communications". *[Foundations and Trends in Communications and Information Theory](https://en.wikipedia.org/wiki/Foundations_and_Trends_in_Communications_and_Information_Theory)*. **1** (1): 1–182. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1561/0100000001](https://doi.org/10.1561%2F0100000001). [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [1143.94303](https://zbmath.org/?format=complete&q=an:1143.94303).
- Zhang, W.; Abreu, G.; Inamori, M.; Sanada, Y. (2011). "Spectrum sensing algorithms via finite random matrices". *IEEE Transactions on Communications*. **60** (1): 164–175. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TCOMM.2011.112311.100721](https://doi.org/10.1109%2FTCOMM.2011.112311.100721). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [206642535](https://api.semanticscholar.org/CorpusID:206642535).
