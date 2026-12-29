---
source_url: http://en.wikipedia.org/wiki/Kolmogorov_complexity
ingested: 2026-12-28
kind: web-capture
title: "Kolmogorov complexity"
sha256: 56109a7adbf0c6eae6338093bce59cd024f6aa9a2b9f952f4928e5ee87f1d340
---
# Kolmogorov complexity

In [algorithmic information theory](https://en.wikipedia.org/wiki/Algorithmic_information_theory) (a subfield of [computer science](https://en.wikipedia.org/wiki/Computer_science) and [mathematics](https://en.wikipedia.org/wiki/Mathematics)), the **Kolmogorov complexity** of an object, such as a piece of text, is the length of a shortest [computer program](https://en.wikipedia.org/wiki/Computer_program) (in a predetermined [programming language](https://en.wikipedia.org/wiki/Programming_language)) that produces the object as output. It is a measure of the [computational](https://en.wikipedia.org/wiki/Computation) resources needed to specify the object, and is also known as **algorithmic complexity**, **Solomonoff–Kolmogorov–Chaitin complexity**, **program-size complexity**, **descriptive complexity**, or **algorithmic entropy**. It is named after [Andrey Kolmogorov](https://en.wikipedia.org/wiki/Andrey_Kolmogorov), who first published on the subject in 1963[\[1\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-Kolmogorov1963-1)<sup>[\[note 1\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-2)</sup> and is a generalization of classical information theory.

The notion of Kolmogorov complexity can be used to state and [prove impossibility](https://en.wikipedia.org/wiki/Proof_of_impossibility) results akin to [Cantor's diagonal argument](https://en.wikipedia.org/wiki/Cantor's_diagonal_argument), [Gödel's incompleteness theorem](https://en.wikipedia.org/wiki/Gödel's_incompleteness_theorem), and [Turing's halting problem](https://en.wikipedia.org/wiki/Halting_problem).
In particular, no program *P* computing a [lower bound](https://en.wikipedia.org/wiki/Lower_bound) for each text's Kolmogorov complexity can return a value essentially larger than *P*'s own length (see section [§ Chaitin's incompleteness theorem](http://en.wikipedia.org/wiki/Kolmogorov_complexity#Chaitin's_incompleteness_theorem)); hence no single program can compute the exact Kolmogorov complexity for infinitely many texts.

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=1)\]

### Intuition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=2)\]

Consider the following two [strings](<https://en.wikipedia.org/wiki/String_(computer_science)>) of 32 lowercase letters and digits:

`abababababababababababababababab`, and`4c1j5b2p0cv4w1x8rx2y39umgw5q85s7`
The first string has a short English-language description, namely "write ab 16 times", which consists of **17** characters. The second one has no obvious simple description (using the same character set) other than writing down the string itself, i.e., "write 4c1j5b2p0cv4w1x8rx2y39umgw5q85s7" which has **38** characters. Hence the operation of writing the first string can be said to have "less complexity" than writing the second.

More formally, the [complexity](https://en.wikipedia.org/wiki/Complexity) of a string is the length of the shortest possible description of the string in some fixed [universal](https://en.wikipedia.org/wiki/Turing_complete) description language (the sensitivity of complexity relative to the choice of description language is discussed below). It can be shown that the Kolmogorov complexity of any string cannot be more than a few bytes larger than the length of the string itself. Strings like the *abab* example above, whose Kolmogorov complexity is small relative to the string's size, are not considered to be complex.

The Kolmogorov complexity can be defined for any mathematical object, but for simplicity the scope of this article is restricted to strings. We must first specify a description language for strings.  Such a description language can be based on any computer programming language, such as [Lisp](<https://en.wikipedia.org/wiki/Lisp_(programming_language)>), [Pascal](<https://en.wikipedia.org/wiki/Pascal_(programming_language)>), or [Java](<https://en.wikipedia.org/wiki/Java_(programming_language)>).  If **P** is a program which outputs a string *x*, then **P** is a description of *x*. The length of the description is just the length of **P** as a character string, multiplied by the number of bits in a character (e.g., 7 for [ASCII](https://en.wikipedia.org/wiki/ASCII)).

We could, alternatively, choose an encoding for [Turing machines](https://en.wikipedia.org/wiki/Turing_machine), where an *encoding* is a function which associates to each Turing Machine **M** a bitstring \<**M**>. If **M** is a Turing Machine which, on input *w*, outputs string *x*, then the concatenated string \<**M**> *w* is a description of *x*. For theoretical analysis, this approach is more suited for constructing detailed formal proofs and is generally preferred in the research literature. In this article, an informal approach is discussed.

Any string *s* has at least one description. For example, the second string above is output by the [pseudo-code](https://en.wikipedia.org/wiki/Pseudo-code):

```
def generate_string2():
    return "4c1j5b2p0cv4w1x8rx2y39umgw5q85s7"
```
whereas the first string is output by the (much shorter) pseudo-code:

```
def generate_string1():
    return "ab" × 16
```
If a description *d*(*s*) of a string *s* is of minimal length (i.e., using the fewest bits), it is called a **minimal description** of *s*, and the length of *d*(*s*) (i.e. the number of bits in the minimal description) is the **Kolmogorov complexity** of *s*, written *K*(*s*). Symbolically,

*K*(

*s*) = |

*d*(

*s*)|.

The length of the shortest description will depend on the choice of description language; but the effect of changing languages is bounded (a result called the *invariance theorem*, see [below](http://en.wikipedia.org/wiki/Kolmogorov_complexity#invariance_theorem)).

### Plain Kolmogorov complexity *C*

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=3)\]

There are two definitions of Kolmogorov complexity: *plain* and *prefix-free*. The plain complexity is the minimal description length of any program, and denoted  while the prefix-free complexity is the minimal description length of any program encoded in a [prefix-free code](https://en.wikipedia.org/wiki/Prefix_code), and denoted . The plain complexity is more intuitive, but the prefix-free complexity is easier to study.

By default, all equations hold only up to an additive constant. For example, really means that , that is, .

Let be a computable function mapping finite binary strings to binary strings. It is a universal function if, and only if, for any computable , we can encode the function in a "program" , such that . We can think of as a program interpreter, which takes in an initial segment describing the program, followed by data that the program should process.

One problem with plain complexity is that , because intuitively speaking, there is no general way to tell where to divide an output string just by looking at the concatenated string. We can divide it by specifying the length of  or , but that would take  extra symbols. Indeed, for any  there exists  such that .[\[2\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-3)

Typically, inequalities with plain complexity have a term like on one side, whereas the same inequalities with prefix-free complexity have only .

The main problem with plain complexity is that there is something extra sneaked into a program. A program not only represents for something with its code, but also represents its own length. In particular, a program  may represent a binary number up to , simply by its own length. Stated in another way, it is as if we are using a termination symbol to denote where a word ends, and so we are not using 2 symbols, but 3. To fix this defect, we introduce the prefix-free Kolmogorov complexity.[\[3\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-4)

### Prefix-free Kolmogorov complexity *K*

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=4)\]

A **prefix-free universal Turing machine** is a universal partial computable function  whose domain is a prefix-free set of binary strings. 
Equivalently, no valid program for  is a prefix of any other, the domain satisfies the [prefix property](https://en.wikipedia.org/wiki/Prefix_code). For instance, if every valid program for a universal Turing machine  ended with a termination string that could not appear elsewhere in the program,  would be prefix-free.

The prefix-free Kolmogorov complexity of a string is defined by the length of the shortest self-delimiting program that causes to output .

Different choices of prefix-free universal machines change  by at most an additive constant.[\[4\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-hutter-5)

## Invariance theorem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=5)\]

### Informal treatment

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=6)\]

There are some description languages which are optimal, in the following sense: given any description of an object in a description language, said description may be used in the optimal description language with a constant overhead. The constant depends only on the languages involved, not on the description of the object, nor the object being described.

Here is an example of an optimal description language. A description will have two parts:

- The first part describes another description language.
- The second part is a description of the object in that language.

In more technical terms, the first part of a description is a computer program (specifically: a compiler for the object's language, written in the description language), with the second part being the input to that computer program which produces the object as output.

**The invariance theorem follows:** Given any description language *L*, the optimal description language is at least as efficient as *L*, with some constant overhead.

**Proof:** Any description *D* in *L* can be converted into a description in the optimal language by first describing *L* as a computer program *P* (part 1), and then using the original description *D* as input to that program (part 2). The
total length of this new description *D′* is (approximately):

*D′*| = |

*P*| + |

*D*|

The length of *P* is a constant that doesn't depend on *D*. So, there is at most a constant overhead, regardless of the object described. Therefore, the optimal language is universal [up to](https://en.wikipedia.org/wiki/Up_to) this additive constant.

### A more formal treatment

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=7)\]

**Theorem**: If *K*<sub>1</sub> and *K*<sub>2</sub> are the complexity functions relative to [Turing complete](https://en.wikipedia.org/wiki/Turing_complete) description languages *L*<sub>1</sub> and *L*<sub>2</sub>, then there is a constant *c* – which depends only on the languages *L*<sub>1</sub> and *L*<sub>2</sub> chosen – such that

**Proof**: By symmetry, it suffices to prove that there is some constant *c* such that for all strings *s*

Now, suppose there is a program in the language *L*<sub>1</sub> which acts as an [interpreter](<https://en.wikipedia.org/wiki/Interpreter_(computing)>) for *L*<sub>2</sub>:

```
def interpret_language(p: str)
```
where *p* is a program in *L*<sub>2</sub>. The interpreter is characterized by the following property:

`interpret_language` on input *p*returns the result of running

*p*.

Thus, if **P** is a program in *L*<sub>2</sub> which is a minimal description of *s*, then `interpret_language`(**P**) returns the string *s*. The length of this description of *s* is the sum of

1. The length of the program `interpret_language`, which we can take to be the constant *c*.
2. The length of **P** which by definition is *K*<sub>2</sub>(*s*).

This proves the desired upper bound.

## History and context

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=8)\]

[Algorithmic information theory](https://en.wikipedia.org/wiki/Algorithmic_information_theory) is the area of computer science that studies Kolmogorov complexity and other complexity measures on strings (or other [data structures](https://en.wikipedia.org/wiki/Data_structure)).

The concept and theory of Kolmogorov Complexity is based on a crucial theorem first discovered by [Ray Solomonoff](https://en.wikipedia.org/wiki/Ray_Solomonoff), who published it in 1960, describing it in "A Preliminary Report on a General Theory of Inductive Inference"<sup>[\[5\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-6)</sup> as part of his invention of [algorithmic probability](https://en.wikipedia.org/wiki/Algorithmic_probability). He gave a more complete description in his 1964 publications, "A Formal Theory of Inductive Inference," Part 1 and Part 2 in *Information and Control*.[\[6\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-7)[\[7\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-8)

Andrey Kolmogorov later [independently published](https://en.wikipedia.org/wiki/Multiple_discovery) this theorem in *Problems Inform. Transmission* in 1965.[\[8\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-9)[Gregory Chaitin](https://en.wikipedia.org/wiki/Gregory_Chaitin) also presents this theorem in the *[Journal of the ACM](https://en.wikipedia.org/wiki/Journal_of_the_ACM)* – Chaitin's paper was submitted October 1966 and revised in December 1968, and cites both Solomonoff's and Kolmogorov's papers.[\[9\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-10)

The theorem says that, among algorithms that decode strings from their descriptions (codes), there exists an optimal one. This algorithm, for all strings, allows codes as short as allowed by any other algorithm up to an additive constant that depends on the algorithms, but not on the strings themselves. Solomonoff used this algorithm and the code lengths it allows to define a "universal probability" of a string on which inductive inference of the subsequent digits of the string can be based. Kolmogorov used this theorem to define several functions of strings, including complexity, randomness, and information.

When Kolmogorov became aware of Solomonoff's work, he acknowledged Solomonoff's priority.<sup>[\[10\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-11)</sup> For several years, Solomonoff's work was better known in the Soviet Union than in the West. The general consensus in the scientific community, however, was to associate this type of complexity with Kolmogorov, who was concerned with randomness of a sequence, while Algorithmic Probability became associated with Solomonoff, who focused on prediction using his invention of the universal prior probability distribution. The broader area encompassing descriptional complexity and probability is often called Kolmogorov complexity. The computer scientist [Ming Li](https://en.wikipedia.org/wiki/Ming_Li) considers this an example of the [Matthew effect](<https://en.wikipedia.org/wiki/Matthew_effect_(sociology)>): "...to everyone who has, more will be given..."[\[11\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-12)

There are several other variants of Kolmogorov complexity or algorithmic information. The most widely used one is based on [self-delimiting programs](https://en.wikipedia.org/wiki/Self-delimiting_program?action=edit&redlink=1), and is mainly due to [Leonid Levin](https://en.wikipedia.org/wiki/Leonid_Levin) (1974).

An axiomatic approach to Kolmogorov complexity based on [Blum axioms](https://en.wikipedia.org/wiki/Blum_axioms) (Blum 1967) was introduced by Mark Burgin in the paper presented for publication by Andrey Kolmogorov.[\[12\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-Burgin1982-13)

## Basic results

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=9)\]

We write to be , where means some fixed way to code for a tuple of strings x and y.

### Inequalities

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=10)\]

We omit additive factors of . This section is based on.[\[4\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-hutter-5)

**Theorem.**

**Proof.** Take any program for the universal Turing machine used to define plain complexity, and convert it to a prefix-free program by first coding the length of the program in binary, then convert the length to prefix-free coding. For example, suppose the program has length 9, then we can convert it as follows:where we double each digit, then add a termination code. The prefix-free universal Turing machine can then read in any program for the other machine as follows:The first part programs the machine to simulate the other machine, and is a constant overhead . The second part has length . The third part has length .

**Theorem**: There exists  such that . More succinctly, . Similarly, , and .<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup>

**Proof.** For the plain complexity, just write a program that simply copies the input to the output. For the prefix-free complexity, we need to first describe the length of the string, before writing out the string itself.

**Theorem. (extra information bounds, subadditivity)**

Note that there is no way to compare and or or or . There are strings such that the whole string is easy to describe, but its substrings are very hard to describe.

**Theorem. (symmetry of information)** .

**Proof.** One side is simple. For the other side with , we need to use a counting argument (page 38 <sup>[\[13\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-14)</sup>).

**Theorem. (information non-increase)** For any computable function , we have .

**Proof.** Program the Turing machine to read two subsequent programs, one describing the function and one describing the string. Then run both programs on the work tape to produce , and write it out.

### Uncomputability of Kolmogorov complexity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=11)\]

#### A naive attempt at a program to compute *K*

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=12)\]

At first glance it might seem trivial to write a program which can compute *K*(*s*) for any *s*, such as the following:

```
def kolmogorov_complexity(s: str):
    for i = 1 to infinity:
        for each string p of length exactly i
            if is_valid_program(p) and evaluate(p) == s
                return i
```
This program iterates through all possible programs (by iterating through all possible strings and only considering those which are valid programs), starting with the shortest. Each program is executed to find the result produced by that program, comparing it to the input *s*. If the result matches then the length of the program is returned.

However this will not work because some of the programs *p* tested will not terminate, e.g. if they contain infinite loops. There is no way to avoid all of these programs by testing them in some way before executing them due to the non-computability of the [halting problem](https://en.wikipedia.org/wiki/Halting_problem).

What is more, no program at all can compute the function *K*, be it ever so sophisticated. This is proven in the following.

#### Formal proof of uncomputability of *K*

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=13)\]

**Theorem**: There exist strings of arbitrarily large Kolmogorov complexity. Formally: for each natural number *n*, there is a string *s* with *K*(*s*) ≥ *n*.[\[note 2\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-15)

**Proof:** Otherwise all of the infinitely many possible finite strings could be generated by the finitely many<sup>[\[note 3\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-16)</sup> programs with a complexity below *n* bits.

**Theorem**:  *K* is not a [computable function](https://en.wikipedia.org/wiki/Computable_function). In other words, there is no program which takes any string *s* as input and produces the integer *K*(*s*) as output.

The following [**proof** by contradiction](https://en.wikipedia.org/wiki/Proof_by_contradiction) uses a simple [Pascal](<https://en.wikipedia.org/wiki/Pascal_(programming_language)>)-like language to denote programs; for sake of proof simplicity assume its description (i.e. an [interpreter](<https://en.wikipedia.org/wiki/Interpreter_(computing)>)) to have a length of 1400000 bits.
Assume for contradiction there is a program

```
def kolmogorov_complexity(s: str)
```
which takes as input a string *s* and returns *K*(*s*). All programs are of finite length so, for sake of proof simplicity, assume it to be 7000000000 bits.
Now, consider the following program of length 1288 bits:

```
def generate_complex_string(): str
    for i = 1 to infinity:
        for each string s of length exactly i
            if kolmogorov_complexity(s) >= 8000000000
                return s
```
Using `kolmogorov_complexity` as a subroutine, the program tries every string, starting with the shortest, until it returns a string with Kolmogorov complexity at least 8000000000 bits,<sup>[\[note 4\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-17)</sup> i.e. a string that cannot be produced by any program shorter than 8000000000 bits. However, the overall length of the above program that produced *s* is only 7001401288 bits,<sup>[\[note 5\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-18)</sup> which is a contradiction. (If the code of `KolmogorovComplexity` is shorter, the contradiction remains. If it is longer, the constant used in `GenerateComplexString` can always be changed appropriately.)[\[note 6\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-19)

The above proof uses a contradiction similar to that of the [Berry paradox](https://en.wikipedia.org/wiki/Berry_paradox): "<sub>1</sub>The <sub>2</sub>smallest <sub>3</sub>positive <sub>4</sub>integer <sub>5</sub>that <sub>6</sub>cannot <sub>7</sub>be <sub>8</sub>defined <sub>9</sub>in <sub>10</sub>fewer <sub>11</sub>than <sub>12</sub>twenty <sub>13</sub>English <sub>14</sub>words". It is also possible to show the non-computability of *K* by reduction from the non-computability of the halting problem *H*, since *K* and *H* are [Turing-equivalent](https://en.wikipedia.org/wiki/Turing_degree#Turing_equivalence).[\[14\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-20)

There is a corollary, humorously called the "[full employment theorem](https://en.wikipedia.org/wiki/Full_employment_theorem)" in the programming language community, stating that there is no perfect size-optimizing compiler.

### Chain rule for Kolmogorov complexity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=14)\]

The chain rule<sup>[\[15\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-21)</sup> for Kolmogorov complexity states that there exists a constant *c* such that for all *X* and *Y*:

It states that the shortest program that reproduces *X* and *Y* is [no more](https://en.wikipedia.org/wiki/Big-O_notation) than a logarithmic term larger than a program to reproduce *X* and a program to reproduce *Y* given *X*. Using this statement, one can define [an analogue of mutual information for Kolmogorov complexity](https://en.wikipedia.org/wiki/Mutual_information#Absolute_mutual_information).

## Compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=15)\]

It is straightforward to compute upper bounds for *K*(*s*) – simply [compress](https://en.wikipedia.org/wiki/Data_compression) the string *s* with some method, implement the corresponding decompressor in the chosen language, concatenate the decompressor to the compressed string, and measure the length of the resulting string – concretely, the size of a [self-extracting archive](https://en.wikipedia.org/wiki/Self-extracting_archive) in the given language.

A string *s* is compressible by a number *c* if it has a description whose length does not exceed |*s*| − *c* bits. This is equivalent to saying that *K*(*s*) ≤ |*s*| − *c*.  Otherwise, *s* is incompressible by *c*. A string incompressible by 1 is said to be simply *incompressible* – by the [pigeonhole principle](https://en.wikipedia.org/wiki/Pigeonhole_principle), which applies because every compressed string maps to only one uncompressed string, [incompressible strings](https://en.wikipedia.org/wiki/Incompressible_string) must exist, since there are 2<sup>*n*</sup> bit strings of length *n*, but only 2<sup>*n*</sup> − 1 shorter strings, that is, strings of length less than *n*, (i.e. with length 0, 1, ..., *n* − 1).[\[note 7\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-22)

For the same reason, most strings are complex in the sense that they cannot be significantly compressed – their *K*(*s*) is not much smaller than |*s*|, the length of *s* in bits. To make this precise, fix a value of *n*. There are 2<sup>*n*</sup> bitstrings of length *n*. The [uniform](<https://en.wikipedia.org/wiki/Uniform_distribution_(discrete)>) [probability](https://en.wikipedia.org/wiki/Probability) distribution on the space of these bitstrings assigns exactly equal weight 2<sup>−*n*</sup> to each string of length *n*.

**Theorem**: With the uniform probability distribution on the space of bitstrings of length *n*, the probability that a string is incompressible by *c* is at least 1 − 2<sup>−*c*+1</sup> + 2<sup>−*n*</sup>.

To prove the theorem, note that the number of descriptions of length not exceeding *n* − *c* is given by the geometric series:

<sup>2</sup>+ ... + 2

<sup>*n* − *c*</sup>= 2

<sup>*n*−*c*+1</sup>− 1.

There remain at least

<sup>*n*</sup>− 2

<sup>*n*−*c*+1</sup>+ 1

bitstrings of length *n* that are incompressible by *c*.  To determine the probability, divide by 2<sup>*n*</sup>.

## Chaitin's incompleteness theorem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=16)\]

By the above theorem ([§ Compression](http://en.wikipedia.org/wiki/Kolmogorov_complexity#Compression)), most strings are complex in the sense that they cannot be described in any significantly "compressed" way. However, it turns out that the fact that a specific string is complex cannot be formally proven, if the complexity of the string is above a certain threshold. The precise formalization is as follows. First, fix a particular [axiomatic system](https://en.wikipedia.org/wiki/Axiomatic_system) **S** for the [natural numbers](https://en.wikipedia.org/wiki/Natural_number). The axiomatic system has to be powerful enough so that, to certain assertions  **A** about complexity of strings, one can associate a formula **F**<sub>**A**</sub> in **S**. This association must have the following property:

If **F**<sub>**A**</sub> is provable from the axioms of **S**, then the corresponding assertion **A** must be true. This "formalization" can be achieved based on a [Gödel numbering](https://en.wikipedia.org/wiki/Gödel_numbering).

**Theorem**: There exists a constant *L* (which only depends on **S** and on the choice of description language) such that there does not exist a string *s* for which the statement

**S**)

can be proven within **S**.[\[16\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-23)[\[17\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-24)

**Proof Idea**: The proof of this result is modeled on a self-referential construction used in [Berry's paradox](https://en.wikipedia.org/wiki/Berry's_paradox). We initially obtain a program which enumerates the proofs within **S** and we specify a procedure *P* which takes as an input an integer *L* and prints the strings *x* which are within proofs within **S** of the statement *K*(*x*) ≥ *L*. By then setting *L* to greater than the length of this procedure *P*, we have that the required length of a program to print *x* as stated in *K*(*x*) ≥ *L* as being at least *L* is then less than the amount *L* since the string *x* was printed by the procedure *P*. This is a contradiction. So it is not possible for the proof system **S** to prove *K*(*x*) ≥ *L* for *L* arbitrarily large, in particular, for *L* larger than the length of the procedure *P*, (which is finite).

**Proof**:

We can find an effective enumeration of all the formal proofs in **S** by some procedure

```
def nth_proof(n: int)
```
which takes as input *n* and outputs some proof. This function enumerates all proofs. Some of these are proofs for formulas we do not care about here, since every possible proof in the language of **S** is produced for some *n*. Some of these are complexity formulas of the form *K*(*s*) ≥ *n* where *s* and *n* are constants in the language of **S**. There is a procedure

```
def nth_proof_proves_complexity_formula(n: int): bool
```
which determines whether the *n*th proof actually proves a complexity formula *K*(*s*) ≥ *L*. The strings *s*, and the integer *L* in turn, are computable by procedure:

```
def string_nth_proof(n: int)
```
```
def complexity_lower_bound_nth_proof(n: int): int
```
Consider the following procedure:

```
def generate_provably_complex_string(n: int):
    for i = 1 to infinity:
        if nth_proof_proves_complexity_formula(i) and complexity_lower_bound_nth_proof(i) ≥ n
            return string_nth_proof(i)
```
Given an , this procedure tries every proof until it finds a string and a proof in the formal system **S** of the formula  for some ; if no such proof exists, it loops forever.

Finally, consider the program consisting of all these procedure definitions, and a main call:

```
generate_provably_complex_string(n₀)
```
where the constant will be determined later on. The overall program length can be expressed as , where is some constant and represents the length of the integer value , under the reasonable assumption that it is encoded in binary digits. We will choose to be greater than the program length, that is, such that . This is clearly true for sufficiently large, because the left hand side grows linearly in whilst the right hand side grows logarithmically in up to the fixed constant .

Then no proof of the form "" with  can be obtained in **S**, as can be seen by an [indirect argument](https://en.wikipedia.org/wiki/Indirect_argument):
If `complexity_lower_bound_nth_proof(i)` could return a value , then the loop inside `generate_provably_complex_string` would eventually terminate, and that procedure would return a string *s* such that

| ≥ |  | by construction of `generate_provably_complex_string` | 
| > |  | by the choice of | 
| ≥ |  | since was described by the program with that length | 

This is a contradiction, [Q.E.D.](https://en.wikipedia.org/wiki/Q.E.D.)

As a consequence, the above program, with the chosen value of , must loop forever.

Similar ideas are used to prove the properties of [Chaitin's constant](https://en.wikipedia.org/wiki/Chaitin's_constant).

## Minimum message length

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=17)\]

The minimum message length principle of statistical and inductive inference and machine learning was developed by [C.S. Wallace](<https://en.wikipedia.org/wiki/Chris_Wallace_(computer_scientist)>) and D.M. Boulton in 1968. MML is [Bayesian](https://en.wikipedia.org/wiki/Bayesian_probability) (i.e. it incorporates prior beliefs) and information-theoretic. It has the desirable properties of statistical invariance (i.e. the inference transforms with a re-parametrisation, such as from polar coordinates to Cartesian coordinates), statistical consistency (i.e. even for very hard problems, MML will converge to any underlying model) and efficiency (i.e. the MML model will converge to any true underlying model about as quickly as is possible). C.S. Wallace and D.L. Dowe (1999) showed a formal connection between MML and algorithmic information theory (or Kolmogorov complexity).[\[18\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-25)

## Kolmogorov randomness

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=18)\]

*Kolmogorov randomness* defines a string (usually of [bits](https://en.wikipedia.org/wiki/Bit)) as being [random](https://en.wikipedia.org/wiki/Randomness) if the shortest [computer program](https://en.wikipedia.org/wiki/Computer_program) that can produce that string is about as long as the string itself.  To make this precise, a string  of length  is called *Kolmogorov random* if
 where  is the prefix-free Kolmogorov complexity defined above.
A random string in this sense is *incompressible* in that it is impossible to "compress" the string into a program that is shorter than the string itself. There is at least one Kolmogorov random string of each length.[\[19\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-26)

This definition can be extended to define a notion of randomness for *infinite* sequences from a finite alphabet. These [algorithmically random sequences](https://en.wikipedia.org/wiki/Algorithmically_random_sequence) can be defined in three equivalent ways. One way uses an effective analogue of [measure theory](https://en.wikipedia.org/wiki/Measure_theory); another uses effective [martingales](<https://en.wikipedia.org/wiki/Martingale_(probability_theory)>).  The third way defines an infinite sequence to be random if the prefix-free Kolmogorov complexity of its initial segments grows quickly enough — there must be a constant *c* such that the complexity of an initial segment of length *n* is always at least *n*−*c*.[\[20\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-27)

## Relation to entropy

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=19)\]

For dynamical systems, entropy rate and algorithmic complexity of the trajectories are related by a theorem of Brudno, that the equality  holds for almost all .[\[21\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-28)

It can be shown<sup>[\[22\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-29)</sup> that for the output of [Markov information sources](https://en.wikipedia.org/wiki/Markov_information_source), Kolmogorov complexity is related to the [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of the information source. More precisely, the Kolmogorov complexity of the output of a Markov information source, normalized by the length of the output, converges almost surely (as the length of the output goes to infinity) to the [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of the source.

**Theorem.** (Theorem 14.2.5 <sup>[\[23\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-:1-30)</sup>) The conditional Kolmogorov complexity of a binary string  satisfieswhere  is the [binary entropy function](https://en.wikipedia.org/wiki/Binary_entropy_function) (not to be confused with the entropy rate).

## Halting problem

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=20)\]

The Kolmogorov complexity function is equivalent to deciding the halting problem.

If we have a halting oracle, then the Kolmogorov complexity of a string can be computed by simply trying every halting program, in lexicographic order, until one of them outputs the string.

The other direction is much more involved.[\[24\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-31)<sup>[\[25\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-32)</sup> It shows that given a Kolmogorov complexity function, we can construct a function , such that  for all large , where  is the [Busy Beaver](https://en.wikipedia.org/wiki/Busy_beaver) shift function (also denoted as ). By modifying the function at lower values of  we get an upper bound on , which solves the halting problem.

Consider this program , which takes input as , and uses .

- List all strings of length .
- For each such string , enumerate all (prefix-free) programs of length until one of them does output . Record its runtime .
- Output the largest .

We prove by contradiction that for all large .

Let be a Busy Beaver of length . Consider this (prefix-free) program, which takes no input:

- Run the program , and record its runtime length .
- Generate all programs with length . Run every one of them for up to steps. Note the outputs of those that have halted.
- Output the string with the lowest lexicographic order that has not been output by any of those.

Let the string output by the program be .

The program has length , where  comes from the length of the Busy Beaver ,  comes from using the (prefix-free) [Elias delta code](https://en.wikipedia.org/wiki/Elias_delta_code) for the number , and  comes from the rest of the program. Therefore,for all big . Further, since there are only so many possible programs with length , we have  by [pigeonhole principle](https://en.wikipedia.org/wiki/Pigeonhole_principle).
By assumption, , so every string of length  has a minimal program with runtime . Thus, the string  has a minimal program with runtime . Further, that program has length . This contradicts how  was constructed.

## Universal probability

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=21)\]

Fix a universal Turing machine , the same one used to define the (prefix-free) Kolmogorov complexity. Define the (prefix-free) universal probability of a string to beIn other words, it is the probability that, given a uniformly random binary stream as input, the universal Turing machine would halt after reading a certain prefix of the stream, and output .

Note. does not mean that the input stream is , but that the universal Turing machine would halt at some point after reading the initial segment , without reading any further input, and that, when it halts, it has written to the output tape.

**Theorem.** (Theorem 14.11.1<sup>[\[23\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-:1-30)</sup>)

## Implications in biology

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=22)\]

Kolmogorov complexity has been used in the context of biology to argue that the symmetries and modular arrangements observed in multiple species emerge from the tendency of evolution to prefer minimal Kolmogorov complexity.<sup>[\[26\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-33)</sup> Considering the genome as a program that must solve a task or implement a series of functions, shorter programs would be preferred on the basis that they are easier to find by the mechanisms of evolution.<sup>[\[27\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-34)</sup> An example of this approach is the eight-fold symmetry of the compass circuit that is found across insect species, which correspond to the circuit that is both functional and requires the minimum Kolmogorov complexity to be generated from self-replicating units.[\[28\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-35)

## Conditional versions

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=23)\]

The conditional Kolmogorov complexity of two strings  is, roughly speaking, defined as the Kolmogorov complexity of *x* given *y* as an auxiliary input to the procedure.[\[29\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-Rissanen2007-36)<sup>[\[30\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-37)</sup> So while the (unconditional) Kolmogorov complexity  of a sequence  is the length of the shortest binary program that outputs  on a universal computer and can be thought of as the minimal amount of information necessary to produce , the conditional Kolmogorov complexity  is defined as the length of the shortest binary program that computes  when  is given as input, using a universal computer.[\[31\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-38)

There is also a length-conditional complexity , which is the complexity of *x* given the length of *x* as known/input.[\[32\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-39)[\[33\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-40)

Conditional complexity is also used to define the algorithmic mutual information between two strings, a measure of how much of the information in one string overlaps with the other. The algorithmic mutual information between *x* and *y* is I(*x*:*y*) = K(*y*) − K(*y*∣*x*), the number of bits saved in describing *y* when *x* is already known.<sup>[\[34\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-41)</sup> Two strings are considered algorithmically independent when this quantity is close to zero, meaning that knowing one string does not make the other easier to describe.

## Time-bounded complexity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=24)\]

Time-bounded Kolmogorov complexity is a modified version of Kolmogorov complexity where the space of programs to be searched for a solution is confined to only programs that can run within some pre-defined number of steps.<sup>[\[35\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-42)</sup> It is hypothesised that the possibility of the existence of an efficient algorithm for determining approximate time-bounded Kolmogorov complexity is related to the question of whether true [one-way functions](https://en.wikipedia.org/wiki/One-way_function) exist.[\[36\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-43)[\[37\]](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_note-44)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=25)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=26)\]

1. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-2) This is an English reprint of Kolmogorov's original 1963 Russian article "О таблицах случайных чисел".
2. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-15) However, an *s* with *K*(*s*) = *n* need not exist for every *n*. For example, if *n* is not a multiple of 7, no [ASCII](https://en.wikipedia.org/wiki/ASCII) program can have a length of exactly *n* bits.
3. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-16) There are 1 + 2 + 2<sup>2</sup> + 2<sup>3</sup> + ... + 2<sup>*n*</sup> = 2<sup>*n*+1</sup> − 1 different program texts of length up to *n* bits; cf. [geometric series](https://en.wikipedia.org/wiki/Geometric_series). If program lengths are to be multiples of 7 bits, even fewer program texts exist.
4. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-17) By the previous theorem, such a string exists, hence the `for` loop will eventually terminate.
5. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-18) including the language interpreter and the subroutine code for `KolmogorovComplexity`
6. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-19) If `KolmogorovComplexity` has length *n* bits, the constant *m* used in `GenerateComplexString` needs to be adapted to satisfy *n* + 1400000 + 1218 + 7·log<sub>10</sub>(*m*) \< *m*, which is always possible since *m* grows faster than log<sub>10</sub>(*m*).
7. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-22) As there are *N*<sub>*L*</sub> = 2<sup>*L*</sup> strings of length *L*, the number of strings of lengths *L* = 0, 1, ..., *n* − 1 is *N*<sub>0</sub> + *N*<sub>1</sub> + ... + *N*<sub>*n*−1</sub> = 2<sup>0</sup> + 2<sup>1</sup> + ... + 2<sup>*n*−1</sup>, which is a finite [geometric series](https://en.wikipedia.org/wiki/Geometric_series) with sum 2<sup>0</sup> + 2<sup>1</sup> + ... + 2<sup>*n*−1</sup> = 2<sup>0</sup> × (1 − 2<sup>*n*</sup>) / (1 − 2) = 2<sup>*n*</sup> − 1

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=27)\]

1. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-Kolmogorov1963_1-0) Kolmogorov, Andrey N. (1998) \[1963\]. ["On tables of random numbers"](https://www.sciencedirect.com/science/article/pii/S0304397598000759). *Theoretical Computer Science*. **207** (2): 387–395. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0304-3975(98)00075-9](https://doi.org/10.1016%2FS0304-3975%2898%2900075-9). Retrieved 14 January 2026.
2. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-3) (Downey and Hirschfeldt, 2010), Theorem 3.1.4
3. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-4) (Downey and Hirschfeldt, 2010), Section 3.5
4. [1](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-hutter_5-0) [2](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-hutter_5-1) [Hutter, Marcus](https://en.wikipedia.org/wiki/Marcus_Hutter) (2007-03-06). ["Algorithmic information theory"](https://doi.org/10.4249%2Fscholarpedia.2519). *Scholarpedia*. **2** (3): 2519. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2007SchpJ...2.2519H](https://scixplorer.org/abs/2007SchpJ...2.2519H). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4249/scholarpedia.2519](https://doi.org/10.4249%2Fscholarpedia.2519). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1885/15015](https://hdl.handle.net/1885%2F15015). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1941-6016](https://search.worldcat.org/issn/1941-6016).
5. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-6) [Solomonoff, Ray](https://en.wikipedia.org/wiki/Ray_Solomonoff) (February 4, 1960). [A Preliminary Report on a General Theory of Inductive Inference](http://world.std.com/~rjs/rayfeb60.pdf) (PDF). *Report V-131* (Report). [Revision](http://world.std.com/~rjs/z138.pdf) published November 1960. [Archived](https://ghostarchive.org/archive/20221009/http://world.std.com/~rjs/rayfeb60.pdf) (PDF) from the original on 2022-10-09.
6. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-7) Solomonoff, Ray (March 1964). ["A Formal Theory of Inductive Inference Part I"](http://world.std.com/~rjs/1964pt1.pdf) (PDF). *Information and Control*. **7** (1): 1–22. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0019-9958(64)90223-2](https://doi.org/10.1016%2FS0019-9958%2864%2990223-2). [Archived](https://ghostarchive.org/archive/20221009/http://world.std.com/~rjs/1964pt1.pdf) (PDF) from the original on 2022-10-09.
7. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-8) Solomonoff, Ray (June 1964). ["A Formal Theory of Inductive Inference Part II"](http://world.std.com/~rjs/1964pt2.pdf) (PDF). *Information and Control*. **7** (2): 224–254. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0019-9958(64)90131-7](https://doi.org/10.1016%2FS0019-9958%2864%2990131-7). [Archived](https://ghostarchive.org/archive/20221009/http://world.std.com/~rjs/1964pt2.pdf) (PDF) from the original on 2022-10-09.
8. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-9) Kolmogorov, A.N. (1965). ["Three Approaches to the Quantitative Definition of Information"](https://web.archive.org/web/20110928032821/http://www.ece.umd.edu/~abarg/ppi/contents/1-65-abstracts.html). *Problems Inform. Transmission*. **1** (1): 1–7. Archived from [the original](http://www.ece.umd.edu/~abarg/ppi/contents/1-65-abstracts.html#1-65.2) on September 28, 2011.
9. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-10) Chaitin, Gregory J. (1969). "On the Simplicity and Speed of Programs for Computing Infinite Sets of Natural Numbers". *Journal of the ACM*. **16** (3): 407–422. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/321526.321530](https://doi.org/10.1145%2F321526.321530). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [12584692](https://api.semanticscholar.org/CorpusID:12584692).
10. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-11) Kolmogorov, A. (1968). "Logical basis for information theory and probability theory". *IEEE Transactions on Information Theory*. **14** (5): 662–664. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.1968.1054210](https://doi.org/10.1109%2FTIT.1968.1054210). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [11402549](https://api.semanticscholar.org/CorpusID:11402549).
11. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-12) Li, Ming; Vitányi, Paul (2008). "Preliminaries". [*An Introduction to Kolmogorov Complexity and its Applications*](https://archive.org/details/introductiontoko00limi_695). Texts in Computer Science. pp. [1](https://archive.org/details/introductiontoko00limi_695/page/n23)–99. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-0-387-49820-1\_1](https://doi.org/10.1007%2F978-0-387-49820-1_1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-33998-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-33998-6).
12. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-Burgin1982_13-0) Burgin, M. (1982). ["Generalized Kolmogorov complexity and duality in theory of computations"](https://www.mathnet.ru/eng/dan45265). *Notices of the Russian Academy of Sciences*. **25** (3): 19–23.
13. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-14) Hutter, Marcus (2005). *Universal artificial intelligence: sequential decisions based on algorithmic probability*. Texts in theoretical computer science. Berlin New York: Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-26877-2](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-26877-2).
14. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-20) Stated without proof in: P. B. Miltersen (2005). ["Course notes for Data Compression - Kolmogorov complexity"](https://web.archive.org/web/20090909132048/http://www.daimi.au.dk/~bromille/DC05/Kolmogorov.pdf) (PDF). p. 7. Archived from [the original](http://www.daimi.au.dk/~bromille/DC05/Kolmogorov.pdf) (PDF) on 2009-09-09.
15. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-21) Zvonkin, A.; L. Levin (1970). ["The complexity of finite objects and the development of the concepts of information and randomness by means of the theory of algorithms"](http://alexander.shen.free.fr/library/Zvonkin_Levin_70.pdf) (PDF). *Russian Mathematical Surveys*. **25** (6): 83–124. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1970RuMaS..25...83Z](https://scixplorer.org/abs/1970RuMaS..25...83Z). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1070/RM1970v025n06ABEH001269](https://doi.org/10.1070%2FRM1970v025n06ABEH001269). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [250850390](https://api.semanticscholar.org/CorpusID:250850390).
16. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-23) Gregory J. Chaitin (Jul 1974). ["Information-theoretic limitations of formal systems"](<http://www.cas.mcmaster.ca/~sancheg/EE_UCU2006_thesis/biblio/Information-theoretic%20limitations%20of%20Formal%20Systems%20(acm74).pdf>) (PDF). *Journal of the ACM*. **21** (3): 403–434. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/321832.321839](https://doi.org/10.1145%2F321832.321839). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [2142553](https://api.semanticscholar.org/CorpusID:2142553). Here: Thm.4.1b
17. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-24) Calude, Cristian S. (12 September 2002). [*Information and Randomness: an algorithmic perspective*](https://www.springer.com/br/book/9783540434665). Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-43466-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-43466-5).
18. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-25) Wallace, C. S.; Dowe, D. L. (1999). "Minimum Message Length and Kolmogorov Complexity". *Computer Journal*. **42** (4): 270–283. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/comjnl/42.4.270](https://doi.org/10.1093%2Fcomjnl%2F42.4.270).
19. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-26) Venkataramanan, Venkat; Gács, Peter (2020). ["Kolmogorov Complexity"](https://www.cs.cmu.edu/~venkatg/teaching/15252-sp20/notes/Kolmogorov-Complexity.pdf) (PDF). *Lecture Notes for 15-252 (Spring 2020)*. Carnegie Mellon University. Retrieved 14 January 2026. there are 2<sup>*n*</sup> binary strings of length *n* but only 2<sup>*n*</sup>-1 binary strings of length strictly less than *n*.
20. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-27) Martin-Löf, Per (1966). ["The definition of random sequences"](https://doi.org/10.1016%2Fs0019-9958%2866%2980018-9). *Information and Control*. **9** (6): 602–619. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/s0019-9958(66)80018-9](https://doi.org/10.1016%2Fs0019-9958%2866%2980018-9).
21. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-28) Galatolo, Stefano; Hoyrup, Mathieu; Rojas, Cristóbal (2010). ["Effective symbolic dynamics, random points, statistical behavior, complexity and entropy"](http://www.loria.fr/~hoyrup/random_ergodic.pdf) (PDF). *Information and Computation*. **208**: 23–41. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0801.0209](https://arxiv.org/abs/0801.0209). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.ic.2009.05.001](https://doi.org/10.1016%2Fj.ic.2009.05.001). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5555443](https://api.semanticscholar.org/CorpusID:5555443). [Archived](https://ghostarchive.org/archive/20221009/http://www.loria.fr/~hoyrup/random_ergodic.pdf) (PDF) from the original on 2022-10-09.
22. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-29) Alexei Kaltchenko (2004). "Algorithms for Estimating Information Distance with Application to Bioinformatics and Linguistics". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[cs.CC/0404039](https://arxiv.org/abs/cs.CC/0404039).
23. [1](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-:1_30-0) [2](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-:1_30-1) Cover, Thomas M.; Thomas, Joy A. (2006). *Elements of information theory* (2nd ed.). Wiley-Interscience. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-471-24195-4](https://en.wikipedia.org/wiki/Special:BookSources/0-471-24195-4).
24. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-31) Chaitin, G.; Arslanov, A.; Calude, Cristian S. (1995-09-01). "Program-size Complexity Computes the Halting Problem". *Bull. EATCS*. [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [39718973](https://api.semanticscholar.org/CorpusID:39718973).
25. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-32) Li, Ming; Vitányi, Paul (2008). [*An Introduction to Kolmogorov Complexity and Its Applications*](https://link.springer.com/book/10.1007/978-0-387-49820-1). Texts in Computer Science. Exercise 2.7.7. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008ikca.book.....L](https://scixplorer.org/abs/2008ikca.book.....L). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-0-387-49820-1](https://doi.org/10.1007%2F978-0-387-49820-1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-33998-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-33998-6). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1868-0941](https://search.worldcat.org/issn/1868-0941).
26. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-33) Johnston, Iain G.; Dingle, Kamaludin; Greenbury, Sam F.; Camargo, Chico Q.; Doye, Jonathan P. K.; Ahnert, Sebastian E.; Louis, Ard A. (2022-03-15). ["Symmetry and simplicity spontaneously emerge from the algorithmic nature of evolution"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8931234). *Proceedings of the National Academy of Sciences*. **119** (11) e2113883119. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2022PNAS..11913883J](https://scixplorer.org/abs/2022PNAS..11913883J). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1073/pnas.2113883119](https://doi.org/10.1073%2Fpnas.2113883119). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [8931234](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8931234). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [35275794](https://pubmed.ncbi.nlm.nih.gov/35275794).
27. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-34) Alon, Uri (Mar 2007). ["Simplicity in biology"](https://www.nature.com/articles/446497a). *Nature*. **446** (7135): 497. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2007Natur.446..497A](https://scixplorer.org/abs/2007Natur.446..497A). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1038/446497a](https://doi.org/10.1038%2F446497a). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1476-4687](https://search.worldcat.org/issn/1476-4687). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [17392770](https://pubmed.ncbi.nlm.nih.gov/17392770).
28. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-35) Vilimelis Aceituno, Pau; Dall'Osto, Dominic; Pisokas, Ioannis (2024-05-30). Colgin, Laura L; Vafidis, Pantelis (eds.). ["Theoretical principles explain the structure of the insect head direction circuit"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11139481). *eLife*. **13** e91533. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.7554/eLife.91533](https://doi.org/10.7554%2FeLife.91533). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2050-084X](https://search.worldcat.org/issn/2050-084X). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [11139481](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11139481). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [38814703](https://pubmed.ncbi.nlm.nih.gov/38814703).
29. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-Rissanen2007_36-0) Jorma Rissanen (2007). [*Information and Complexity in Statistical Modeling*](https://link.springer.com/book/10.1007/978-0-387-68812-1). Information Science and Statistics. Springer S. p. [53](https://archive.org/details/informationcompl00riss_364/page/n59). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-0-387-68812-1](https://doi.org/10.1007%2F978-0-387-68812-1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-68812-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-68812-1).
30. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-37) Ming Li; Paul M.B. Vitányi (2009). [*An Introduction to Kolmogorov Complexity and Its Applications*](https://link.springer.com/book/10.1007/978-0-387-49820-1). Springer. pp. [105](https://archive.org/details/introductiontoko00limi_695/page/n127)–106. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-0-387-49820-1](https://doi.org/10.1007%2F978-0-387-49820-1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-49820-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-49820-1).
31. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-38) Kelemen, Árpád; Abraham, Ajith; Liang, Yulan, eds. (2008). *Computational intelligence in medical informatics*. New York; London: Springer. p. 160. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-75766-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-75766-5). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [181069666](https://search.worldcat.org/oclc/181069666).
32. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-39) Ming Li; Paul M.B. Vitányi (2009). [*An Introduction to Kolmogorov Complexity and Its Applications*](https://archive.org/details/introductiontoko00limi_695). Springer. p. [119](https://archive.org/details/introductiontoko00limi_695/page/n141). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-49820-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-49820-1).
33. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-40) Vitányi, Paul M.B. (2013). ["Conditional Kolmogorov complexity and universal probability"](https://ir.cwi.nl/pub/26818). *Theoretical Computer Science*. **501**: 93–100. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1206.0983](https://arxiv.org/abs/1206.0983). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.tcs.2013.07.009](https://doi.org/10.1016%2Fj.tcs.2013.07.009). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [12085503](https://api.semanticscholar.org/CorpusID:12085503).
34. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-41) Janzing, Dominik; Schölkopf, Bernhard (2010). "Causal Inference Using the Algorithmic Markov Condition". *IEEE Transactions on Information Theory*. **56** (10): 5168–5194. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.2010.2060095](https://doi.org/10.1109%2FTIT.2010.2060095).
35. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-42) Hirahara, Shuichi; Kabanets, Valentine; Lu, Zhenjian; Oliveira, Igor C. (2024). ["Exact Search-To-Decision Reductions for Time-Bounded Kolmogorov Complexity"](https://doi.org/10.4230%2FLIPIcs.CCC.2024.29). *39th Computational Complexity Conference (CCC 2024)*. Leibniz International Proceedings in Informatics (LIPIcs). **300**. Schloss Dagstuhl – Leibniz-Zentrum für Informatik: 29:1–29:56. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4230/LIPIcs.CCC.2024.29](https://doi.org/10.4230%2FLIPIcs.CCC.2024.29). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-95977-331-7](https://en.wikipedia.org/wiki/Special:BookSources/978-3-95977-331-7).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: periodical has ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_periodical_has_ISBN))
36. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-43) Klarreich, Erica (2022-04-06). ["Researchers Identify 'Master Problem' Underlying All Cryptography"](https://www.quantamagazine.org/researchers-identify-master-problem-underlying-all-cryptography-20220406/). *Quanta Magazine*. Retrieved 2024-11-16.
37. [↑](http://en.wikipedia.org/wiki/Kolmogorov_complexity#cite_ref-44) Liu, Yanyi; [Pass, Rafael](https://en.wikipedia.org/wiki/Rafael_Pass) (2020-09-24), *On One-way Functions and Kolmogorov Complexity*, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2009.11514](https://arxiv.org/abs/2009.11514)

## Further reading

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=28)\]

- [Blum, M.](https://en.wikipedia.org/wiki/Manuel_Blum) (1967). ["On the size of machines"](https://doi.org/10.1016%2FS0019-9958%2867%2990546-3). *Information and Control*. **11** (3): 257. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0019-9958(67)90546-3](https://doi.org/10.1016%2FS0019-9958%2867%2990546-3).
- Brudno, A. (1983). "Entropy and the complexity of the trajectories of a dynamical system". *Transactions of the Moscow Mathematical Society*. **2**: 127–151.
- Cover, Thomas M.; Thomas, Joy A. (2006). *Elements of information theory* (2nd ed.). Wiley-Interscience. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-471-24195-4](https://en.wikipedia.org/wiki/Special:BookSources/0-471-24195-4).
- Lajos, Rónyai; Gábor, Ivanyos; Réka, Szabó (1999). *Algoritmusok*. TypoTeX. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [963-279-014-6](https://en.wikipedia.org/wiki/Special:BookSources/963-279-014-6).
- Li, Ming; Vitányi, Paul (1997). *An Introduction to Kolmogorov Complexity and Its Applications*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-33998-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-33998-6).
- Yu, Manin (1977). [*A Course in Mathematical Logic*](https://archive.org/details/courseinmathemat0000bell). Springer-Verlag. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7204-2844-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7204-2844-5).
- Sipser, Michael (1997). [*Introduction to the Theory of Computation*](https://archive.org/details/introductiontoth00sips). PWS. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-534-95097-3](https://en.wikipedia.org/wiki/Special:BookSources/0-534-95097-3).
- Downey, Rodney G.; Hirschfeldt, Denis R. (2010). ["Algorithmic Randomness and Complexity"](https://link.springer.com/book/10.1007/978-0-387-68441-3). *Theory and Applications of Computability*. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-0-387-68441-3](https://doi.org/10.1007%2F978-0-387-68441-3). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-95567-4](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-95567-4). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2190-619X](https://search.worldcat.org/issn/2190-619X).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: periodical has ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_periodical_has_ISBN))

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Kolmogorov_complexity&action=edit&section=29)\]

- [The Legacy of Andrei Nikolaevich Kolmogorov](https://web.archive.org/web/20180321163508/http://kolmogorov.com/)
- [Chaitin's online publications](https://web.archive.org/web/20150215210504/http://www.cs.umaine.edu/~chaitin/)
- [Solomonoff's IDSIA page](http://www.idsia.ch/~juergen/ray.html)
- [Generalizations of algorithmic information](http://www.idsia.ch/~juergen/kolmogorov.html) by [J. Schmidhuber](https://en.wikipedia.org/wiki/Juergen_Schmidhuber)
- ["Review of Li Vitányi 1997"](http://homepages.cwi.nl/~paulv/kolmogorov.html).
- Tromp, John. ["John's Lambda Calculus and Combinatory Logic Playground"](https://tromp.github.io/cl/cl.html). Tromp's lambda calculus computer model offers a concrete definition of K()\]
- Universal AI based on Kolmogorov Complexity [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-22139-5](https://en.wikipedia.org/wiki/Special:BookSources/3-540-22139-5) by [M. Hutter](https://en.wikipedia.org/wiki/Marcus_Hutter): [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-22139-5](https://en.wikipedia.org/wiki/Special:BookSources/3-540-22139-5)
- [David Dowe](http://www.csse.monash.edu.au/~dld)'s [Minimum Message Length (MML)](http://www.csse.monash.edu.au/~dld/MML.html) and [Occam's razor](http://www.csse.monash.edu.au/~dld/Occam.html) pages.
- Grunwald, P.; Pitt, M.A. (2005). Myung, I. J. (ed.). *Advances in Minimum Description Length: Theory and Applications*. MIT Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-07262-9](https://en.wikipedia.org/wiki/Special:BookSources/0-262-07262-9).
