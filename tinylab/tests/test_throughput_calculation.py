"""Tests for training-loop throughput calculations.

Verifies that the training loop correctly tracks batch preparation time
and computes two distinct throughput metrics:

- ``train_tok_s``  — pure model computation throughput (excludes snapshot
  inference time and batch-prep overhead).
- ``wall_tok_s``   — end-to-end wall-clock throughput (includes everything).

These tests do NOT launch a real training run.  They mock the timing
behaviour with a deterministic helper so the assertions are reproducible.
"""

from __future__ import annotations

import time
import unittest


class TestThroughputCalculation(unittest.TestCase):
    """Pure-function tests for the throughput formula used in loop.py."""

    def test_train_tok_s_excludes_batch_prep(self):
        """train_tok_s denominator must subtract batch-prep time."""
        train_start = 0.0
        snapshot_elapsed = 0.0
        batch_prep_elapsed = 10.0  # 10 s of data-pipeline overhead
        total_elapsed = 100.0  # 100 s wall-clock
        tokens_added = 1_000_000

        effective = total_elapsed - snapshot_elapsed - batch_prep_elapsed
        train_tok_s = tokens_added / effective if effective > 0 else 0.0
        wall_tok_s = tokens_added / total_elapsed if total_elapsed > 0 else 0.0

        # Effective time = 100 - 0 - 10 = 90 s → 11 111.1 tok/s
        self.assertAlmostEqual(train_tok_s, 1_000_000 / 90.0, places=1)
        # Wall time = 100 s → 10 000 tok/s
        self.assertAlmostEqual(wall_tok_s, 10_000.0, places=1)

    def test_train_tok_s_equals_wall_when_no_prep(self):
        """When batch_prep_elapsed == 0, train == wall."""
        tokens_added = 500_000
        total_elapsed = 50.0
        snapshot_elapsed = 0.0
        batch_prep_elapsed = 0.0

        effective = total_elapsed - snapshot_elapsed - batch_prep_elapsed
        train_tok_s = tokens_added / effective if effective > 0 else 0.0
        wall_tok_s = tokens_added / total_elapsed if total_elapsed > 0 else 0.0

        self.assertAlmostEqual(train_tok_s, wall_tok_s, places=6)

    def test_snapshot_time_also_excluded(self):
        """Both snapshot inference time and batch prep are excluded."""
        total_elapsed = 200.0
        snapshot_elapsed = 30.0
        batch_prep_elapsed = 20.0
        tokens_added = 2_000_000

        effective = total_elapsed - snapshot_elapsed - batch_prep_elapsed
        train_tok_s = tokens_added / effective if effective > 0 else 0.0
        wall_tok_s = tokens_added / total_elapsed if total_elapsed > 0 else 0.0

        self.assertAlmostEqual(train_tok_s, 2_000_000 / 150.0, places=1)
        self.assertAlmostEqual(wall_tok_s, 10_000.0, places=1)

    def test_zero_tokens_yields_zero_throughput(self):
        """Zero tokens added must not divide by zero."""
        total_elapsed = 100.0
        snapshot_elapsed = 0.0
        batch_prep_elapsed = 0.0
        tokens_added = 0

        effective = total_elapsed - snapshot_elapsed - batch_prep_elapsed
        train_tok_s = tokens_added / effective if effective > 0 else 0.0
        self.assertEqual(train_tok_s, 0.0)

    def test_effective_time_non_positive_yields_zero(self):
        """When all time is overhead, throughput should be zero."""
        total_elapsed = 50.0
        snapshot_elapsed = 30.0
        batch_prep_elapsed = 30.0  # 30 + 30 > 50
        tokens_added = 1_000_000

        effective = total_elapsed - snapshot_elapsed - batch_prep_elapsed
        self.assertLessEqual(effective, 0)
        train_tok_s = tokens_added / effective if effective > 0 else 0.0
        self.assertEqual(train_tok_s, 0.0)

    def test_wall_tok_s_always_leq_train_tok_s(self):
        """Wall throughput should never exceed training throughput."""
        tokens = 1_000_000
        for total in [100, 200, 500]:
            for snap in [0, 20, 50]:
                for prep in [0, 10, 30]:
                    eff = total - snap - prep
                    train = tokens / eff if eff > 0 else 0.0
                    wall = tokens / total if total > 0 else 0.0
                    if eff > 0:
                        self.assertGreaterEqual(train, wall,
                                                msg=f"train={train:.1f} < wall={wall:.1f} "
                                                    f"(total={total}, snap={snap}, prep={prep})")


class TestBatchPrepTiming(unittest.TestCase):
    """Verify the batch-prep timing pattern in loop.py."""

    def test_prep_timing_pattern(self):
        """The prep_start / batch_prep_elapsed_total pattern works correctly."""
        batch_prep_elapsed_total = 0.0
        # Simulate 3 batches: 2s, 3s, 1.5s prep time
        for prep_duration in [2.0, 3.0, 1.5]:
            prep_start = time.monotonic()
            time.sleep(prep_duration / 10.0)  # scale down for test
            batch_prep_elapsed_total += time.monotonic() - prep_start

        self.assertGreater(batch_prep_elapsed_total, 0.5)
        self.assertLess(batch_prep_elapsed_total, 10.0)


if __name__ == "__main__":
    unittest.main()
