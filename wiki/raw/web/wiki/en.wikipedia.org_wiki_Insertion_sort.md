---
source_url: http://en.wikipedia.org/wiki/Insertion_sort
ingested: 2026-12-28
kind: web-capture
title: "Insertion sort"
sha256: b54cc6aa5b566885bb3e013e15da811b6e5a5519b24ed5a9be41521dc944e324
---
# Insertion sort

| Insertion sort |  | 
|---|---|
| Class | [Sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) | 
| Data structure | [Array](https://en.wikipedia.org/wiki/Array_data_structure) | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | comparisons and swaps | 
| [Best-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | comparisons, swaps | 
| [Average](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | comparisons and swaps | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [space complexity](https://en.wikipedia.org/wiki/Space_complexity) | total, auxiliary | 
| Optimal | No | 

**Insertion sort** is a simple [sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) that builds the final [sorted array](https://en.wikipedia.org/wiki/Sorted_array) (or list) one item at a time [by comparisons](https://en.wikipedia.org/wiki/Comparison_sort). It is much less efficient on large lists than more advanced algorithms such as [quicksort](https://en.wikipedia.org/wiki/Quicksort), [heapsort](https://en.wikipedia.org/wiki/Heapsort), or [merge sort](https://en.wikipedia.org/wiki/Merge_sort). However, insertion sort provides several advantages:

- Simple implementation: [Jon Bentley](<https://en.wikipedia.org/wiki/Jon_Bentley_(computer_scientist)>) shows a version that is three lines in [C](<https://en.wikipedia.org/wiki/C_(programming_language)>)-like pseudo-code, and five lines when [optimized](https://en.wikipedia.org/wiki/Program_optimization).<sup>[\[1\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-pearls-1)</sup>
- Efficient for (quite) small data sets, much like other quadratic (i.e., [O](https://en.wikipedia.org/wiki/Big_O_notation)(*n*<sup>2</sup>)) sorting algorithms
- May be more efficient in practice than most other simple quadratic algorithms such as [selection sort](https://en.wikipedia.org/wiki/Selection_sort) or [bubble sort](https://en.wikipedia.org/wiki/Bubble_sort) – but relative incoming data order and read/write costs matter – with high exchange costs and randomly ordered data, [selection sort](https://en.wikipedia.org/wiki/Selection_sort) is faster<sup>[\[2\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-2)</sup>
- [Adaptive](https://en.wikipedia.org/wiki/Adaptive_sort), i.e., efficient for data sets that are already substantially sorted: the [time complexity](https://en.wikipedia.org/wiki/Time_complexity) is [O](https://en.wikipedia.org/wiki/Big_O_notation)(*kn*) when each element in the input is no more than k places away from its sorted position
- [Stable](https://en.wikipedia.org/wiki/Stable_sort); i.e., does not change the relative order of elements with equal keys
- [In-place](https://en.wikipedia.org/wiki/In-place_algorithm); i.e., only requires a constant amount O(1) of additional memory space
- [Online](https://en.wikipedia.org/wiki/Online_algorithm); i.e., can sort a list as it receives it

When people manually sort cards in a [bridge](https://en.wikipedia.org/wiki/Contract_bridge) hand, most use a method that is similar to insertion sort.[\[3\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-3)

## Algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=1)\]

Insertion sort [iterates](https://en.wikipedia.org/wiki/Iteration), consuming one input element each repetition, and grows a sorted output list. At each iteration, insertion sort removes one element from the input data, finds the correct location within the sorted list, and inserts it there. It repeats until no input elements remain.

Sorting is typically done in-place, by iterating up the array, growing the sorted list behind it. At each array-position, it checks the value there against the largest value in the sorted list (which happens to be next to it, in the previous array-position checked). If larger, it leaves the element in place and moves to the next. If smaller, it finds the correct position within the sorted list, shifts all the larger values up to make a space, and inserts into that correct position.

The resulting array after *k* iterations has the property where the first *k* + 1 entries are sorted ("+1" because the first entry is skipped). In each iteration the first remaining entry of the input is removed, and inserted into the result at the correct position, thus extending the result:

becomes

with each element greater than *x* copied to the right as it is compared against *x*.

The most common variant of insertion sort, which operates on arrays, can be described as follows:

1. Suppose there exists a function called *Insert* designed to insert a value into a sorted sequence at the beginning of an array. It operates by beginning at the end of the sequence and shifting each element one place to the right until a suitable position is found for the new element. The function has the side effect of overwriting the value stored immediately after the sorted sequence in the array.
2. To perform an insertion sort, begin at the left-most element of the array and invoke *Insert* to insert each element encountered into its correct position. The ordered sequence into which the element is inserted is stored at the beginning of the array in the set of indices already examined. Each insertion overwrites a single value: the value being inserted.

[Pseudocode](https://en.wikipedia.org/wiki/Pseudocode) of the complete algorithm follows, where the arrays are [zero-based](https://en.wikipedia.org/wiki/Zero-based_numbering):[\[1\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-pearls-1)

i ← 1
**while** i \< length(A)
    j ← i
    **while** j > 0 **and** A\[j-1\] > A\[j\]
        **swap** A\[j\] and A\[j-1\]
        j ← j - 1
    **end while**
    i ← i + 1
**end while**

The outer loop runs over all the elements except the first one, because the single-element prefix `A[0:1]` is trivially sorted, so the [invariant](<https://en.wikipedia.org/wiki/Invariant_(computer_science)>) that the first `i` entries are sorted is true from the start. The inner loop moves element `A[i]` to its correct place so that after the loop, the first `i+1` elements are sorted. Note that the -operator in the test must use **and**[short-circuit evaluation](https://en.wikipedia.org/wiki/Short-circuit_evaluation), otherwise the test might result in an [array bounds error](https://en.wikipedia.org/wiki/Bounds_checking), when `j=0` and it tries to evaluate `A[j-1] > A[j]` (i.e. accessing `A[-1]` fails).

After expanding the  operation in-place as **swap**`x ← A[j]; A[j] ← A[j-1]; A[j-1] ← x` (where `x` is a [temporary variable](https://en.wikipedia.org/wiki/Temporary_variable)), a slightly faster version can be produced that moves `A[i]` to its position in one go and only performs one assignment in the inner loop body:[\[1\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-pearls-1)

i ← 1
**while** i \< length(A)
    x ← A\[i\]
    j ← i
    **while** j > 0 **and** A\[j-1\] > x
        A\[j\] ← A\[j-1\]
        j ← j - 1
    **end while**
    A\[j\] ← x<sup>[\[4\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-4)</sup>
    i ← i + 1
**end while**

The new inner loop shifts elements to the right to clear a spot for `x = A[i]`.

The algorithm can also be implemented in a recursive way. The recursion just replaces the outer loop, calling itself and storing successively smaller values of *n* on the stack until *n* equals 0, where the function then returns up the call chain to execute the code after each recursive call starting with *n* equal to 1, with *n* increasing by 1 as each instance of the function returns to the prior instance. The initial call would be *`insertionSortR(A, length(A)-1)`*.

**function** insertionSortR(array A, int n)
    **if** n > 0
        insertionSortR(A, n-1)
        x ← A\[n\]
        j ← n-1
        **while** j >= 0 **and** A\[j\] > x
            A\[j+1\] ← A\[j\]
            j ← j-1
        **end while**
        A\[j+1\] ← x
    **end if
end function**

It does not make the code any shorter, it also does not reduce the execution time, but it increases the additional memory consumption from O(1) to O(N) (at the deepest level of recursion the stack contains N references to the `A` array, each with accompanying value of variable `n` from N down to 1).

## Implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=2)\]

Below is an implementation in [C](<https://en.wikipedia.org/wiki/C_(programming_language)>).

```
// Sorts the array in ascending order using insertion sort.
void insertionSort(int a[], int n) {
    // We treat a[0..i-1] as the sorted part, and a[i..end] as unsorted.
    for (int i = 1; i < n; i++) {
        int key = a[i];  // The value we want to insert into the sorted prefix.
        int j = i - 1;
        // Shift larger elements one position to the right
        // until we find where 'key' belongs.
        while (j >= 0 && a[j] > key) {
            a[j + 1] = a[j];
            j--;
        }
        // Place 'key' into the gap created by shifting.
        a[j + 1] = key;
    }
}
```
## Best, worst, and average cases

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=3)\]

The best case input is an array that is already sorted. In this case insertion sort has a linear running time (i.e., O(*n*)). During each iteration, the first remaining element of the input is only compared with the right-most element of the sorted subsection of the array.

The simplest worst case input is an array sorted in reverse order. The set of all worst case inputs consists of all arrays where each element is the smallest or second-smallest of the elements before it. In these cases every iteration of the inner loop will scan and shift the entire sorted subsection of the array before inserting the next element. This gives insertion sort a quadratic running time (i.e., O(*n*<sup>2</sup>)).

The average case is also quadratic,<sup>[\[5\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-5)</sup> which makes insertion sort impractical for sorting large arrays. However, insertion sort is one of the fastest algorithms for sorting very small arrays, even faster than [quicksort](https://en.wikipedia.org/wiki/Quicksort); indeed, good [quicksort](https://en.wikipedia.org/wiki/Quicksort) implementations use insertion sort for arrays smaller than a certain threshold, also when arising as subproblems; the exact threshold must be determined experimentally and depends on the machine, but is commonly around ten.

Example: The following table shows the steps for sorting the sequence {3, 7, 4, 9, 5, 2, 6, 1}. In each step, the key under consideration is underlined. The key that was moved (or left in place because it was the biggest yet considered) in the previous step is marked with an asterisk.

<u>3</u>  7  4  9  5  2  6  1
3\* <u>7</u>  4  9  5  2  6  1
3  7\* <u>4</u>  9  5  2  6  1
3  4\* 7  <u>9</u>  5  2  6  1
3  4  7  9\* <u>5</u>  2  6  1
3  4  5\* 7  9  <u>2</u>  6  1
2\* 3  4  5  7  9  <u>6</u>  1
2  3  4  5  6\* 7  9  <u>1</u>
1\* 2  3  4  5  6  7  9

## Relation to other sorting algorithms

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=4)\]

Insertion sort is very similar to [selection sort](https://en.wikipedia.org/wiki/Selection_sort). As in selection sort, after *k* passes through the array, the first *k* elements are in sorted order. However, the fundamental difference between the two algorithms is that insertion sort scans backwards from the current key, while selection sort scans forwards.  This results in selection sort making the first k elements the *k* smallest elements of the unsorted input, while in insertion sort they are simply the first *k* elements of the input.

The primary advantage of insertion sort over selection sort is that selection sort must always scan all remaining elements to find the absolute smallest element in the unsorted portion of the list, while insertion sort requires only a single comparison when the (*k* + 1)-st element is greater than the *k*-th element; when this is frequently true (such as if the input array is already sorted or partly sorted), insertion sort is distinctly more efficient compared to selection sort. On average (assuming the rank of the (*k* + 1)-st element rank is random), insertion sort will require comparing and shifting half of the previous *k* elements, meaning that insertion sort will perform about half as many comparisons as selection sort on average.

In the worst case for insertion sort (when the input array is reverse-sorted), insertion sort performs just as many comparisons as selection sort. However, a disadvantage of insertion sort over selection sort is that it requires more writes due to the fact that, on each iteration, inserting the (*k* + 1)-st element into the sorted portion of the array requires many element swaps to shift all of the following elements, while only a single swap is required for each iteration of selection sort. In general, insertion sort will write to the array O(*n*<sup>2</sup>) times, whereas selection sort will write only O(n) times. For this reason selection sort may be preferable in cases where writing to memory is significantly more expensive than reading, such as with [EEPROM](https://en.wikipedia.org/wiki/EEPROM) or [flash memory](https://en.wikipedia.org/wiki/Flash_memory).

While some [divide-and-conquer algorithms](https://en.wikipedia.org/wiki/Divide-and-conquer_algorithm) such as [quicksort](https://en.wikipedia.org/wiki/Quicksort) and [mergesort](https://en.wikipedia.org/wiki/Mergesort) outperform insertion sort for larger arrays, non-recursive sorting algorithms such as insertion sort or selection sort are generally faster for very small arrays (the exact size varies by environment and implementation, but is typically between 7 and 50 elements). Therefore, a useful optimization in the implementation of those algorithms is a hybrid approach, using the simpler algorithm when the array has been divided to a small size.[\[1\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-pearls-1)

## Variants

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=5)\]

[D.L. Shell](https://en.wikipedia.org/wiki/Donald_Shell) made substantial improvements to the algorithm; the modified version is called [Shell sort](https://en.wikipedia.org/wiki/Shellsort).  The sorting algorithm compares elements separated by a distance that decreases on each pass. Shell sort has distinctly improved running times in practical work, with two simple variants requiring O(*n*<sup>3/2</sup>) and O(*n*<sup>4/3</sup>) running time.[\[6\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-6)[\[7\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-Sedgewick2-7)

If the cost of comparisons exceeds the cost of swaps, as is the case for example with string keys stored by reference or with human interaction (such as choosing one of a pair displayed side-by-side), then using *binary insertion sort* may yield better performance.<sup>[\[8\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-:0-8)</sup> Binary insertion sort employs a [binary search](https://en.wikipedia.org/wiki/Binary_search_algorithm) to determine the correct location to insert new elements, and therefore performs ⌈log<sub>2</sub> *n*⌉ comparisons in the worst case. When each element in the array is searched for and inserted this is O(*n* log *n*).<sup>[\[8\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-:0-8)</sup> The algorithm as a whole still has a running time of O(*n*<sup>2</sup>) on average because of the series of swaps required for each insertion.[\[8\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-:0-8)

The number of swaps can be reduced by calculating the position of multiple elements before moving them. For example, if the target position of two elements is calculated before they are moved into the proper position, the number of swaps can be reduced by about 25% for random data. In the extreme case, this variant works similar to [merge sort](https://en.wikipedia.org/wiki/Merge_sort).

A variant named *binary merge sort* uses a *binary insertion sort* to sort groups of 32 elements, followed by a final sort using [merge sort](https://en.wikipedia.org/wiki/Merge_sort). It combines the speed of insertion sort on small data sets with the speed of merge sort on large data sets.[\[9\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-9)

To avoid having to make a series of swaps for each insertion, the input could be stored in a [linked list](https://en.wikipedia.org/wiki/Linked_list), which allows elements to be spliced into or out of the list in constant time when the position in the list is known.  However, searching a linked list requires sequentially following the links from each element to the next (or previous) element: a linked list does not have [random access](https://en.wikipedia.org/wiki/Random_access), so it cannot use a faster method such as binary search to find the insertion point for an unsorted element.  Therefore, the running time required for searching is O(*n*), and the time for sorting is O(*n*<sup>2</sup>). If a more sophisticated [data structure](https://en.wikipedia.org/wiki/Data_structure) (e.g., [heap](<https://en.wikipedia.org/wiki/Heap_(data_structure)>) or [binary tree](https://en.wikipedia.org/wiki/Binary_tree)) is used, the time required for searching and insertion can be reduced significantly; this is the essence of [heap sort](https://en.wikipedia.org/wiki/Heap_sort) and [binary tree sort](https://en.wikipedia.org/wiki/Binary_tree_sort).

In 2006 Bender, [Martin Farach-Colton](https://en.wikipedia.org/wiki/Martin_Farach-Colton), and Mosteiro published a new variant of insertion sort called *[library sort](https://en.wikipedia.org/wiki/Library_sort)* or *gapped insertion sort* that leaves a small number of unused spaces (i.e., "gaps") spread throughout the array. The benefit is that insertions need only shift elements over until a gap is reached. The authors show that this sorting algorithm runs [with high probability](https://en.wikipedia.org/wiki/With_high_probability) in O(*n* log *n*) time.[\[10\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-10)

If a [skip list](https://en.wikipedia.org/wiki/Skip_list) is used, the insertion time is brought down to O(log *n*), and swaps are not needed because the skip list is implemented on a linked list structure.  The final running time for insertion would be O(*n* log *n*).

### List insertion sort code in C

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=6)\]

If the items are stored in a linked list, then the list can be sorted with O(1) additional space. The algorithm starts with an initially empty (and therefore trivially sorted) list. The input items are taken off the list one at a time, and then inserted in the proper place in the sorted list. When the input list is empty, the sorted list has the desired result.

```
struct LinkedList {
    int value;
    struct LinkedList* next;
};
struct LinkedList* sortList(struct LinkedList* list) {
    // zero or one element in list
    if (list == NULL || list->next == NULL) {
        return list;
    }
    // head is the first element of resulting sorted list
    struct LinkedList* head = NULL;
    while (list != NULL) {
        struct LinkedList* current = list;
        list = list->next;
        if (head == NULL || current->value < head->value) {
            // insert into the head of the sorted list
            // or as the first element into an empty sorted list
            current->next = head;
            head = current;
        } else {
            // insert current element into proper position in non-empty sorted list
            struct LinkedList* p = head;
            while (p != NULL) {
                // check last element of the sorted list and middle of the list
                if (p->next == NULL || current->value < p->next->value) {
                    // insert into middle of the sorted list or as the last element
                    current->next = p->next;
                    p->next = current;
                    break; // done
                }
                p = p->next;
            }
        }
    }
    return head;
}
```
The algorithm below uses a trailing pointer<sup>[\[11\]](http://en.wikipedia.org/wiki/Insertion_sort#cite_note-11)</sup> for the insertion into the sorted list. A simpler recursive method rebuilds the list each time (rather than splicing) and can use O(*n*) stack space.

```
struct LinkedList* sortList(struct LinkedList* list) {
    // zero or one element in list
    if (list == NULL || list->next == NULL) {
        return list;
    }
    // build up the sorted array from the empty list
    struct LinkedList* sorted = NULL;
    // take items off the input list one by one until empty
    while (list != NULL) {
        // remember the head
        struct LinkedList* head  = list;
        // trailing pointer for efficient splice
        struct LinkedList** trail = &sorted;
        // pop head off list
        list = list->next;
        // splice head into sorted list at proper place
        // does 'head' belong here?
        while (!(*trail == NULL || head->value < (*trail)->value)) {
            // no - continue down the list
            trail = &(*trail)->next;
        }
        head->next = *trail;
        *trail = head;
    }
    return sorted;
}
```
## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=7)\]

1. [1](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-pearls_1-0) [2](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-pearls_1-1) [3](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-pearls_1-2) [4](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-pearls_1-3) Bentley, Jon (2000). ["Column 11: Sorting"](https://books.google.com/books?id=kse_7qbWbjsC&pg=PA116). *Programming Pearls* (2nd ed.). ACM Press / Addison-Wesley. pp. 115–116. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-201-65788-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-201-65788-3). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [1047840657](https://search.worldcat.org/oclc/1047840657).
2. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-2) [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (2011). *Algorithms*. Addison-Wesley. p. 248,250. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-321-57351-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-321-57351-3).
3. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-3) [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1983). [*Algorithms*](https://archive.org/details/algorithms00sedg/page/95). Addison-Wesley. p. 95. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-201-06672-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-201-06672-2).
4. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-4) [Cormen, Thomas H.](https://en.wikipedia.org/wiki/Thomas_H._Cormen); [Leiserson, Charles E.](https://en.wikipedia.org/wiki/Charles_E._Leiserson); [Rivest, Ronald L.](https://en.wikipedia.org/wiki/Ron_Rivest); [Stein, Clifford](https://en.wikipedia.org/wiki/Clifford_Stein) (2009) \[1990\], "Section 2.1: Insertion sort", [*Introduction to Algorithms*](https://en.wikipedia.org/wiki/Introduction_to_Algorithms) (3rd ed.), MIT Press and McGraw-Hill, pp. 16–18, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03384-4](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03384-4). See page 18.
5. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-5) Schwarz, Keith. ["Why is insertion sort Θ(n^2) in the average case? (answer by "templatetypedef")"](https://stackoverflow.com/a/17055342). Stack Overflow.
6. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-6) Frank, R. M.; Lazarus, R. B. (1960). ["A High-Speed Sorting Procedure"](https://doi.org/10.1145%2F366947.366957). *Communications of the ACM*. **3** (1): 20–22. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/366947.366957](https://doi.org/10.1145%2F366947.366957). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [34066017](https://api.semanticscholar.org/CorpusID:34066017).
7. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-Sedgewick2_7-0) [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>) (1986). "A New Upper Bound for Shellsort". *Journal of Algorithms*. **7** (2): 159–173. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0196-6774(86)90001-5](https://doi.org/10.1016%2F0196-6774%2886%2990001-5).
8. [1](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-:0_8-0) [2](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-:0_8-1) [3](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-:0_8-2) Samanta, Debasis (2008). *Classic Data Structures*. PHI Learning. p. 549. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9788120337312](https://en.wikipedia.org/wiki/Special:BookSources/9788120337312).
9. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-9) ["Binary Merge Sort"](https://docs.google.com/file/d/0B8KIVX-AaaGiYzcta0pFUXJnNG8)
10. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-10) Bender, Michael A.; [Farach-Colton, Martín](https://en.wikipedia.org/wiki/Martin_Farach-Colton); Mosteiro, Miguel A. (2006). "Insertion sort is *O*(*n* log *n*)". *Theory of Computing Systems*. **39** (3): 391–397. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[cs/0407003](https://arxiv.org/abs/cs/0407003). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00224-005-1237-z](https://doi.org/10.1007%2Fs00224-005-1237-z). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2218409](https://mathscinet.ams.org/mathscinet-getitem?mr=2218409). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14701669](https://api.semanticscholar.org/CorpusID:14701669).
11. [↑](http://en.wikipedia.org/wiki/Insertion_sort#cite_ref-11) Hill, Curt (ed.), "Trailing Pointer Technique", [*Euler*](https://web.archive.org/web/20120426051041/http://euler.vcsu.edu:7000/11421/), Valley City State University, archived from [the original](http://euler.vcsu.edu:7000/11421/) on 26 April 2012, retrieved 22 September 2012.

## Further reading

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=8)\]

- [Knuth, Donald](https://en.wikipedia.org/wiki/Donald_Knuth) (1998), "5.2.1: Sorting by Insertion", *[The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming)*, vol. 3. Sorting and Searching (second ed.), Addison-Wesley, pp. 80–105, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-89685-0](https://en.wikipedia.org/wiki/Special:BookSources/0-201-89685-0).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Insertion_sort&action=edit&section=9)\]

*[Algorithm implementation](https://en.wikibooks.org/wiki/Algorithm%20implementation)*has a page on the topic of:

***[Insertion sort](https://en.wikibooks.org/wiki/Algorithm%20implementation/Sorting/Insertion_sort)***

[Insertion sort](https://commons.wikimedia.org/wiki/Category:Insertion%20sort).

- [Animated Sorting Algorithms: Insertion Sort](https://web.archive.org/web/20150308232109/http://www.sorting-algorithms.com/insertion-sort) at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) (archived 8 March 2015) – graphical demonstration
- Adamovsky, John Paul, [*Binary Insertion Sort – Scoreboard – Complete Investigation and C Implementation*](https://web.archive.org/web/20120224225904/http://www.pathcom.com/~vadco/binary.html), Pathcom, archived from [the original](http://www.pathcom.com/~vadco/binary.html) on 2012-02-24, retrieved 2009-10-21.
- [*Insertion Sort – a comparison with other O(n<sup>2</sup>) sorting algorithms*](https://corewar.co.uk/assembly/insertion.htm), [UK](https://en.wikipedia.org/wiki/United_Kingdom): Core war.
- [*Insertion sort (C)*](https://literateprograms.org/insertion_sort__c_.html) (wiki), LiteratePrograms – implementations of insertion sort in C and several other programming languages
