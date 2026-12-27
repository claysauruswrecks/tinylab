---
source_url: https://x.com/whyarethis/status/2136565382261719402 ; https://github.com/project-89/llama.cpp-fold/blob/fold-kv/FOLD_RUNTIME_README.md
ingested: 2026-12-27
sha256: 357ecb150a770ae574de538d4ef36c069868151e70959d146676bc100f8e5a9d
---

**The screenshots formalize a geometric “binary-counter monoid” KV-cache folding scheme** (called flat inference / Fold-KV by @whyarethis / project-89). Tokens act as rotational directions in \(SO(d)\). Similar or temporally adjacent tokens fold into logarithmic “octave-aged” summary bins via monoid aggregation of moments; the active (hot) cache stays \(W + O(\log T)\) while a cold host mirror supports reversible unfold of exact spans on demand. The SFourdrinier post’s “sample the tail” points at the unfold/retrieval step that pulls detailed (tail) information out of compressed bins when a query needs it.[](<https://x.com/whyarethis/status/2136565382261719402>)[](<https://github.com/project-89/llama.cpp-fold/blob/fold-kv/FOLD_RUNTIME_README.md>)

### Core geometric folding (first image)

The dominant structure is RoPE-style rotations in the special orthogonal group:

\[
R(p) := \bigoplus_{m=1}^{d/2}
\begin{pmatrix}
\cos(p\theta_m) & -\sin(p\theta_m)\\
\sin(p\theta_m) & \cos(p\theta_m)
\end{pmatrix}
\in SO(d).
\]

Relative rotations \(R(\hat{p}_i(t))\) and \(R(\hat{p}_i(j))\) are applied to pre-rotated query/key vectors \(q^{(0)}, k^{(0)}\). The attention-like output is then

\[
y_t = \frac{1}{Z_t}\Biggl(
\sum_{j\in\mathcal{H}_t\cup\mathcal{U}_t}
\exp\Bigl(\tfrac{1}{\sqrt{d}}\langle R(\hat{p}_i(t))q_i^{(0)},R(\hat{p}_i(j))k_j^{(0)}\rangle\Bigr)\hat{v}_j
+
\sum_{b\in\mathcal{M}_t}
m_b\exp\bigl(\ldots+\Delta_b\bigr)\bar{v}_b
\Biggr),
\]

where \(\mathcal{H}_t\) is a local exact window, \(\mathcal{U}_t = \bigcup_{b\in\mathcal{B}_t}b\) are selected summary bins, and \(m_b\) is the monoid mass (count / log-mass) of bin \(b\).

Bin selection itself is an argmax over subsets:

\[
\mathcal{B}_t = \arg\max_{\mathcal{B}\subseteq\mathcal{C}_t,\,|\mathcal{B}|=\min(k,|\mathcal{C}_t|)}
\sum_{b\in\mathcal{B}}\max_{g\in G_h}\bigl\langle q_{t,g}^{(0)},\Pi_B Q_4(\|u\|_b\hat{u}_b)\bigr\rangle.
\]

\(\mathcal{C}_t\) is the candidate set of octave bins whose age/position indices follow a binary-counter layout (\(s_t = S + b_t B\), block size \(B\), window \(W_B\)). When a bin fills it folds into the next higher octave via monoid addition of moments (mean, second-moment curvature, log-mass), keeping the number of active bins \(\lfloor\log_2 T\rfloor+1\). This is exactly the “binary-counter monoid” described in the implementation: additive structure + monoid inverse for exact moment subtraction on unfold.[](<https://github.com/project-89/llama.cpp-fold/blob/fold-kv/FOLD_RUNTIME_README.md>)

The local window \(\mathcal{H}_t = [0,\min(S,t+1))\cup[s_t,t]\) plus the logarithmic global bins yields the claimed flat memory \(W+O(\log T)\).

### Second image: error bounds, hardness, and sampling

The denser second screenshot is a formal analysis layer (error propagation, complexity, and sampling). Visible fragments include:

- Reconstruction / residual norms \(\|\hat{N}-Dz\|_2+E+E_D\|z\|_2+\ldots\) and KL-style terms \(\rho_*=\mathbb{E}_{p_{0,4}}(e^t-1-t)=\exp(D_{\mathrm{KL}}(\ldots))-1\).
- Implications of the form \((\mathrm{Pr}[\|\hat{y}-y\|_2\le\epsilon\|y\|_2]\wedge t_{\mathrm{dec}}=O(n^{1-\kappa}))\implies\neg\mathrm{SETH}\), suggesting that unstructured exact reconstruction or naïve long-context matching is hard under the Strong Exponential Time Hypothesis, so the structured monoid + selective unfold is the efficient route.
- Cryptographic/hash elements (\(\chi=\mathrm{SHA256}[\mathrm{hdr}\|K\|V]\)) and SVD/projections for bin quality or content-addressed lookup.
- Sampling / Bernoulli and covariance terms that bound the variance of the folded summaries and the probability of successfully retrieving a buried span (the “tail”).

In practice the unfold step (“sample the tail”) works by cosine-index lookup on a host-side cold mirror; when a query matches, a \(\pm N\) exact span is re-uploaded, its moments are subtracted from the owning bin via the monoid inverse, and the bin’s log-mass is driven to \(-\infty\) so it is not double-counted. Lossy mode alone drops needles; the reversible path recovers them at 100 % up to 128 k in the reported experiments.[](<https://github.com/project-89/llama.cpp-fold/blob/fold-kv/FOLD_RUNTIME_README.md>)

### Summary of the mathematics

- **Geometry**: Tokens \(\leftrightarrow\) rotations in \(SO(d)\); folding = monoid aggregation of rotated moments; relative RoPE is preserved inside each bin.
- **Data structure**: Binary-counter / LSM-style octave bins \(\Rightarrow\) \(O(\log T)\) summaries + fixed exact window \(W\).
- **Inference**: Attention aggregates local exact tokens + mass-weighted bin summaries; on demand the tail is sampled/unfolded by exact moment subtraction.
- **Complexity / correctness**: Active memory \(W+O(\log T)\); formal bounds (and SETH-style hardness of naïve alternatives) appear in the second page.

The live implementation (binary-counter monoid, moment subtraction, cold-mirror unfold, 1 M-token flat runs on M1 Max) is in the project-89/llama.cpp-fold repository; the screenshots are the corresponding dense mathematical spine.
