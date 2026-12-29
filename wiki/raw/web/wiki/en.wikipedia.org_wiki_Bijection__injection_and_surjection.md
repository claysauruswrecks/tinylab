---
source_url: http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection
ingested: 2026-12-28
kind: web-capture
title: "Bijection, injection and surjection"
sha256: d301b3e0b1945eed00e82feb647d4719c757ae8be0954a27902fe5460fadf06b
---
# Bijection, injection and surjection

|  | surjective | non-surjective | 
|---|---|---|
| injective |  **bijective** |  **injective-only** | 
| non- injective |  **surjective-only** |  **general** | 

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), **injections**, **surjections**, and **bijections** are classes of [functions](<https://en.wikipedia.org/wiki/Function_(mathematics)>) distinguished by the manner in which *[arguments](https://en.wikipedia.org/wiki/Parameter)* (input [expressions](<https://en.wikipedia.org/wiki/Expression_(mathematics)>) from the [domain](https://en.wikipedia.org/wiki/Domain_of_a_function)) and *[images](<https://en.wikipedia.org/wiki/Image_(mathematics)>)* (output expressions from the [codomain](https://en.wikipedia.org/wiki/Codomain)) are related or *mapped to* each other.

A function [maps](<https://en.wikipedia.org/wiki/Map_(mathematics)>) elements from its domain to elements in its codomain. Given a function :

- The function is **[injective](https://en.wikipedia.org/wiki/Injective_function)**, or **one-to-one**, if each element of the codomain is mapped to by *at most* one element of the domain, or equivalently, if distinct elements of the domain map to distinct elements in the codomain. An injective function is also called an **injection**.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup> Notationally:

  or, equivalently (using [logical transposition](<https://en.wikipedia.org/wiki/Transposition_(logic)>)),

- The function is **[surjective](https://en.wikipedia.org/wiki/Surjective_function)**, or **onto**, if each element of the codomain is mapped to by *at least* one element of the domain; that is, if the image and the codomain of the function are equal. A surjective function is a **surjection**.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup> Notationally:

- The function is **[bijective](https://en.wikipedia.org/wiki/Bijective_function)** (**one-to-one and onto**, **one-to-one correspondence**, or **invertible**) if each element of the codomain is mapped to by *exactly* one element of the domain; that is, if the function is *both* injective and surjective. A bijective function is also called a **bijection**.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup><sup>[\[2\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:2-2)</sup><sup>[\[3\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:3-3)</sup><sup>[\[4\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:4-4)</sup> That is, combining the definitions of injective and surjective,

  where  means "there [exists exactly one](https://en.wikipedia.org/wiki/Uniqueness_quantification) x".

- In any case (for any function), the following holds:

An injective function need not be surjective (not all elements of the codomain may be associated with arguments), and a surjective function need not be injective (some images may be associated with *more than one* argument). The four possible combinations of injective and surjective features are illustrated in the adjacent diagrams.

## Injection

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=1)\]

A function is **injective** (**one-to-one**) if each possible element of the codomain is mapped to by at most one argument. Equivalently, a function is injective if it maps distinct arguments to distinct images. An injective function is an **injection**.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup> The formal definition is the following.

The following are some facts related to injections:

- A function  is injective [if and only if](https://en.wikipedia.org/wiki/If_and_only_if) is empty or  is left-[invertible](https://en.wikipedia.org/wiki/Inverse_function); that is, there is a function  such that [identity function](https://en.wikipedia.org/wiki/Identity_function) on *X*. Here,  is the image of .
- Since every function is surjective when its [codomain](https://en.wikipedia.org/wiki/Codomain) is restricted to its [image](<https://en.wikipedia.org/wiki/Image_(mathematics)>), every injection induces a bijection onto its image. More precisely, every injection  can be factored as a bijection followed by an inclusion as follows. Let  be  with codomain restricted to its image, and let  be the [inclusion map](https://en.wikipedia.org/wiki/Inclusion_map) from  into . Then . A dual factorization is given for surjections below.
- The composition of two injections is again an injection, but if is injective, then it can only be concluded that is injective (see figure).
- Every [embedding](https://en.wikipedia.org/wiki/Embedding) is injective.

## Surjection

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=2)\]

A function is *surjective* or *onto* if each element of the [codomain](https://en.wikipedia.org/wiki/Codomain) is mapped to by at least one element of the [domain](https://en.wikipedia.org/wiki/Domain_of_a_function). In other words, each element of the codomain has a non-empty [preimage](https://en.wikipedia.org/wiki/Preimage). Equivalently, a function is surjective if its image is equal to its codomain. A surjective function is a *surjection*.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup> The formal definition is the following.

The following are some facts related to surjections:

- A function  is surjective if and only if it is right-invertible; that is, if and only if there is a function  such that  identity function on . (This statement is equivalent to the [axiom of choice](https://en.wikipedia.org/wiki/Axiom_of_choice).)
- By collapsing all arguments mapping to a given fixed image, every surjection induces a bijection from a [quotient set](https://en.wikipedia.org/wiki/Quotient_set) of its domain to its codomain. More precisely, given a function , define an [equivalence relation](https://en.wikipedia.org/wiki/Equivalence_relation) on the domain of , such that *x* and *y* are equivalent if and only if they have the same image under ; then the [equivalence classes](https://en.wikipedia.org/wiki/Equivalence_classes) of this relation are the preimages under  of the elements of the image of . As all elements of any one of these equivalence classes are mapped by  on the same element of the codomain, this induces a bijection between the [quotient set](https://en.wikipedia.org/wiki/Quotient_set) by this equivalence relation (the set of the equivalence classes) and the image of  (which is its codomain when  is surjective). Moreover,  is the [composition](https://en.wikipedia.org/wiki/Function_composition) of the [canonical projection](https://en.wikipedia.org/wiki/Canonical_projection) from  to the quotient set, and the bijection between the quotient set and the codomain of .
- The composition of two surjections is again a surjection, but if is surjective, then it can only be concluded that is surjective (see figure).

## Bijection

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=3)\]

A function is *bijective* if it is both injective and surjective. A bijective function is also called a *bijection* or a *one-to-one correspondence* (not to be confused with *one-to-one function*, which refers to injection). A function is bijective if and only if every possible image is mapped to by exactly one argument.<sup>[\[1\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-:1-1)</sup> This equivalent condition is formally expressed as follows:

The following are some facts related to bijections:

- A function is bijective if and only if it is invertible; that is, there is a function such that identity function on and identity function on . This function maps each image to its unique preimage.
- The composition of two bijections is again a bijection, but if is a bijection, then it can only be concluded that is injective and is surjective (see the figure at right and the remarks above regarding injections and surjections).
- The bijections from a set to itself form a [group](<https://en.wikipedia.org/wiki/Group_(mathematics)>) under composition, called the [symmetric group](https://en.wikipedia.org/wiki/Symmetric_group).

### Cardinality

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=4)\]

Suppose that one wants to define what it means for two sets to "have the same number of elements". One way to do this is to say that two sets "have the same number of elements", if and only if all the elements of one set can be paired with the elements of the other, in such a way that each element is paired with exactly one element. Accordingly, one can define two sets to "have the same number of elements"—if there is a bijection between them. In which case, the two sets are said to have the same [cardinality](https://en.wikipedia.org/wiki/Cardinality).

Likewise, one can say that set "has fewer than or the same number of elements" as set , if there is an injection from to ; one can also say that set "has fewer than the number of elements" in set , if there is an injection from to , but not a bijection between and .

## Examples

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=5)\]

It is important to specify the domain and codomain of each function, since by changing these, functions which appear to be the same may have different properties.

- Injective and surjective (bijective)

- The identity function id<sub>*X*</sub> for every non-empty set *X*, and thus specifically
- , and thus also its inverse
- The [exponential function](https://en.wikipedia.org/wiki/Exponential_function) (that is, the exponential function with its codomain restricted to its image), and thus also its inverse the [natural logarithm](https://en.wikipedia.org/wiki/Natural_logarithm) Here,  denotes the [positive real numbers](https://en.wikipedia.org/wiki/Positive_real_numbers).

- Injective and non-surjective

- The exponential function

- Non-injective and surjective

- Non-injective and non-surjective

## Properties

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=6)\]

- For every function , let  be a subset of the domain and  a subset of the codomain. One has always  and , where  is the [image](https://en.wikipedia.org/wiki/Image) of  and  is the [preimage](https://en.wikipedia.org/wiki/Preimage) of  under . If  is injective, then , and if  is surjective, then .
- For every function , one can define a surjection  and an injection . It follows that . This decomposition as the [composition](https://en.wikipedia.org/wiki/Function_composition) of a surjection and an injection is unique [up to](https://en.wikipedia.org/wiki/Up_to) an isomorphism, in the sense that, given such a decomposition, there is a unique bijection  such that  and   for every

## Category theory

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=7)\]

In the [category](<https://en.wikipedia.org/wiki/Category_(mathematics)>) of [sets](<https://en.wikipedia.org/wiki/Set_(mathematics)>), injections, surjections, and bijections correspond precisely to [monomorphisms](https://en.wikipedia.org/wiki/Monomorphism), [epimorphisms](https://en.wikipedia.org/wiki/Epimorphism), and [isomorphisms](https://en.wikipedia.org/wiki/Isomorphism), respectively.[\[5\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-5)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=8)\]

The [Oxford English Dictionary](https://en.wikipedia.org/wiki/Oxford_English_Dictionary) records the use of the word *injection* as a noun by [S. Mac Lane](https://en.wikipedia.org/wiki/Saunders_Mac_Lane) in *[Bulletin of the American Mathematical Society](https://en.wikipedia.org/wiki/Bulletin_of_the_American_Mathematical_Society)* (1950), and *injective* as an adjective by [Eilenberg](https://en.wikipedia.org/wiki/Samuel_Eilenberg) and [Steenrod](https://en.wikipedia.org/wiki/Norman_Steenrod) in *Foundations of Algebraic Topology* (1952).[\[6\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-6)

However, it was not until the French [Bourbaki group](https://en.wikipedia.org/wiki/Bourbaki_group) coined the injective-surjective-bijective terminology in 1954 in *Théorie des ensembles* (both as nouns and adjectives) that they achieved widespread adoption.[\[7\]](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_note-7)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=9)\]

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=10)\]

1. [1](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-0) [2](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-1) [3](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-2) [4](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-3) [5](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-4) [6](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:1_1-5) ["Injective, Surjective and Bijective"](https://www.mathsisfun.com/sets/injective-surjective-bijective.html). *www.mathsisfun.com*. Retrieved 2019-12-07.
2. [1](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-0) [2](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-1) [3](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-2) [4](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-3) [5](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-4) [6](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:2_2-5) ["Bijection, Injection, And Surjection | Brilliant Math & Science Wiki"](https://brilliant.org/wiki/bijection-injection-and-surjection/). *brilliant.org*. Retrieved 2019-12-07.
3. [1](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-0) [2](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-1) [3](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-2) [4](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-3) [5](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-4) [6](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:3_3-5) [Farlow, S. J.](https://en.wikipedia.org/wiki/Stanley_Farlow) ["Injections, Surjections, and Bijections"](https://web.archive.org/web/20200110134729/http://www.math.umaine.edu/~farlow/sec42.pdf) (PDF). *math.umaine.edu*. Archived from [the original](http://www.math.umaine.edu/~farlow/sec42.pdf) (PDF) on 2020-01-10. Retrieved 2019-12-06.
4. [1](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-0) [2](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-1) [3](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-2) [4](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-3) [5](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-4) [6](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-:4_4-5) ["6.3: Injections, Surjections, and Bijections"](<https://math.libretexts.org/Bookshelves/Mathematical_Logic_and_Proof/Book%3A_Mathematical_Reasoning_-_Writing_and_Proof_(Sundstrom)/6%3A_Functions/6.3%3A_Injections%2C_Surjections%2C_and_Bijections>). *Mathematics LibreTexts*. 2017-09-20. Retrieved 2019-12-07.
5. [↑](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-5) ["Section 7.3 (00V5): Injective and surjective maps of presheaves—The Stacks project"](https://stacks.math.columbia.edu/tag/00V5). *stacks.math.columbia.edu*. Retrieved 2019-12-07.
6. [↑](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-6) ["Earliest Known Uses of Some of the Words of Mathematics (I)"](https://jeff560.tripod.com/i.html). *jeff560.tripod.com*. Retrieved 2022-06-11.
7. [↑](http://en.wikipedia.org/wiki/Bijection,_injection_and_surjection#cite_ref-7) Mashaal, Maurice (2006). [*Bourbaki*](https://books.google.com/books?id=-CXn6y_1nJ8C&q=bijective%2C+surjective+injective+bourbaki&pg=PA106). American Mathematical Soc. p. 106. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8218-3967-6](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8218-3967-6).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Bijection,_injection_and_surjection&action=edit&section=11)\]
