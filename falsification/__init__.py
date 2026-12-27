"""Falsification test suite — CPU-only, offline.

Each test is self-contained. Run individual tests with:
    python falsification/k0_memory_baseline.py
    python falsification/k1_count_cap_decay.py
    ...

Or run all tests via the test runner:
    python falsification/run_all.py

Test catalog:
    K0  Memory baseline       — Can counting memory beat a neural net?
    K1  Count cap / decay     — Do bounded tables spike at topic switches?
    K2  Table size scaling    — Does bigger memory help monotonically?
    K3  Order comparison      — Does context length matter?
    K4  Hybrid kill           — Does memory+MLP beat memory alone?
    K5  SSD-only kill         — Does SSD beat counting memory?
    K6  LSTM vs. SSD          — Does recurrence beat attention?
    K7  Position encoding     — Does position info matter?
    K8  Dropout               — Does stochastic regularization matter?
    K9  FFN kill              — Does the FFN matter?
    K10 Architecture kill     — Can ANY model beat n-gram baseline?
"""

from __future__ import annotations

__all__ = [
    "k0_memory_baseline",
    "k1_count_cap_decay",
    "k2_table_size_scaling",
    "k3_order_comparison",
    "k4_hybrid",
    "k5_ssd_only",
    "k6_lstm_vs_ssd",
    "k7_position_encoding",
    "k8_dropout",
    "k9_ffn",
    "k10_architecture",
]
