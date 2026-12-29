---
source_url: https://en.wikipedia.org/wiki/Wahba%27s_problem
ingested: 2026-12-28
kind: web-capture
title: "Wahba's problem"
sha256: 37fda909c4687b05f442cdf84a5c2dd6774df4244344e5d2ccb6a96bd0b3c750
---
# Wahba's problem

In [applied mathematics](https://en.wikipedia.org/wiki/Applied_mathematics), **Wahba's problem**, first posed by [Grace Wahba](https://en.wikipedia.org/wiki/Grace_Wahba) in 1965, seeks to find a [rotation matrix](https://en.wikipedia.org/wiki/Rotation_matrix) ([special orthogonal matrix](https://en.wikipedia.org/wiki/Orthogonal_matrix)) between two coordinate systems from a set of (weighted) vector observations. Solutions to Wahba's problem are often used in [satellite](https://en.wikipedia.org/wiki/Satellite) [attitude determination](https://en.wikipedia.org/wiki/Attitude_determination) utilising sensors such as [magnetometers](https://en.wikipedia.org/wiki/Magnetometer) and multi-antenna [GPS receivers](https://en.wikipedia.org/wiki/Global_Positioning_System). The cost function that Wahba's problem seeks to minimise is as follows:

  for

where  is the *k*-th 3-vector measurement in the reference frame,  is the corresponding *k*-th 3-vector measurement in the body frame and  is a 3 by 3 rotation matrix between the coordinate frames.<sup>[\[1\]](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_note-1)</sup>
 is an optional set of weights for each observation.

A number of solutions to the problem have appeared in literature, notably Davenport's q-method,[\[2\]](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_note-2)[QUEST](https://en.wikipedia.org/wiki/Quaternion_estimator_algorithm) and methods based on the [singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition) (SVD). Several methods for solving Wahba's problem are discussed by Markley and Mortari.

This is an alternative formulation of the [orthogonal Procrustes problem](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem) (consider all the vectors multiplied by the square-roots of the corresponding weights as columns of two matrices with *N* columns to obtain the alternative formulation). A compact and elegant derivation can be found in Appel (2015).[\[3\]](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_note-3)

## Solution via SVD

\[
[edit](https://en.wikipedia.org/w/index.php?title=Wahba%27s_problem&action=edit&section=1)\]

One solution can be found using a singular value decomposition (SVD).

1\. Obtain a matrix as follows:

2\. Find the [singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition) of

3\. The rotation matrix is simply:

where

## Geometric interpretation using quaternion circles

\[
[edit](https://en.wikipedia.org/w/index.php?title=Wahba%27s_problem&action=edit&section=2)\]

A geometric interpretation of Wahba’s problem using unit quaternions was presented by Liu, et al. (2026)[\[4\]](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_note-:1-4)

For unit vector observations, each correspondence defines a circle of admissible quaternions, called a ''quaternion circle''. To see this, choose any unit quaternion whose rotation maps to . Every other rotation satisfying this correspondence is obtained by subsequently rotating about . With scalar-first quaternions and Hamilton multiplication , the corresponding quaternion can therefore be written asQuaternion multiplication preserves norms, and . Thus and are orthonormal vectors in , and the complete set of admissible quaternions forms a great circle; this arises from the 2-to-1 mapping from unit quaternions to rotation matrices.

For mutually consistent observations, the solution lies at the common intersection of these circles. Two correspondences with non-collinear source vectors determine a unique rotation, represented by two antipodal intersection points. With measurement noise, the circles need not have a common intersection<sup>[\[4\]](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_note-:1-4)</sup>.

The same geometry gives a linear least-squares formulation. Let the rows of form an orthonormal basis for the orthogonal complement of the subspace spanned by and . Therefore, each exact correspondence is equivalent towhich yields a classical linear formulation subject to a unit-norm constraint.

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Wahba%27s_problem&action=edit&section=3)\]

1. [↑](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_ref-1) The rotation  in the problem's definition transforms the body frame to the reference frame. Most publications define rotation in the reverse direction, i.e. from the reference to the body frame which amounts to .
2. [↑](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_ref-2) ["Davenport's Q-method (Finding an orientation matching a set of point samples)"](https://math.stackexchange.com/q/1634113). *Mathematics Stack Exchange*. Retrieved 2020-07-23.
3. [↑](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_ref-3) Appel, M. ["Robust Spoofing Detection and Mitigation based on Direction of Arrival Estimation"](https://elib.dlr.de/99721/1/appel_ion_2015_v05.pdf) (PDF). *Ion GNSS+ 2015*. **28**.
4. [1](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_ref-:1_4-0) [2](https://en.wikipedia.org/wiki/Wahba%27s_problem#cite_ref-:1_4-1) Liu, Yinlong; Huang, Tianyu; Yang, Zhi-Xin (2026). ["Linearly Solving Robust Rotation Estimation"](https://ieeexplore.ieee.org/document/11578277/). *IEEE Transactions on Pattern Analysis and Machine Intelligence*. **48** (10): 13305–13322. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2506.11547](https://arxiv.org/abs/2506.11547). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TPAMI.2026.3707470](https://doi.org/10.1109%2FTPAMI.2026.3707470). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1939-3539](https://search.worldcat.org/issn/1939-3539).

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Wahba%27s_problem&action=edit&section=4)\]

- Wahba, G. Problem 65–1: [A Least Squares Estimate of Satellite Attitude](https://epubs.siam.org/doi/abs/10.1137/1007077), SIAM Review, 1965, 7(3), 409
- Shuster, M. D. and Oh, S. D. [Three-Axis Attitude Determination from Vector Observations](https://web.archive.org/web/20181121070028/http://www.malcolmdshuster.com/Pub_1981a_J_TRIAD-QUEST_scan.pdf), Journal of Guidance and Control, 1981, 4(1):70–77
- Markley, F. L. [Attitude Determination using Vector Observations and the Singular Value Decomposition](https://www.researchgate.net/profile/Landis_Markley/publication/243753921_Attitude_Determination_Using_Vector_Observations_and_the_Singular_Value_Decomposition/links/00463533d8a184d09d000000.pdf), Journal of the Astronautical Sciences, 1988, 38:245–258
- Markley, F. L. and Mortari, D. [Quaternion Attitude Estimation Using Vector Observations](https://web.archive.org/web/20171201030630/https://pdfs.semanticscholar.org/f151/97510b1e501876a6f6d8683ac69ab1ef8d39.pdf), Journal of the Astronautical Sciences, 2000, 48(2):359–380
- Markley, F. L. and Crassidis, J. L. [Fundamentals of Spacecraft Attitude Determination and Control](http://ancs.eng.buffalo.edu/index.php/Fundamentals_of_Spacecraft_Attitude_Determination_and_Control), Springer 2014
- Libbus, B. and Simons, G. and Yao, Y. [Rotating Multiple Sets of Labeled Points to Bring Them Into Close Coincidence: A Generalized Wahba Problem](https://www.researchgate.net/publication/313483723_Rotating_Multiple_Sets_of_Labeled_Points_to_Bring_Them_Into_Close_Coincidence_A_Generalized_Wahba_Problem), The American Mathematical Monthly, 2017, 124(2):149–160
- Lourakis, M. and Terzakis, G. [Efficient Absolute Orientation Revisited](https://www.researchgate.net/publication/326683452_Efficient_Absolute_Orientation_Revisited), IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 2018, pp. 5813-5818.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Wahba%27s_problem&action=edit&section=5)\]
