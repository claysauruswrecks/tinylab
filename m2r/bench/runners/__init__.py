"""Benchmark runners — orchestration and execution harness.

Runners drive training runs and coordinate benchmark suites:

- ``grid`` — unified grid benchmark runner (runs all suites in sequence)
- ``launch`` — experiment launcher (reads YAML, runs train.py)
- ``grid_bench`` — standalone grid benchmark (v0 vs v1)
- ``certification_bench`` — 20m-token certification benchmark
"""

from __future__ import annotations
