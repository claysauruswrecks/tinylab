"""Sliding window cache — ring buffer for recurrent decoder state.

Stores full hidden states (not K/V projections) as a proxy for the
"recurrent state" in the recurrent looped transformer. Each decoder
layer maintains its own cache, appending one [B, d_model] tensor per
step and dropping oldest to maintain capacity.

Capacity is always 4 * window, but the effective window parameter
controls the O(window) sliding window behavior.
"""
from __future__ import annotations

import torch
import torch.nn as nn


class SlidingWindowCache(nn.Module):
    """Ring buffer storing full hidden states for recurrent decoder.

    Each append adds [B, d_model] and drops oldest to maintain
    capacity = 4 * window. The cache maintains O(window) state
    instead of O(seq_len) KV cache.

    Args:
        d_model: Hidden dimension size.
        window: Sliding window size (capacity = 4 * window).
    """

    def __init__(self, d_model: int, window: int) -> None:
        super().__init__()
        self.d_model = d_model
        self.window = window
        self.capacity = 4 * window
        self.reset()

    def reset(self) -> None:
        """Clear the cache."""
        self.buffer: torch.Tensor = torch.zeros(
            0, self.d_model, dtype=torch.float32
        )
        self.idx = 0

    def append(self, tensor: torch.Tensor) -> None:
        """Append [B, d_model] tensor to cache, dropping oldest if at capacity.

        Args:
            tensor: Hidden state of shape [B, d_model].
        """
        if self.capacity == 0:
            return
        B, _ = tensor.shape

        if len(self.buffer) + B > self.capacity:
            # Overwrite oldest; compute wrap-around
            start = self.idx % self.capacity
            end = (self.idx + B) % self.capacity

            if end <= start:
                # Wraps around: fill from start to capacity, then 0 to end
                remaining = self.capacity - start
                self.buffer[start : start + remaining] = tensor[:remaining]
                self.buffer[:end] = tensor[remaining:]
            else:
                # Doesn't wrap
                self.buffer[start : start + B] = tensor
            self.idx += B
        else:
            # Plenty of room
            self.buffer = torch.cat(
                [self.buffer, tensor], dim=0
            )
            self.idx += B

    def get_all(self) -> torch.Tensor:
        """Return cached history as [cache_size, d_model].

        Returns the buffer as-is (may be padded with zeros).
        """
        return self.buffer

    def get_size(self) -> int:
        """Return current cache size (not including padding zeros)."""
        return self.idx

    def get_valid(self) -> torch.Tensor:
        """Return only the valid (non-padded) portion of the cache.

        Returns:
            Tensor of shape [min(idx, capacity), d_model].
        """
        return self.buffer[: min(self.idx, self.capacity)]

    def get_last(self, n: int = 1) -> torch.Tensor:
        """Return the last n entries from the cache.

        Args:
            n: Number of last entries to return.

        Returns:
            Tensor of shape [min(n, cache_size), d_model].
        """
        valid = self.get_valid()
        return valid[-n:] if len(valid) > 0 else valid
