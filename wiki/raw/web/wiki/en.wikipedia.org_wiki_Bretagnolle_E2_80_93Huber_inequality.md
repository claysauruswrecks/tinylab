---
source_url: https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality
ingested: 2026-12-28
kind: web-capture
title: "Bretagnolle–Huber inequality"
sha256: 0794a6f440caa6a3410a14ffb91d370addd678ae2cfc0bb195ddb1692eb5ab8c
---
# Bretagnolle–Huber inequality

In [information theory](https://en.wikipedia.org/wiki/Information_theory), the **Bretagnolle–Huber inequality** bounds the [total variation](https://en.wikipedia.org/wiki/Total_variation) distance between two probability distributions  and  by a concave and [bounded function](https://en.wikipedia.org/wiki/Bounded_function) of the [Kullback–Leibler divergence](https://en.wikipedia.org/wiki/Kullback–Leibler_divergence) . The bound can be viewed as an alternative to the well-known [Pinsker's inequality](https://en.wikipedia.org/wiki/Pinsker's_inequality): when  is large (larger than 2 for instance.<sup>[\[1\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-canonne-1)</sup>), Pinsker's inequality is vacuous, while Bretagnolle–Huber remains bounded and hence non-vacuous. It is used in statistics and [machine learning](https://en.wikipedia.org/wiki/Machine_learning) to prove information-theoretic lower bounds relying on [hypothesis testing](https://en.wikipedia.org/wiki/Hypothesis_testing).<sup>[\[2\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-bandit_algs-2)</sup> ([Bretagnolle–Huber–Carol Inequality](https://en.wikipedia.org/wiki/Concentration_inequality#Bretagnolle–Huber–Carol_inequality) is a variation of Concentration inequality for multinomially distributed random variables which bounds the total variation distance.)

## Formal statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=1)\]

### Preliminary definitions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=2)\]

Let  and  be two [probability distributions](https://en.wikipedia.org/wiki/Probability_distribution) on a [measurable space](https://en.wikipedia.org/wiki/Measurable_space) .
Recall that the [total variation](https://en.wikipedia.org/wiki/Total_variation) between  and  is defined by

The [Kullback–Leibler divergence](https://en.wikipedia.org/wiki/Kullback–Leibler_divergence) is defined as follows:

In the above, the notation  stands for [absolute continuity](https://en.wikipedia.org/wiki/Absolute_continuity) of  with respect to , and  stands for the [Radon–Nikodym derivative](https://en.wikipedia.org/wiki/Radon–Nikodym_derivative) of  with respect to .

### General statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=3)\]

The Bretagnolle–Huber inequality says:

## Alternative version

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=4)\]

The following version is directly implied by the bound above but some authors<sup>[\[2\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-bandit_algs-2)</sup> prefer stating it this way.  
Let  be any event. Then

where is the complement of .

Indeed, by definition of the total variation, for any ,

Rearranging, we obtain the claimed lower bound on .

## Proof

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=5)\]

We prove the main statement following the ideas in Tsybakov's book (Lemma 2.6, page 89),<sup>[\[3\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-:0-3)</sup> which differ from the original proof<sup>[\[4\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-:1-4)</sup> (see C.Canonne's note <sup>[\[1\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-canonne-1)</sup> for a modernized retranscription of their argument).

The proof is in two steps:

1\. Prove using Cauchy–Schwarz that the total variation is related to the [Bhattacharyya coefficient](https://en.wikipedia.org/wiki/Bhattacharyya_distance) (right-hand side of the inequality):

2\. Prove by a clever application of Jensen’s inequality that

- Step 1:

  First notice that

  To see this, denote  and [without loss of generality](https://en.wikipedia.org/wiki/Without_loss_of_generality), assume that   such that . Then we can rewrite

  And then adding and removing we obtain both identities.

  Then

  because

- Step 2:

  We write  and apply [Jensen's inequality](https://en.wikipedia.org/wiki/Jensen's_inequality):

  Combining the results of steps 1 and 2 leads to the claimed bound on the total variation.

## Examples of applications

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=6)\]

### Sample complexity of biased coin tosses

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=7)\]

Source:[\[1\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-canonne-1)

The question is 
*How many coin tosses do I need to distinguish a fair coin from a biased one?*

Assume you have 2 coins, a [fair coin](https://en.wikipedia.org/wiki/Fair_coin) ([Bernoulli](https://en.wikipedia.org/wiki/Bernoulli_distribution) distributed with mean ) and an -biased coin (). Then, in order to identify the biased coin with probability at least  (for some ), at least

In order to obtain this lower bound we impose that the total variation distance between two sequences of samples is at least . This is because the total variation upper bounds the probability of under- or over-estimating the coins' means. Denote and the respective joint distributions of the coin tosses for each coin, then

We have

The result is obtained by rearranging the terms.

### Information-theoretic lower bound for *k*-armed bandit games

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=8)\]

In [multi-armed bandit](https://en.wikipedia.org/wiki/Multi-armed_bandit), a lower bound on the minimax regret of any bandit algorithm can be proved using Bretagnolle–Huber and its consequence on hypothesis testing (see Chapter 15 of *Bandit Algorithms*<sup>[\[2\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-bandit_algs-2)</sup>).

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=9)\]

The result was first proved in 1979 by Jean Bretagnolle and Catherine Huber, and published in the proceedings of the Strasbourg Probability Seminar.<sup>[\[4\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-:1-4)</sup>  Alexandre Tsybakov's book<sup>[\[3\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-:0-3)</sup> features an early re-publication of the inequality and its attribution to Bretagnolle and Huber, which is presented as an early and less general version of Assouad's lemma (see notes 2.8). A constant improvement on Bretagnolle–Huber was proved in 2014 as a consequence of an extension of [Fano's Inequality](https://en.wikipedia.org/wiki/Fano's_Inequality).[\[5\]](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_note-5)

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=10)\]

- [Total variation](https://en.wikipedia.org/wiki/Total_variation) for a list of upper bounds
- [Bretagnolle–Huber–Carol Inequality](https://en.wikipedia.org/wiki/Concentration_inequality#Bretagnolle–Huber–Carol_inequality) in Concentration inequality

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Bretagnolle%E2%80%93Huber_inequality&action=edit&section=11)\]

1. [1](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-canonne_1-0) [2](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-canonne_1-1) [3](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-canonne_1-2) Canonne, Clément (2022). "A short note on an inequality between KL and TV". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2202.07198](https://arxiv.org/abs/2202.07198) \[[math.PR](https://arxiv.org/archive/math.PR)\].
2. [1](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-bandit_algs_2-0) [2](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-bandit_algs_2-1) [3](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-bandit_algs_2-2) Lattimore, Tor; Szepesvari, Csaba (2020). [*Bandit Algorithms*](https://tor-lattimore.com/downloads/book/book.pdf) (PDF). Cambridge University Press. Retrieved 18 August 2022.
3. [1](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-:0_3-0) [2](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-:0_3-1) Tsybakov, Alexandre B. (2010). [*Introduction to nonparametric estimation*](https://link.springer.com/book/10.1007/b13794). Springer Series in Statistics. Springer. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/b13794](https://doi.org/10.1007%2Fb13794). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-2709-5](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-2709-5). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [757859245](https://search.worldcat.org/oclc/757859245). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [42933599](https://api.semanticscholar.org/CorpusID:42933599).
4. [1](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-:1_4-0) [2](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-:1_4-1) Bretagnolle, J.; Huber, C. (1978), ["Estimation des densités : Risque minimax"](https://dx.doi.org/10.1007/bfb0064610), *Séminaire de Probabilités XII*, Lecture notes in Mathematics, vol. 649, Berlin, Heidelberg: Springer Berlin Heidelberg, pp. 342–363, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bfb0064610](https://doi.org/10.1007%2Fbfb0064610), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-08761-8](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-08761-8), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [122597694](https://api.semanticscholar.org/CorpusID:122597694), retrieved 2022-08-20
5. [↑](https://en.wikipedia.org/wiki/Bretagnolle%E2%80%93Huber_inequality#cite_ref-5) Gerchinovitz, Sébastien; Ménard, Pierre; Stoltz, Gilles (2020-05-01). ["Fano's Inequality for Random Variables"](https://dx.doi.org/10.1214/19-sts716). *Statistical Science*. **35** (2). [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1702.05985](https://arxiv.org/abs/1702.05985). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1214/19-sts716](https://doi.org/10.1214%2F19-sts716). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0883-4237](https://search.worldcat.org/issn/0883-4237). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [15808752](https://api.semanticscholar.org/CorpusID:15808752).
