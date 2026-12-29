---
source_url: http://en.wikipedia.org/wiki/Hilbert_curve
ingested: 2026-12-28
kind: web-capture
title: "Hilbert curve"
sha256: f731297f0eac5fd044da50ebcc1f4e10bd50578f4b389ad471305729b76bfe37
---
# Hilbert curve

The **Hilbert curve** (also known as the **Hilbert space-filling curve**) is a [continuous](https://en.wikipedia.org/wiki/Geometric_continuity) [fractal](https://en.wikipedia.org/wiki/Fractal_curve) [space-filling curve](https://en.wikipedia.org/wiki/Space-filling_curve) first described by the German mathematician [David Hilbert](https://en.wikipedia.org/wiki/David_Hilbert) in 1891,<sup>[\[1\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-1)</sup> as a variant of the space-filling [Peano curves](https://en.wikipedia.org/wiki/Peano_curve) discovered by [Giuseppe Peano](https://en.wikipedia.org/wiki/Giuseppe_Peano) in 1890.[\[2\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-2)

Because it is space-filling, its [Hausdorff dimension](https://en.wikipedia.org/wiki/Hausdorff_dimension) is 2 (precisely, its image is the [unit square](https://en.wikipedia.org/wiki/Unit_square), whose dimension is 2 in any definition of dimension; its graph is a compact set [homeomorphic](https://en.wikipedia.org/wiki/Homeomorphism) to the closed unit interval, with Hausdorff dimension 1).

The Hilbert curve is constructed as a limit of [piecewise linear curves](https://en.wikipedia.org/wiki/Piecewise_linear_curve). The length of the th curve is , i.e., the length grows exponentially with , even though each curve is contained in a square with area .

## Images

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=1)\]

- Hilbert curve, first order
- Hilbert curves, first and second orders
- Hilbert curves, first to third orders
- Production rules
- Hilbert curve, construction color-coded
- A 3-D Hilbert curve with color showing progression
- Variant, first three iterations<sup>[\[3\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-3)</sup>

## Applications and mapping algorithms

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=2)\]

Both the true Hilbert curve and its discrete approximations are useful because they give a mapping between 1D and 2D space that preserves locality fairly well.<sup>[\[4\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-4)</sup>  This means that two data points which are close to each other in one-dimensional space are also close to each other after folding. The converse is not always true.

Because of this locality property, the Hilbert curve is widely used in computer science. For example, the range of [IP addresses](https://en.wikipedia.org/wiki/IP_address) used by computers can be mapped into a picture using the Hilbert curve.  Code to generate the image would map from 2D to 1D to find the color of each pixel, and the Hilbert curve is sometimes used because it keeps nearby IP addresses close to each other in the picture.<sup>[\[5\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-5)</sup> The locality property of the Hilbert curve has also been used to design algorithms for exploring regions with mobile robots[\[6\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-6)<sup>[\[7\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-7)</sup> and indexing geospatial location data.[\[8\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-8)

In an algorithm called Riemersma dithering, [grayscale](https://en.wikipedia.org/wiki/Grayscale) photographs can be converted to a [dithered](https://en.wikipedia.org/wiki/Dithering) black-and-white image using thresholding, with the leftover amount from each pixel added to the next pixel along the Hilbert curve.  Code to do this would map from 1D to 2D, and the Hilbert curve is sometimes used because it does not create the distracting patterns that would be visible to the eye if the order were simply left to right across each row of pixels.<sup>[\[9\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-9)</sup>  Hilbert curves in higher dimensions are an instance of a generalization of [Gray codes](https://en.wikipedia.org/wiki/Gray_code), and are sometimes used for similar purposes, for similar reasons.  For multidimensional databases, Hilbert order has been proposed to be used instead of [Z order](<https://en.wikipedia.org/wiki/Z-order_(curve)>) because it has better locality-preserving behavior. For example, Hilbert curves have been used to compress and accelerate [R-tree](https://en.wikipedia.org/wiki/R-tree) indexes<sup>[\[10\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-10)</sup> (see [Hilbert R-tree](https://en.wikipedia.org/wiki/Hilbert_R-tree)). They have also been used to help compress data warehouses.[\[11\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-11)[\[12\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-12)

The linear distance of any point along the curve can be converted to coordinates in *n* dimensions for a given *n*, and vice versa, using any of several standard mathematical techniques such as Skilling's method.[\[13\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-13)[\[14\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-14)

It is possible to implement Hilbert curves efficiently even when the data space does not form a square.<sup>[\[15\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-15)</sup> Moreover, there are several possible generalizations of Hilbert curves to higher dimensions.[\[16\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-16)[\[17\]](http://en.wikipedia.org/wiki/Hilbert_curve#cite_note-17)

## Representation as Lindenmayer system

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=3)\]

The Hilbert Curve can be expressed by a [rewrite system](https://en.wikipedia.org/wiki/Rewriting) ([L-system](https://en.wikipedia.org/wiki/L-system)).

  **Alphabet** :   A, B
  **Constants** :   F + −
  **Axiom** :   A
  **Production rules**:
    A → +BF−AFA−FB+
    B → −AF+BFB+FA−

Here, "F" means "draw forward", "+" means "turn left 90°", "-" means "turn right 90°" (see [turtle graphics](https://en.wikipedia.org/wiki/Turtle_graphics)), and "A" and "B" are ignored during drawing.

## Other implementations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=4)\]

The Hilbert Curve is commonly used among [rendering](<https://en.wikipedia.org/wiki/Rendering_(computer_graphics)>) images or videos. Common programs such as [Blender](<https://en.wikipedia.org/wiki/Blender_(software)>) and [Cinema 4D](https://en.wikipedia.org/wiki/Cinema_4D) use the Hilbert Curve to trace the objects, and render the scene.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The [slicer](<https://en.wikipedia.org/wiki/Slicer_(3D_printing)>) software used to convert 3D models into toolpaths for a [3D printer](https://en.wikipedia.org/wiki/3D_printer) typically has the Hilbert curve as an option for an infill pattern.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=5)\]

[Hilbert curve](https://commons.wikimedia.org/wiki/Hilbert%20curve).

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=6)\]

1. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-1) D. Hilbert: [Über die stetige Abbildung einer Linie auf ein Flächenstück.](http://www.digizeitschriften.de/dms/img/?PPN=PPN235181684_0038&DMDID=dmdlog40) [Mathematische Annalen](https://en.wikipedia.org/wiki/Mathematische_Annalen) 38 (1891), 459–460.
2. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-2) G.Peano: [Sur une courbe, qui remplit toute une aire plane.](http://www.digizeitschriften.de/dms/img/?PPN=PPN235181684_0036&DMDID=dmdlog13) [Mathematische Annalen](https://en.wikipedia.org/wiki/Mathematische_Annalen) 36 (1890), 157–160.
3. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-3) Bourges, Pascale. "[Chapitre 1: fractales](http://pascale.et.vincent.bourges.pagesperso-orange.fr/fractales%20et%20chaos1/Chapitre%201.htm)", *Fractales et chaos*. Accessed: 9 February 2019.
4. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-4) Moon, B.; Jagadish, H.V.; Faloutsos, C.; Saltz, J.H. (2001), "Analysis of the clustering properties of the Hilbert space-filling curve", *IEEE Transactions on Knowledge and Data Engineering*, **13** (1): 124–141, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/69.908985](https://doi.org/10.1109%2F69.908985), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [728511](https://api.semanticscholar.org/CorpusID:728511).
5. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-5) ["Mapping the whole internet with Hilbert curves"](https://blog.benjojo.co.uk/post/scan-ping-the-internet-hilbert-curve). *blog.benjojo.co.uk*. Retrieved 2021-01-02.
6. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-6) Spires, Shannon V.; Goldsmith, Steven Y. (1998), ["Exhaustive geographic search with mobile robots along space-filling curves"](http://link.springer.com/10.1007/BFb0033369), in Drogoul, Alexis; Tambe, Milind; Fukuda, Toshio (eds.), *Collective Robotics*, vol. 1456, Berlin, Heidelberg: Springer Berlin Heidelberg, pp. 1–12, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bfb0033369](https://doi.org/10.1007%2Fbfb0033369), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-64768-3](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-64768-3), [OSTI](<https://en.wikipedia.org/wiki/OSTI_(identifier)>) [650372](https://www.osti.gov/biblio/650372), retrieved 2023-08-14
7. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-7) Sadat, Seyed Abbas; Wawerla, Jens; Vaughan, Richard (2015). *Fractal trajectories for online non-uniform aerial coverage*. 2015 IEEE International Conference on Robotics and Automation (ICRA). pp. 2971–2976.
8. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-8) Wang, Xujin; Wang, Rui; Zhan, Wen; Yang, Beibei; Li, Linyi; Chen, Fei; Meng, Lingkui (2020). ["A Storage Method for Remote Sensing Images Based on Google S2"](https://doi.org/10.1109%2FACCESS.2020.2988631). *IEEE Access*. **8**: 74943–74956. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2020IEEEA...874943W](https://scixplorer.org/abs/2020IEEEA...874943W). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ACCESS.2020.2988631](https://doi.org/10.1109%2FACCESS.2020.2988631). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2169-3536](https://search.worldcat.org/issn/2169-3536).
9. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-9) Thiadmer Riemersma (1998-12-01). ["A Balanced Dithering Technique"](https://www.drdobbs.com/a-balanced-dithering-technique/184403590). *C/C++ User's Journal*. Dr. Dobb's.
10. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-10) I. Kamel, C. Faloutsos, Hilbert R-tree: An improved R-tree using fractals, in: Proceedings of the 20th International Conference on Very Large Data Bases, Morgan Kaufmann Publishers Inc., San Francisco, CA, USA, 1994, pp. 500–509.
11. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-11) Eavis, T.; Cueva, D. (2007). "A Hilbert Space Compression Architecture for Data Warehouse Environments". *Data Warehousing and Knowledge Discovery*. Lecture Notes in Computer Science. Vol. 4654. pp. 1–12. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-540-74553-2\_1](https://doi.org/10.1007%2F978-3-540-74553-2_1). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-74552-5](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-74552-5).
12. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-12) Lemire, Daniel; Kaser, Owen (2011). "Reordering Columns for Smaller Indexes". *Information Sciences*. **181** (12): 2550–2570. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0909.1346](https://arxiv.org/abs/0909.1346). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.ins.2011.02.002](https://doi.org/10.1016%2Fj.ins.2011.02.002). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [15253857](https://api.semanticscholar.org/CorpusID:15253857).
13. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-13) [Programming The Hilbert Curve by John Skilling](https://pubs.aip.org/aip/acp/article-abstract/707/1/381/719611/Programming-the-Hilbert-curve?redirectedFrom=fulltext)
14. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-14) [Grant Tebbin: Calculating Hilbert Curve Coordinates](https://www.grant-trebbin.com/2017/03/calculating-hilbert-curve-coordinates.html?m=1)
15. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-15) Hamilton, C. H.; Rau-Chaplin, A. (2007). "Compact Hilbert indices: Space-filling curves for domains with unequal side lengths". *Information Processing Letters*. **105** (5): 155–163. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.ipl.2007.08.034](https://doi.org/10.1016%2Fj.ipl.2007.08.034).
16. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-16) Alber, J.; [Niedermeier, R.](https://en.wikipedia.org/wiki/Rolf_Niedermeier) (2000). "On multidimensional curves with Hilbert property". *Theory of Computing Systems*. **33** (4): 295–312. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s002240010003](https://doi.org/10.1007%2Fs002240010003). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [788382](https://api.semanticscholar.org/CorpusID:788382).
17. [↑](http://en.wikipedia.org/wiki/Hilbert_curve#cite_ref-17) H. J. Haverkort, F. van Walderveen, Four-dimensional Hilbert curves for R-trees, in: Proceedings of the Eleventh Workshop on Algorithm Engineering and Experiments, 2009, pp. 63–73.

## Further reading

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=7)\]

- Warren Jr., Henry S. (2013). [*Hacker's Delight*](https://en.wikipedia.org/wiki/Hacker's_Delight) (2 ed.). [Addison Wesley](https://en.wikipedia.org/wiki/Addison_Wesley) – [Pearson Education, Inc.](https://en.wikipedia.org/wiki/Pearson_Education,_Inc.) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-321-84268-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-321-84268-8).
- McKenna, Douglas M. (2019). [*Hilbert Curves: Outside-In and Inside-Gone*](http://www.mathemaesthetics.com/HilbertCurves.html). Mathemaesthetics, Inc. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-7332188-0-1](https://en.wikipedia.org/wiki/Special:BookSources/978-1-7332188-0-1).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Hilbert_curve&action=edit&section=8)\]
