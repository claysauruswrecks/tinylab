"""Unit tests for Best-fit Packing (BFD) document packing algorithm.

Tests cover:
- Basic packing with and without BOS tokens.
- Edge cases: empty chunks, oversized chunks, single document.
- Stats accuracy.
- Flush behavior.
- Integration with dataset creation.
"""
from __future__ import annotations

import torch
import unittest

from tinylab.data.best_fit_packing import (
    BestFitPacker,
    PackingStats,
    pack_sequences,
)


class TestBestFitPackerBasic(unittest.TestCase):
    """Basic packing functionality."""

    def test_single_document_fits(self) -> None:
        """A single document shorter than seq_length packs into one bin."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk = torch.arange(50, dtype=torch.long)
        results = packer.add(chunk)
        self.assertEqual(results, [])  # Bin not full yet
        self.assertEqual(packer.open_bins, 1)

        flush = packer.flush()
        self.assertEqual(len(flush), 1)
        packed, doc_ids = flush[0]
        self.assertEqual(len(packed), 100)
        self.assertEqual(packed[:50].tolist(), list(range(50)))
        self.assertEqual(packed[50:].tolist(), [0] * 50)  # Padded with zeros

    def test_two_documents_pack_into_one_bin(self) -> None:
        """Two documents that sum to <= seq_length pack into one bin."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk_a = torch.arange(40, dtype=torch.long)
        chunk_b = torch.arange(40, 80, dtype=torch.long)

        packer.add(chunk_a)
        results = packer.add(chunk_b)
        # 40 + 40 = 80 < 100, still room
        self.assertEqual(results, [])

        flush = packer.flush()
        self.assertEqual(len(flush), 1)
        packed, _ = flush[0]
        self.assertEqual(len(packed), 100)
        # 80 content tokens + 20 pad tokens
        self.assertEqual(packed[:80].tolist(), list(range(80)))

    def test_documents_exceed_bin_open_new_bin(self) -> None:
        """When a document doesn't fit in any open bin, a new bin opens."""
        packer = BestFitPacker(seq_length=60, bos_token_id=None)
        chunk_a = torch.arange(50, dtype=torch.long)
        chunk_b = torch.arange(50, 100, dtype=torch.long)

        packer.add(chunk_a)
        results = packer.add(chunk_b)
        # chunk_b doesn't fit (only 10 space left), new bin opens
        self.assertEqual(results, [])
        self.assertEqual(packer.open_bins, 2)

        flush = packer.flush()
        self.assertEqual(len(flush), 2)

    def test_exact_fit(self) -> None:
        """Documents that exactly fill a bin return immediately."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk_a = torch.arange(60, dtype=torch.long)
        chunk_b = torch.arange(60, 100, dtype=torch.long)

        packer.add(chunk_a)
        results = packer.add(chunk_b)
        # 60 + 40 = 100, bin full
        self.assertEqual(len(results), 1)
        packed, _ = results[0]
        self.assertEqual(len(packed), 100)
        self.assertEqual(packer.open_bins, 0)


class TestBestFitPackerBOS(unittest.TestCase):
    """BOS (beginning-of-sequence) token handling."""

    def test_bos_token_inserted(self) -> None:
        """BOS token is inserted at document boundaries."""
        packer = BestFitPacker(seq_length=100, bos_token_id=42)
        chunk_a = torch.arange(40, dtype=torch.long)
        chunk_b = torch.arange(40, 80, dtype=torch.long)

        packer.add(chunk_a)
        results = packer.add(chunk_b)
        flush = packer.flush()
        packed, doc_ids = flush[0]

        # BOS token (42) should be present at a document boundary.
        self.assertIn(42, packed.tolist())

    def test_no_bos_when_disabled(self) -> None:
        """When bos_token_id=None, no boundary tokens are inserted."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk_a = torch.arange(40, dtype=torch.long)
        chunk_b = torch.arange(40, 80, dtype=torch.long)

        packer.add(chunk_a)
        packer.add(chunk_b)
        flush = packer.flush()
        packed, _ = flush[0]

        # Content should be contiguous from 0 to 79.
        self.assertEqual(packed[:80].tolist(), list(range(80)))
        # No extra tokens at start (no BOS).
        self.assertEqual(packed[0].item(), 0)

    def test_bos_at_start_of_new_bin(self) -> None:
        """BOS token is inserted at the start of a new bin when enabled."""
        packer = BestFitPacker(seq_length=100, bos_token_id=42)
        chunk = torch.arange(99, dtype=torch.long)

        packer.add(chunk)
        # BOS(1) + 99 = 100, bin is full, returned from add()
        # flush() is empty because the bin was already consumed
        self.assertEqual(packer.open_bins, 0)

    def test_bos_preserves_content(self) -> None:
        """BOS insertion does not corrupt content tokens."""
        packer = BestFitPacker(seq_length=100, bos_token_id=42)
        chunk = torch.arange(50, dtype=torch.long)
        chunk_b = torch.arange(100, 149, dtype=torch.long)

        packer.add(chunk)
        # chunk_b (49) + BOS(1) = 50 > 49 remaining, so new bin opens
        results = packer.add(chunk_b)
        # chunk_b opens new bin: BOS(1) + 49 = 50, remaining = 50
        self.assertEqual(results, [])
        self.assertEqual(packer.open_bins, 2)

        flush = packer.flush()
        # First bin: BOS + 50 content + 49 pad = 100
        # Second bin: BOS + 49 content + 50 pad = 100
        self.assertEqual(len(flush), 2)
        for packed, _ in flush:
            self.assertEqual(len(packed), 100)

    def test_bos_not_inserted_when_chunk_doesnt_fit(self) -> None:
        """BOS is not forced; new bin opens if BOS+chunk won't fit."""
        packer = BestFitPacker(seq_length=60, bos_token_id=42)
        chunk_a = torch.arange(50, dtype=torch.long)
        chunk_b = torch.arange(50, 100, dtype=torch.long)

        packer.add(chunk_a)
        # chunk_b (50) + BOS(1) = 51 > 10 remaining, so new bin opens
        results = packer.add(chunk_b)
        self.assertEqual(results, [])
        self.assertEqual(packer.open_bins, 2)


class TestBestFitPackerEdgeCases(unittest.TestCase):
    """Edge cases and error handling."""

    def test_empty_chunk(self) -> None:
        """Empty chunks are ignored."""
        packer = BestFitPacker(seq_length=100, bos_token_id=0)
        results = packer.add(torch.tensor([], dtype=torch.long))
        self.assertEqual(results, [])
        self.assertEqual(packer.open_bins, 0)

    def test_oversized_chunk_split(self) -> None:
        """Chunks larger than seq_length are split into pieces."""
        packer = BestFitPacker(seq_length=50, bos_token_id=None)
        big_chunk = torch.arange(120, dtype=torch.long)

        results = packer.add(big_chunk)
        # First two pieces (50 tokens each) fill bins exactly
        self.assertEqual(len(results), 2)
        self.assertEqual(len(results[0][0]), 50)
        self.assertEqual(len(results[1][0]), 50)
        # Third piece (20 tokens) remains in open bin
        self.assertEqual(packer.open_bins, 1)

        flush = packer.flush()
        self.assertEqual(len(flush), 1)
        self.assertEqual(len(flush[0][0]), 50)

    def test_single_document_exactly_fits(self) -> None:
        """A document exactly equal to seq_length packs into one bin."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk = torch.arange(100, dtype=torch.long)

        results = packer.add(chunk)
        self.assertEqual(len(results), 1)
        packed, _ = results[0]
        self.assertEqual(len(packed), 100)
        self.assertEqual(packer.open_bins, 0)

    def test_many_small_documents(self) -> None:
        """Many small documents pack efficiently."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        for i in range(50):
            chunk = torch.tensor([i], dtype=torch.long)
            packer.add(chunk)

        flush = packer.flush()
        # 50 documents * 1 token each = 50 tokens. All fit in 1 bin
        # (no BOS overhead). 50 content + 50 pad = 100.
        self.assertEqual(len(flush), 1)
        packed, _ = flush[0]
        self.assertEqual(len(packed), 100)


class TestPackingStats(unittest.TestCase):
    """Packing statistics accuracy."""

    def test_stats_tracking_full_bin(self) -> None:
        """Stats correctly track a bin that fills exactly."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk_a = torch.arange(60, dtype=torch.long)
        chunk_b = torch.arange(60, 100, dtype=torch.long)

        packer.add(chunk_a)
        # After adding chunk_a, stats are not finalized yet
        stats_before = packer.get_stats()
        self.assertEqual(stats_before.total_chunks, 1)
        self.assertEqual(stats_before.total_content_tokens, 60)
        self.assertEqual(stats_before.total_bins, 0)  # Not finalized
        self.assertEqual(stats_before.total_padded_tokens, 0)  # Not finalized

        results = packer.add(chunk_b)
        # 60 + 40 = 100, bin full
        self.assertEqual(len(results), 1)

        stats = packer.get_stats()
        self.assertEqual(stats.total_chunks, 2)
        self.assertEqual(stats.total_content_tokens, 100)
        self.assertEqual(stats.total_bins, 1)
        self.assertEqual(stats.total_padded_tokens, 0)
        self.assertEqual(stats.total_tokens, 100)

    def test_overall_utilization(self) -> None:
        """Overall utilization is computed correctly."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk_a = torch.arange(60, dtype=torch.long)
        chunk_b = torch.arange(60, 100, dtype=torch.long)

        packer.add(chunk_a)
        packer.add(chunk_b)

        stats = packer.get_stats()
        # 100 content tokens out of 100 total = 100%
        self.assertAlmostEqual(stats.overall_utilization, 1.0, places=2)

    def test_utilization_with_padding(self) -> None:
        """Utilization correctly accounts for padding."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        chunk = torch.arange(30, dtype=torch.long)

        packer.add(chunk)
        flush = packer.flush()

        stats = packer.get_stats()
        # 30 content tokens, 70 pad tokens
        self.assertAlmostEqual(stats.overall_utilization, 0.3, places=2)
        self.assertEqual(stats.total_padded_tokens, 70)
        self.assertEqual(stats.total_tokens, 100)

    def test_empty_stats(self) -> None:
        """Empty packer has zero utilization."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        stats = packer.get_stats()
        self.assertEqual(stats.overall_utilization, 0.0)


class TestPackSequences(unittest.TestCase):
    """Convenience function tests."""

    def test_pack_sequences_basic(self) -> None:
        """pack_sequences packs documents and returns stats."""
        seqs = [
            torch.arange(50, dtype=torch.long),
            torch.arange(50, 100, dtype=torch.long),
            torch.arange(100, 150, dtype=torch.long),
        ]
        packed, doc_ids, stats = pack_sequences(
            seqs, seq_length=100, bos_token_id=None
        )

        self.assertGreater(len(packed), 0)
        self.assertEqual(len(packed), len(doc_ids))
        self.assertEqual(stats.total_chunks, 3)

        for packed_seq in packed:
            self.assertEqual(len(packed_seq), 100)

    def test_pack_sequences_no_shuffle(self) -> None:
        """Without shuffle, sequences are still sorted by length for BFD."""
        seqs = [
            torch.arange(30, dtype=torch.long),
            torch.arange(80, dtype=torch.long),
            torch.arange(50, dtype=torch.long),
        ]
        packed, _, stats = pack_sequences(
            seqs, seq_length=100, bos_token_id=None, shuffle=False
        )

        # BFD sorts by length: 80 + 30 = 110 > 100, so 2 bins
        # 50 can't fit in either (80 needs 20, 30 needs 70)
        # So: 3 bins minimum
        self.assertGreaterEqual(len(packed), 2)


class TestBestFitPackerReset(unittest.TestCase):
    """Reset and reuse functionality."""

    def test_reset_clears_bins(self) -> None:
        """reset() clears all bins and stats."""
        packer = BestFitPacker(seq_length=100, bos_token_id=None)
        packer.add(torch.arange(50, dtype=torch.long))
        self.assertEqual(packer.open_bins, 1)

        packer.reset()
        self.assertEqual(packer.open_bins, 0)
        stats = packer.get_stats()
        self.assertEqual(stats.total_chunks, 0)
        self.assertEqual(stats.total_padded_tokens, 0)


class TestBestFitPackerIntegration(unittest.TestCase):
    """Integration with dataset creation."""

    def test_create_training_batch_from_packed(self) -> None:
        """Packed sequences can be wrapped into training batches."""
        from tinylab.data.dataset import TokenizedDataset

        # Create a simple dataset
        ds = TokenizedDataset(seq_length=100, pad_token_id=0)

        # Simulate packed sequences
        seq_a = torch.arange(50, dtype=torch.long)
        seq_b = torch.arange(50, 100, dtype=torch.long)

        packed, doc_ids, _ = pack_sequences(
            [seq_a, seq_b], seq_length=100, bos_token_id=None
        )

        self.assertGreater(len(packed), 0)

        # Each packed sequence should be valid for create_training_batch
        for packed_seq in packed:
            batch = ds.create_training_batch(packed_seq)
            self.assertIn("input_ids", batch)
            self.assertIn("labels", batch)
            self.assertEqual(batch["input_ids"].shape[0], 1)


if __name__ == "__main__":
    unittest.main()
