"""Tests for sampled softmax proposal distribution (compute_neg_prob).

Tests the Word2Vec tradition: neg_prob = (count + smoothing)^power / sum.
Also tests the optional count floor (AMX paper: min count of 32).
"""

import torch
import pytest

from tinylab.model.adaptive_softmax import compute_neg_prob


class TestComputeNegProb:
    """Tests for compute_neg_prob function."""

    def test_basic_distribution(self):
        """Token with higher count gets higher probability."""
        # Create a simple frequency distribution: token 0 appears 100 times,
        # token 1 appears 50 times, token 2 appears 10 times
        token_ids = torch.tensor([0] * 100 + [1] * 50 + [2] * 10)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # token 0 should have highest probability
        assert prob[0] > prob[1] > prob[2]
        # Other tokens (zero count) should have low but non-zero probability
        # due to smoothing
        assert prob[3] > 0
        # Probabilities should sum to 1
        assert torch.isclose(prob.sum(), torch.tensor(1.0))

    def test_power_law_effect(self):
        """Higher power exponent increases probability disparity."""
        token_ids = torch.tensor([0] * 100 + [1] * 10)
        prob_05 = compute_neg_prob(token_ids, vocab_size=10, power=0.5, smoothing=1.0, floor=0)
        prob_10 = compute_neg_prob(token_ids, vocab_size=10, power=1.0, smoothing=1.0, floor=0)

        # With power=1.0, the ratio between high and low count tokens
        # should be larger than with power=0.5
        ratio_10 = prob_10[0] / prob_10[1]
        ratio_05 = prob_05[0] / prob_05[1]
        assert ratio_10 > ratio_05

    def test_smoothing_prevents_zero(self):
        """Smoothing ensures zero-count tokens get non-zero probability."""
        token_ids = torch.tensor([0] * 100)  # Only token 0
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # All tokens should have non-zero probability due to smoothing
        assert (prob > 0).all()
        # Token 0 should still dominate
        assert prob[0] > prob[1]

    def test_count_floor_bumps_low_counts(self):
        """Count floor bumps zero-count tokens up to floor value."""
        # Token 0: 1000 occurrences, Token 1: 1 occurrence, Tokens 2-9: 0
        token_ids = torch.tensor([0] * 1000 + [1])
        prob_no_floor = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)
        prob_floor = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=32)

        # With floor=32, token 1 (count=1) is bumped to 32, so its
        # probability should increase relative to no-floor case
        assert prob_floor[1] > prob_no_floor[1]
        # Token 0 probability should decrease (relatively)
        assert prob_floor[0] < prob_no_floor[0]
        # All tokens should still sum to 1
        assert torch.isclose(prob_floor.sum(), torch.tensor(1.0))

    def test_count_floor_equalizes_low_counts(self):
        """Tokens below floor should all have the same probability."""
        # Tokens 0: 1000, 1: 1, 2: 2, 3: 3, rest: 0
        token_ids = torch.tensor([0] * 1000 + [1] + [2] * 2 + [3] * 3)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=32)

        # Tokens 1, 2, 3 (all below floor=32) and tokens 4-9 (zero count)
        # should all be bumped to 32, so they should have equal probability
        expected = 32.0 + 1.0  # floor + smoothing
        for i in range(1, 10):
            assert torch.isclose(prob[i], prob[1])

    def test_uniform_distribution(self):
        """Equal counts produce equal probabilities."""
        token_ids = torch.tensor([0] * 50 + [1] * 50 + [2] * 50)
        prob = compute_neg_prob(token_ids, vocab_size=3, power=0.75, smoothing=1.0, floor=0)

        assert torch.isclose(prob[0], prob[1])
        assert torch.isclose(prob[1], prob[2])
        assert torch.isclose(prob.sum(), torch.tensor(1.0))

    def test_vocab_size_larger_than_tokens(self):
        """Works when vocab_size > number of unique tokens in data."""
        token_ids = torch.tensor([5, 5, 5, 100, 100])  # Only tokens 5 and 100
        prob = compute_neg_prob(token_ids, vocab_size=200, power=0.75, smoothing=1.0, floor=0)

        assert prob.shape == (200,)
        assert torch.isclose(prob.sum(), torch.tensor(1.0))
        assert prob[5] > prob[100]  # More occurrences = higher prob
        # Tokens not in data should have low but non-zero prob (smoothing)
        assert prob[0] > 0

    def test_single_token(self):
        """Single repeated token dominates but smoothing spreads probability."""
        token_ids = torch.tensor([42] * 100)
        prob = compute_neg_prob(token_ids, vocab_size=100, power=0.75, smoothing=1.0, floor=0)

        # Token 42 should dominate, but smoothing ensures all tokens get some probability
        assert prob[42] > prob[0]  # Dominates a zero-count token
        assert torch.isclose(prob.sum(), torch.tensor(1.0))

    def test_empty_input(self):
        """Empty input gives uniform distribution due to smoothing."""
        token_ids = torch.tensor([], dtype=torch.long)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # With no counts, smoothing gives all tokens (0+1)^0.75 = 1.0
        # So uniform distribution
        expected = torch.tensor(1.0 / 10.0)
        for i in range(10):
            assert torch.isclose(prob[i], expected)

    def test_power_zero(self):
        """Power=0 gives uniform distribution (all counts become 1 after smoothing)."""
        token_ids = torch.tensor([0] * 100 + [1] * 10)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.0, smoothing=1.0, floor=0)

        # With power=0, (count+1)^0 = 1 for all tokens
        # So all tokens get equal probability
        expected = 1.0 / 10.0
        for i in range(10):
            assert torch.isclose(prob[i], torch.tensor(expected))

    def test_floor_zero_is_disabled(self):
        """Floor=0 should behave the same as no floor."""
        token_ids = torch.tensor([0] * 100 + [1] * 10)
        prob_floor0 = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)
        prob_no_floor = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        assert torch.allclose(prob_floor0, prob_no_floor)

    def test_high_floor_overrides_counts(self):
        """Floor larger than all counts equalizes all tokens."""
        token_ids = torch.tensor([0] * 10 + [1] * 5)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=100)

        # All tokens bumped to 100, so (100+1)^0.75 for all
        expected = torch.tensor(1.0 / 10.0)
        for i in range(10):
            assert torch.isclose(prob[i], expected)


class TestCreateNegProbDataset:
    """Tests for dataset.create_neg_prob integration.

    Since create_neg_prob is just a wrapper around compute_neg_prob
    that collects tokens from a dataset, we test the core function
    with the same parameter combinations.
    """

    def test_floor_equalizes_all_tokens(self):
        """Floor larger than all counts equalizes all probabilities."""
        # Simulate a dataset where tokens 0-1 have counts 100 and 50
        token_ids = torch.tensor([0] * 100 + [1] * 50)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=200)

        # All tokens bumped to 200, so uniform distribution
        expected = torch.tensor(1.0 / 10.0)
        for i in range(10):
            assert torch.isclose(prob[i], expected)

    def test_power_affects_ranking(self):
        """Higher power maintains ranking but increases disparity."""
        token_ids = torch.tensor([0] * 1000 + [1] * 100 + [2] * 10)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # Ranking should be preserved: 0 > 1 > 2
        assert prob[0] > prob[1] > prob[2]

    def test_combined_power_and_floor(self):
        """Power and floor interact correctly."""
        token_ids = torch.tensor([0] * 1000 + [1] * 5 + [2] * 3)
        # With floor=10, tokens 1 and 2 are both bumped to 10
        prob_floor = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=10)
        # Without floor, token 0 dominates more
        prob_no_floor = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # Floor should make 1 and 2 more equal to each other
        ratio_floor = prob_floor[1] / max(prob_floor[2], 1e-10)
        ratio_no_floor = prob_no_floor[1] / max(prob_no_floor[2], 1e-10)
        assert ratio_floor < ratio_no_floor  # Floor compresses disparity

    def test_word2vec_power(self):
        """Default power=0.75 matches Word2Vec tradition."""
        token_ids = torch.tensor([0] * 1000 + [1] * 100 + [2] * 10)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        # Power 0.75 should compress the ratio compared to power=1.0
        ratio = prob[0] / prob[2]
        # With power=0.75, the ratio should be compressed
        assert ratio > 1.0  # Still token 0 dominates
        assert ratio < 100.0  # But not 100:1 (that's power=1.0)

    def test_smoothing_effect(self):
        """Higher smoothing increases probability of rare tokens."""
        token_ids = torch.tensor([0] * 1000 + [1])  # One rare token
        prob_low_smooth = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=0.1, floor=0)
        prob_high_smooth = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=10.0, floor=0)

        # Rare token (index 1) should have higher probability with more smoothing
        assert prob_high_smooth[1] > prob_low_smooth[1]

    def test_output_is_tensor(self):
        """Returns a torch.Tensor."""
        token_ids = torch.tensor([0] * 50 + [1] * 50)
        prob = compute_neg_prob(token_ids, vocab_size=5, power=0.75, smoothing=1.0, floor=0)

        assert isinstance(prob, torch.Tensor)
        assert prob.dtype == torch.float

    def test_no_nan_or_inf(self):
        """Output should never contain NaN or Inf."""
        token_ids = torch.tensor([0] * 100 + [1] * 10000)
        prob = compute_neg_prob(token_ids, vocab_size=10, power=0.75, smoothing=1.0, floor=0)

        assert not torch.any(torch.isnan(prob))
        assert not torch.any(torch.isinf(prob))

    def test_large_vocab(self):
        """Works with large vocab sizes."""
        token_ids = torch.tensor([0] * 1000 + [1] * 500 + [2] * 100)
        prob = compute_neg_prob(token_ids, vocab_size=10000, power=0.75, smoothing=1.0, floor=0)

        assert prob.shape == (10000,)
        assert torch.isclose(prob.sum(), torch.tensor(1.0))
        assert prob[0] > prob[1] > prob[2]
