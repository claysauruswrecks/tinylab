---
source_url: https://en.wikipedia.org/wiki/Strassen_algorithm
ingested: 2026-12-28
kind: web-capture
title: "Strassen algorithm"
sha256: 85bd0fb4a0a6370a84257e833d7919d6fcfcd7937c351c0f7355b266ef86e488
---
# Strassen algorithm

In [linear algebra](https://en.wikipedia.org/wiki/Linear_algebra), the **Strassen algorithm**, named after [Volker Strassen](https://en.wikipedia.org/wiki/Volker_Strassen), is an [algorithm for matrix multiplication](https://en.wikipedia.org/wiki/Matrix_multiplication_algorithm). It is faster than the standard matrix multiplication algorithm for large matrices, with a better [asymptotic complexity](https://en.wikipedia.org/wiki/Asymptotic_complexity) ( versus ), although the naive algorithm is often better for smaller matrices. The Strassen algorithm is slower than [the fastest known algorithms](https://en.wikipedia.org/wiki/Computational_complexity_of_matrix_multiplication) for extremely large matrices, but such [galactic algorithms](https://en.wikipedia.org/wiki/Galactic_algorithm) are not useful in practice, as they are much slower for matrices of practical size. For small matrices, highly optimized implementations of the conventional algorithm are generally faster because Strassen's additional additions and recursion overhead outweigh its reduction in multiplications.[\[2\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-huang_et_al.-2)

Strassen's algorithm works for any [ring](<https://en.wikipedia.org/wiki/Ring_(mathematics)>) such as plus/multiply, but not all [semirings](https://en.wikipedia.org/wiki/Semirings), particularly [combinatorial matrix multiplication](https://en.wikipedia.org/wiki/Combinatorial_matrix_theory) such as [min-plus](https://en.wikipedia.org/wiki/Min-plus_matrix_multiplication) or [boolean algebra](https://en.wikipedia.org/wiki/Boolean_algebra), where the naive algorithm still works.[\[3\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-CLRS4-3)

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=1)\]

[Volker Strassen](https://en.wikipedia.org/wiki/Volker_Strassen) first published this algorithm in 1969 and thereby proved that the  general matrix multiplication algorithm was not optimal.<sup>[\[4\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-4)</sup> The Strassen algorithm's publication resulted in more research about matrix multiplication that led to both asymptotically lower bounds and improved computational upper bounds.

## Algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=2)\]

Let ,  be two [square matrices](https://en.wikipedia.org/wiki/Square_matrix) over a [ring](<https://en.wikipedia.org/wiki/Ring_(mathematics)>) , for example matrices whose entries are integers or the real numbers. The goal of matrix multiplication is to calculate the matrix product . The following exposition of the algorithm assumes that all of these matrices have sizes that are powers of two (i.e., ), but this is only conceptually necessary — if the matrices ,  are not of type , the "missing" rows and columns can be filled with zeros to obtain matrices with sizes of powers of two.[\[5\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-thottethodi-5)

The Strassen algorithm partitions ,  and  into equally sized [block matrices](https://en.wikipedia.org/wiki/Block_matrix)

with . The naive algorithm would be:

This construction does not reduce the number of multiplications: 8 multiplications of matrix blocks are still needed to calculate the matrices, the same number of multiplications needed when using standard matrix multiplication.

The Strassen algorithm defines instead new values:

using only 7 multiplications (one for each ) instead of 8. We may now express the in terms of :

We recursively iterate this division process until the [submatrices](https://en.wikipedia.org/wiki/Submatrices) degenerate into numbers (elements of the ring ). If, as mentioned above, the original matrix had a size that was not a power of 2, then the resulting product will have zero rows and columns just like  and , and these will then be stripped at this point to obtain the (smaller) matrix  we really wanted.

Practical implementations of Strassen's algorithm switch to standard methods of matrix multiplication for small enough submatrices, for which those algorithms are more efficient. The particular crossover point for which Strassen's algorithm is more efficient depends on the specific implementation and hardware. Earlier authors had estimated that Strassen's algorithm is faster for matrices with widths from 32 to 128 for optimized implementations.<sup>[\[6\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-6)</sup> A 2005 study found “up to 15% speed-up over ATLAS alone”.<sup>[\[7\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-dalberto-7)</sup>  A more recent study (2016) observed benefits for double-precision square matrices as small as 500 × 500 on a single x86 core.[\[2\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-huang_et_al.-2)

## Improvements to Strassen algorithm

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=3)\]

It is possible to reduce the number of matrix additions by instead using the following form discovered by Winograd:[\[5\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-thottethodi-5)

where .

This reduces the number of matrix additions and subtractions from 18 to 15. The number of matrix multiplications is still 7, and the asymptotic complexity is the same.[\[8\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-FOOTNOTEKnuth1997500-8)[\[9\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-9)

The algorithm was further optimised in 2017 using an alternative basis,<sup>[\[10\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-10)</sup> reducing the number of matrix additions per bilinear step to 12 while maintaining the number of matrix multiplications, and again in 2023:[\[11\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-11)


## Asymptotic complexity

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=4)\]

The outline of the algorithm above showed that one can get away with just 7, instead of the traditional 8, matrix-matrix multiplications for the sub-blocks of the matrix. On the other hand, one has to do additions and subtractions of blocks, though this is of no concern for the overall complexity: Adding matrices of size requires only operations whereas multiplication is substantially more expensive (traditionally addition or multiplication operations).

The question then is how many operations exactly one needs for Strassen's algorithms, and how this compares with the standard matrix multiplication that takes approximately (where ) arithmetic operations, i.e. an asymptotic complexity .

The number of additions and multiplications required in the Strassen algorithm can be calculated as follows: let  be the number of operations for a  matrix. Then by recursive application of the Strassen algorithm, we see that , for some constant  that depends on the number of additions performed at each application of the algorithm. Hence , i.e., the asymptotic complexity for multiplying matrices of size  using the Strassen algorithm is  . The reduction in the number of arithmetic operations however comes at the price of a somewhat reduced [numerical stability](https://en.wikipedia.org/wiki/Numerical_stability).[\[12\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-12)

Strassen's algorithm needs to be compared to the "naive" way of doing the matrix multiplication that would require 8 instead of 7 multiplications of sub-blocks. This would then give rise to the complexity one expects from the standard approach: . The comparison of these two algorithms shows that *asymptotically*, Strassen's algorithm is faster: There exists a size  so that matrices that are larger are more efficiently multiplied with Strassen's algorithm than the "traditional" way. However, the asymptotic statement does not imply that Strassen's algorithm is *always* faster even for small matrices, and in practice this is in fact not the case: For small matrices, the cost of the additional additions of matrix blocks outweighs the savings in the number of multiplications. There are also other factors not captured by the analysis above, such as the difference in cost on today's hardware between loading data from memory onto processors vs. the cost of actually doing operations on this data. As a consequence of these sorts of considerations, Strassen's algorithm is typically only used on "large" matrices. This kind of effect is even more pronounced with alternative algorithms such as the one by [Coppersmith and Winograd](https://en.wikipedia.org/wiki/Coppersmith-Winograd_algorithm): While *asymptotically* even faster, the cross-over point  is so large that the algorithm is not generally used on matrices one encounters in practice.

### Rank or bilinear complexity

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=5)\]

The bilinear complexity or **rank** of a [bilinear map](https://en.wikipedia.org/wiki/Bilinear_map) is an important concept in the asymptotic complexity of matrix multiplication.  The rank of a bilinear map  over a field **F** is defined as (somewhat of an [abuse of notation](https://en.wikipedia.org/wiki/Abuse_of_notation))

In other words, the rank of a bilinear map is the length of its shortest bilinear computation.<sup>[\[13\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-13)</sup>  The existence of Strassen's algorithm shows that the rank of  matrix multiplication is no more than seven.  To see this, let us express this algorithm (alongside the standard algorithm) as such a bilinear computation.  In the case of matrices, the [dual spaces](https://en.wikipedia.org/wiki/Dual_space) **A**\* and **B**\* consist of maps into the field **F** induced by a scalar **[double-dot product](https://en.wikipedia.org/wiki/Dyadics#Product_of_dyadic_and_dyadic)**, (i.e. in this case the sum of all the entries of a [Hadamard product](<https://en.wikipedia.org/wiki/Hadamard_product_(matrices)>).)

|  | Standard algorithm |  |  |  | Strassen algorithm |  |  | 
| 1 |  |  |  |  |  |  |  | 
| 2 |  |  |  |  |  |  |  | 
| 3 |  |  |  |  |  |  |  | 
| 4 |  |  |  |  |  |  |  | 
| 5 |  |  |  |  |  |  |  | 
| 6 |  |  |  |  |  |  |  | 
| 7 |  |  |  |  |  |  |  | 
| 8 |  |  |  |  |  |  |  | 

It can be shown that the total number of elementary multiplications  required for matrix multiplication is tightly asymptotically bound to the rank , i.e. , or more specifically, since the constants are known, . One useful property of the rank is that it is submultiplicative for [tensor products](https://en.wikipedia.org/wiki/Tensor_product), and this enables one to show that  matrix multiplication can be accomplished with no more than  elementary multiplications for any .  (This -fold tensor product of the  matrix multiplication map with itself — an -th tensor power—is realized by the recursive step in the algorithm shown.)

### Cache behavior

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=6)\]

Strassen's algorithm is [cache oblivious](https://en.wikipedia.org/wiki/Cache-oblivious_algorithm). Analysis of its [cache](https://en.wikipedia.org/wiki/CPU_cache) behavior has shown it to incur

cache misses during its execution, assuming an idealized cache of size  (i.e. with  lines of length ).[\[14\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-prokop-14)

## Implementation considerations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=7)\]

The description above states that the matrices are square, and the size is a [power of two](https://en.wikipedia.org/wiki/Power_of_two), and that padding should be used if needed. This restriction allows the matrices to be split in half, recursively, until limit of [scalar multiplication](https://en.wikipedia.org/wiki/Scalar_multiplication) is reached. The restriction simplifies the explanation, and analysis of complexity, but is not actually necessary;<sup>[\[15\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-15)</sup>
and in fact, padding the matrix as described will increase the computation time and can easily eliminate the fairly narrow time savings obtained by using the method in the first place.

A good implementation will observe the following:

- It is not necessary nor desirable to use the Strassen algorithm down to the limit of scalars. Compared to conventional matrix multiplication, the algorithm adds a considerable workload in addition/subtractions; so below a certain size, it will be better to use conventional multiplication. Thus, for instance, a does not need to be padded to , since it could be subdivided down to matrices and conventional multiplication can then be used at that level.
- The method can indeed be applied to square matrices of any dimension.<sup>[\[7\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-dalberto-7)</sup> If the dimension is even, they are split in half as described. If the dimension is odd, zero padding by one row and one column can be applied first.<sup>[\[5\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-thottethodi-5)</sup> Such padding can be applied on-the-fly and lazily, and the extra rows and columns discarded as the result is formed. For instance, suppose the matrices are . They can be split so that the upper-left portion is  and the lower-right is . Wherever the operations require it, dimensions of  are zero padded to  first. Note, for instance, that the product  is only used in the lower row of the output, so is only required to be  rows high; and thus the left factor  used to generate it need only be  rows high; accordingly, there is no need to pad that sum to  rows; it is only necessary to pad  to  columns to match .

Furthermore, there is no need for the matrices to be square. Non-square matrices can be split in half using the same methods, yielding smaller non-square matrices. If the matrices are sufficiently non-square it will be worthwhile reducing the initial operation to more square products, using simple methods which are essentially , for instance:

- A product of size can be done as 20 separate operations, arranged to form the result;
- A product of size can be done as 10 separate operations, summed to form the result.

These techniques will make the implementation more complicated, compared to simply padding to a power-of-two square; however, it is a reasonable assumption that anyone undertaking an implementation of Strassen, rather than conventional multiplication, will place a higher priority on computational efficiency than on simplicity of the implementation.

In practice, Strassen's algorithm can be implemented to attain better performance than conventional multiplication even for matrices as small as , for matrices that are not at all square, and without requiring workspace beyond buffers that are already needed for a high-performance conventional multiplication.[\[2\]](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_note-huang_et_al.-2)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=8)\]

- [Computational complexity of mathematical operations](https://en.wikipedia.org/wiki/Computational_complexity_of_mathematical_operations)
- [Gauss–Jordan elimination](https://en.wikipedia.org/wiki/Gauss–Jordan_elimination)
- [Computational complexity of matrix multiplication](https://en.wikipedia.org/wiki/Computational_complexity_of_matrix_multiplication)
- [Z-order curve](https://en.wikipedia.org/wiki/Z-order_curve)
- [Karatsuba algorithm](https://en.wikipedia.org/wiki/Karatsuba_algorithm), for multiplying *n*-digit integers in  instead of in  time
  - A similar [complex multiplication algorithm](https://en.wikipedia.org/wiki/Multiplication_algorithm#Complex_number_multiplication) multiplies two complex numbers using 3 real multiplications instead of 4
- [Toom-Cook algorithm](https://en.wikipedia.org/wiki/Toom–Cook_multiplication), a faster generalization of the Karatsuba algorithm that permits recursive divide-and-conquer decomposition into more than 2 blocks at a time

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=9)\]

1. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-1) Schönhage, A.; Strassen, V. (1971). "Schnelle Multiplikation großer Zahlen". *Computing*. **7** (3–4): 281–292. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bf02242355](https://doi.org/10.1007%2Fbf02242355).
2. [1](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-huang_et_al._2-0) [2](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-huang_et_al._2-1) [3](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-huang_et_al._2-2) Huang, Jianyu; Smith, Tyler M.; Henry, Greg M.; van de Geijn, Robert A. (13 Nov 2016). [*Strassen's Algorithm Reloaded*](https://jianyuhuang.com/papers/sc16.pdf) (PDF). [SC16: The International Conference for High Performance Computing, Networking, Storage and Analysis](https://ieeexplore.ieee.org/xpl/conhome/7875333/proceeding). IEEE Press. pp. 690–701. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/SC.2016.58](https://doi.org/10.1109%2FSC.2016.58). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781467388153](https://en.wikipedia.org/wiki/Special:BookSources/9781467388153). The most naive implementation of one-level Strassen requires an additional seven submatrices \[...\]
3. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-CLRS4_3-0) Cormen, Thomas H.; Leiserson, Charles E.; Rivest, Ronald L.; Stein, Clifford (2022). [*Introduction to Algorithms*](https://mit.edu) (4th ed.). The MIT Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-262-04630-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-262-04630-5).
4. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-4) Strassen, Volker (1969). "Gaussian Elimination is not Optimal". *Numer. Math*. **13** (4): 354–356. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF02165411](https://doi.org/10.1007%2FBF02165411). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [121656251](https://api.semanticscholar.org/CorpusID:121656251).
5. [1](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-thottethodi_5-0) [2](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-thottethodi_5-1) [3](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-thottethodi_5-2) Thottethodi, M.; Chatterjee, S.; Lebeck, A.R. (1998). [*Tuning Strassen's Matrix Multiplication for Memory Efficiency*](https://users.cs.duke.edu/~alvy/papers/sc98/index.htm). Proceedings of the IEEE/ACM SC98 Conference. p. 36. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/sc.1998.10045](https://doi.org/10.1109%2Fsc.1998.10045). identification and reuse of common subexpressions
6. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-6) Skiena, Steven S. (1998), "§8.2.3 Matrix multiplication", *The Algorithm Design Manual*, Berlin, New York: [Springer-Verlag](https://en.wikipedia.org/wiki/Springer-Verlag), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-94860-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-94860-7).
7. [1](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-dalberto_7-0) [2](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-dalberto_7-1) D'Alberto, Paolo; Nicolau, Alexandru (2008). [*Using Recursion to Boost ATLAS's Performance*](https://ics.uci.edu/~paolo/Reference/paoloA.ishp-vi.pdf) (PDF). Sixth International Symposium on High Performance Computing (ISHPC 2005). pp. 142–151. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-540-77704-5\_12](https://doi.org/10.1007%2F978-3-540-77704-5_12). We show experimental results for 7 different systems.
8. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-FOOTNOTEKnuth1997500_8-0) [Knuth (1997)](https://en.wikipedia.org/wiki/Strassen_algorithm#CITEREFKnuth1997), p. 500.
9. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-9) Probert, Robert L. (1976). "On the Additive Complexity of Matrix Multiplication". *SIAM Journal on Computing*. **5** (2): 187–203. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0205016](https://doi.org/10.1137%2F0205016).
10. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-10) Karstadt, Elaye; Schwartz, Oded (2017-07-24). ["Matrix Multiplication, a Little Faster"](https://dl.acm.org/doi/10.1145/3087556.3087579). *Proceedings of the 29th ACM Symposium on Parallelism in Algorithms and Architectures*. ACM. pp. 101–110. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/3087556.3087579](https://doi.org/10.1145%2F3087556.3087579). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4503-4593-4](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4503-4593-4).
11. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-11) Schwartz, Oded; Vaknin, Noa (2023-12-31). ["Pebbling Game and Alternative Basis for High Performance Matrix Multiplication"](https://epubs.siam.org/doi/10.1137/22M1502719). *SIAM Journal on Scientific Computing*. **45** (6): C277–C303. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2023SJSC...45C.277S](https://scixplorer.org/abs/2023SJSC...45C.277S). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/22M1502719](https://doi.org/10.1137%2F22M1502719). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1064-8275](https://search.worldcat.org/issn/1064-8275).
12. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-12) Miller, Webb (1975). "Computational complexity and numerical stability". *SIAM J. Comput*. **4** (2): 97–107. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0204009](https://doi.org/10.1137%2F0204009).
13. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-13) Burgisser; Clausen; Shokrollahi (1997). *Algebraic Complexity Theory*. Springer-Verlag. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-60582-7](https://en.wikipedia.org/wiki/Special:BookSources/3-540-60582-7).
14. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-prokop_14-0) Frigo, Matteo; Leiserson, Charles E.; Prokop, Harald; Ramachandran, Sridhar (2012). ["Cache-Oblivious Algorithms"](https://cs.uwaterloo.ca/~imunro/cs840/frigo.pdf) (PDF). *ACM Transactions on Algorithms*. **8** (1). pp. 4:2–4:4, 4:6, 4:20. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2071379.2071383](https://doi.org/10.1145%2F2071379.2071383). P. 4:4, “an optimal cache-replacement strategy” and “the cache is fully associative”. P. 4:6, “stored in row-major order”. P. 4:6, “storage must be reused in a stack-like fashion”.
15. [↑](https://en.wikipedia.org/wiki/Strassen_algorithm#cite_ref-15) Higham, Nicholas J. (1990). ["Exploiting fast matrix multiplication within the level 3 BLAS"](http://www.maths.manchester.ac.uk/~higham/papers/high90s.pdf) (PDF). *ACM Transactions on Mathematical Software*. **16** (4): 352–368. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/98267.98290](https://doi.org/10.1145%2F98267.98290). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1813/6900](https://hdl.handle.net/1813%2F6900). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5715053](https://api.semanticscholar.org/CorpusID:5715053).

- [Thomas H. Cormen](https://en.wikipedia.org/wiki/Thomas_H._Cormen), [Charles E. Leiserson](https://en.wikipedia.org/wiki/Charles_E._Leiserson), [Ronald L. Rivest](https://en.wikipedia.org/wiki/Ronald_L._Rivest), and [Clifford Stein](https://en.wikipedia.org/wiki/Clifford_Stein). *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)*, Second Edition. MIT Press and McGraw-Hill, 2001. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03293-7](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03293-7). Chapter 28: Section 28.2: Strassen's algorithm for matrix multiplication, pp. 735–741.
- [Knuth, Donald](https://en.wikipedia.org/wiki/Donald_Knuth) (1997). *[The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming), Seminumerical Algorithms*. Vol. II (3rd ed.). Addison-Wesley. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-89684-2](https://en.wikipedia.org/wiki/Special:BookSources/0-201-89684-2).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Strassen_algorithm&action=edit&section=10)\]

- [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Strassen's Formulas"](https://mathworld.wolfram.com/StrassenFormulas.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*. (also includes formulas for fast [matrix inversion](https://en.wikipedia.org/wiki/Matrix_inversion))
- Tyler J. Earnest, *[Strassen's Algorithm on the Cell Broadband Engine](https://web.archive.org/web/20100612150812/http://www.mc2.umbc.edu/docs/earnest.pdf)*
