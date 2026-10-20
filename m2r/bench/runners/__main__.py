"""Entry point for python -m m2r.bench.runners.

Dispatches to parallel_grid or launch based on arguments.
"""

import sys

if "--parallel" in sys.argv or "-p" in sys.argv:
    sys.argv = [a for a in sys.argv if a not in ("--parallel", "-p")]
    from .parallel_grid import main
else:
    from .launch import main

main()
