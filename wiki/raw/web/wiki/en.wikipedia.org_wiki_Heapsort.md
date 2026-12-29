---
source_url: http://en.wikipedia.org/wiki/Heapsort
ingested: 2026-12-28
kind: web-capture
title: "Heapsort"
sha256: 3a3b0f767f757d58f9cf9db54da0fb8f8d9aa602ae0229487167649d04138725
---
# Heapsort


| Heapsort |  | 
|---|---|
| Class | [Sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) | 
| Data structure | [Array](https://en.wikipedia.org/wiki/Array_data_structure) | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) |  | 
| [Best-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | (distinct keys) <sup>[\[1\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-1)</sup><sup>[\[2\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-2)</sup> or (equal keys) | 
| [Average](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) |  | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [space complexity](https://en.wikipedia.org/wiki/Space_complexity) | total, auxiliary | 

In [computer science](https://en.wikipedia.org/wiki/Computer_science), **heapsort** is an efficient, [comparison-based](https://en.wikipedia.org/wiki/Comparison_sort) [sorting algorithm](https://en.wikipedia.org/wiki/Sorting_algorithm) that reorganizes an input array into a [heap](<https://en.wikipedia.org/wiki/Heap_(data_structure)>) (a data structure where each node is greater than its children) and then repeatedly removes the largest node from that heap, placing it at the end of the array in a similar manner to [selection sort](https://en.wikipedia.org/wiki/Selection_sort).[\[3\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-3)

Although somewhat slower in practice on most machines than a well-implemented [quicksort](https://en.wikipedia.org/wiki/Quicksort), it has the advantages of very simple implementation and a more favorable worst-case [*O*(*n* log *n*)](https://en.wikipedia.org/wiki/Big_O_notation) runtime.  Most real-world quicksort variants include an implementation of heapsort as a fallback should they detect that quicksort is becoming degenerate. Heapsort is an [in-place algorithm](https://en.wikipedia.org/wiki/In-place_algorithm), but it is not a [stable sort](https://en.wikipedia.org/wiki/Stable_sort).

Heapsort was invented by [J. W. J. Williams](https://en.wikipedia.org/wiki/J._W._J._Williams) in 1964.<sup>[\[4\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-4)</sup> The paper also introduced the [binary heap](https://en.wikipedia.org/wiki/Binary_heap) as a useful data structure in its own right.<sup>[\[5\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-brass-5)</sup> In the same year, [Robert W. Floyd](https://en.wikipedia.org/wiki/Robert_W._Floyd) published an improved version that could sort an array in-place, continuing his earlier research into the [treesort](https://en.wikipedia.org/wiki/Treesort) algorithm.[\[5\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-brass-5)

## Overview

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=1)\]

The heapsort algorithm can be divided into two phases: heap construction and heap extraction.

The heap is an [implicit data structure](https://en.wikipedia.org/wiki/Implicit_data_structure) which takes no space beyond the array of objects to be sorted; the array is interpreted as a [complete binary tree](https://en.wikipedia.org/wiki/Complete_binary_tree#Types_of_binary_trees) where each array element is a node and each node's parent and child links are defined by simple arithmetic on the array indexes. For a zero-based array, the root node is stored at index 0, and the nodes linked to node `i` are

iLeftChild(i)  = 2⋅i + 1
  iRightChild(i) = 2⋅i + 2
  iParent(i)     = floor((i−1) / 2)

where the [floor function](https://en.wikipedia.org/wiki/Floor_function) rounds down to the preceding integer.  For a more detailed explanation, see [Binary heap § Heap implementation](https://en.wikipedia.org/wiki/Binary_heap#Heap_implementation).

This binary tree is a max-heap when each node is greater than or equal to both of its children. Equivalently, each node is less than or equal to its parent. This rule, applied throughout the tree, results in the maximum node being located at the root of the tree.

In the first phase, a heap is built out of the data (see [Binary heap § Building a heap](https://en.wikipedia.org/wiki/Binary_heap#Building_a_heap)).

In the second phase, the heap is converted to a sorted array by repeatedly removing the largest element from the heap (the root of the heap), and placing it at the start of the sorted array. The heap is updated after each removal to maintain the [heap property](<https://en.wikipedia.org/wiki/Heap_(data_structure)>). Once all objects have been removed from the heap, the result is a sorted array.

Heapsort is normally performed in place. During the first phase, the array is divided into an unsorted prefix and a heap-ordered suffix (initially empty). Each step shrinks the prefix and expands the suffix. When the prefix is empty, this phase is complete. During the second phase, the array is divided into a heap-ordered prefix and a sorted suffix (initially empty). Each step shrinks the prefix and expands the suffix. When the prefix is empty, the array is sorted.

## Algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=2)\]

The heapsort algorithm begins by rearranging the array into a binary max-heap. The algorithm then repeatedly swaps the root of the heap (the greatest element remaining in the heap) with its last element, which is then declared to be part of the sorted suffix. Then the heap property, which was lost by replacing the root, is restored so that the greatest element is again at the root. This repeats until only one value remains in the heap.

The steps are:

1. Call the `heapify()` function on the array. This builds a heap from an array in *O*(*n*) operations.
2. Swap the first element of the array (the largest element in the heap) with the final element of the heap. Decrease the considered range of the heap by one.
3. Call the `siftDown()` function on the array to move the new first element to its correct place in the heap.
4. Go back to step (2) until the remaining array is a single element.

The `heapify()` operation is run once, and is *O*(*n*) in performance. The `siftDown()` function is called n times and requires *O*(log *n*) work each time, due to its traversal starting from the root node.  Therefore, the performance of this algorithm is *O*(*n* + *n* log *n*) = *O*(*n* log *n*).

The heart of the algorithm is the `siftDown()` function.  This constructs binary heaps out of smaller heaps, and may be thought of in two equivalent ways:

- given two binary heaps, and a shared parent node which is not part of either heap, merge them into a single larger binary heap; or
- given a "damaged" binary heap, where the max-heap property (no child is greater than its parent) holds everywhere *except* possibly between the root node and its children, repair it to produce an undamaged heap.

To establish the max-heap property at the root, up to three nodes must be compared (the root and its two children), and the greatest must be made the root. This is most easily done by finding the greatest child, then comparing that child to the root. There are three cases:

1. If there are no children (the two original heaps are empty), the heap property trivially holds, and no further action is required.
2. If root is greater than or equal to the greatest child, the heap property holds and likewise, no further action is required.
3. If the root is less than the greatest child, exchange the two nodes.  The heap property now holds at the newly promoted node (it is greater than or equal to both of its children, and in fact greater than any descendant), but may be violated between the newly demoted ex-root and its new children.  To correct this, repeat the `siftDown()` operation on the subtree rooted at the newly demoted ex-root.

The number of iterations in any one `siftdown()` call is bounded by the height of the tree, which is ⌊log<sub>2</sub> *n*⌋ = *O*(log *n*).

### Pseudocode

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=3)\]

The following is a simple way to implement the algorithm in [pseudocode](https://en.wikipedia.org/wiki/Pseudocode). Arrays are [zero-based](<https://en.wikipedia.org/wiki/Comparison_of_programming_languages_(array)>) and `swap` is used to exchange two elements of the array. Movement 'down' means from the root towards the leaves, or from lower indices to higher. Note that during the sort, the largest element is at the root of the heap at `a[0]`, while at the end of the sort, the largest element is in `a[end]`.

**procedure** heapsort(a, count) **is
    input:** an unordered array *a* of length *count
 
    (Build the heap in array a so that largest value is at the root)*
    heapify(a, count)
    *(The following loop maintains the [invariants](https://en.wikipedia.org/wiki/Loop_invariant) that a\[0:end−1\] is a heap, and*
    *every element a\[end:count−1\] beyond end is greater than everything before it,
    i.e. a\[end:count−1\] is in sorted order.)*
    end ← count
    **while** end > 1 **do**
        *(the heap size is reduced by one)*
        end ← end − 1
        *(a\[0\] is the root and largest value. The swap moves it in front of the sorted elements.)*
        swap(a\[end\], a\[0\])
        *(the swap ruined the heap property, so restore it)*
        siftDown(a, 0, end)

The sorting routine uses two subroutines, `heapify` and `siftDown`. The former is the common in-place heap construction routine, while the latter is a common subroutine for implementing `heapify`.

*(Put elements of 'a' in heap order, in-place)*
**procedure** heapify(a, count) **is**
    *(start is initialized to the first leaf node)
    (the last element in a 0-based array is at index count-1; find the parent of that element)*
    start ← iParent(count-1) + 1
    
    **while** start > 0 **do**
        *(go to the last non-heap node)*
        start ← start − 1
        *(sift down the node at index 'start' to the proper place such that all nodes below
         the start index are in heap order)*
        siftDown(a, start, count)
    *(after sifting down the root all nodes/elements are in heap order)
    
(Repair the heap whose root element is at index 'start', assuming the heaps rooted at its children are valid)*
**procedure** siftDown(a, root, end) **is
    while** iLeftChild(root) \< end **do**    *(While the root has at least one child)*
        child ← iLeftChild(root)       *(Left child of root)
        (If there is a right child and that child is greater)*
        **if** child+1 \< end **and** a\[child\] \< a\[child+1\] **then**
            child ← child + 1
    
        **if** a\[root\] \< a\[child\] **then**
            swap(a\[root\], a\[child\])
            root ← child         *(repeat to continue sifting down the child now)*
        **else**
            *(The root holds the largest element. Since we may assume the heaps rooted
             at the children are valid, this means that we are done.)*
            **return**

The `heapify` procedure operates by building small heaps and repeatedly merging them using `siftDown`.  It starts with the leaves, observing that they are trivial but valid heaps by themselves, and then adds parents.  Starting with element *n*/2 and working backwards, each internal node is made the root of a valid heap by sifting down. The last step is sifting down the first element, after which the entire array obeys the heap property.

To see that this takes *O*(*n*) time, count the worst-case number of `siftDown` iterations.  The last half of the array requires zero iterations, the preceding quarter requires at most one iteration, the eighth before that requires at most two iterations, the sixteenth before that requires at most three, and so on.

Looked at a different way, if we assume every `siftDown` call requires the maximum number of iterations, the first half of the array requires one iteration, the first quarter requires one more (total 2), the first eighth requires yet another (total 3), and so on.

This totals *n*/2 + *n*/4 + *n*/8 + ⋯ = n⋅(1/2 + 1/4 + 1/8 + ⋯), where the infinite sum is a [well-known geometric series](https://en.wikipedia.org/wiki/1/2_+_1/4_+_1/8_+_1/16_+_⋯) whose sum is 1, thus the product is simply n.

The above is an approximation.  The exact worst-case number of comparisons during the heap-construction phase of heapsort is known to be equal to 2*n* − 2*s*<sub>2</sub>(*n*) − *e*<sub>2</sub>(*n*), where *s*<sub>2</sub>(*n*) is the [number of 1 bits](https://en.wikipedia.org/wiki/Hamming_weight) in the binary representation of n and *e*<sub>2</sub>(*n*) is the [number of trailing 0 bits](https://en.wikipedia.org/wiki/Find_first_set).[\[6\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-6)[\[7\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-7)

### Standard implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=4)\]

Although it is convenient to think of the two phases separately, most implementations combine the two, allowing a single instance of `siftDown`to be [expanded inline](https://en.wikipedia.org/wiki/Inline_expansion).[\[8\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-8)<sup>: Algorithm H</sup>   Two variables (here, `start` and `end`) keep track of the bounds of the heap area.  The portion of the array before `start` is unsorted, while the portion beginning at `end` is sorted.  Heap construction decreases `start` until it is zero, after which heap extraction decreases `end` until it is 1 and the array is entirely sorted.

**procedure** heapsort(a, count) **is
    input:** an unordered array *a* of length *count*
    
    start ← floor(count/2)
    end ← count
    **while** end > 1 **do
        if** start > 0 **then**    *(Heap construction)*
            start ← start − 1
        **else**                 *(Heap extraction)*
            end ← end − 1
            swap(a\[end\], a\[0\])
   
        *(The following is siftDown(a, start, end))*
        root ← start
        **while** iLeftChild(root) \< end **do**
            child ← iLeftChild(root)
            *(If there is a right child and that child is greater)*
            **if** child+1 \< end **and** a\[child\] \< a\[child+1\] **then**
                child ← child + 1
    
            **if** a\[root\] \< a\[child\] **then**
                swap(a\[root\], a\[child\])
                root ← child         *(repeat to continue sifting down the child now)*
            **else
                break**                *(return to outer loop)*

## Variations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=5)\]

### Williams' heap construction

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=6)\]

The description above uses Floyd's improved heap-construction algorithm, which operates in *O*(*n*) time and uses the same `siftDown` primitive as the heap-extraction phase.  Although this algorithm, being both faster and simpler to program, is used by all practical heapsort implementations, Williams' original algorithm may be easier to understand, and is needed to implement a more general binary heap [priority queue](https://en.wikipedia.org/wiki/Priority_queue).

Rather than merging many small heaps, Williams' algorithm maintains one single heap at the front of the array and repeatedly appends an additional element using a `siftUp` primitive.  Being at the end of the array, the new element is a leaf and has no children to worry about, but may violate the heap property by being greater than its parent.  In this case, exchange it with its parent and repeat the test until the parent is greater or there is no parent (we have reached the root).  In pseudocode, this is:

**procedure** siftUp(a, end) **is
     input:** *a is the array, which heap-ordered up to end-1.
            end is the node to sift up.*
     **while** end > 0
         parent := iParent(end)
         **if** a\[parent\] \< a\[end\] **then** *(out of max-heap order)*
             swap(a\[parent\], a\[end\])
             end := parent          *(continue sifting up)*
         **else
             return
    
 procedure** heapify(a, count) **is**
     *(start with a trivial single-element heap)*
     end := 1
     
     **while** end \< count
         *(sift up the node at index end to the proper place such that
          all nodes above the end index are in heap order)*
         siftUp(a, end)
         end := end + 1
     *(after sifting up the last node all nodes are in heap order)*

To understand why this algorithm can take asymptotically more time to build a heap (*O*(*n* log *n*) vs. *O*(*n*) worst case), note that in Floyd's algorithm, almost all the calls to `siftDown` operations apply to very *small* heaps.  Half the heaps are height-1 trivial heaps and can be skipped entirely, half of the remainder are height-2, and so on.  Only two calls are on heaps of size *n*/2, and only one `siftDown` operation is done on the full n-element heap.  The overall average `siftDown` operation takes *O*(1) time.

In contrast, in Williams' algorithm most of the calls to `siftUp` are made on *large* heaps of height *O*(log *n*).  Half of the calls are made with a heap size of *n*/2 or more, three-quarters are made with a heap size of *n*/4 or more, and so on.  Although the *average* number of steps is similar to Floyd's technique,[\[9\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Bojesen00-9)<sup>: 3</sup>  pre-sorted input will cause the worst case: each added node is sifted up to the root, so the average call to `siftUp` will require approximately (log<sub>2</sub>*n* − 1)/2 + (log<sub>2</sub>*n* − 2)/4  + (log<sub>2</sub>*n* − 3)/8 + ⋯ = log<sub>2</sub>*n* − (1 + 1/2 + 1/4 + ⋯) = log<sub>2</sub>*n* − 2 iterations.

Because it is dominated by the second heap-extraction phase, the heapsort algorithm itself has *O*(*n* log *n*) time complexity using either version of heapify.

### Bottom-up heapsort

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=7)\]

Bottom-up heapsort is a variant that reduces the number of comparisons required by a significant factor. While ordinary "top-down" heapsort requires 2*n* log<sub>2</sub> *n* + *O*(*n*) comparisons worst-case and on average,<sup>[\[10\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Wegener-10)</sup> the bottom-up variant requires *n* log<sub>2</sub> *n* + *O*(1) comparisons on average,[\[10\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Wegener-10)<sup>[\[11\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-11)</sup> and 1.5*n* log<sub>2</sub> *n* + *O*(*n*) in the worst case.[\[12\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-fleischer-12)

If comparisons are cheap (e.g. integer keys) then the difference is unimportant,<sup>[\[13\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Melhorn-13)</sup> as top-down heapsort compares values that have already been loaded from memory. If, however, comparisons require a [function call](https://en.wikipedia.org/wiki/Function_call) or other complex logic, then bottom-up heapsort is advantageous.

This is accomplished by using a more elaborate `siftDown` procedure. The change improves the linear-time heap-building phase slightly (from 1.88*n* to 1.52*n* comparisons on average<sup>[\[14\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-McDiarmid-14)</sup>), but is more significant in the second phase. Like top-down heapsort, each iteration of the second phase extracts the top of the heap, `a[0]`, and fills the gap it leaves with `a[end]`, then sifts this latter element down the heap. But this element came from the lowest level of the heap, meaning it is one of the smallest elements in the heap, so the sift-down will likely take many steps to move it back down.<sup>[\[15\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-MacKay05-15)</sup> In top-down heapsort, each step of `siftDown` requires two comparisons, to find the minimum of three elements: the new node and its two children.

Bottom-up heapsort conceptually replaces the root with a value of −∞ and sifts it down using only one comparison per level (since no child can possibly be less than −∞) until the leaves are reached, then replaces the −∞ with the correct value and sifts it *up* (again, using one comparison per level) until the correct position is found.

This places the root in the same location as top-down `siftDown`, but fewer comparisons are required to find that location.  For any single `siftDown` operation, the bottom-up technique is advantageous if the number of downward movements is at least 2⁄3 of the height of the tree (when the number of comparisons is 4⁄3 times the height for either technique), and it turns out that this is more than true on average, even for worst-case inputs.[\[12\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-fleischer-12)

A naïve implementation of this conceptual algorithm would cause some redundant data copying, as the sift-up portion undoes part of the sifting down.  A practical implementation searches downward for a leaf where −∞ *would* be placed, then upward for where the root *should* be placed.  Finally, the upward traversal continues to the root's starting position, performing no more comparisons but exchanging nodes to complete the necessary rearrangement.  This optimized form performs the same number of exchanges as top-down `siftDown`.

Because it goes all the way to the bottom and then comes back up, it is called **heapsort with bounce** by some authors.[\[16\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-16)

**function** leafSearch(a, i, end) **is**
    j ← i
    **while** iRightChild(j) \< end **do**
        *(Determine which of j's two children is the greater)*
        **if** a\[iRightChild(j)\] > a\[iLeftChild(j)\] **then**
            j ← iRightChild(j)
        **else**
            j ← iLeftChild(j)
    *(At the last level, there might be only one child)*
    **if** iLeftChild(j) \< end **then**
        j ← iLeftChild(j)
    **return** j

The return value of the `leafSearch` is used in the modified `siftDown` routine:[\[12\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-fleischer-12)

**procedure** siftDown(a, i, end) **is**
    j ← leafSearch(a, i, end)
    **while** a\[i\] > a\[j\] **do**
        j ← iParent(j)
    **while** j > i **do**
        swap(a\[i\], a\[j\])
        j ← iParent(j)

Bottom-up heapsort was announced as beating quicksort (with median-of-three pivot selection) on arrays of size ≥16000.[\[10\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Wegener-10)

A 2008 re-evaluation of this algorithm showed it to be no faster than top-down heapsort for integer keys, presumably because modern [branch prediction](https://en.wikipedia.org/wiki/Branch_prediction) nullifies the cost of the predictable comparisons that bottom-up heapsort manages to avoid.[\[13\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Melhorn-13)

A further refinement does a [binary search](https://en.wikipedia.org/wiki/Binary_search) in the upward search, and sorts in a worst case of (*n*+1)(log<sub>2</sub>(*n*+1) + log<sub>2</sub> log<sub>2</sub>(*n*+1) + 1.82) + *O*(log<sub>2</sub>*n*) comparisons, approaching [the information-theoretic lower bound](https://en.wikipedia.org/wiki/Comparison_sort#Number_of_comparisons_required_to_sort_a_list) of *n* log<sub>2</sub>*n* − 1.4427*n* comparisons.[\[17\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Carlsson-17)

A variant that uses two extra bits per internal node (*n*−1 bits total for an *n*-element heap) to cache information about which child is greater (two bits are required to store three cases: left, right, and unknown)<sup>[\[14\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-McDiarmid-14)</sup> uses less than *n* log<sub>2</sub>*n* + 1.1*n* compares.[\[18\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-18)

### Other variations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=8)\]

- Ternary heapsort uses a [ternary heap](https://en.wikipedia.org/wiki/Ternary_heap) instead of a binary heap; that is, each element in the heap has three children. It is more complicated to program but does a constant number of times fewer swap and comparison operations. This is because each sift-down step in a ternary heap requires three comparisons and one swap, whereas in a binary heap, two comparisons and one swap are required. Two levels in a ternary heap cover 3<sup>2</sup> = 9 elements, doing more work with six comparisons than three levels in the binary heap, which only cover 2<sup>3</sup> = 8.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> This is primarily of academic interest, or as a student exercise,<sup>[\[19\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-19)</sup> as the additional complexity is not worth the minor savings, and bottom-up heapsort beats both.
- Memory-optimized heapsort<sup>[\[20\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-LaMarca99-20)</sup><sup>: 87</sup>  improves heapsort's [locality of reference](https://en.wikipedia.org/wiki/Locality_of_reference) by increasing the number of children even more. This increases the number of comparisons, but because all children are stored consecutively in memory, reduces the number of [cache lines](https://en.wikipedia.org/wiki/Cache_line) accessed during heap traversal, a net performance improvement.
- The standard implementation of Floyd's heap-construction algorithm causes a large number of [cache misses](https://en.wikipedia.org/wiki/Cache_miss) once the size of the data exceeds that of the [CPU cache](https://en.wikipedia.org/wiki/CPU_cache).<sup>[\[20\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-LaMarca99-20)</sup><sup>: 87</sup>  Better performance on large data sets can be obtained by merging in [depth-first](https://en.wikipedia.org/wiki/Depth-first) order, combining subheaps as soon as possible, rather than combining all subheaps on one level before proceeding to the one above.<sup>[\[9\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Bojesen00-9)</sup><sup>[\[21\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-21)</sup>
- Out-of-place heapsort<sup>[\[22\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-22)</sup><sup>[\[23\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-23)</sup><sup>[\[15\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-MacKay05-15)</sup> improves on bottom-up heapsort by eliminating the worst case, guaranteeing *n* log<sub>2</sub>*n* + *O*(*n*) comparisons. When the maximum is taken, rather than fill the vacated space with an unsorted data value, fill it with a −∞ [sentinel value](https://en.wikipedia.org/wiki/Sentinel_value), which never "bounces" back up. It turns out that this can be used as a primitive in an in-place (and non-recursive) "QuickHeapsort" algorithm.<sup>[\[24\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-24)</sup> First, you perform a quicksort-like partitioning pass, but reversing the order of the partitioned data in the array. Suppose ([without loss of generality](https://en.wikipedia.org/wiki/Without_loss_of_generality)) that the smaller partition is the one greater than the pivot, which should go at the end of the array, but our reversed partitioning step places it at the beginning. Form a heap out of the smaller partition and do out-of-place heapsort on it, exchanging the extracted maxima with values from the end of the array. These are less than the pivot, meaning less than any value in the heap, so serve as −∞ sentinel values. Once the heapsort is complete (and the pivot moved to just before the now-sorted end of the array), the order of the partitions has been reversed, and the larger partition at the beginning of the array may be sorted in the same way. (Because there is no non-[tail recursion](https://en.wikipedia.org/wiki/Tail_recursion), this also eliminates quicksort's *O*(log *n*) stack usage.)
- The [smoothsort](https://en.wikipedia.org/wiki/Smoothsort) algorithm<sup>[\[25\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-25)</sup> is a variation of heapsort developed by [Edsger W. Dijkstra](https://en.wikipedia.org/wiki/Edsger_W._Dijkstra) in 1981. Like heapsort, smoothsort's upper bound is *O*(*n* log *n*). The advantage of smoothsort is that it comes closer to *O*(*n*) time if the [input is already sorted to some degree](https://en.wikipedia.org/wiki/Adaptive_sort), whereas heapsort averages *O*(*n* log *n*) regardless of the initial sorted state. Due to its complexity, smoothsort is rarely used.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- Levcopoulos and Petersson<sup>[\[26\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-26)</sup> describe a variation of heapsort based on a heap of [Cartesian trees](https://en.wikipedia.org/wiki/Cartesian_tree). First, a Cartesian tree is built from the input in *O*(*n*) time, and its root is placed in a 1-element binary heap. Then we repeatedly extract the minimum from the binary heap, output the tree's root element, and add its left and right children (if any) which are themselves Cartesian trees, to the binary heap.<sup>[\[27\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-27)</sup> As they show, if the input is already nearly sorted, the Cartesian trees will be very unbalanced, with few nodes having left and right children, resulting in the binary heap remaining small, and allowing the algorithm to sort more quickly than *O*(*n* log *n*) for inputs that are already nearly sorted.
- Several variants such as [weak heapsort](https://en.wikipedia.org/wiki/Weak_heap#Weak-heap_sort) require *n* log<sub>2</sub> *n*+*O*(n) comparisons in the worst case, close to the theoretical minimum, using one extra bit of state per node. While this extra bit makes the algorithms not truly in-place, if space for it can be found inside the element, these algorithms are simple and efficient,<sup>[\[9\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Bojesen00-9)</sup><sup>: 40</sup>  but still slower than binary heaps if key comparisons are cheap enough (e.g. integer keys) that a constant factor does not matter.<sup>[\[28\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Kat2014-11-14P-28)</sup>
- Katajainen's "ultimate heapsort" requires no extra storage, performs *n* log<sub>2</sub> *n*+*O*(n) comparisons, and a similar number of element moves.<sup>[\[29\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-29)</sup> It is, however, even more complex and not justified unless comparisons are very expensive.

## Comparison with other sorts

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=9)\]

Heapsort primarily competes with [quicksort](https://en.wikipedia.org/wiki/Quicksort), another very efficient general purpose in-place unstable comparison-based sort algorithm.

Heapsort's primary advantages are its simple, non-[recursive](<https://en.wikipedia.org/wiki/Recursion_(computer_science)>) code, minimal auxiliary storage requirement, and reliably good performance: its best and worst cases are within a small constant factor of each other, and of the [theoretical lower bound on comparison sorts](https://en.wikipedia.org/wiki/Comparison_sort#Number_of_comparisons_required_to_sort_a_list). While it cannot do better than *O*(*n* log *n*) for pre-sorted inputs, it does not suffer from quicksort's *O*(*n*<sup>2</sup>) worst case, either.

Real-world quicksort implementations use a variety of [heuristics](https://en.wikipedia.org/wiki/Heuristic) to avoid the worst case, but that makes their implementation far more complex, and implementations such as [introsort](https://en.wikipedia.org/wiki/Introsort) and pattern-defeating quicksort<sup>[\[30\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-30)</sup> use heapsort as a last-resort fallback if they detect degenerate behaviour.  Thus, their worst-case performance is slightly worse than if heapsort had been used from the beginning.

Heapsort's primary disadvantages are its poor [locality of reference](https://en.wikipedia.org/wiki/Locality_of_reference) and its inherently serial nature; the accesses to the implicit tree are widely scattered and mostly random, and there is no straightforward way to convert it to a [parallel algorithm](https://en.wikipedia.org/wiki/Parallel_algorithm).

The worst-case performance guarantees make heapsort popular in [real-time computing](https://en.wikipedia.org/wiki/Real-time_computing), and systems concerned with maliciously chosen inputs<sup>[\[31\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-31)</sup> such as the Linux kernel.<sup>[\[32\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-32)</sup>  The combination of small implementation and dependably ["good enough"](https://en.wikipedia.org/wiki/Principle_of_good_enough) performance make it popular in [embedded systems](https://en.wikipedia.org/wiki/Embedded_system), and generally any application where sorting is not a [performance bottleneck](<https://en.wikipedia.org/wiki/Bottleneck_(software)>).  E.g. heapsort is ideal for sorting a list of [filenames](https://en.wikipedia.org/wiki/Filename) for display, but a [database management system](https://en.wikipedia.org/wiki/Database_management_system) would probably want a more aggressively optimized sorting algorithm.

A well-implemented quicksort is usually 2–3 times faster than heapsort.[\[20\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-LaMarca99-20)<sup>[\[33\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-33)</sup> Although quicksort requires fewer comparisons, this is a minor factor. (Results claiming twice as many comparisons are measuring the top-down version; see [§ Bottom-up heapsort](http://en.wikipedia.org/wiki/Heapsort#Bottom-up_heapsort).) The main advantage of quicksort is its much better locality of reference: partitioning is a linear scan with good spatial locality, and the recursive subdivision has good temporal locality. With additional effort, quicksort can also be implemented in mostly [branch-free code](https://en.wikipedia.org/wiki/Branch-free_code),[\[34\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-34)<sup>[\[35\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-35)</sup> and multiple CPUs can be used to sort subpartitions in parallel. Thus, quicksort is preferred when the additional performance justifies the implementation effort.

The other major *O*(*n* log *n*) sorting algorithm is [merge sort](https://en.wikipedia.org/wiki/Merge_sort), but that rarely competes directly with heapsort because it is not in-place. Merge sort's requirement for Ω(*n*) extra space (roughly half the size of the input) is usually prohibitive except in the situations where merge sort has a clear advantage:

- When a [stable sort](https://en.wikipedia.org/wiki/Stable_sort) is required
- When taking advantage of (partially) pre-sorted input
- Sorting [linked lists](https://en.wikipedia.org/wiki/Linked_list) (in which case merge sort requires minimal extra space)
- Parallel sorting; merge sort parallelizes even better than quicksort and can easily achieve close to [linear speedup](https://en.wikipedia.org/wiki/Linear_speedup)
- [External sorting](https://en.wikipedia.org/wiki/External_sorting); merge sort has excellent locality of reference

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=10)\]

The examples sort the values { 6, 5, 3, 1, 8, 7, 2, 4 } in increasing order using both heap-construction algorithms.  The elements being compared are shown in a **bold** font.  There are typically two when sifting up, and three when sifting down, although there may be fewer when the top or bottom of the tree is reached.

### Heap construction (Williams' algorithm)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=11)\]

| Heap | Unsorted | Swap elements | 
|---|---|---|
| 6 | 5, 3, 1, 8, 7, 2, 4 |  | 
| **6**, **5** | 3, 1, 8, 7, 2, 4 |  | 
| **6**, 5, **3** | 1, 8, 7, 2, 4 |  | 
| 6, **5**, 3, **1** | 8, 7, 2, 4 |  | 
| 6, **5**, 3, 1, **8** | 7, 2, 4 | 5 ↔ 8 | 
| **6**, **8**, 3, 1, 5 | 7, 2, 4 | 6 ↔ 8 | 
| **8**, 6, 3, 1, 5 | 7, 2, 4 |  | 
| 8, 6, **3**, 1, 5, **7** | 2, 4 | 3 ↔ 7 | 
| **8**, 6, **7**, 1, 5, 3 | 2, 4 |  | 
| 8, 6, **7**, 1, 5, 3, **2** | 4 |  | 
| 8, 6, 7, **1**, 5, 3, 2, **4** |  | 1 ↔ 4 | 
| 8, **6**, 7, **4**, 5, 3, 2, 1 |  |  | 

### Heap construction (Floyd's algorithm)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=12)\]

| Unsorted | Heap | Swap elements | 
|---|---|---|
| 6, 5, 3, 1 | 8, 7, 2, 4 |  | 
| 6, 5, 3 | **1**, 8, 7, 2, **4** | 1 ↔ 4 | 
| 6, 5, 3 | 4, 8, 7, 2, **1** |  | 
| 6, 5 | **3**, 4, 8, **7**, **2**, 1 | 3 ↔ 7 | 
| 6, 5 | 7, 4, 8, **3**, 2, 1 |  | 
| 6 | **5**, 7, **4**, **8**, 3, 2, 1 | 5 ↔ 8 | 
| 6 | 8, 7, 4, **5**, 3, 2, 1 |  | 
|  | **6**, **8**, **7**, 4, 5, 3, 2, 1 | 6 ↔ 8 | 
|  | 8, **6**, 7, **4**, **5**, 3, 2, 1 |  | 

### Heap extraction

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=13)\]

| Heap | Sorted array | Swap elements | Details | 
|---|---|---|---|
| **8**, 6, 7, 4, 5, 3, 2, **1** |  | 8 ↔ 1 | Add 8 to the sorted array by swapping it with 1 | 
| **1**, **6**, **7**, 4, 5, 3, 2 | 8 | 1 ↔ 7 | Swap 1 and 7 as they are not in order in the heap | 
| 7, 6, **1**, 4, 5, **3**, **2** | 8 | 1 ↔ 3 | Swap 1 and 3 as they are not in order in the heap | 
| 7, 6, 3, 4, 5, **1**, 2 | 8 |  | 1 has no children; siftDown complete | 
| **7**, 6, 3, 4, 5, 1, **2** | 8 | 7 ↔ 2 | Add 7 to the sorted array by swapping it with 2 | 
| **2**, **6**, **3**, 4, 5, 1 | 7, 8 | 2 ↔ 6 | Swap 2 and 6 as they are not in order in the heap | 
| 6, **2**, 3, **4**, **5**, 1 | 7, 8 | 2 ↔ 5 | Swap 2 and 5 as they are not in order in the heap | 
| 6, 5, 3, 4, **2**, 1 | 7, 8 |  | 2 has no children; siftDown complete | 
| **6**, 5, 3, 4, 2, **1** | 7, 8 | 6 ↔ 1 | Add 6 to the sorted array by swapping it with 1 | 
| **1**, **5**, **3**, 4, 2 | 6, 7, 8 | 1 ↔ 5 | Swap 1 and 5 as they are not in order in the heap | 
| 5, **1**, 3, **4**, **2** | 6, 7, 8 | 1 ↔ 4 | Swap 1 and 4 as they are not in order in the heap | 
| 5, 4, 3, **1**, 2 | 6, 7, 8 |  | 1 has no children; siftDown complete | 
| **5**, 4, 3, 1, **2** | 6, 7, 8 | 5 ↔ 2 | Add 5 to the sorted array by swapping it with 2 | 
| **2**, **4**, **3**, 1 | 5, 6, 7, 8 | 2 ↔ 4 | Swap 2 and 4 as they are not in order in the heap | 
| 4, **2**, 3, **1** | 5, 6, 7, 8 |  | 2 is greater than 1; siftDown complete | 
| **4**, 2, 3, **1** | 5, 6, 7, 8 | 4 ↔ 1 | Add 4 to the sorted array by swapping it with 1 | 
| **1**, **2**, **3** | 4, 5, 6, 7, 8 | 1 ↔ 3 | Swap 1 and 3 as they are not in order in the heap | 
| 3, 2, **1** | 4, 5, 6, 7, 8 |  | 1 has no children; siftDown complete | 
| **3**, 2, **1** | 4, 5, 6, 7, 8 | 1 ↔ 3 | Add 3 to the sorted array by swapping it with 1 | 
| **1**, **2** | 3, 4, 5, 6, 7, 8 | 1 ↔ 2 | Swap 1 and 2 as they are not in order in the heap | 
| 2, **1** | 3, 4, 5, 6, 7, 8 |  | 1 has no children; siftDown complete | 
| **2**, **1** | 3, 4, 5, 6, 7, 8 | 2 ↔ 1 | Add 2 to the sorted array by swapping it with 1 | 
| 1 | 2, 3, 4, 5, 6, 7, 8 |  | Add 1 to the sorted array | 
|  | 1, 2, 3, 4, 5, 6, 7, 8 |  | Completed | 

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=14)\]

1. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-1) Bollobás, B.; Fenner, T. I.; Frieze, A. M. (1996). ["On the Best Case of Heapsort"](https://www.math.cmu.edu/~af1p/Texfiles/Best.pdf) (PDF). *Journal of Algorithms*. **20** (11): 205–217. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1006/jagm.1996.0011](https://doi.org/10.1006%2Fjagm.1996.0011).
2. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-2) [Sedgewick, Robert](<https://en.wikipedia.org/wiki/Robert_Sedgewick_(computer_scientist)>); Schaffer, Russel W. (October 1990). [*The Best Case of Heapsort*](https://www.cs.princeton.edu/research/techreps/TR-293-90) (Technical report). Princeton University. TR-293-90.
3. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-3) Cormen, Thomas H.; Leiserson, Charles Eric; Rivest, Ronald L.; Stein, Clifford (2022). *Introduction to algorithms* (4th ed.). Cambridge, Massachusetts: The MIT Press. p. 170. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-262-04630-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-262-04630-5).
4. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-4) [Williams 1964](http://en.wikipedia.org/wiki/Heapsort#CITEREFWilliams1964)
5. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-brass_5-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-brass_5-1) Brass, Peter (2008). *Advanced Data Structures*. Cambridge University Press. p. 209. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-88037-4](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-88037-4).
6. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-6) Suchenek, Marek A. (2012). "Elementary Yet Precise Worst-Case Analysis of Floyd's Heap-Construction Program". *[Fundamenta Informaticae](https://en.wikipedia.org/wiki/Fundamenta_Informaticae)*. **120** (1): 75–92. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.3233/FI-2012-751](https://doi.org/10.3233%2FFI-2012-751).
7. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-7) Suchenek, Marek A. (7 April 2015). "A Complete Worst-Case Analysis of Heapsort with Experimental Verification of Its Results, A manuscript". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1504.01459](https://arxiv.org/abs/1504.01459) \[[cs.DS](https://arxiv.org/archive/cs.DS)\].
8. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-8) [Knuth 1997](http://en.wikipedia.org/wiki/Heapsort#CITEREFKnuth1997)
9. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Bojesen00_9-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Bojesen00_9-1) [3](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Bojesen00_9-2) Bojesen, Jesper; Katajainen, Jyrki; Spork, Maz (2000). ["Performance Engineering Case Study: Heap Construction"](http://hjemmesider.diku.dk/~jyrki/Paper/katajain.ps) (PostScript). *ACM Journal of Experimental Algorithmics*. **5** (15): 15–es. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/351827.384257](https://doi.org/10.1145%2F351827.384257). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [30995934](https://api.semanticscholar.org/CorpusID:30995934). [Alternate PDF source](https://www.semanticscholar.org/paper/Performance-Engineering-Case-Study-Heap-Bojesen-Katajainen/6f4ada5912c1da64e16453d67ec99c970173fb5b).
10. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Wegener_10-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Wegener_10-1) [3](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Wegener_10-2) [Wegener, Ingo](https://en.wikipedia.org/wiki/Ingo_Wegener) (13 September 1993). ["Bottom-Up Heapsort, a new variant of Heapsort beating, on an average, Quicksort (if n is not very small)"](https://core.ac.uk/download/pdf/82350265.pdf) (PDF). *Theoretical Computer Science*. **118** (1): 81–98. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0304-3975(93)90364-y](https://doi.org/10.1016%2F0304-3975%2893%2990364-y). Although this is a reprint of work first published in 1990 (at the Mathematical Foundations of Computer Science conference), the technique was published by Carlsson in 1987.<sup>[\[17\]](http://en.wikipedia.org/wiki/Heapsort#cite_note-Carlsson-17)</sup>
11. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-11) [Knuth, Donald E.](https://en.wikipedia.org/wiki/Donald_Knuth) (1973). *Sorting and Searching*. [The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming). Vol. 3 (1st ed.). Reading, MA: Addison-Wesley Professional. Ex. 18, p. 158, § 5.2.3. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-03803-X](https://en.wikipedia.org/wiki/Special:BookSources/0-201-03803-X).
12. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-fleischer_12-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-fleischer_12-1) [3](http://en.wikipedia.org/wiki/Heapsort#cite_ref-fleischer_12-2) Fleischer, Rudolf (February 1994). ["A tight lower bound for the worst case of Bottom-Up-Heapsort"](https://web.archive.org/web/20180614144211/http://staff.gutech.edu.om/~rudolf/Paper/buh_algorithmica94.pdf) (PDF). *Algorithmica*. **11** (2): 104–115. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bf01182770](https://doi.org/10.1007%2Fbf01182770). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[11858/00-001M-0000-0014-7B02-C](https://hdl.handle.net/11858%2F00-001M-0000-0014-7B02-C). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [21075180](https://api.semanticscholar.org/CorpusID:21075180). Archived from [the original](http://staff.gutech.edu.om/~rudolf/Paper/buh_algorithmica94.pdf) (PDF) on 14 June 2018. Retrieved 14 June 2018. Also available as Fleischer, Rudolf (April 1991). [*A tight lower bound for the worst case of Bottom-Up-Heapsort*](http://pubman.mpdl.mpg.de/pubman/item/escidoc:1834997:3/component/escidoc:2463941/MPI-I-94-104.pdf) (PDF) (Technical report). [MPI-INF](https://en.wikipedia.org/wiki/Max_Planck_Institute_for_Informatics). MPI-I-91-104.
13. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Melhorn_13-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Melhorn_13-1) [Mehlhorn, Kurt](https://en.wikipedia.org/wiki/Kurt_Mehlhorn); [Sanders, Peter](<https://en.wikipedia.org/wiki/Peter_Sanders_(computer_scientist)>) (2008). ["Priority Queues"](http://people.mpi-inf.mpg.de/~mehlhorn/ftp/Toolbox/PriorityQueues.pdf#page=16) (PDF). [*Algorithms and Data Structures: The Basic Toolbox*](http://people.mpi-inf.mpg.de/~mehlhorn/Toolbox.html). Springer. p. 142. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-77977-3](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-77977-3).
14. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-McDiarmid_14-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-McDiarmid_14-1) McDiarmid, C. J. H.; Reed, B. A. (September 1989). ["Building heaps fast"](https://cgm.cs.mcgill.ca/~breed/2016COMP610/BUILDINGHEAPSFAST.pdf) (PDF). *Journal of Algorithms*. **10** (3): 352–365. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0196-6774(89)90033-3](https://doi.org/10.1016%2F0196-6774%2889%2990033-3).
15. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-MacKay05_15-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-MacKay05_15-1) [MacKay, David J. C.](https://en.wikipedia.org/wiki/David_J._C._MacKay) (December 2005). ["Heapsort, Quicksort, and Entropy"](https://inference.org.uk/mackay/sorting/sorting.html). Retrieved 12 February 2021.
16. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-16) [Moret, Bernard](https://en.wikipedia.org/wiki/Bernard_Moret); Shapiro, Henry D. (1991). "8.6 Heapsort". *Algorithms from P to NP Volume 1: Design and Efficiency*. Benjamin/Cummings. p. 528. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8053-8008-6](https://en.wikipedia.org/wiki/Special:BookSources/0-8053-8008-6). For lack of a better name we call this enhanced program 'heapsort with bounce.'
17. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Carlsson_17-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Carlsson_17-1) Carlsson, Scante (March 1987). ["A variant of heapsort with almost optimal number of comparisons"](https://web.archive.org/web/20161227055904/https://pdfs.semanticscholar.org/caec/6682ffd13c6367a8c51b566e2420246faca2.pdf) (PDF). *Information Processing Letters*. **24** (4): 247–250. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0020-0190(87)90142-6](https://doi.org/10.1016%2F0020-0190%2887%2990142-6). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [28135103](https://api.semanticscholar.org/CorpusID:28135103). Archived from [the original](https://pdfs.semanticscholar.org/caec/6682ffd13c6367a8c51b566e2420246faca2.pdf) (PDF) on 27 December 2016.
18. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-18) [Wegener, Ingo](https://en.wikipedia.org/wiki/Ingo_Wegener) (March 1992). ["The worst-case complexity of McDiarmid and Reed's variant of Bottom-Up Heapsort is less than *n* log *n* + 1.1*n*"](https://doi.org/10.1016%2F0890-5401%2892%2990005-Z). *Information and Computation*. **97** (1): 86–96. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0890-5401(92)90005-Z](https://doi.org/10.1016%2F0890-5401%2892%2990005-Z).
19. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-19) Tenenbaum, Aaron M.; Augenstein, Moshe J. (1981). "Chapter 8: Sorting". *Data Structures Using Pascal*. Prentice-Hall. p. 405. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-196501-8](https://en.wikipedia.org/wiki/Special:BookSources/0-13-196501-8). Write a sorting routine similar to the heapsort except that it uses a ternary heap.
20. [1](http://en.wikipedia.org/wiki/Heapsort#cite_ref-LaMarca99_20-0) [2](http://en.wikipedia.org/wiki/Heapsort#cite_ref-LaMarca99_20-1) [3](http://en.wikipedia.org/wiki/Heapsort#cite_ref-LaMarca99_20-2) LaMarca, Anthony; [Ladner, Richard E.](https://en.wikipedia.org/wiki/Richard_E._Ladner) (April 1999). ["The Influence of Caches on the Performance of Sorting"](https://www.cs.auckland.ac.nz/~mcw/Teaching/refs/sorting/ladner-lamarca-cach-sorting.pdf) (PDF). *Journal of Algorithms*. **31** (1): 66–104. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1006/jagm.1998.0985](https://doi.org/10.1006%2Fjagm.1998.0985). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [206567217](https://api.semanticscholar.org/CorpusID:206567217). See particularly figure 9c on p. 98.
21. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-21) Chen, Jingsen; Edelkamp, Stefan; Elmasry, Amr; Katajainen, Jyrki (27–31 August 2012). ["In-place Heap Construction with Optimized Comparisons, Moves, and Cache Misses"](https://web.archive.org/web/20161229031307/https://pdfs.semanticscholar.org/9cc6/36d7998d58b3937ba0098e971710ff039612.pdf) ( (PDF)). *Mathematical Foundations of Computer Science 2012*. 37th international conference on Mathematical Foundations of Computer Science. Lecture Notes in Computer Science. Vol. 7464. pp. 259–270. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-642-32589-2\_25](https://doi.org/10.1007%2F978-3-642-32589-2_25). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-642-32588-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-642-32588-5). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1462216](https://api.semanticscholar.org/CorpusID:1462216). Archived from [the original](https://pdfs.semanticscholar.org/9cc6/36d7998d58b3937ba0098e971710ff039612.pdf) on 29 December 2016. See particularly Fig. 3.
22. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-22) Cantone, Domenico; Concotti, Gianluca (1–3 March 2000). [*QuickHeapsort, an efficient mix of classical sorting algorithms*](https://archive.org/details/springer_10.1007-3-540-46521-9). 4th Italian Conference on Algorithms and Complexity. Lecture Notes in Computer Science. Vol. 1767. Rome. pp. 150–162. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-67159-5](https://en.wikipedia.org/wiki/Special:BookSources/3-540-67159-5).
23. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-23) Cantone, Domenico; Concotti, Gianluca (August 2002). ["QuickHeapsort, an efficient mix of classical sorting algorithms"](https://core.ac.uk/download/pdf/81957449.pdf) (PDF). *Theoretical Computer Science*. **285** (1): 25–42. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0304-3975(01)00288-2](https://doi.org/10.1016%2FS0304-3975%2801%2900288-2). [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [1016.68042](https://zbmath.org/?format=complete&q=an:1016.68042).
24. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-24) Diekert, Volker; Weiß, Armin (August 2016). "QuickHeapsort: Modifications and improved analysis". *Theory of Computing Systems*. **59** (2): 209–230. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1209.4214](https://arxiv.org/abs/1209.4214). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00224-015-9656-y](https://doi.org/10.1007%2Fs00224-015-9656-y). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [792585](https://api.semanticscholar.org/CorpusID:792585).
25. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-25) [Dijkstra, Edsger W.](https://en.wikipedia.org/wiki/Edsger_W._Dijkstra) [*Smoothsort – an alternative to sorting in situ (EWD-796a)*](http://www.cs.utexas.edu/users/EWD/ewd07xx/EWD796a.PDF) (PDF). E.W. Dijkstra Archive. Center for American History, [University of Texas at Austin](https://en.wikipedia.org/wiki/University_of_Texas_at_Austin). ([transcription](http://www.cs.utexas.edu/users/EWD/transcriptions/EWD07xx/EWD796a.html))
26. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-26) Levcopoulos, Christos; Petersson, Ola (1989). "Heapsort—Adapted for Presorted Files". *WADS '89: Proceedings of the Workshop on Algorithms and Data Structures*. Lecture Notes in Computer Science. Vol. 382. London, UK: Springer-Verlag. pp. 499–509. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/3-540-51542-9\_41](https://doi.org/10.1007%2F3-540-51542-9_41). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-51542-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-51542-5). [Heapsort—Adapted for presorted files (Q56049336)](https://www.wikidata.org/wiki/Special:EntityPage/Q56049336).
27. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-27) Schwartz, Keith (27 December 2010). ["CartesianTreeSort.hh"](http://www.keithschwarz.com/interesting/code/?dir=cartesian-tree-sort). *Archive of Interesting Code*. Retrieved 5 March 2019.
28. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-Kat2014-11-14P_28-0) Katajainen, Jyrki (23 September 2013). [*Seeking for the best priority queue: Lessons learnt*](http://hjemmesider.diku.dk/~jyrki/Myris/Kat2013-09-23P.html). Algorithm Engineering (Seminar 13391). Dagstuhl. pp. 19–20, 24.
29. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-29) Katajainen, Jyrki (2–3 February 1998). [*The Ultimate Heapsort*](http://hjemmesider.diku.dk/~jyrki/Myris/Kat1998C.html). Computing: the 4th Australasian Theory Symposium. *Australian Computer Science Communications*. Vol. 20, no. 3. Perth. pp. 87–96.
30. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-30) Peters, Orson R. L. (9 June 2021). "Pattern-defeating Quicksort". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2106.05123](https://arxiv.org/abs/2106.05123) \[[cs.DS](https://arxiv.org/archive/cs.DS)\].
Peters, Orson R. L.["pdqsort"](https://github.com/orlp/pdqsort). *Github*. Retrieved 2 October 2023.
31. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-31) Morris, John (1998). ["Comparing Quick and Heap Sorts"](https://www.cs.auckland.ac.nz/software/AlgAnim/qsort3.html). *Data Structures and Algorithms* (Lecture notes). University of Western Australia. Retrieved 12 February 2021.
32. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-32) [https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/lib/sort.c#n205](https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/lib/sort.c#n205) Linux kernel source
33. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-33) [Maus, Arne](https://no.wikipedia.org/wiki/Arne%20Maus) \[in Norwegian\] (14 May 2014). ["Sorting by generating the sorting permutation, and the effect of caching on sorting"](https://www.researchgate.net/publication/228620592). See Fig. 1 on p. 6.
34. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-34) Edelkamp, Stefan; [Weiß, Armin](https://en.wikipedia.org/wiki/Armin_Weiss) (30 January 2019). ["BlockQuicksort: Avoiding Branch Mispredictions in Quicksort"](https://drops.dagstuhl.de/storage/00lipics/lipics-vol057-esa2016/LIPIcs.ESA.2016.38/LIPIcs.ESA.2016.38.pdf) (PDF). *Journal of Experimental Algorithmics*. **24** 1.4. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1604.06697](https://arxiv.org/abs/1604.06697). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/3274660](https://doi.org/10.1145%2F3274660).
35. [↑](http://en.wikipedia.org/wiki/Heapsort#cite_ref-35) Aumüller, Martin; Hass, Nikolaj (7–8 January 2019). *Simple and Fast BlockQuicksort using Lomuto's Partitioning Scheme*. Twenty-First Workshop on Algorithm Engineering and Experiments (ALENEX). San Diego. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1810.12047](https://arxiv.org/abs/1810.12047). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9781611975499.2](https://doi.org/10.1137%2F1.9781611975499.2).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=15)\]

- [Williams, J. W. J.](https://en.wikipedia.org/wiki/J._W._J._Williams) (1964). "Algorithm 232 – Heapsort". *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **7** (6): 347–348. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/512274.512284](https://doi.org/10.1145%2F512274.512284).
- [Floyd, Robert W.](https://en.wikipedia.org/wiki/Robert_W._Floyd) (1964). ["Algorithm 245 – Treesort 3"](https://doi.org/10.1145%2F355588.365103). *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **7** (12): 701. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/355588.365103](https://doi.org/10.1145%2F355588.365103). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [52864987](https://api.semanticscholar.org/CorpusID:52864987).
- [Carlsson, Svante](https://sv.wikipedia.org/wiki/Svante%20Carlsson) \[in Swedish\] (1987). "Average-case results on heapsort". *[BIT Numerical Mathematics](https://en.wikipedia.org/wiki/BIT_Numerical_Mathematics)*. **27** (1): 2–17. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bf01937350](https://doi.org/10.1007%2Fbf01937350). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [31450060](https://api.semanticscholar.org/CorpusID:31450060).
- [Knuth, Donald](https://en.wikipedia.org/wiki/Donald_Knuth) (1997). "§5.2.3, Sorting by Selection". *[The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming)*. Vol. 3: Sorting and Searching (3rd ed.). Addison-Wesley. pp. 144–155. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-201-89685-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-201-89685-5).
- [Cormen, Thomas H.](https://en.wikipedia.org/wiki/Thomas_H._Cormen); [Leiserson, Charles E.](https://en.wikipedia.org/wiki/Charles_E._Leiserson); [Rivest, Ronald L.](https://en.wikipedia.org/wiki/Ron_Rivest); [Stein, Clifford](https://en.wikipedia.org/wiki/Clifford_Stein) (2001). *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)* (2nd ed.). MIT Press and McGraw-Hill. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03293-7](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03293-7). Chapters 6 and 7 Respectively: Heapsort and Priority Queues
- [A PDF of Dijkstra's original paper on Smoothsort](http://www.cs.utexas.edu/users/EWD/ewd07xx/EWD796a.PDF)
- [Heaps and Heapsort Tutorial](http://cis.stvincent.edu/html/tutorials/swd/heaps/heaps.html) by David Carlson, St. Vincent College

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Heapsort&action=edit&section=16)\]

*[Algorithm implementation](https://en.wikibooks.org/wiki/Algorithm%20implementation)*has a page on the topic of:

***[Heapsort](https://en.wikibooks.org/wiki/Algorithm%20implementation/Sorting/Heapsort)***

- [Animated Sorting Algorithms: Heap Sort](https://web.archive.org/web/20150306071556/http://www.sorting-algorithms.com/heap-sort) at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) (archived 6 March 2015) – graphical demonstration
- [Courseware on Heapsort from Univ. Oldenburg](https://web.archive.org/web/20130326084250/http://olli.informatik.uni-oldenburg.de/heapsort_SALA/english/start.html) – With text, animations and interactive exercises
- [NIST's Dictionary of Algorithms and Data Structures: Heapsort](https://xlinux.nist.gov/dads/HTML/heapSort.html)
- [Heapsort implemented in 12 languages](http://www.codecodex.com/wiki/Heapsort) [Archived](https://web.archive.org/web/20101228072445/http://www.codecodex.com/wiki/Heapsort) 28 December 2010 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [Sorting revisited](http://www.azillionmonkeys.com/qed/sort.html) by Paul Hsieh
- [A PowerPoint presentation demonstrating how Heap sort works](http://employees.oneonta.edu/zhangs/powerPointPlatform/index.php) that is for educators.
- [Open Data Structures – Section 11.1.3 – Heap-Sort](http://opendatastructures.org/versions/edition-0.1e/ods-java/11_1_Comparison_Based_Sorti.html#SECTION001413000000000000000), [Pat Morin](https://en.wikipedia.org/wiki/Pat_Morin)
- [Heap Sort Algorithm Implementation in C](https://www.sanfoundry.com/c-program-heap-sort-algorithm/)
- [Heap Sort Algorithm Implementation in Python](https://github.com/Ronlin1/heap-sort-)
- [Heap Sort Algorithm Implementation in JavaScript](https://www.oodlestechnologies.com/blogs/heap-sort-implementation-using-javascript/)
