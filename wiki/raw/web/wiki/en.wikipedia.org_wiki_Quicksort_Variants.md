---
source_url: http://en.wikipedia.org/wiki/Quicksort#Variants
ingested: 2026-12-28
kind: web-capture
title: "Quicksort"
sha256: 4e96b7a7570a3fe0666decc66ecb82b394d671c73ee5a8502293bd61241e42ce
---
# Quicksort


| Quicksort |  | 
|---|---|
| Class | [Sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | (rarely) | 
| [Best-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | (simple partition) or (three-way partition and equal keys) | 
| [Average](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) |  | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [space complexity](https://en.wikipedia.org/wiki/Space_complexity) | auxiliary (naive) auxiliary (Hoare 1962) | 
| Optimal | No | 

**Quicksort** is an efficient, general-purpose [sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm). Quicksort was developed by British computer scientist [Tony Hoare](https://en.wikipedia.org/wiki/Tony_Hoare) in 1959[\[1\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-1)<sup>[\[2\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-2)</sup> and published in 1961.<sup>[\[3\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Hoare-1961-3)</sup> It is still a commonly used algorithm for sorting. Overall, it is slightly faster than [merge sort](https://en.wikipedia.org/wiki/Merge_sort) and [heapsort](https://en.wikipedia.org/wiki/Heapsort) for randomized data, particularly on larger distributions.[\[4\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-4)

Quicksort is a [divide-and-conquer algorithm](https://en.wikipedia.org/wiki/Divide-and-conquer_algorithm). It works by selecting a "pivot" element from the array and partitioning the other elements into two sub-arrays, according to whether they are less than or greater than the pivot. For this reason, it is sometimes called **partition-exchange sort**.<sup>[\[5\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-5)</sup> The sub-arrays are then sorted [recursively](<https://en.wikipedia.org/wiki/Recursion_(computer_science)>). This can be done [in-place](https://en.wikipedia.org/wiki/In-place_algorithm), requiring small additional amounts of [memory](https://en.wikipedia.org/wiki/Main_memory) to perform the sorting.

Quicksort is a [comparison sort](https://en.wikipedia.org/wiki/Comparison_sort), meaning that it can sort items of any type for which a "less-than" relation (formally, a [total order](https://en.wikipedia.org/wiki/Total_order)) is defined. It is a comparison-based sort since elements *a* and *b* are only swapped in case their relative order has been obtained in the transitive closure of prior comparison-outcomes. Most implementations of quicksort are not [stable](https://en.wikipedia.org/wiki/Sorting_algorithm#Stability), meaning that the relative order of equal sort items is not preserved.

[Mathematical analysis](https://en.wikipedia.org/wiki/Analysis_of_algorithms) of quicksort shows that, [on average](https://en.wikipedia.org/wiki/Best,_worst_and_average_case), the algorithm takes  comparisons to sort *n* items. In the [worst case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case), it makes  comparisons.

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=1)\]

The quicksort algorithm was developed in 1959 by [Tony Hoare](https://en.wikipedia.org/wiki/Tony_Hoare) while he was a visiting student at [Moscow State University](https://en.wikipedia.org/wiki/Moscow_State_University). At that time, Hoare was working on a [machine translation](https://en.wikipedia.org/wiki/Machine_translation) project for the [National Physical Laboratory](https://en.wikipedia.org/wiki/National_Physical_Laboratory,_UK). As a part of the translation process, he needed to sort the words in Russian sentences before looking them up in a Russian-English dictionary, which was in alphabetical order on [magnetic tape](https://en.wikipedia.org/wiki/Magnetic_tape_data_storage).<sup>[\[6\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-6)</sup> After recognizing that his first idea, [insertion sort](https://en.wikipedia.org/wiki/Insertion_sort), would be slow, he came up with a new idea. He wrote the partition part in Mercury [Autocode](https://en.wikipedia.org/wiki/Autocode) but had trouble dealing with the list of unsorted segments. On return to England, he was asked to write code for [Shellsort](https://en.wikipedia.org/wiki/Shellsort). Hoare mentioned to his boss that he knew of a faster algorithm, and his boss bet a [sixpence](<https://en.wikipedia.org/wiki/Sixpence_(British_coin)>) that he did not. His boss ultimately accepted that he had lost the bet. Hoare published a paper about his algorithm, including a theoretical analysis, in [The Computer Journal](https://en.wikipedia.org/wiki/The_Computer_Journal) [Volume 5, Issue 1, 1962, Pages 10–16](https://academic.oup.com/comjnl/article/5/1/10/395338?login=false). Later, Hoare learned about [ALGOL](https://en.wikipedia.org/wiki/ALGOL) and its ability to do recursion, which enabled him to publish an improved version of the algorithm in ALGOL in *[Communications of the Association for Computing Machinery](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*, the premier computer science journal of the time.[\[3\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Hoare-1961-3)<sup>[\[7\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-7)</sup> The ALGOL code is published in [Communications of the ACM (CACM), Volume 4, Issue 7 July 1961, pp 321 Algorithm 63: partition and Algorithm 64: Quicksort](https://dl.acm.org/doi/pdf/10.1145/366622.366642).

Quicksort gained widespread adoption, appearing, for example, in [Unix](https://en.wikipedia.org/wiki/Unix) as the default library sort subroutine. Hence, it lent its name to the [C standard library](https://en.wikipedia.org/wiki/C_standard_library) subroutine [qsort](https://en.wikipedia.org/wiki/Qsort)<sup>[\[8\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1993-8)</sup> and in the [reference implementation](https://en.wikipedia.org/wiki/Reference_implementation) of [Java](<https://en.wikipedia.org/wiki/Java_(programming_language)>).

[Robert Sedgewick](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>)'s PhD thesis in 1975 is considered a milestone in the study of Quicksort where he resolved many open problems related to the analysis of various pivot selection schemes including [Samplesort](https://en.wikipedia.org/wiki/Samplesort), adaptive partitioning by Van Emden<sup>[\[9\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-9)</sup> as well as derivation of expected number of comparisons and swaps.[\[8\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1993-8)[Jon Bentley](<https://en.wikipedia.org/wiki/Jon_Bentley_(computer_scientist)>) and [Doug McIlroy](https://en.wikipedia.org/wiki/Douglas_McIlroy) in 1993 incorporated various improvements for use in programming libraries, including a technique to deal with equal elements and a pivot scheme known as *pseudomedian of nine,* where a sample of nine elements is divided into groups of three and then the median of the three medians from three groups is chosen.<sup>[\[8\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1993-8)</sup> Bentley described another simpler and compact partitioning scheme in his book *Programming Pearls* that he attributed to [Nico Lomuto](https://en.wikipedia.org/wiki/Nico_Lomuto?action=edit&redlink=1). Later Bentley wrote that he used Hoare's version for years but never really understood it but Lomuto's version was simple enough to prove correct.<sup>[\[10\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-10)</sup> Bentley described Quicksort as the "most beautiful code I had ever written" in the same essay. Lomuto's partition scheme was also popularized by the textbook *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)* although it is inferior to Hoare's scheme because it does three times more swaps on average and degrades to *O*(*n*<sup>2</sup>) runtime when all elements are equal.[\[11\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-cs.stackexchange.com-11)<sup>\[*[self-published source?](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Self-published_sources)*\]</sup> McIlroy would further produce an *AntiQuicksort* (aqsort) function in 1998, which consistently drives even his 1993 variant of Quicksort into quadratic behavior by producing adversarial data on-the-fly.[\[12\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-12)

## Algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=2)\]

Quicksort is a type of [divide-and-conquer algorithm](https://en.wikipedia.org/wiki/Divide-and-conquer_algorithm) for sorting an array, based on a partitioning routine; the details of this partitioning can vary somewhat, so that quicksort is really a family of closely related algorithms. Applied to a range of at least two elements, partitioning produces a division into two consecutive non-empty sub-ranges, in such a way that no element of the first sub-range is greater than any element of the second sub-range. After applying this partition, quicksort then recursively sorts the sub-ranges, possibly after excluding from them an element at the point of division that is at this point known to be already in its final location. Due to its recursive nature, quicksort (like the partition routine) has to be formulated so as to be callable for a range within a larger array, even if the ultimate goal is to sort a complete array. The steps for [in-place](https://en.wikipedia.org/wiki/In-place_algorithm) quicksort are:

1. If the range has fewer than two elements, return immediately as there is nothing to do.
2. (Optional) If the range is very short, use a special-purpose sorting method, and return. For example, ranges of two elements can be sorted with a single comparison.
3. Otherwise select a value, called a *pivot*, which occurs in the range. (The way the pivot is chosen greatly affects performance, but not correctness.)
4. *Partition* the range: reorder its elements into sub-ranges, so that all elements with values less than the pivot are in the first sub-range, while all elements with values greater than the pivot are in the second.  Elements with values equal to the pivot may be placed in either sub-range, or in a third sub-range between the other two.  This middle sub-range is optional, but quicksort requires that the first two sub-ranges are each strictly smaller than the original range, which is most easily achieved by placing at least one pivot element in the middle.
5. [Recursively](<https://en.wikipedia.org/wiki/Recursion_(computer_science)>) apply quicksort to the two sub-ranges, excluding the middle sub-range which is already in its final position.

These are the basic requirement for correct operation. Details not specified above, including the partition algorithm, and particularly the pivot selection, can greatly affect the algorithm's performance for some input arrays. To discuss the efficiency of quicksort, it is therefore necessary to specify these choices first. Here, we mention two specific partition methods.

### Lomuto partition scheme

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=3)\]

This scheme is attributed to Nico Lomuto and popularized by Bentley in his book *Programming Pearls*<sup>[\[13\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1999-13)</sup> and Cormen *et al.* in their book *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)*.<sup>[\[14\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Cormen-2009-14)</sup> In most formulations, this scheme chooses as the pivot the last element in the array. The algorithm maintains index i as it scans the array using another index j such that the elements at lo through i−1 (inclusive) are less than the pivot, and the elements at i through j (inclusive) are equal to or greater than the pivot. As this scheme is more compact and easier to understand, it is frequently used in introductory material, although it is less efficient than Hoare's original scheme, e.g., when all elements are equal.<sup>[\[15\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-15)</sup> The complexity of Quicksort with this scheme degrades to *O*(*n*<sup>2</sup>) when the array is already in order, due to the partition being the worst possible one.<sup>[\[11\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-cs.stackexchange.com-11)</sup> There have been various variants proposed to boost performance, including various ways to select the pivot, deal with equal elements, use other sorting algorithms such as [insertion sort](https://en.wikipedia.org/wiki/Insertion_sort) for small arrays, and so on. In [pseudocode](https://en.wikipedia.org/wiki/Pseudocode), a quicksort that sorts elements at lo through hi (inclusive) of an array A can be expressed as:[\[14\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Cormen-2009-14)

*// Sorts (a portion of) an array, divides it into partitions, then sorts those*
**algorithm** quicksort(A, lo, hi) **is** 
  *// Ensure indices are in correct order*
  **if** lo >= hi || lo \< 0 **then** 
    return
    
  *// Partition array and get the pivot index*
  p := partition(A, lo, hi) 
      
  *// Sort the two partitions*
  quicksort(A, lo, p - 1) *// Left side of pivot*
  quicksort(A, p + 1, hi) *// Right side of pivot
// Divides array into two partitions*
**algorithm** partition(A, lo, hi) **is** 
  pivot := A\[hi\] *// Choose the last element as the pivot
  // Temporary pivot index*
  i := lo
  **for** j := lo **to** hi - 1 **do** 
    *// If the current element is less than or equal to the pivot*
    **if** A\[j\] \<= pivot **then** 
      *// Swap the current element with the element at the temporary pivot index*
      swap A\[i\] **with** A\[j\]
      *// Move the temporary pivot index forward*
      i := i + 1
  *// Swap the pivot with the last element*
  swap A\[i\] **with** A\[hi\]
  **return** i *// the pivot index*

Sorting the entire array is accomplished by quicksort(A, 0, length(A) - 1).

### Hoare partition scheme

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=4)\]

The original partition scheme described by [Tony Hoare](https://en.wikipedia.org/wiki/Tony_Hoare) uses two pointers (indices into the range) that start at both ends of the array being partitioned, then move toward each other, until they detect an inversion: a pair of elements, one greater than the pivot at the first pointer, and one less than the pivot at the second pointer; if at this point the first pointer is still before the second, these elements are in the wrong order relative to each other, and they are then exchanged.<sup>[\[16\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-16)</sup> After this the pointers are moved inwards, and the search for an inversion is repeated; when eventually the pointers cross (the first points after the second), no exchange is performed; a valid partition is found, with the point of division between the crossed pointers (any entries that might be strictly between the crossed pointers are equal to the pivot and can be excluded from both sub-ranges formed). With this formulation, it is possible that one sub-range turns out to be the whole original range, which would prevent the algorithm from advancing. Hoare therefore stipulates that at the end, the sub-range containing the pivot element (which still is at its original position) can be decreased in size by excluding that pivot, after (if necessary) exchanging it with the sub-range element closest to the separation; thus, termination of quicksort is ensured.

With respect to this original description, implementations often make minor but important variations. Notably, the scheme as presented below includes elements equal to the pivot among the candidates for an inversion (so "greater than or equal" and "less than or equal" tests are used instead of "greater than" and "less than" respectively; since the formulation uses **do**...**while** rather than **repeat**...**until** which is actually reflected by the use of strict comparison operators<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup>). While there is no reason to exchange elements equal to the pivot, this change allows tests on the pointers themselves to be omitted, which are otherwise needed to ensure they do not run out of range. Indeed, since at least one instance of the pivot value is present in the range, the first advancement of either pointer cannot pass across this instance if an inclusive test is used; once an exchange is performed, these exchanged elements are now both strictly ahead of the pointer that found them, preventing that pointer from running off. (The latter is true independently of the test used, so it would be possible to use the inclusive test only when looking for the first inversion. However, using an inclusive test throughout also ensures that a division near the middle is found when all elements in the range are equal, which gives an important efficiency gain for sorting arrays with many equal elements.) The risk of producing a non-advancing separation is avoided in a different manner than described by Hoare. Such a separation can only result when no inversions are found, with both pointers advancing to the pivot element at the first iteration (they are then considered to have crossed, and no exchange takes place).

In [pseudocode](https://en.wikipedia.org/wiki/Pseudocode),[\[14\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Cormen-2009-14)

*// Sorts (a portion of) an array, divides it into partitions, then sorts those*
**algorithm** quicksort(A, lo, hi) **is 
  if** lo >= 0 && hi >= 0 && lo \< hi **then**
    p := partition(A, lo, hi) 
    quicksort(A, lo, p) // Note: the pivot is now included
    quicksort(A, p + 1, hi) 
*// Divides array into two partitions*
**algorithm** partition(A, lo, hi) **is** 
  *// Pivot value*
  pivot := A\[lo\] *// Choose the first element as the pivot
  // Left index*
  i := lo - 1 
  *// Right index*
  j := hi + 1
  **loop forever** 
    *// Move the left index to the right at least once and while the element at
    // the left index is less than the pivot*
    **do** i := i + 1 **while** A\[i\] \< pivot
    
    *// Move the right index to the left at least once and while the element at
    // the right index is greater than the pivot*
    **do** j := j - 1 **while** A\[j\] > pivot
    *// If the indices crossed, return*
    **if** i >= j **then return** j
    
    *// Swap the elements at the left and right indices*
    **swap** A\[i\] **with** A\[j\]

The entire array is sorted by quicksort(A, 0, length(A) - 1).

Hoare's scheme is more efficient than Lomuto's partition scheme because it does three times fewer swaps on average. Also, as mentioned, the implementation given creates a balanced partition even when all values are equal.[\[11\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-cs.stackexchange.com-11)<sup>\[*[self-published source?](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Self-published_sources)*\]</sup>, which Lomuto's scheme does not. Like Lomuto's partition scheme, Hoare's partitioning also would cause Quicksort to degrade to *O*(*n*<sup>2</sup>) for already sorted input, if the pivot was chosen as the first or the last element. With the middle element as the pivot, however, sorted data results with (almost) no swaps in equally sized partitions leading to best case behavior of Quicksort, i.e. *O*(*n* log(*n*)). Like others, Hoare's partitioning doesn't produce a stable sort. In this scheme, the pivot's final location is not necessarily at the index that is returned, as the pivot and elements equal to the pivot can end up anywhere within the partition after a partition step, and may not be sorted until the base case of a partition with a single element is reached via recursion. Therefore, the next two segments that the main algorithm recurs on are (lo..p) (elements ≤ pivot) and (p+1..hi) (elements ≥ pivot) as opposed to (lo..p−1) and (p+1..hi) as in Lomuto's scheme.

- Subsequent recursions (expansion on previous paragraph)

Let us expand a little bit on the next two segments that the main algorithm recurs on. Because we are using strict comparators (>, \<) in the **"do...while"** loops to prevent ourselves from running out of range, there's a chance that the pivot itself gets swapped with other elements in the partition function. Therefore, **the index returned in the partition function isn't necessarily where the actual pivot is.** Consider the example of **\[5, 2, 3, 1, 0\]**, following the scheme, after the first partition the array becomes **\[0, 2, 1, 3, 5\]**, the "index" returned is 2, which is the number 1, when the real pivot, the one we chose to start the partition with was the number 3. With this example, we see how it is necessary to include the returned index of the partition function in our subsequent recursions. As a result, we are presented with the choices of either recursing on (lo..p) and (p+1..hi), or (lo..p−1) and (p..hi). Which of the two options we choose depends on which index (**i** or **j**) we return in the partition function when the indices cross, and how we choose our pivot in the partition function (**floor** v.s. **ceiling**).

First, examine the choice of recursing on (lo..p) and (p+1..hi), with the example of sorting an array where multiple identical elements exist **\[0, 0\]**. If index i (the "latter" index) is returned after indices cross in the partition function, the index 1 would be returned after the first partition. The subsequent recursion on (lo..p) would be on (0, 1), which corresponds to the same array **\[0, 0\]**. A non-advancing separation that causes infinite recursion is produced. It is therefore obvious that **when recursing on (lo..p) and (p+1..hi), because the left half of the recursion includes the returned index, it is the partition function's job to exclude the "tail" in non-advancing scenarios.** Which is to say, index j (the "former" index when indices cross) should be returned instead of i. Going with a similar logic, when considering the example of an already sorted array **\[0, 1\]**, the choice of pivot needs to be "floor" to ensure that the pointers stop on the "former" instead of the "latter" (with "ceiling" as the pivot, the index 1 would be returned and included in **(lo..p)** causing infinite recursion). It is for the same reason why the choice of the last element as the pivot must be avoided.

The choice of recursing on (lo..p−1) and (p..hi) follows the same logic as above. **Because the right half of the recursion includes the returned index, it is the partition function's job to exclude the "head" in non-advancing scenarios.** The index i (the "latter" index after the indices cross) in the partition function needs to be returned, and "ceiling" needs to be chosen as the pivot. The two nuances are clear, again, when considering the examples of sorting an array where multiple identical elements exist (**\[0, 0\]**), and an already sorted array **\[0, 1\]** respectively. It is noteworthy that with this version of recursion, for the same reason, the choice of the first element as pivot must be avoided.

### Implementation issues

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=5)\]

#### Choice of pivot

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=6)\]

In the very early versions of quicksort, the leftmost element of the partition would often be chosen as the pivot element. Unfortunately, this causes worst-case behavior on already sorted arrays, which is a rather common use case.<sup>[\[17\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-17)</sup> The problem was easily solved by choosing either a random index for the pivot, choosing the middle index of the partition or (especially for longer partitions) choosing the [median](https://en.wikipedia.org/wiki/Median) of the first, middle and last element of the partition for the pivot (as recommended by [Sedgewick](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>)).<sup>[\[18\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Sedgewick-1998-18)</sup> This "median-of-three" rule counters the case of sorted (or reverse-sorted) input, and gives a better estimate of the optimal pivot (the true median) than selecting any single element, when no information about the ordering of the input is known.

Median-of-three code snippet for Lomuto partition:

mid := ⌊(lo + hi) / 2⌋
**if** A\[mid\] \< A\[lo\]
    swap A\[lo\] with A\[mid\]
**if** A\[hi\] \< A\[lo\]
    swap A\[lo\] with A\[hi\]
**if** A\[mid\] \< A\[hi\]
    swap A\[mid\] with A\[hi\]
pivot := A\[hi\]

It puts a median into `A[hi]` first, then that new value of `A[hi]` is used for a pivot, as in a basic algorithm presented above.

Specifically, the expected number of comparisons needed to sort n elements (see [§ Average-case analysis](http://en.wikipedia.org/wiki/Quicksort#Average-case_analysis)) with random pivot selection is 1.386 *n* log *n*. Median-of-three pivoting brings this down to *C*<sub>*n*, 2</sub> ≈ 1.188 *n* log *n*, at the expense of a three-percent increase in the expected number of swaps.<sup>[\[19\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-engineering-19)</sup> An even stronger pivoting rule, for larger arrays, is to pick the [ninther](https://en.wikipedia.org/wiki/Ninther), a recursive median-of-three (Mo3), defined as[\[19\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-engineering-19)

  ninther(*a*) = median(Mo3(first 1/3 of *a*), Mo3(middle 1/3 of *a*), Mo3(final 1/3 of *a*))

Selecting a pivot element is also complicated by the existence of [integer overflow](https://en.wikipedia.org/wiki/Integer_overflow). If the boundary indices of the subarray being sorted are sufficiently large, the naïve expression for the middle index, (*lo* + *hi*)/2, will cause overflow and provide an invalid pivot index. This can be overcome by using, for example, *lo* + (*hi*−*lo*)/2 to index the middle element, at the cost of more complex arithmetic. Similar issues arise in some other methods of selecting the pivot element.

#### Repeated elements

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=7)\]

With a partitioning algorithm such as the Lomuto partition scheme described above (even one that chooses good pivot values), quicksort exhibits poor performance for inputs that contain many repeated elements. The problem is clearly apparent when all the input elements are equal: at each recursion, the left partition is empty (no input values are less than the pivot), and the right partition has only decreased by one element (the pivot is removed). Consequently, the Lomuto partition scheme takes [quadratic time](https://en.wikipedia.org/wiki/Quadratic_time) to sort an array of equal values. However, with a partitioning algorithm such as the Hoare partition scheme, repeated elements generally result in better partitioning, and although needless swaps of elements equal to the pivot may occur, the running time generally decreases as the number of repeated elements increases (with memory cache reducing the swap overhead). In the case where all elements are equal, the Hoare partition scheme needlessly swaps elements, but the partitioning itself is best case, as noted in the Hoare partition section above.

To solve the Lomuto partition scheme problem (sometimes called the [Dutch national flag problem](https://en.wikipedia.org/wiki/Dutch_national_flag_problem)<sup>[\[8\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1993-8)</sup>), an alternative linear-time partition routine can be used that separates the values into three groups: values less than the pivot, values equal to the pivot, and values greater than the pivot. (Bentley and McIlroy call this a "fat partition" and it was already implemented in the [qsort](https://en.wikipedia.org/wiki/Qsort) of [Version 7 Unix](https://en.wikipedia.org/wiki/Version_7_Unix).<sup>[\[8\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1993-8)</sup>) The values equal to the pivot are already sorted, so only the less-than and greater-than partitions need to be recursively sorted. In pseudocode, the quicksort algorithm becomes:

*// Sorts (a portion of) an array, divides it into partitions, then sorts those*
**algorithm** quicksort(A, lo, hi) **is
  if** lo >= 0 && lo \< hi **then**
    lt, gt := partition(A, lo, hi) *// Multiple return values*
    quicksort(A, lo, lt - 1)
    quicksort(A, gt + 1, hi)
*// Divides array into three partitions*
**algorithm** partition(A, lo, hi) **is**
  *// Pivot value*
  pivot := A\[(lo + hi) / 2\] *// Choose the middle element as the pivot (integer division)
  
  // Lesser, equal and greater index*
  lt := lo
  eq := lo
  gt := hi
  
  *// Iterate and compare all elements with the pivot*
  **while** eq \<= gt **do
    if** A\[eq\] \< pivot **then**
      *// Swap the elements at the equal and lesser indices*
      **swap** A\[eq\] **with** A\[lt\]
      *// Increase lesser index*
      lt := lt + 1
      *// Increase equal index*
      eq := eq + 1
    **else if** A\[eq\] > pivot **then**
      *// Swap the elements at the equal and greater indices*
      **swap** A\[eq\] **with** A\[gt\]
      *// Decrease greater index*
      gt := gt - 1
    **else** *// **if** A\[eq\] = pivot **then***
      *// Increase equal index*
      eq := eq + 1
  
  *// Return lesser and greater indices*
  **return** lt, gt

The `partition` algorithm returns indices to the first ('leftmost') and to the last ('rightmost') item of the middle partition. Every other item of the partition is equal to the pivot and is therefore sorted. Consequently, the items of the partition need not be included in the recursive calls to `quicksort`.

The best case for the algorithm now occurs when all elements are equal (or are chosen from a small set of *k* ≪ *n* elements). In the case of all equal elements, the modified quicksort will perform only two recursive calls on empty subarrays and thus finish in linear time (assuming the `partition` subroutine takes no longer than linear time).

#### Optimizations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=8)\]

Other important optimizations, also suggested by Sedgewick and widely used in practice, are:[\[20\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-20)[\[21\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-21)

- To make sure at most *O*(log *n*) space is used, [recur](https://en.wiktionary.org/wiki/recurse) first into the smaller side of the partition, then use a [tail call](https://en.wikipedia.org/wiki/Tail_call) to recur into the other, or update the parameters to no longer include the now sorted smaller side, and iterate to sort the larger side.
- When the number of elements is below some threshold (perhaps ten elements), switch to a non-recursive sorting algorithm such as [insertion sort](https://en.wikipedia.org/wiki/Insertion_sort) that performs fewer swaps, comparisons or other operations on such small arrays. The ideal 'threshold' will vary based on the details of the specific implementation.
- An older variant of the previous optimization: when the number of elements is less than the threshold k, simply stop; then after the whole array has been processed, perform insertion sort on it. Stopping the recursion early leaves the array k-sorted, meaning that each element is at most k positions away from its final sorted position. In this case, insertion sort takes *O*(*kn*) time to finish the sort, which is linear if k is a constant.<sup>[\[22\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-sedgewickQsortPaper-22)</sup><sup>[\[13\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Bentley-1999-13)</sup><sup>: 117</sup>  Compared to the "many small sorts" optimization, this version may execute fewer instructions, but it makes suboptimal use of the [cache memories](https://en.wikipedia.org/wiki/Cache_memory) in modern computers.<sup>[\[23\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-LaMarca-1999-23)</sup>

#### Parallelization

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=9)\]

Quicksort's divide-and-conquer formulation makes it amenable to [parallelization](https://en.wikipedia.org/wiki/Parallel_algorithm) using [task parallelism](https://en.wikipedia.org/wiki/Task_parallelism). The partitioning step is accomplished through the use of a [parallel prefix sum](https://en.wikipedia.org/wiki/Prefix_sum) algorithm to compute an index for each array element in its section of the partitioned array.[\[24\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-24)<sup>[\[25\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-25)</sup> Given an array of size n, the partitioning step performs O(*n*) work in *O*(log *n*) time and requires O(*n*) additional scratch space. After the array has been partitioned, the two partitions can be sorted recursively in parallel. Assuming an ideal choice of pivots, parallel quicksort sorts an array of size n in O(*n* log *n*) work in O(log<sup>2</sup> *n*) time using O(*n*) additional space.

Quicksort has some disadvantages when compared to alternative sorting algorithms, like [merge sort](https://en.wikipedia.org/wiki/Merge_sort), which complicate its efficient parallelization. The depth of quicksort's divide-and-conquer tree directly impacts the algorithm's scalability, and this depth is highly dependent on the algorithm's choice of pivot. Additionally, it is difficult to parallelize the partitioning step efficiently in-place. The use of scratch space simplifies the partitioning step, but increases the algorithm's [memory footprint](https://en.wikipedia.org/wiki/Memory_footprint) and constant overheads.

Other, more sophisticated parallel sorting algorithms can achieve even better time bounds.<sup>[\[26\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-26)</sup> For example, in 1991 [David M W Powers](https://en.wikipedia.org/wiki/David_M_W_Powers?action=edit&redlink=1) described a parallelized quicksort (and a related [radix sort](https://en.wikipedia.org/wiki/Radix_sort)) that can operate in *O*(log *n*) time on a [CRCW](https://en.wikipedia.org/wiki/Parallel_random-access_machine#Read/write_conflicts) (concurrent read and concurrent write) [PRAM](https://en.wikipedia.org/wiki/Parallel_Random_Access_Machine) (parallel [random-access machine](https://en.wikipedia.org/wiki/Random-access_machine)) with n processors by performing partitioning implicitly.[\[27\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-27)

## Formal analysis

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=10)\]

### Worst-case analysis

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=11)\]

The most unbalanced partition occurs when one of the sublists returned by the partitioning routine is of size *n* − 1.<sup>[\[28\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-28)</sup> This may occur if the pivot happens to be the smallest or largest element in the list, or in some implementations (e.g., the Lomuto partition scheme as described above) when all the elements are equal.

If this happens repeatedly in every partition, then each recursive call processes a list of size one less than the previous list. Consequently, it takes *n* − 1 nested calls before reaching a list of size 1. This means that the [call tree](https://en.wikipedia.org/wiki/Call_stack) is a linear chain of *n* − 1 nested calls. The ith call does *O*(*n* − *i*) work to do the partition, and , so in that case quicksort takes *O*(*n*<sup>2</sup>) time.

### Best-case analysis

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=12)\]

In the most balanced case, each partition divides the list into two nearly equal pieces. This means each recursive call processes a list of half the size. Consequently, only log<sub>2</sub> *n* nested calls can be made before reaching a list of size 1. This means that the depth of the [call tree](https://en.wikipedia.org/wiki/Call_stack) is log<sub>2</sub> *n*. But no two calls at the same level of the call tree process the same part of the original list; thus, each level of calls needs only *O*(*n*) time all together (each call has some constant overhead, but since there are only *O*(*n*) calls at each level, this is subsumed in the *O*(*n*) factor). The result is that the algorithm uses only *O*(*n* log *n*) time.

### Average-case analysis

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=13)\]

To sort an array of n distinct elements, quicksort takes *O*(*n* log *n*) time in expectation, averaged over all *n*! permutations of n elements with [equal probability](<https://en.wikipedia.org/wiki/Uniform_distribution_(discrete)>). Alternatively, if the algorithm selects the pivot uniformly at random from the input array, the same analysis can be used to bound the expected running time for any input sequence; the expectation is then taken over the random choices made by the algorithm (Cormen *et al.*, *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)*,<sup>[\[14\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Cormen-2009-14)</sup> Section 7.3).

Three common proofs of this claim use percentiles, recurrences, and binary search trees, each providing different insights into quicksort's workings.

#### Using percentiles

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=14)\]

If each pivot has rank somewhere in the middle 50 percent, that is, between the 25th [percentile](https://en.wikipedia.org/wiki/Percentile) and the 75th percentile, then it splits the elements with at least 25% and at most 75% on each side. Consistently choosing such pivots would only have to split the list at most  times before reaching lists of size 1, yielding an *O*(*n* log *n*) algorithm.

When the input is a [random permutation](https://en.wikipedia.org/wiki/Random_permutation), the pivot has a random rank, and so it is not guaranteed to be in the middle 50%. However, when starting from a random permutation, each recursive call's pivot has a random rank in its list, and therefore is in the middle 50% approximately half the time. Imagine that a coin is flipped: heads means that the rank of the pivot is in the middle 50%, tails means that it is not. Now imagine that the coin is flipped over and over until it gets k heads. Although this could take a long time, on average only 2*k* flips are required, and the chance that the coin will not obtain k heads after 100*k* flips is highly improbable (this can be made rigorous using [Chernoff bounds](https://en.wikipedia.org/wiki/Chernoff_bound)). By the same argument, Quicksort's recursion will terminate on average at a call depth of only . But if its average call depth is *O*(log *n*), and each level of the call tree processes at most n elements, the total amount of work done on average is the product, *O*(*n* log *n*). The algorithm does not have to verify that the pivot is in the middle half as long as it is a consistent number of times.

Using more careful arguments, it is possible to extend this proof to the version of Quicksort where the pivot is randomly chosen,
to show a time bound that holds *with high probability*: specifically, for any given , let , then with probability at least , the number of comparisons will not exceed .[\[29\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-29)

#### Using recurrences

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=15)\]

An alternative approach is to set up a [recurrence relation](https://en.wikipedia.org/wiki/Recurrence_relation) for the *T*(*n*) factor, the time needed to sort a list of size n. In the most unbalanced case, a single quicksort call involves *O*(*n*) work plus two recursive calls on lists of size 0 and *n*−1, so the recurrence relation is

This is the same relation as for [insertion sort](https://en.wikipedia.org/wiki/Insertion_sort) and [selection sort](https://en.wikipedia.org/wiki/Selection_sort), and it solves to worst case *T*(*n*) = *O*(*n*<sup>2</sup>).

In the most balanced case, a single quicksort call involves *O*(*n*) work plus two recursive calls on lists of size *n*/2, so the recurrence relation is

The [master theorem for divide-and-conquer recurrences](<https://en.wikipedia.org/wiki/Master_theorem_(analysis_of_algorithms)>) tells us that *T*(*n*) = *O*(*n* log *n*).

The outline of a formal proof of the *O*(*n* log *n*) expected time complexity follows. Assume that there are no duplicates, as duplicates could be handled with linear time pre- and post-processing, or considered cases easier than the analyzed. When the input is a random permutation, the rank of the pivot is uniformly random from 0 to *n* − 1. Then the resulting parts of the partition have sizes i and *n* − *i* − 1, and i is uniform random from 0 to *n* − 1. So, averaging over all possible splits and noting that the number of comparisons for the partition is *n* − 1, the average number of comparisons over all permutations of the input sequence can be estimated accurately by solving the recurrence relation:

Solving the recurrence gives *C*(*n*) = 2 *n* ln *n* ≈ 1.39 *n* log<sub>2</sub> *n*.

This means that, on average, quicksort performs only about 39% worse than in its best case. In this sense, it is closer to the best case than the worst case. A [comparison sort](https://en.wikipedia.org/wiki/Comparison_sort) cannot use less than log<sub>2</sub>(*n*!) comparisons on average to sort n items (as [explained in the article Comparison sort](https://en.wikipedia.org/wiki/Comparison_sort#Lower_bound_for_the_average_number_of_comparisons)) and in case of large n, [Stirling's approximation](https://en.wikipedia.org/wiki/Stirling's_approximation) yields log<sub>2</sub>(*n*!) ≈ *n*(log<sub>2</sub> *n* − log<sub>2</sub> *e*), so quicksort is not much worse than an ideal comparison sort. This fast average runtime is another reason for quicksort's practical dominance over other sorting algorithms.

#### Using a binary search tree

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=16)\]

The following [binary search tree](https://en.wikipedia.org/wiki/Binary_search_tree) (BST) corresponds to each execution of quicksort: the initial pivot is the root node; the pivot of the left half is the root of the left subtree, the pivot of the right half is the root of the right subtree, and so on. The number of comparisons of the execution of quicksort equals the number of comparisons during the construction of the BST by a sequence of insertions. So, the average number of comparisons for randomized quicksort equals the average cost of constructing a BST when the values inserted  form a random permutation.

Consider a BST created by the insertion of a sequence  of values forming a random permutation. Let C denote the cost of creation of the BST. We have , where  is a binary [random variable](https://en.wikipedia.org/wiki/Random_variable) expressing whether during the insertion of  there was a comparison to .

By [linearity of expectation](https://en.wikipedia.org/wiki/Expected_value#Linearity), the expected value  of C is .

Fix i and *j*\<*i*. The values , once sorted, define *j*+1 intervals. The core structural observation is that  is compared to  in the algorithm if and only if  falls inside one of the two intervals adjacent to .

Observe that since is a random permutation, is also a random permutation, so the probability that is adjacent to is exactly .

Simplified as the short calculation:

### Space complexity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=17)\]

The space used by quicksort depends on the version used.

The in-place version of quicksort has a space complexity of *O*(log *n*), even in the worst case, when it is carefully implemented using the following strategies.

- In-place partitioning is used. This unstable partition requires *O*(1) space.
- After partitioning, the partition with the fewest elements is (recursively) sorted first, requiring at most *O*(log *n*) space. Then the other partition is sorted using [tail recursion](https://en.wikipedia.org/wiki/Tail_recursion) or iteration, which doesn't add to the call stack. This idea, as discussed above, was described by [R. Sedgewick](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>), and keeps the stack depth bounded by *O*(log *n*).<sup>[\[18\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Sedgewick-1998-18)</sup><sup>[\[30\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Sedgewick-1978-30)</sup>

Quicksort with in-place and unstable partitioning uses only constant additional space before making any recursive call. Quicksort must store a constant amount of information for each nested recursive call. Since the best case makes at most *O*(log *n*) nested recursive calls, it uses *O*(log *n*) space. However, without Sedgewick's trick to limit the recursive calls, in the worst case, quicksort could make *O*(*n*) nested recursive calls and need *O*(*n*) auxiliary space.

From a bit complexity viewpoint, variables such as *lo* and *hi* do not use constant space; it takes *O*(log *n*) bits to index into a list of n items. Because there are such variables in every stack frame, quicksort using Sedgewick's trick requires *O*((log *n*)<sup>2</sup>) bits of space. This space requirement isn't too terrible, though, since if the list contained distinct elements, it would need at least *O*(*n* log *n*) bits of space.

Stack-free versions of Quicksort have been proposed. These use  additional space (more precisely, one cell of the type 
of the sorted records, in order to exchange records, and a constant number of integer variables used as indices).[\[31\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-31)

Another, less common, not-in-place version of quicksort<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> uses *O*(*n*) space for working storage and can implement a stable sort. The working storage allows the input array to be easily partitioned in a stable way and then copied back to the input array for successive recursive calls. Sedgewick's optimization is still appropriate.

## Relation to other algorithms

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=18)\]

Quicksort is a space-optimized version of the [binary tree sort](https://en.wikipedia.org/wiki/Binary_tree_sort). Instead of inserting items sequentially into an explicit tree, quicksort organizes them concurrently into a tree that is implied by the recursive calls. The algorithms make exactly the same comparisons, but in a different order. An often desirable property of a [sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) is stability – that is, the order of elements that compare equal is not changed, allowing controlling order of multikey tables (e.g., directory or folder listings) in a natural way. This property is hard to maintain for in-place quicksort (that uses only constant additional space for pointers and buffers, and *O*(log *n*) additional space for the management of explicit or implicit recursion). For variant quicksorts involving extra memory due to representations using pointers (e.g., lists or trees) or files (effectively lists), it is trivial to maintain stability. The more complex, or disk-bound, data structures tend to increase time cost, in general, making increasing use of [virtual memory](https://en.wikipedia.org/wiki/Virtual_memory) or disk.

The most direct competitor of quicksort is [heapsort](https://en.wikipedia.org/wiki/Heapsort). Heapsort has the advantages of simplicity and a worst-case run time of *O*(*n* log *n*), but heapsort's *average* running time is usually considered slower than in-place quicksort, primarily due to its worse [locality of reference](https://en.wikipedia.org/wiki/Locality_of_reference).<sup>[\[32\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-32)</sup> This result is debatable; some publications indicate the opposite.[\[33\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-33)<sup>[\[34\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-34)</sup> The main disadvantage of quicksort is the implementation complexity required to avoid bad pivot choices and the resultant *O*(*n*<sup>2</sup>) performance.  [Introsort](https://en.wikipedia.org/wiki/Introsort) is a variant of quicksort that solves this problem by switching to heapsort when a bad case is detected.  Major programming languages, such as C++ (in the GNU and LLVM implementations), use introsort.[\[35\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Kutenin-2022-35)

Quicksort also competes with [merge sort](https://en.wikipedia.org/wiki/Merge_sort), another *O*(*n* log *n*) sorting algorithm.  Merge sort's main advantages are that it is a [stable sort](https://en.wikipedia.org/wiki/Stable_sort) and has excellent worst-case performance.  The main disadvantage of merge sort is that it is an out-of-place algorithm, so when operating on arrays, efficient implementations require *O*(*n*) auxiliary space (vs. *O*(log *n*) for quicksort with in-place partitioning and tail recursion, or *O*(1) for heapsort).

Merge sort works very well on [linked lists](https://en.wikipedia.org/wiki/Linked_list), requiring only a small, constant amount of auxiliary storage.  Although quicksort *can* be implemented as a stable sort using linked lists, there is no reason to; it will often suffer from poor pivot choices without random access, and is essentially always inferior to merge sort.  Merge sort is also the algorithm of choice for [external sorting](https://en.wikipedia.org/wiki/External_sorting) of very large data sets stored on slow-to-access media such as [disk storage](https://en.wikipedia.org/wiki/Disk_storage) or [network-attached storage](https://en.wikipedia.org/wiki/Network-attached_storage).

In modern software engineering, this approach has been frequently utilized within database indexing and [full stack](<https://en.wikipedia.org/wiki/Full_stack_(software)>) [web development](https://en.wikipedia.org/wiki/Web_development) to optimize data retrieval times. When handling large datasets in languages like Python or C, implementing this logic reduces the time complexity compared to standard linear operations, making it highly effective for real time query processing.[\[36\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-36)

[Bucket sort](https://en.wikipedia.org/wiki/Bucket_sort) with two buckets is very similar to quicksort; the pivot in this case is effectively the value in the middle of the value range, which does well on average for uniformly distributed inputs.

### Selection-based pivoting

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=19)\]

A [selection algorithm](https://en.wikipedia.org/wiki/Selection_algorithm) chooses the kth smallest of a list of numbers; this is an easier problem in general than sorting. One simple but effective selection algorithm works nearly in the same manner as quicksort, and is accordingly known as [quickselect](https://en.wikipedia.org/wiki/Quickselect). The difference is that instead of making recursive calls on both sublists, it only makes a single tail-recursive call on the sublist that contains the desired element. This change lowers the average complexity to linear or *O*(*n*) time, which is optimal for selection, but the selection algorithm is still *O*(*n*<sup>2</sup>) in the worst case.

A variant of quickselect, the [median of medians](https://en.wikipedia.org/wiki/Median_of_medians) algorithm, chooses pivots more carefully, ensuring that the pivots are near the middle of the data (between the 30th and 70th percentiles), and thus has guaranteed linear time – *O*(*n*). This same pivot strategy can be used to construct a variant of quicksort (median of medians quicksort) with *O*(*n* log *n*) time. However, the overhead of choosing the pivot is significant, so this is generally not used in practice.

More abstractly, given an *O*(*n*) selection algorithm, one can use it to find the ideal pivot (the median) at every step of quicksort and thus produce a sorting algorithm with *O*(*n* log *n*) running time. Practical implementations of this variant are considerably slower on average, but they are of theoretical interest because they show an optimal selection algorithm can yield an optimal sorting algorithm.

### Variants

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=20)\]

#### Multi-pivot quicksort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=21)\]

Instead of partitioning into two subarrays using a single pivot, multi-pivot quicksort (also multiquicksort<sup>[\[37\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-LaMarca1999-37)</sup>) partitions its input into some s number of subarrays using *s* − 1 pivots. While the dual-pivot case (*s* = 3) was considered by Sedgewick and others already in the mid-1970s, the resulting algorithms were not faster in practice than the "classical" quicksort.<sup>[\[38\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-38)</sup> A 1999 assessment of a multiquicksort with a variable number of pivots, tuned to make efficient use of processor caches, found it to increase the instruction count by some 20%, but simulation results suggested that it would be more efficient on very large inputs.<sup>[\[37\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-LaMarca1999-37)</sup> A version of dual-pivot quicksort developed by Yaroslavskiy in 2009<sup>[\[39\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-39)</sup> turned out to be fast enough<sup>[\[40\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-40)</sup> to warrant implementation in [Java 7](https://en.wikipedia.org/wiki/Java_version_history#Java_SE_7), as the standard algorithm to sort arrays of [primitives](https://en.wikipedia.org/wiki/Primitive_data_type) (sorting arrays of [objects](<https://en.wikipedia.org/wiki/Object_(computer_science)>) is done using [Timsort](https://en.wikipedia.org/wiki/Timsort)).<sup>[\[41\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-41)</sup> The performance benefit of this algorithm was subsequently found to be mostly related to cache performance,<sup>[\[42\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-42)</sup> and experimental results indicate that the three-pivot variant may perform even better on modern machines.[\[43\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-43)[\[44\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-44)

#### External quicksort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=22)\]

For disk files, an external sort based on partitioning similar to quicksort is possible. It is slower than external merge sort, but doesn't require extra disk space. 4 buffers are used, 2 for input, 2 for output. Let  the number of records in the file,  the number of records per buffer, and  the number of buffer segments in the file. Data is read (and written) from both ends of the file inwards. Let  represent the segments that start at the beginning of the file, and  represent segments that start at the end of the file. Data is read into the  and  read buffers. A pivot record is chosen and the records in the  and  buffers other than the pivot record are copied to the  write buffer in ascending order and  write buffer in descending order based comparison with the pivot record. Once either  or  buffer is filled, it is written to the file, and the next  or  buffer is read from the file. The process continues until all segments are read and one write buffer remains. If that buffer is an  write buffer, the pivot record is appended to it and the  buffer is written. If that buffer is a  write buffer, the pivot record is prepended to the  buffer and the  buffer written. This constitutes one partition step of the file, and the file is now composed of two subfiles. The start and end positions of each subfile are pushed/popped to a stand-alone stack or the main stack via recursion. To limit stack space to , the smaller subfile is processed first. For a stand-alone stack, push the larger subfile parameters onto the stack, iterate on the smaller subfile. For recursion, recurse on the smaller subfile first, then iterate to handle the larger subfile. Once a sub-file is less than or equal to 4 B records, the subfile is sorted in-place via quicksort and written. That subfile is now sorted and in place in the file. The process is continued until all sub-files are sorted and in place. The average number of passes on the file is approximately , but worst case pattern is  passes (equivalent to  for worst case internal sort).[\[45\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-45)

#### Three-way radix quicksort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=23)\]

This algorithm is a combination of [radix sort](https://en.wikipedia.org/wiki/Radix_sort) and quicksort. Pick an element from the array (the pivot) and consider the first character (key) of the string (multikey). Partition the remaining elements into three sets: those whose corresponding character is less than, equal to, and greater than the pivot's character. Recursively sort the "less than" and "greater than" partitions on the same character. Recursively sort the "equal to" partition by the next character (key). Given we sort using bytes or words of length W bits, the best case is *O*(*KN*) and the worst case *O*(2*KN*) or at least *O*(*N*<sup>2</sup>) as for standard quicksort, given for unique keys *N*\<2<sup>*K*</sup>, and K is a hidden constant in all standard [comparison sort](https://en.wikipedia.org/wiki/Comparison_sort) algorithms including quicksort. This is a kind of three-way quicksort in which the middle partition represents a (trivially) sorted subarray of elements that are *exactly* equal to the pivot.

#### Quick radix sort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=24)\]

Also developed by Powers as an *O*(*K*) parallel [PRAM](https://en.wikipedia.org/wiki/Parallel_random-access_machine) algorithm. This is again a combination of [radix sort](https://en.wikipedia.org/wiki/Radix_sort) and quicksort, but the quicksort left/right partition decision is made on successive bits of the key, and is thus *O*(*KN*) for N K-bit keys. All [comparison sort](https://en.wikipedia.org/wiki/Comparison_sort) algorithms implicitly assume the [transdichotomous model](https://en.wikipedia.org/wiki/Transdichotomous_model) with K in *Θ*(log *N*), as if K is smaller we can sort in *O*(*N*) time using a hash table or [integer sorting](https://en.wikipedia.org/wiki/Integer_sorting).  If *K* ≫ log *N* but elements are unique within *O*(log *N*) bits, the remaining bits will not be looked at by either quicksort or quick radix sort.  Failing that, all comparison sorting algorithms will also have the same overhead of looking through *O*(*K*) relatively useless bits but quick radix sort will avoid the worst case *O*(*N*<sup>2</sup>) behaviours of standard quicksort and radix quicksort, and will be faster even in the best case of those comparison algorithms under these conditions of uniqueprefix(*K*) ≫ log *N*. See Powers<sup>[\[46\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-46)</sup> for further discussion of the hidden overheads in comparison, radix, and parallel sorting.

#### BlockQuicksort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=25)\]

In any comparison-based sorting algorithm, minimizing the number of comparisons requires maximizing the amount of information gained from each comparison, meaning that the comparison results are unpredictable.  This causes frequent [branch mispredictions](https://en.wikipedia.org/wiki/Branch_misprediction), limiting performance.<sup>[\[47\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-47)</sup> BlockQuicksort<sup>[\[48\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-48)</sup> rearranges the computations of quicksort to convert unpredictable branches to [data dependencies](https://en.wikipedia.org/wiki/Data_dependencies).  When partitioning, the input is divided into moderate-sized [blocks](https://en.wikipedia.org/wiki/Loop_blocking) (which fit easily into the [data cache](https://en.wikipedia.org/wiki/Data_cache)), and two arrays are filled with the positions of elements to swap.  (To avoid conditional branches, the position is unconditionally stored at the end of the array, and the index of the end is incremented if a swap is needed.) A second pass exchanges the elements at the positions indicated in the arrays.  Both loops have only one conditional branch, a test for termination, which is usually taken.

The BlockQuicksort technique is incorporated into [LLVM](https://en.wikipedia.org/wiki/LLVM)'s C++ STL implementation, libcxx, providing a 50% improvement on random integer sequences. Pattern-defeating quicksort ([pdqsort](https://en.wikipedia.org/wiki/Introsort#pdqsort)), a version of introsort, also incorporates this technique.[\[35\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-Kutenin-2022-35)

#### Partial and incremental quicksort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=26)\]

Several variants of quicksort exist that separate the k smallest or largest elements from the rest of the input.

### Generalization

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=27)\]

[Richard Cole](https://en.wikipedia.org/wiki/Richard_J._Cole) and David C. Kandathil, in 2004, discovered a one-parameter family of sorting algorithms, called partition sorts, which on average (with all input orderings equally likely) perform at most  comparisons (close to the information theoretic lower bound) and  operations; at worst they perform  comparisons (and also operations); these are in-place, requiring only additional  space. Practical efficiency and smaller variance in performance were demonstrated against optimized quicksorts (of [Sedgewick](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) and [Bentley](<https://en.wikipedia.org/wiki/Jon_Bentley_(computer_scientist)>)-[McIlroy](https://en.wikipedia.org/wiki/Douglas_McIlroy)).[\[49\]](http://en.wikipedia.org/wiki/Quicksort#cite_note-49)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=28)\]

- [Introsort](https://en.wikipedia.org/wiki/Introsort) – Hybrid sorting algorithm

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=29)\]

1. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-1) ["Sir Antony Hoare"](https://web.archive.org/web/20150403184558/http://www.computerhistory.org/fellowawards/hall/bios/Antony%2CHoare/). Computer History Museum. Archived from [the original](http://www.computerhistory.org/fellowawards/hall/bios/Antony,Hoare/) on 3 April 2015. Retrieved 22 April 2015.
2. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-2) [Wilson, John](<https://en.wikipedia.org/wiki/John_Wilson_(broadcaster)>) (3 April 2026). ["Robert Fox, Mary Rand MBE, Sir Tony Hoare, Biruté Galdikas"](https://www.bbc.co.uk/sounds/play/m002tn1t). *[Last Word](https://en.wikipedia.org/wiki/Last_Word), [Radio 4](https://en.wikipedia.org/wiki/BBC_Radio_4)*. UK: [BBC](https://en.wikipedia.org/wiki/BBC). Retrieved 4 April 2026. (14 minutes 50 seconds into the programme, interview with [Bill Roscoe](https://en.wikipedia.org/wiki/Bill_Roscoe).)
3. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Hoare-1961_3-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Hoare-1961_3-1) [Hoare, C. A. R.](https://en.wikipedia.org/wiki/Tony_Hoare) (1961). "Algorithm 64: Quicksort". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **4** (7): 321. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/366622.366644](https://doi.org/10.1145%2F366622.366644).
4. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-4) [Skiena, Steven S.](https://en.wikipedia.org/wiki/Steven_Skiena) (2008). [*The Algorithm Design Manual*](https://books.google.com/books?id=7XUSn0IKQEgC). Springer. p. 129. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-84800-069-8](https://en.wikipedia.org/wiki/Special:BookSources/978-1-84800-069-8).
5. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-5) C.L. Foster, *Algorithms, Abstraction and Implementation*, 1992, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0122626605](https://en.wikipedia.org/wiki/Special:BookSources/0122626605), p. 98
6. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-6) Shustek, L. (2009). "Interview: An interview with C.A.R. Hoare". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **52** (3): 38–41. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1467247.1467261](https://doi.org/10.1145%2F1467247.1467261). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1868477](https://api.semanticscholar.org/CorpusID:1868477).
7. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-7) ["My Quickshort interview with Sir Tony Hoare, the inventor of Quicksort"](http://anothercasualcoder.blogspot.com/2015/03/my-quickshort-interview-with-sir-tony.html). Marcelo M De Barros. 15 March 2015.
8. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1993_8-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1993_8-1) [3](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1993_8-2) [4](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1993_8-3) [5](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1993_8-4) Bentley, Jon L.; McIlroy, M. Douglas (1993). "Engineering a sort function". *Software: Practice and Experience*. **23** (11): 1249–1265. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/spe.4380231105](https://doi.org/10.1002%2Fspe.4380231105). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [8822797](https://api.semanticscholar.org/CorpusID:8822797).
9. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-9) Van Emden, M. H. (1 November 1970). ["Algorithms 402: Increasing the Efficiency of Quicksort"](https://doi.org/10.1145%2F362790.362803). *Commun. ACM*. **13** (11): 693–694. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/362790.362803](https://doi.org/10.1145%2F362790.362803). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0001-0782](https://search.worldcat.org/issn/0001-0782). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [4774719](https://api.semanticscholar.org/CorpusID:4774719).
10. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-10) [Bentley, Jon](<https://en.wikipedia.org/wiki/Jon_Bentley_(computer_scientist)>) (2007). "The most beautiful code I never wrote". In Oram, Andy; Wilson, Greg (eds.). *Beautiful Code: Leading Programmers Explain How They Think*. O'Reilly Media. p. 30. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-596-51004-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-596-51004-6).
11. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-cs.stackexchange.com_11-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-cs.stackexchange.com_11-1) [3](http://en.wikipedia.org/wiki/Quicksort#cite_ref-cs.stackexchange.com_11-2) ["Quicksort Partitioning: Hoare vs. Lomuto"](https://cs.stackexchange.com/q/11550). *cs.stackexchange.com*. Retrieved 3 August 2015.
12. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-12) McIlroy, M. D. (10 April 1999). ["A killer adversary for quicksort"](https://www.cs.dartmouth.edu/~doug/mdmspe.pdf) (PDF). *Software: Practice and Experience*. **29** (4): 341–344. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/(SICI)1097-024X(19990410)29:4\<341::AID-SPE237>3.0.CO;2-R](https://doi.org/10.1002%2F%28SICI%291097-024X%2819990410%2929%3A4%3C341%3A%3AAID-SPE237%3E3.0.CO%3B2-R). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [35935409](https://api.semanticscholar.org/CorpusID:35935409).
13. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1999_13-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Bentley-1999_13-1) Jon Bentley (1999). *Programming Pearls*. Addison-Wesley Professional.
14. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Cormen-2009_14-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Cormen-2009_14-1) [3](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Cormen-2009_14-2) [4](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Cormen-2009_14-3) [Cormen, Thomas H.](https://en.wikipedia.org/wiki/Thomas_H._Cormen); [Leiserson, Charles E.](https://en.wikipedia.org/wiki/Charles_E._Leiserson); [Rivest, Ronald L.](https://en.wikipedia.org/wiki/Ron_Rivest); [Stein, Clifford](https://en.wikipedia.org/wiki/Clifford_Stein) (2009) \[1990\]. "Quicksort". [*Introduction to Algorithms*](https://en.wikipedia.org/wiki/Introduction_to_Algorithms) (3rd ed.). MIT Press and McGraw-Hill. pp. 170–190. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03384-4](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03384-4).
15. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-15) Wild, Sebastian (2012). [*Java 7's Dual Pivot Quicksort*](https://kluedo.ub.uni-kl.de/frontdoor/index/index/docId/3463) (Thesis). Technische Universität Kaiserslautern.
16. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-16) [Hoare, C. A. R.](https://en.wikipedia.org/wiki/Tony_Hoare) (1 January 1962). ["Quicksort"](https://doi.org/10.1093%2Fcomjnl%2F5.1.10). *The Computer Journal*. **5** (1): 10–16. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/comjnl/5.1.10](https://doi.org/10.1093%2Fcomjnl%2F5.1.10). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0010-4620](https://search.worldcat.org/issn/0010-4620).
17. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-17) Chandramouli, Badrish; Goldstein, Jonathan (18 June 2014). ["Patience is a virtue"](https://dl.acm.org/doi/10.1145/2588555.2593662). *Proceedings of the 2014 ACM SIGMOD International Conference on Management of Data*. Sigmod '14. Snowbird Utah USA: ACM. pp. 731–742. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2588555.2593662](https://doi.org/10.1145%2F2588555.2593662). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4503-2376-5](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4503-2376-5). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7830071](https://api.semanticscholar.org/CorpusID:7830071).
18. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Sedgewick-1998_18-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Sedgewick-1998_18-1) [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1 September 1998). [*Algorithms in C: Fundamentals, Data Structures, Sorting, Searching, Parts 1–4*](https://books.google.com/books?id=ylAETlep0CwC) (3 ed.). Pearson Education. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-81-317-1291-7](https://en.wikipedia.org/wiki/Special:BookSources/978-81-317-1291-7).
19. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-engineering_19-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-engineering_19-1) Cite error: The named reference `engineering` was invoked but never defined (see the [help page](http://en.wikipedia.org/wiki/Help:Cite_errors/Cite_error_references_no_text)).
20. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-20) qsort.c in [GNU libc](https://en.wikipedia.org/wiki/GNU_libc): , 21. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-21) [http://www.ugrad.cs.ubc.ca/\~cs260/chnotes/ch6/Ch6CovCompiled.html](http://www.ugrad.cs.ubc.ca/~cs260/chnotes/ch6/Ch6CovCompiled.html) <sup>\[*[permanent dead link](https://en.wikipedia.org/wiki/Wikipedia:Link_rot)*\]</sup>
22. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-sedgewickQsortPaper_22-0) Cite error: The named reference `sedgewickQsortPaper` was invoked but never defined (see the [help page](http://en.wikipedia.org/wiki/Help:Cite_errors/Cite_error_references_no_text)).
23. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-LaMarca-1999_23-0) LaMarca, Anthony; Ladner, Richard E. (1999). "The Influence of Caches on the Performance of Sorting". *Journal of Algorithms*. **31** (1): 66–104. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1006/jagm.1998.0985](https://doi.org/10.1006%2Fjagm.1998.0985). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [206567217](https://api.semanticscholar.org/CorpusID:206567217). Although saving small subarrays until the end makes sense from an instruction count perspective, it is exactly the wrong thing to do from a cache performance perspective.
24. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-24) Umut A. Acar, Guy E Blelloch, Margaret Reid-Miller, and Kanat Tangwongsan, [Quicksort and Sorting Lower Bounds](https://www.cs.cmu.edu/afs/cs/academic/class/15210-s13/www/lectures/lecture19.pdf), *Parallel and Sequential Data Structures and Algorithms*. 2013.
25. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-25) Breshears, Clay (2012). ["Quicksort Partition via Prefix Scan"](http://www.drdobbs.com/parallel/quicksort-partition-via-prefix-scan/240003109). *Dr. Dobb's*.
26. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-26) Miller, Russ; Boxer, Laurence (2000). [*Algorithms sequential & parallel: a unified approach*](https://books.google.com/books?id=dZoZAQAAIAAJ). Prentice Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-086373-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-086373-7).
27. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-27) Powers, David M. W. (1991). *Parallelized Quicksort and Radixsort with Optimal Speedup*. Proc. Int'l Conf. on Parallel Computing Technologies.
28. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-28) The other one may either have 1 element or be empty (have 0 elements), depending on whether the pivot is included in one of subpartitions, as in the Hoare's partitioning routine, or is excluded from both of them, like in the Lomuto's routine.
29. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-29) Motwani, Rajeev; Raghavan, Prabhakar (25 August 1995). *Randomized Algorithms*. Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-47465-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-47465-8).
30. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Sedgewick-1978_30-0) [Sedgewick, R.](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1978). "Implementing Quicksort programs". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **21** (10): 847–857. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/359619.359631](https://doi.org/10.1145%2F359619.359631). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10020756](https://api.semanticscholar.org/CorpusID:10020756).
31. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-31) Ďurian, Branislav. "Quicksort without a stack". *Mathematical Foundations of Computer Science 1986: Proceedings of the 12th Symposium*. MFCS 1986. Bratislava, Czechoslovakia: Springer Berlin Heidelberg.
32. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-32) Edelkamp, Stefan; Weiß, Armin (7–8 January 2019). *Worst-Case Efficient Sorting with QuickMergesort*. ALENEX 2019: 21st Workshop on Algorithm Engineering and Experiments. San Diego. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1811.99833](https://arxiv.org/abs/1811.99833). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9781611975499.1](https://doi.org/10.1137%2F1.9781611975499.1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-61197-549-9](https://en.wikipedia.org/wiki/Special:BookSources/978-1-61197-549-9). on small instances Heapsort is already considerably slower than Quicksort (in our experiments more than 30% for *n* = 2<sup>10</sup>) and on larger instances it suffers from its poor cache behavior (in our experiments more than eight times slower than Quicksort for sorting 2<sup>28</sup> elements).
33. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-33) Hsieh, Paul (2004). ["Sorting revisited"](http://www.azillionmonkeys.com/qed/sort.html). azillionmonkeys.com.
34. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-34) MacKay, David (December 2005). ["Heapsort, Quicksort, and Entropy"](http://www.inference.org.uk/mackay/sorting/sorting.html). [Archived](https://web.archive.org/web/20090401163041/http://users.aims.ac.za/~mackay/sorting/sorting.html) from the original on 1 April 2009.
35. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Kutenin-2022_35-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-Kutenin-2022_35-1) Kutenin, Danila (20 April 2022). ["Changing std::sort at Google's Scale and Beyond"](https://danlark.org/2022/04/20/changing-stdsort-at-googles-scale-and-beyond/comment-page-1). *Experimental chill*.
36. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-36) Cormen, Thomas H.; Leiserson, Charles E.; Rivest, Ronald L.; Stein, Clifford (2009). *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)* (3rd ed.). MIT Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-262-03384-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-262-03384-8).
37. [1](http://en.wikipedia.org/wiki/Quicksort#cite_ref-LaMarca1999_37-0) [2](http://en.wikipedia.org/wiki/Quicksort#cite_ref-LaMarca1999_37-1) Cite error: The named reference `LaMarca1999` was invoked but never defined (see the [help page](http://en.wikipedia.org/wiki/Help:Cite_errors/Cite_error_references_no_text)).
38. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-38) Wild, Sebastian; Nebel, Markus E. (2012). *Average case analysis of Java 7's dual pivot quicksort*. European Symposium on Algorithms. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1310.7409](https://arxiv.org/abs/1310.7409). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2013arXiv1310.7409W](https://scixplorer.org/abs/2013arXiv1310.7409W).
39. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-39) Yaroslavskiy, Vladimir (2009). ["Dual-Pivot Quicksort"](https://web.archive.org/web/20151002230717/http://iaroslavski.narod.ru/quicksort/DualPivotQuicksort.pdf) (PDF). Archived from [the original](http://iaroslavski.narod.ru/quicksort/DualPivotQuicksort.pdf) (PDF) on 2 October 2015.
40. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-40) Wild, S.; Nebel, M.; Reitzig, R.; Laube, U. (7 January 2013). *Engineering Java 7's Dual Pivot Quicksort Using MaLiJAn*. Proceedings. Society for Industrial and Applied Mathematics. pp. 55–69. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9781611972931.5](https://doi.org/10.1137%2F1.9781611972931.5). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-61197-253-5](https://en.wikipedia.org/wiki/Special:BookSources/978-1-61197-253-5).
41. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-41) ["Arrays"](http://docs.oracle.com/javase/7/docs/api/java/util/Arrays.html#sort%28byte%5B%5D%29). *Java Platform SE 7*. Oracle. Retrieved 4 September 2014.
42. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-42) Wild, Sebastian (3 November 2015). "Why Is Dual-Pivot Quicksort Fast?". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1511.01138](https://arxiv.org/abs/1511.01138) \[[cs.DS](https://arxiv.org/archive/cs.DS)\].
43. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-43) Kushagra, Shrinu; López-Ortiz, Alejandro; Qiao, Aurick; Munro, J. Ian (2014). *Multi-Pivot Quicksort: Theory and Experiments*. Proc. Workshop on Algorithm Engineering and Experiments (ALENEX). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9781611973198.6](https://doi.org/10.1137%2F1.9781611973198.6).
44. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-44) Kushagra, Shrinu; López-Ortiz, Alejandro; Munro, J. Ian; Qiao, Aurick (7 February 2014). [*Multi-Pivot Quicksort: Theory and Experiments*](https://lusy.fri.uni-lj.si/sites/lusy.fri.uni-lj.si/files/publications/alopez2014-seminar-qsort.pdf) (PDF) (Seminar presentation). [Waterloo, Ontario](https://en.wikipedia.org/wiki/Waterloo,_Ontario).
45. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-45) Motzkin, D.; Hansen, C.L. (1982), "An efficient external sorting with minimal space requirement", *International Journal of Computer and Information Sciences*, **11** (6): 381–396, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF00996816](https://doi.org/10.1007%2FBF00996816), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [6829805](https://api.semanticscholar.org/CorpusID:6829805)
46. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-46) David M. W. Powers, [Parallel Unification: Practical Complexity](http://david.wardpowers.info/Research/AI/papers/199501-ACAW-PUPC.pdf), Australasian Computer Architecture Workshop, Flinders University, January 1995
47. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-47) Kaligosi, Kanela; Sanders, Peter (11–13 September 2006). [*How Branch Mispredictions Affect Quicksort*](https://www.cs.auckland.ac.nz/~mcw/Teaching/refs/sorting/quicksort-branch-prediction.pdf) (PDF). ESA 2006: 14th Annual European Symposium on Algorithms. [Zurich](https://en.wikipedia.org/wiki/Zurich). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/11841036\_69](https://doi.org/10.1007%2F11841036_69).
48. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-48) Edelkamp, Stefan; Weiß, Armin (22 April 2016). "BlockQuicksort: How Branch Mispredictions don't affect Quicksort". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1604.06697](https://arxiv.org/abs/1604.06697) \[[cs.DS](https://arxiv.org/archive/cs.DS)\].
49. [↑](http://en.wikipedia.org/wiki/Quicksort#cite_ref-49) Richard Cole, David C. Kandathil: ["The average case analysis of Partition sorts"](http://www.cs.nyu.edu/cole/papers/part-sort.pdf), European Symposium on Algorithms, 14–17 September 2004, Bergen, Norway. Published: *Lecture Notes in Computer Science* 3221, Springer Verlag, pp. 240–251.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=30)\]

- [Sedgewick, R.](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1978). "Implementing Quicksort programs". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **21** (10): 847–857. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/359619.359631](https://doi.org/10.1145%2F359619.359631). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10020756](https://api.semanticscholar.org/CorpusID:10020756).
- Dean, B. C. (2006). ["A simple expected running time analysis for randomized 'divide and conquer' algorithms"](https://doi.org/10.1016%2Fj.dam.2005.07.005). *Discrete Applied Mathematics*. **154**: 1–5. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.dam.2005.07.005](https://doi.org/10.1016%2Fj.dam.2005.07.005).
- [Hoare, C. A. R.](https://en.wikipedia.org/wiki/Tony_Hoare) (1961). "Algorithm 63: Partition". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **4** (7): 321. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/366622.366642](https://doi.org/10.1145%2F366622.366642). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [52800011](https://api.semanticscholar.org/CorpusID:52800011).
- [Hoare, C. A. R.](https://en.wikipedia.org/wiki/Tony_Hoare) (1961). "Algorithm 65: Find". *[Comm. ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **4** (7): 321–322. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/366622.366647](https://doi.org/10.1145%2F366622.366647).
- [Hoare, C. A. R.](https://en.wikipedia.org/wiki/Tony_Hoare) (1962). ["Quicksort"](https://doi.org/10.1093%2Fcomjnl%2F5.1.10). *[Comput. J.](https://en.wikipedia.org/wiki/The_Computer_Journal)* **5** (1): 10–16. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/comjnl/5.1.10](https://doi.org/10.1093%2Fcomjnl%2F5.1.10). (Reprinted in Hoare and Jones: [*Essays in computing science*](http://portal.acm.org/citation.cfm?id=SERIES11430.63445), 1989.)
- [Musser, David R.](https://en.wikipedia.org/wiki/David_Musser) (1997). ["Introspective Sorting and Selection Algorithms"](http://www.cs.rpi.edu/~musser/gp/introsort.ps). *Software: Practice and Experience*. **27** (8): 983–993. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/(SICI)1097-024X(199708)27:8\<983::AID-SPE117>3.0.CO;2-#](https://doi.org/10.1002%2F%28SICI%291097-024X%28199708%2927%3A8%3C983%3A%3AAID-SPE117%3E3.0.CO%3B2-%23).
- [Donald Knuth](https://en.wikipedia.org/wiki/Donald_Knuth). *The Art of Computer Programming*, Volume 3: *Sorting and Searching*, Third Edition. Addison-Wesley, 1997. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-89685-0](https://en.wikipedia.org/wiki/Special:BookSources/0-201-89685-0). Pages 113–122 of section 5.2.2: Sorting by Exchanging.
- [Thomas H. Cormen](https://en.wikipedia.org/wiki/Thomas_H._Cormen), [Charles E. Leiserson](https://en.wikipedia.org/wiki/Charles_E._Leiserson), [Ronald L. Rivest](https://en.wikipedia.org/wiki/Ronald_L._Rivest), and [Clifford Stein](https://en.wikipedia.org/wiki/Clifford_Stein). *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)*, Second Edition. [MIT Press](https://en.wikipedia.org/wiki/MIT_Press) and [McGraw-Hill](https://en.wikipedia.org/wiki/McGraw-Hill), 2001. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03293-7](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03293-7). Chapter 7: Quicksort, pp. 145–164.
- [Moller, Faron](https://en.wikipedia.org/wiki/Faron_Moller). ["Analysis of Quicksort"](https://web.archive.org/web/20220707055712/http://www.cs.swan.ac.uk/~csfm/Courses/CS_332/quicksort.pdf) (PDF). Archived from [the original](http://www.cs.swan.ac.uk/~csfm/Courses/CS_332/quicksort.pdf) (PDF) on 7 July 2022. Retrieved 3 December 2024. (CS 332: Designing Algorithms. Department of Computer Science, [Swansea University](https://en.wikipedia.org/wiki/Swansea_University).)
- Martínez, C.; Roura, S. (2001). "Optimal Sampling Strategies in Quicksort and Quickselect". *[SIAM J. Comput.](https://en.wikipedia.org/wiki/SIAM_Journal_on_Computing)* **31** (3): 683–705. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/S0097539700382108](https://doi.org/10.1137%2FS0097539700382108).
- Bentley, J. L.; McIlroy, M. D. (1993). "Engineering a sort function". *Software: Practice and Experience*. **23** (11): 1249–1265. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/spe.4380231105](https://doi.org/10.1002%2Fspe.4380231105). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [8822797](https://api.semanticscholar.org/CorpusID:8822797).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Quicksort&action=edit&section=31)\]

*[Algorithm implementation](https://en.wikibooks.org/wiki/Algorithm%20implementation)*has a page on the topic of:

***[Quicksort](https://en.wikibooks.org/wiki/Algorithm%20implementation/Sorting/Quicksort)***

- ["Animated Sorting Algorithms: Quick Sort"](https://web.archive.org/web/20150302145415/http://www.sorting-algorithms.com/quick-sort). Archived from [the original](http://www.sorting-algorithms.com/quick-sort) on 2 March 2015. Retrieved 25 November 2008. – graphical demonstration
- ["Animated Sorting Algorithms: Quick Sort (3-way partition)"](https://web.archive.org/web/20150306071949/http://www.sorting-algorithms.com/quick-sort-3-way). Archived from [the original](http://www.sorting-algorithms.com/quick-sort-3-way) on 6 March 2015. Retrieved 25 November 2008.
- [Open Data Structures – Section 11.1.2 – Quicksort](http://opendatastructures.org/versions/edition-0.1e/ods-java/11_1_Comparison_Based_Sorti.html#SECTION001412000000000000000), [Pat Morin](https://en.wikipedia.org/wiki/Pat_Morin)
- [Interactive illustration of Quicksort](https://web.archive.org/web/20180629183103/http://www.tomgsmith.com/quicksort/content/illustration/), with code walkthrough
- [Fast Sorting with Quicksort](https://www.kirupa.com/sorts/quicksort.htm), a beginner-friendly deep-dive
