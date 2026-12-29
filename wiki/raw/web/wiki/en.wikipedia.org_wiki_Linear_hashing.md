---
source_url: https://en.wikipedia.org/wiki/Linear_hashing
ingested: 2026-12-28
kind: web-capture
title: "Linear hashing"
sha256: f07ab23b02e0a588c9fe23e2079a67d58970b8619d6d42c13a2ee2facbb7cc66
---
# Linear hashing

**Linear hashing** (**LH**) is a dynamic [data structure](https://en.wikipedia.org/wiki/Data_structure) which implements a [hash table](https://en.wikipedia.org/wiki/Hash_table) and grows or shrinks one bucket at a time. It was invented by Witold Litwin in 1980.[\[1\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-WL80-1)<sup>[\[2\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-Ellis-2)</sup>  It has been analyzed by Baeza-Yates and Soza-Pollman.<sup>[\[3\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-BS-3)</sup> It is the first in a number of schemes known as dynamic hashing[\[3\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-BS-3)<sup>[\[4\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-RD-4)</sup> such as Larson's Linear Hashing with Partial Extensions,<sup>[\[5\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-AL-5)</sup> Linear Hashing with Priority Splitting,<sup>[\[6\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-ruchte-6)</sup> Linear Hashing with Partial Expansions and Priority Splitting,<sup>[\[7\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-7)</sup> or Recursive Linear Hashing.[\[8\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-RS-8)

The file structure of a dynamic hashing data structure adapts itself to changes in the size of the file, so expensive periodic file reorganization is avoided.<sup>[\[4\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-RD-4)</sup> A Linear Hashing file expands by splitting a predetermined bucket into two and shrinks by merging two predetermined buckets into one. The trigger for a reconstruction depends on the flavor of the scheme; it could be an overflow at a bucket or [load factor](<https://en.wikipedia.org/wiki/Load_factor_(computer_science)>) (i.e., the number of records divided by the number of buckets) moving outside of a predetermined range.<sup>[\[1\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-WL80-1)</sup> In Linear Hashing there are two types of buckets, those that are to be split and those already split. While extendible hashing splits only overflowing buckets, [spiral hashing](https://en.wikipedia.org/wiki/Spiral_Hashing) (a.k.a. spiral storage) distributes records unevenly over the buckets such that buckets with high costs of insertion, deletion, or retrieval are earliest in line for a split.[\[5\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-AL-5)

Linear Hashing has also been made into a scalable distributed data structure, **LH\***. In LH\*, each bucket resides at a different server.<sup>[\[9\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-WL93-9)</sup> LH\* itself has been expanded to provide data availability in the presence of failed buckets.<sup>[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)</sup> Key based operations (inserts, deletes, updates, reads) in LH and LH\* take maximum constant time independent of the number of buckets and hence of records.[\[1\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-WL80-1)[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

## Algorithm details

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=1)\]

Records in LH or LH\* consists of a key and a content, the latter basically all the other attributes of the record.[\[1\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-WL80-1)<sup>[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)</sup>  They are stored in buckets. For example, in Ellis' implementation, a bucket is a [linked list](https://en.wikipedia.org/wiki/Linked_list) of records.<sup>[\[2\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-Ellis-2)</sup> The file allows the key based CRUD operations create or insert, read, update, and delete as well as a scan operations that scans all records, for example to do a database select operation on a non-key attribute.<sup>[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)</sup> Records are stored in buckets whose numbering starts with 0.[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

The key distinction from schemes such as Fagin's extendible hashing is that as the file expands due to insertions, only one bucket is split at a time, and the order in which buckets are split is already predetermined.[\[11\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-Fagin-11)

### Hash functions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=2)\]

The hash function  returns the 0-based index of the bucket that contains the record with key . When a bucket which uses the hash function  is split into two new buckets, the hash function  is replaced with  for both of those new buckets. At any time, at most two hash functions  and  are used; such that  corresponds to the current **level**. The family of hash functions  is also referred to as the dynamic [hash function](https://en.wikipedia.org/wiki/Hash_function).

Typically, the value of in corresponds to the number of rightmost binary digits of the key that are used to segregate the buckets. This dynamic hash function can be expressed arithmetically as . Note that when the total number of buckets is equal to one, .

Complete the calculations below to determine the correct hashing function for the given hashing key .[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

```
# l represents the current level
# s represents the split pointer index
a = h_l(c)
if (a < s): a = h_{l+1}(c)
```
### Split control

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=3)\]

Linear hashing algorithms may use only controlled splits or both controlled and uncontrolled splits.

**Controlled splitting** occurs if a split is performed whenever the [load factor](<https://en.wikipedia.org/wiki/Load_factor_(computer_science)>), which is monitored by the file, exceeds a predetermined threshold.<sup>[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)</sup> If the hash index uses controlled splitting, the buckets are allowed to overflow by using linked overflow blocks. When the *load factor* surpasses a set threshold, the *split pointer's* designated bucket is split. Instead of using the load factor, this threshold can also be expressed as an occupancy percentage, in which case, the maximum number of records in the hash index equals (occupancy percentage)\*(max records per non-overflowed bucket)\*(number of buckets).[\[12\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-:0-12)

An **uncontrolled split** occurs when a split is performed whenever a bucket overflows, in which case that bucket would be split into two separate buckets.

**File contraction** occurs in some LH algorithm implementations if a controlled split causes the load factor to sink below a threshold. In this case, a merge operation would be triggered which would undo the last split, and reset the file state.[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

### Split pointer

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=4)\]

The index of the next bucket to be split is part of the file state and called the **split pointer** . The split pointer corresponds to the first bucket that uses the hash function  instead of .[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

For example, if numerical records are inserted into the hash index according to their farthest right binary digits, the bucket corresponding with the appended bucket will be split. Thus, if we have the buckets labelled as 000, 001, 10, 11, 100, 101, we would split the bucket 10 because we are appending and creating the next sequential bucket 110. This would give us the buckets 000, 001, 010, 11, 100, 101, 110.[\[12\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-:0-12)

When a bucket is split, split pointer and possibly the level are updated according to the following, such that the level is 0 when the linear hashing index only has 1 bucket.[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)

```
# l represents the current level
# s represents the split pointer index
s = s + 1
if (s >= 2^l): 
    l = l + 1
    s = 0
```
### LH\*

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=5)\]

The main contribution of LH\* is to allow a client of an LH\* file to find the bucket where
the record resides even if the client does not know the file state. Clients in fact store
their version of the file state, which is initially just the knowledge of the first bucket, namely Bucket 0. Based on their file state, a client calculates the address of a
key and sends a request to that bucket. At the bucket, the request is checked and if
the record is not at the bucket, it is forwarded.  In a reasonably stable system, that is, 
if there is only one split or merge going on while the request is processed, it can
be shown that there are at most two forwards. After a forward, the final bucket sends an 
Image Adjustment Message to the client whose state is now closer to the state of the distributed file.<sup>[\[10\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-LMS-10)</sup>  While forwards are reasonably rare for active clients, 
their number can be even further reduced by additional information exchange between 
servers and clients [\[13\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-CS-13)

## Other properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=6)\]

### File state calculation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=7)\]

The file state consists of split pointer  and level . If the original file started with  buckets, then the number of buckets  and the file state are related via
[\[13\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-CS-13)

.

## Adoption in language systems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=8)\]

Griswold and Townsend <sup>[\[14\]](https://en.wikipedia.org/wiki/Linear_hashing#cite_note-14)</sup> discussed the adoption of linear hashing in the [Icon language](https://en.wikipedia.org/wiki/Icon_language). They discussed the implementation alternatives of [dynamic array](https://en.wikipedia.org/wiki/Dynamic_array) algorithm used in linear hashing, and presented performance comparisons using a list of Icon benchmark applications.

## Adoption in database systems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=9)\]

Linear hashing is used in the [Berkeley database system (BDB)](https://en.wikipedia.org/wiki/Berkeley_DB), which in turn is used by many software systems, using a C implementation derived from the [CACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM) article and first published on the Usenet in 1988 by Esmond Pitt.

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=10)\]

1. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-WL80_1-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-WL80_1-1) [3](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-WL80_1-2) [4](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-WL80_1-3) Litwin, Witold (1980), ["Linear hashing: A new tool for file and table addressing"](https://www.cs.cmu.edu/afs/cs.cmu.edu/user/christos/www/courses/826-resources/PAPERS+BOOK/linear-hashing.PDF) (PDF), *Proc. 6th Conference on Very Large Databases*: 212–223
2. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-Ellis_2-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-Ellis_2-1) Ellis, Carla Schlatter (June 1987), "Concurrency in Linear Hashing", *ACM Transactions on Database Systems*, **12** (2): 195–217, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/22952.22954](https://doi.org/10.1145%2F22952.22954), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14260177](https://api.semanticscholar.org/CorpusID:14260177)
3. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-BS_3-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-BS_3-1) Baeza-Yates, Ricardo; Soza-Pollman, Hector (1998), ["Analysis of Linear Hashing Revised"](https://web.archive.org/web/20190307204217/http://pdfs.semanticscholar.org/e6cd/667fef7cd377ed8d417cc648d3d578675ad5.pdf) (PDF), *Nordic Journal of Computing*: 70–85, [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7497598](https://api.semanticscholar.org/CorpusID:7497598), archived from [the original](http://pdfs.semanticscholar.org/e6cd/667fef7cd377ed8d417cc648d3d578675ad5.pdf) (PDF) on 2019-03-07
4. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-RD_4-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-RD_4-1) Enbody, Richard; Du, HC (June 1988), "Dynamic hashing schemes", *ACM Computing Surveys*, **20** (2): 85–113, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/46157.330532](https://doi.org/10.1145%2F46157.330532), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1437123](https://api.semanticscholar.org/CorpusID:1437123)
5. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-AL_5-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-AL_5-1) Larson, Per-Åke (April 1988), "Dynamic Hash Tables", *Communications of the ACM*, **31** (4): 446–457, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/42404.42410](https://doi.org/10.1145%2F42404.42410), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [207548097](https://api.semanticscholar.org/CorpusID:207548097)
6. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-ruchte_6-0) Ruchte, Willard; Tharp, Alan (Feb 1987), "Linear hashing with Priority Splitting: A method for improving the retrieval performance of linear hashing", *IEEE Third International Conference on Data Engineering*: 2–9
7. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-7) Manolopoulos, Yannis; Lorentzos, N. (1994), "Performance of linear hashing schemes for primary key retrieval", *Information Systems*, **19** (5): 433–446, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0306-4379(94)90005-1](https://doi.org/10.1016%2F0306-4379%2894%2990005-1)
8. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-RS_8-0) Ramamohanarao, K.; Sacks-Davis, R. (Sep 1984), "Recursive linear hashing", *ACM Transactions on Database Systems*, **9** (3): 369–391, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1270.1285](https://doi.org/10.1145%2F1270.1285), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [18577730](https://api.semanticscholar.org/CorpusID:18577730)
9. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-WL93_9-0) Litwin, Witold; Neimat, Marie-Anne; Schneider, Donavan A. (1993), "LH: Linear Hashing for distributed files", *ACM SIGMOD Record*, **22** (2): 327–336, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/170036.170084](https://doi.org/10.1145%2F170036.170084), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [259938726](https://api.semanticscholar.org/CorpusID:259938726)
10. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-1) [3](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-2) [4](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-3) [5](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-4) [6](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-5) [7](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-6) [8](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-7) [9](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-8) [10](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-9) [11](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-LMS_10-10) Litwin, Witold; Moussa, Rim; Schwarz, Thomas (Sep 2005), ["LH\*RS - a highly-available scalable distributed data structure"](https://basepub.dauphine.fr/handle/123456789/15124), *ACM Transactions on Database Systems*, **30** (3): 769–811, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1093382.1093386](https://doi.org/10.1145%2F1093382.1093386), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1802386](https://api.semanticscholar.org/CorpusID:1802386)
11. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-Fagin_11-0) Fagin, Ronald; Nievergelt, Jurg; Pippenger, Nicholas; Strong, Raymond (Sep 1979), ["Extendible Hashing - A Fast Access Method for Dynamic Files"](http://dl.acm.org/citation.cfm?doid=320083.320092), *ACM Transactions on Database Systems*, **4** (2): 315–344, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/320083.320092](https://doi.org/10.1145%2F320083.320092), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [2723596](https://api.semanticscholar.org/CorpusID:2723596)
12. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-:0_12-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-:0_12-1) Silberschatz, Abraham; Korth, Henry F.; Sudarshan, S. (2020). *Database system concepts* (Seventh ed.). New York, NY: McGraw-Hill Education. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-260-08450-4](https://en.wikipedia.org/wiki/Special:BookSources/978-1-260-08450-4).
13. [1](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-CS_13-0) [2](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-CS_13-1) Chabkinian, Juan; Schwarz, Thomas (2016), "Fast LH\*", *International Journal of Parallel Programming*, **44** (4): 709–734, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s10766-015-0371-8](https://doi.org/10.1007%2Fs10766-015-0371-8), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7448240](https://api.semanticscholar.org/CorpusID:7448240)
14. [↑](https://en.wikipedia.org/wiki/Linear_hashing#cite_ref-14) [Griswold, William G.](https://en.wikipedia.org/wiki/Bill_Griswold); Townsend, Gregg M. (April 1993), ["The Design and Implementation of Dynamic Hashing for Sets and Tables in Icon"](http://citeseer.ist.psu.edu/griswold93design.html), *Software: Practice and Experience*, **23** (4): 351–367, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/spe.4380230402](https://doi.org/10.1002%2Fspe.4380230402), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [11595927](https://api.semanticscholar.org/CorpusID:11595927)`{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
:  CS1 maint: miscellaneous url ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_miscellaneous_url))

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=11)\]

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Linear_hashing&action=edit&section=12)\]
