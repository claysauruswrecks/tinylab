"""Entry point for python -m tinylab.bench.runners.

Runs the sequential grid launcher (launch.py).
For parallel execution, use: python -m tinylab.bench.runners.parallel_grid
"""

from .launch import main

main()
