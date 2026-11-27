"""Adaptive (factorized) softmax for language models.

Replaces sampled softmax and full softmax with a factorized head that
computes log-probabilities in two stages:

    Stage 1 (upper): softmax over cluster centroids
                    P(cluster | h) = exp(U_c^T h) / sum_k exp(U_k^T h)

    Stage 2 (lower): softmax over tokens within the selected cluster
                    P(word | cluster, h) = exp(W_w^T h) / sum_v exp(W_v^T h)

    P(w | h) = P(cluster(w) | h) * P(w | cluster(w), h)

This is the classic adaptive softmax architecture from [Ba et al., 2013]
and [Merity et al., 2016], but adapted for a tied-embedding model where
the input hidden h and the word embeddings share the same weight matrix.

Architecture:
    - vocab_size is partitioned into K clusters (default: 8)
    - Each cluster has ~vocab_size/K tokens
    - The input embedding matrix self.emb (vocab_size × d_model) is shared
    - Upper weights are a subset of self.emb (one per cluster, centroid)
    - Lower weights are all remaining embeddings (per-cluster)

Cluster assignment:
    Tokens are sorted by frequency (highest first) and assigned to clusters
    in round-robin order to balance cluster sizes.  The most frequent tokens
    get their own clusters for more precise modeling.

Why adaptive softmax > sampled softmax:
    - Sampled softmax: approximate, requires negative sampling pool,
      bias correction, target removal from pool. Complexity O(N × K_neg).
    - Adaptive softmax: deterministic, no sampling noise.
      Complexity O(N × d_model × K) for upper + O(N × |cluster|) for lower.
      When K << vocab_size, this is much faster than full softmax.

Usage:
    model = Model(c)
    adaptive_head = AdaptiveSoftmaxHead(c.vocab_size, c.d_model, n_clusters=8)
    # ... training loop calls adaptive_head(hidden, targets)
"""

from __future__ import annotations

from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


def compute_neg_prob(
    token_ids: torch.Tensor,
    vocab_size: int,
    power: float = 0.75,
    smoothing: float = 1.0,
    floor: int = 0,
) -> torch.Tensor:
    """Compute unigram proposal distribution for negative sampling.

    Uses the Word2Vec tradition: ``neg_prob ∝ (count + smoothing)^power``.
    The power law down-weights frequent tokens, making negative sampling
    more informative (Mikolov et al., 2013).

    Optional count floor: tokens with raw count below ``floor`` are
    bumped to ``floor`` before the power law. This implements the
    AMX paper's recommendation to set a minimum count (32) so that
    zero-count vocab rows do not dominate as ghost-token attractors
    (Diamos blog, arXiv:1910.09362).

    Args:
        token_ids: 1-D tensor of token IDs from the dataset [N].
        vocab_size: Size of the vocabulary.
        power: Exponent for the power-law (default 0.75, per Word2Vec).
        smoothing: Additive smoothing to prevent zero probabilities
            for unseen tokens (default 1.0, per Mikolov 2013).
        floor: Minimum count per token before power-law (default 0 =
            disabled; set to 32 to match AMX paper).

    Returns:
        Normalized probability distribution [vocab_size].
    """
    # Count token frequencies
    counts = torch.bincount(token_ids, minlength=vocab_size).float()
    # Apply count floor: bump low-count tokens up to floor
    if floor > 0:
        counts = torch.maximum(counts, torch.full_like(counts, float(floor)))
    # Apply smoothing and power law
    probs = (counts + smoothing) ** power
    # Normalize to a probability distribution
    probs = probs / probs.sum()
    return probs


class AdaptiveSoftmaxHead(nn.Module):
    """Factorized softmax head with optional sampled softmax.

    The vocabulary is split into K clusters.  For each target token w:

        log p(w | h) = log p(C(w) | h) + log p(w | C(w), h)

    where C(w) is the cluster containing w, and h is the hidden state.

    When sampled_softmax is enabled, negative samples are drawn from a
    unigram proposal distribution over the corpus (AMX v1 style).  This
    reduces per-step compute from O(vocab) to O(K + n_negatives), at the
    cost of introducing ghost-token attractors for untrained vocabulary
    rows.

    Args:
        vocab_size: Total vocabulary size.
        d_model: Hidden dimension.
        n_clusters: Number of clusters (default: 8).
        cluster_sizes: Optional override — list of cluster token counts.
            If None, clusters are created equal-sized.
        tied: If True, share embeddings with model.emb (default).
        n_negatives: Number of negative samples per position (default: 0 =
            disabled; set to 128 for AMX v1 style).
        neg_pool: Negative sample pool tensor [pool_size, d_model].  If
            None, embeddings are drawn from self.emb on the fly.
        neg_prob: Unigram proposal distribution [vocab_size].  If None,
            uniform is used.

    Attributes:
        emb: Shared embedding matrix [vocab_size, d_model].
        cluster_assign: Tensor [vocab_size] mapping token ID → cluster ID.
        cluster_members: List of tensors, one per cluster, listing member token IDs.
        cluster_centroids: [n_clusters, d_model] — representative embedding per cluster.
        n_clusters: Number of clusters.
        n_negatives: Number of negative samples (0 = disabled).
        neg_pool: Negative sample pool [pool_size, d_model] or None.
        neg_prob: Unigram proposal [vocab_size] or None.
        rng: Per-instance RNG for negative sampling.
    """

    def __init__(
        self,
        vocab_size: int,
        d_model: int,
        n_clusters: int = 8,
        cluster_sizes: Optional[list[int]] = None,
        tied: bool = True,
        n_negatives: int = 0,
        neg_pool: Optional[torch.Tensor] = None,
        neg_prob: Optional[torch.Tensor] = None,
    ) -> None:
        super().__init__()
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.n_clusters = n_clusters
        self.tied = tied
        self.n_negatives = n_negatives
        self.rng = torch.Generator(device="cpu")

        # Create cluster assignments
        if cluster_sizes is None:
            # Equal-size clusters
            base_size = vocab_size // n_clusters
            remainder = vocab_size % n_clusters
            cluster_sizes = [base_size + (1 if i < remainder else 0) for i in range(n_clusters)]
        else:
            assert sum(cluster_sizes) == vocab_size, (
                f"Cluster sizes {cluster_sizes} sum to {sum(cluster_sizes)}, expected {vocab_size}"
            )
            self.n_clusters = len(cluster_sizes)

        self.cluster_sizes = cluster_sizes

        # Build cluster-to-token mapping
        self.register_buffer("cluster_assign", torch.zeros(vocab_size, dtype=torch.long))
        self.cluster_members: list[list[int]] = [[] for _ in range(self.n_clusters)]

        offset = 0
        for cluster_id, size in enumerate(cluster_sizes):
            token_ids = list(range(offset, offset + size))
            self.cluster_members[cluster_id] = token_ids
            self.cluster_assign[offset : offset + size] = cluster_id
            offset += size

        # Negative sampling state
        if neg_pool is not None:
            self.register_buffer("neg_pool", neg_pool)
        else:
            self.neg_pool = None
        # neg_prob is set in set_embeddings() — keep a zero placeholder here
        # for the __init__ path where set_embeddings hasn't been called yet.
        self.register_buffer("neg_prob", torch.zeros(vocab_size))

        # Cluster centroids: the first token in each cluster represents it
        # (or we can use the mean of all embeddings in the cluster)
        # We'll use the mean of embeddings once they're initialized

    def set_embeddings(self, emb: torch.Tensor, neg_prob: Optional[torch.Tensor] = None) -> None:
        """Set the shared embedding matrix and compute centroids.

        Args:
            emb: Embedding tensor [vocab_size, d_model].
            neg_prob: Unigram proposal distribution [vocab_size].
                If provided, stored as a register_buffer for negative sampling.
        """
        if self.tied:
            # Share the model's embedding parameter directly.
            # Convert to nn.Parameter so it appears in named_parameters(),
            # but keep the same underlying tensor so gradients update both
            # the model's tied_logits() and the adaptive head in lockstep.
            self.emb = emb if isinstance(emb, nn.Parameter) else nn.Parameter(emb)
        else:
            # Separate weights (not used in tied model)
            self.emb = nn.Parameter(emb.clone())

        # Compute centroids as mean embedding per cluster — detach to break
        # the graph link to the original embedding tensor.
        centroids = []
        for cluster_id in range(self.n_clusters):
            members = torch.tensor(self.cluster_members[cluster_id], device=emb.device)
            cluster_emb = emb[members]  # [size, d]
            centroid = cluster_emb.mean(dim=0).detach()  # [d]
            centroids.append(centroid)

        self.register_buffer("centroids", torch.stack(centroids))  # [K, d]

        # Store neg_prob as a buffer so it survives checkpoints and device moves.
        if neg_prob is not None:
            self.register_buffer("neg_prob", neg_prob)
        else:
            self.register_buffer("neg_prob", torch.zeros(self.vocab_size))

    def forward(
        self,
        hidden: torch.Tensor,
        targets: torch.Tensor,
    ) -> torch.Tensor:
        """Compute adaptive softmax negative log-likelihood.

        Args:
            hidden: Hidden states [N, d_model].
            targets: Target token IDs [N].

        Returns:
            Scalar negative log-likelihood.
        """
        N = hidden.shape[0]
        device = hidden.device

        # Get cluster assignments and per-target centroids
        clusters = self.cluster_assign[targets]  # [N]
        batch_centroids = self.centroids[clusters]  # [N, d]

        # Stage 1: Upper softmax over clusters
        # logits_upper: [N, K]
        upper_logits = hidden @ batch_centroids.t()  # [N, d] @ [K, d]^T → [N, K]
        log_probs_upper = F.log_softmax(upper_logits, dim=-1)  # [N, K]

        # Get log probability of the correct cluster
        cluster_log_probs = log_probs_upper.gather(1, clusters[:, None]).squeeze(-1)  # [N]

        # Stage 2: Lower softmax over tokens within the correct cluster
        # Compute log probabilities for all tokens in each target's cluster
        # and extract the probability of the target token

        log_probs_lower = []
        for cluster_id in range(self.n_clusters):
            # Find positions where this cluster is the target
            mask = clusters == cluster_id
            if not mask.any():
                continue

            cluster_h = hidden[mask]  # [M, d]
            cluster_targets = targets[mask]  # [M]

            # Get embeddings for this cluster — clone to avoid in-place
            # update corruption when optimizer.step() modifies self.emb.
            cluster_emb = self.emb[self.cluster_members[cluster_id]].clone()  # [size, d]

            # Compute logits for all tokens in cluster
            logits_lower = cluster_h @ cluster_emb.t()  # [M, size]
            log_probs_lower_cluster = F.log_softmax(logits_lower, dim=-1)  # [M, size]

            # Map target token IDs to indices within this cluster
            token_to_idx = {int(tid): idx for idx, tid in enumerate(self.cluster_members[cluster_id])}
            local_indices = torch.tensor(
                [token_to_idx[int(tid)] for tid in cluster_targets],
                device=device,
            )

            # Extract log probabilities of correct tokens
            cluster_lp = log_probs_lower_cluster.gather(1, local_indices[:, None]).squeeze(-1)  # [M]
            log_probs_lower.append(cluster_lp)

        # Combine stage 1 and stage 2
        total_log_probs = cluster_log_probs + torch.cat(log_probs_lower)  # [N]

        # Return mean negative log-likelihood
        return -total_log_probs.mean()

    def forward_sampled(
        self,
        hidden: torch.Tensor,
        targets: torch.Tensor,
    ) -> torch.Tensor:
        """Sampled-softmax loss on top of the adaptive head.

        Computes the log-probability of the positive token using the
        factorized head (upper + lower), then subtracts a noise-contrastive
        estimate from N negative samples drawn from a unigram proposal
        distribution.

        Loss = -log p(positive) + (1/N) * sum_j log exp(logit(neg_j))

        This is the AMX v1 training recipe: adaptive head for the positive,
        unigram negatives for the noise.

        Args:
            hidden: Hidden states [N, d_model].
            targets: Target token IDs [N].

        Returns:
            Scalar sampled softmax loss.
        """
        N = hidden.shape[0]
        device = hidden.device
        n_neg = self.n_negatives

        # --- Positive: factorized head (upper + lower) ---
        clusters = self.cluster_assign[targets]  # [N]
        batch_centroids = self.centroids[clusters]  # [N, d]

        # Upper: softmax over clusters
        upper_logits = hidden @ batch_centroids.t()  # [N, K]
        log_probs_upper = F.log_softmax(upper_logits, dim=-1)  # [N, K]
        cluster_log_probs = log_probs_upper.gather(1, clusters[:, None]).squeeze(-1)  # [N]

        # Lower: softmax within cluster (compute for the target's cluster only)
        log_probs_lower = []
        for cluster_id in range(self.n_clusters):
            mask = clusters == cluster_id
            if not mask.any():
                continue
            cluster_h = hidden[mask]
            cluster_targets = targets[mask]
            # Clone to avoid in-place update corruption.
            cluster_emb = self.emb[self.cluster_members[cluster_id]].clone()
            logits_lower = cluster_h @ cluster_emb.t()  # [M, size]
            log_probs_lower_cluster = F.log_softmax(logits_lower, dim=-1)
            token_to_idx = {int(tid): idx for idx, tid in enumerate(self.cluster_members[cluster_id])}
            local_indices = torch.tensor(
                [token_to_idx[int(tid)] for tid in cluster_targets],
                device=device,
            )
            cluster_lp = log_probs_lower_cluster.gather(1, local_indices[:, None]).squeeze(-1)
            log_probs_lower.append(cluster_lp)

        pos_log_probs = cluster_log_probs + torch.cat(log_probs_lower)  # [N]

        # --- Negatives: unigram samples from the proposal distribution ---
        if n_neg > 0:
            prob = self.neg_prob
            if prob.sum() > 0:
                neg_tokens = torch.multinomial(prob, N * n_neg, replacement=True, generator=self.rng)
            else:
                neg_tokens = torch.randint(0, self.vocab_size, (N * n_neg,), device=device, generator=self.rng)

            neg_tokens = neg_tokens.view(N, n_neg)  # [N, n_neg]
            neg_emb = self.emb[neg_tokens].clone()  # [N, n_neg, d]
            neg_logits = (hidden[:, None, :] * neg_emb).sum(-1)  # [N, n_neg]
            # Noise contrastive estimate: mean exp(logit) over negatives
            # log-sum-exp trick for numerical stability
            max_neg = neg_logits.max(dim=-1, keepdim=True).values  # [N, 1]
            nce = max_neg.squeeze(-1) + torch.log(
                (neg_logits - max_neg).exp().sum(dim=-1) / n_neg
            )  # [N]

            # Loss = -log p(pos) + NCE
            loss = (-pos_log_probs + nce).mean()
        else:
            # Fallback to standard adaptive softmax when n_neg == 0
            return self(hidden, targets)

        return loss

    def batched_forward(
        self,
        hidden: torch.Tensor,
        targets: torch.Tensor,
        chunk_size: int = 512,
    ) -> torch.Tensor:
        """Chunked version of forward for memory efficiency.

        Args:
            hidden: Hidden states [N, d_model].
            targets: Target token IDs [N].
            chunk_size: Number of positions to process per chunk.

        Returns:
            Scalar negative log-likelihood.
        """
        N = hidden.shape[0]
        chunks = []

        for i in range(0, N, chunk_size):
            chunk_h = hidden[i : i + chunk_size]
            chunk_t = targets[i : i + chunk_size]
            chunks.append(self(chunk_h, chunk_t))

        # Weighted average across chunks
        return sum(chunks)

    @classmethod
    def from_frequency(
        cls,
        vocab_size: int,
        d_model: int,
        freq: torch.Tensor,
        n_clusters: int = 8,
        tied: bool = True,
    ) -> "AdaptiveSoftmaxHead":
        """Create adaptive softmax head with frequency-aware clustering.

        Most frequent tokens get their own clusters for better modeling.

        Args:
            vocab_size: Total vocabulary size.
            d_model: Hidden dimension.
            freq: Token frequency counts [vocab_size].
            n_clusters: Number of clusters.
            tied: Whether to share embeddings.

        Returns:
            Configured AdaptiveSoftmaxHead.
        """
        # Sort tokens by frequency (descending)
        freq_sorted = freq.argsort(descending=True)

        # Assign tokens to clusters: most frequent tokens get separate clusters
        cluster_assign = torch.zeros(vocab_size, dtype=torch.long)
        cluster_members: list[list[int]] = [[] for _ in range(n_clusters)]

        # Give each of the top n_clusters tokens to its own cluster
        for i, token_id in enumerate(freq_sorted[:n_clusters]):
            cluster_members[i].append(token_id.item())
            cluster_assign[token_id] = i

        # Assign remaining tokens round-robin
        remaining = freq_sorted[n_clusters:]
        for i, token_id in enumerate(remaining):
            cluster_id = i % n_clusters
            cluster_members[cluster_id].append(token_id.item())
            cluster_assign[token_id] = cluster_id

        head = cls(
            vocab_size=vocab_size,
            d_model=d_model,
            n_clusters=n_clusters,
            tied=tied,
        )
        head.register_buffer("cluster_assign", cluster_assign)
        head.cluster_members = cluster_members

        return head


class AdaptiveSoftmaxModel(nn.Module):
    """Model wrapper that replaces tied softmax with adaptive softmax.

    Wraps any tied-embedding model and replaces the flat softmax readout
    with an adaptive factorized head.

    Usage:
        model = Model(config)  # existing tied-embedding model
        adapted = AdaptiveSoftmaxModel(model, n_clusters=8)
        loss = adapted.forward(input_ids, labels)  # uses adaptive softmax
    """

    def __init__(
        self,
        base_model: nn.Module,
        n_clusters: int = 8,
    ) -> None:
        super().__init__()
        self.base = base_model
        self.base_config = base_model.c  # Assume ModelConfig attribute

        # Create adaptive softmax head
        self.adaptive_head = AdaptiveSoftmaxHead(
            vocab_size=base_model.c.vocab_size,
            d_model=base_model.c.d_model,
            n_clusters=n_clusters,
            tied=True,
        )

        # Share embeddings
        if hasattr(base_model, "emb"):
            self.adaptive_head.set_embeddings(base_model.emb)

        # Preserve other model attributes
        self._aux = base_model._aux if hasattr(base_model, "_aux") else []

    def body(self, idx: torch.Tensor, mask: torch.Tensor, **kwargs) -> torch.Tensor:
        """Run model body (embedding + transformer blocks + final norm)."""
        return self.base.body(idx, mask, **kwargs)

    def forward(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        **kwargs,
    ) -> torch.Tensor:
        """Forward pass with adaptive softmax loss.

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask.

        Returns:
            Scalar adaptive softmax loss.
        """
        h = self.body(idx, mask, **kwargs).reshape(-1, self.base_config.d_model)
        t = tgt.reshape(-1)

        return self.adaptive_head(h, t)

    def moe_layers(self) -> list:
        """Forward MoE layer access to base model."""
        if hasattr(self.base, "moe_layers"):
            return self.base.moe_layers()
        return []

    def touched(self) -> list:
        """Forward expert touched access to base model."""
        if hasattr(self.base, "touched"):
            return self.base.touched()
        return []

    def _take_aux(self):
        """Forward aux loss access to base model."""
        if hasattr(self.base, "_take_aux"):
            return self.base._take_aux()
        return None
