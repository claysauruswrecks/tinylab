"""Entry point for python -m m2r.bench.runners.

Runs the sequential grid launcher (launch.py).
For parallel execution, use: python -m m2r.bench.runners.parallel_grid
"""

from .launch import main

main()
