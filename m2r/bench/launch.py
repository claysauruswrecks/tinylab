"""Shim. Use: uv run python -m m2r.bench.runners.launch

Kept so old docs that say `python bench/launch.py` still start the package launcher.
"""

from m2r.bench.runners.launch import main

if __name__ == "__main__":
    main()
